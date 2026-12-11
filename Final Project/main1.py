"""Living Pagoda: Master Pi, local gold pose + remote MQTT pose + two LEDs."""
import argparse
import json
import os
import threading
import time
import math
import numpy as np

import board
import cv2
import paho.mqtt.client as mqtt
from adafruit_pca9685 import PCA9685

TOPIC = 'IDD/livingpagoda/zz979-ys2473/roomB'


def detect(frame, args):
    # Restrict detection to the room, not the surrounding table/other room.
    x, y, w, h = args.roi or (0, 0, frame.shape[1], frame.shape[0])
    crop = frame[y:y+h, x:x+w]
    if crop.size == 0:
        raise ValueError('ROI is outside the camera frame')
    hsv = cv2.cvtColor(crop, cv2.COLOR_BGR2HSV)
    mask = cv2.inRange(hsv, np.array(args.hsv_low, dtype=np.uint8),
                       np.array(args.hsv_high, dtype=np.uint8))
    kernel = np.ones((3, 3), np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8), iterations=2)
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    contour = max(contours, key=cv2.contourArea, default=None)
    area = cv2.contourArea(contour) if contour is not None else 0.0
    view = frame.copy() if args.preview else None
    if view is not None:
        cv2.rectangle(view, (x,y), (x+w-1,y+h-1), (180,180,180), 1)
    if area < args.min_area:
        return 'EMPTY', area, None, view, mask
    corners = cv2.boxPoints(cv2.minAreaRect(contour))
    edges = np.roll(corners, -1, axis=0) - corners
    lengths = np.linalg.norm(edges, axis=1)
    long = edges[int(np.argmax(lengths))]
    angle = math.degrees(math.atan2(abs(float(long[1])), abs(float(long[0]))))
    aspect = float(max(lengths) / max(1e-6, min(lengths)))
    if aspect < args.min_aspect:
        pose = 'UNKNOWN'
    elif angle <= args.lying_angle:
        pose = 'RESTING'
    elif angle >= args.standing_angle:
        pose = 'STANDING'
    else:
        pose = 'UNKNOWN'
    if view is not None:
        points = np.round(corners + [x,y]).astype(np.int32)
        cv2.polylines(view, [points], True, (0,255,0), 2)
        center = corners.mean(axis=0) + [x,y]
        a, b = np.round(center-long/2).astype(int), np.round(center+long/2).astype(int)
        cv2.line(view, tuple(a), tuple(b), (255,255,255), 2)
    return pose, area, angle, view, mask


class Room:
    def __init__(self):
        self.seen = None
        self.updated = None
        self.present = False
        self.pose = 'STANDING'
        self.pending = None
        self.pending_since = None
        self.phase = 0.0
        self.departure_level = 1.0

    def level(self, now, args):
        if self.updated is None or now-self.updated > getattr(args, "timeout", 3):
            return 'OFFLINE', 0.0
        if self.present:
            if self.pose == 'RESTING':
                v = args.minimum + (1-args.minimum)*(1+math.cos(2*math.pi*(now-self.phase)/args.period))/2
                return 'RESTING', v
            return 'STANDING', 1.0
        elapsed = math.inf if self.seen is None else now-self.seen
        if elapsed < args.hold:
            return 'HOLD', self.departure_level
        if args.fade > 0 and elapsed < args.hold + args.fade:
            return 'FADING', self.departure_level * max(0, 1-(elapsed-args.hold)/args.fade)
        return 'EMPTY', 0.0

    def update(self, raw, now, args):
        if raw == 'EMPTY':
            # Brief segmentation dropouts must not interrupt a breathing cycle.
            if self.seen is None or now-self.seen >= args.lost_grace:
                if self.present:
                    self.departure_level = self.level(now, args)[1]
                self.present = False
                self.pending = None
                if self.seen is None or now-self.seen >= args.hold+args.fade:
                    self.pose = 'STANDING'
        else:
            self.present = True
            self.seen = now
            if raw == 'UNKNOWN':
                pass  # preserve pending pose across ambiguous frames
            elif raw == self.pose:
                self.pending = None
            elif raw != self.pending:
                self.pending, self.pending_since = raw, now
            elif now-self.pending_since >= args.confirm:
                self.pose = raw
                self.phase = now
                self.pending = None
        self.updated = now


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--camera', type=int, default=0)
    p.add_argument('--broker', default='127.0.0.1')
    p.add_argument('--port', type=int, default=1883)
    p.add_argument('--topic', default=TOPIC)
    p.add_argument('--dashboard-topic', default=TOPIC.rsplit('/', 1)[0] + '/dashboard')
    p.add_argument('--hold', type=float, default=2)
    p.add_argument('--fade', type=float, default=5)
    p.add_argument('--period', type=float, default=6)
    p.add_argument('--minimum', type=float, default=.15)
    p.add_argument('--confirm', type=float, default=.25)
    p.add_argument('--lost-grace', type=float, default=1.5)
    p.add_argument('--hsv-low', type=int, nargs=3, default=[8,45,35])
    p.add_argument('--hsv-high', type=int, nargs=3, default=[45,255,255])
    p.add_argument('--min-area', type=float, default=250)
    p.add_argument('--min-aspect', type=float, default=1.15)
    p.add_argument('--lying-angle', type=float, default=30)
    p.add_argument('--standing-angle', type=float, default=60)
    p.add_argument('--roi', type=int, nargs=4, metavar=('X','Y','W','H'))
    p.add_argument('--preview', action='store_true')
    p.add_argument('--timeout', type=float, default=3)
    p.add_argument('--single', action='store_true', help='Room A only, no MQTT connection')
    args = p.parse_args()
    if not (min(args.hold,args.fade,args.confirm,args.lost_grace)>=0 and args.lost_grace<=args.hold and args.period>0 and 0<=args.minimum<=1 and args.min_area>0 and args.min_aspect>=1 and 0<=args.lying_angle<args.standing_angle<=90):
        p.error('Invalid timing, brightness, area or angle')
    if any(not 0<=a<=b<=limit for a,b,limit in zip(args.hsv_low,args.hsv_high,[179,255,255])):
        p.error('Invalid HSV range')
    if args.roi and (min(args.roi[:2])<0 or min(args.roi[2:])<=0):
        p.error('Invalid ROI')
    if args.timeout <= 0:
        p.error('Invalid timeout')
    stop = threading.Event()
    lock = threading.Lock()
    rooms = {name: Room() for name in ('A', 'B')}

    def update(name, raw):
        with lock:
            rooms[name].update(raw, time.monotonic(), args)

    def offline(name):
        with lock:
            rooms[name] = Room()

    def camera_worker():
        while not stop.is_set():
            cap = None
            last_log = -math.inf
            try:
                cap = cv2.VideoCapture(args.camera)
                cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
                cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
                if not cap.isOpened():
                    raise RuntimeError('Could not open camera')
                while not stop.is_set():
                    ok, frame = cap.read()
                    if not ok:
                        raise RuntimeError('Camera frame unavailable')
                    raw, area, angle, view, mask = detect(frame, args)
                    update('A', raw)
                    now = time.monotonic()
                    if now-last_log >= 1:
                        print(f'Camera A: {raw} | angle {angle} | area {area:.0f}', flush=True)
                        last_log = now
                    if args.preview:
                        cv2.putText(view, raw, (8,25), cv2.FONT_HERSHEY_SIMPLEX, .7, (255,255,255), 2)
                        cv2.imshow('Room A', view)
                        cv2.imshow('Gold mask A', mask)
                        if cv2.waitKey(1)&0xFF == ord('q'):
                            stop.set()
            except Exception as exc:
                offline('A')
                print(f'Room A camera error: {exc}; retrying', flush=True)
            finally:
                if cap is not None:
                    cap.release()
                if args.preview:
                    cv2.destroyAllWindows()
            stop.wait(2)

    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    if os.environ.get('MQTT_USER'):
        client.username_pw_set(os.environ['MQTT_USER'], os.environ.get('MQTT_PASSWORD'))

    def on_connect(client, userdata, flags, reason_code, properties):
        print(f'MQTT connection: {reason_code}', flush=True)
        if not reason_code.is_failure:
            client.subscribe(args.topic, qos=0)

    def on_disconnect(client, userdata, disconnect_flags, reason_code, properties):
        offline('B')
        print(f'MQTT disconnected: {reason_code}', flush=True)

    def on_message(client, userdata, msg):
        if msg.retain:  # never use a stale retained occupancy reading
            return
        try:
            data = json.loads(msg.payload)
            if not isinstance(data, dict):
                return
            if data.get('online') is False:
                offline('B')
            elif data.get('online') is True and type(data.get('present')) is bool:
                raw = data.get('pose')
                if raw not in ('STANDING','RESTING','UNKNOWN','EMPTY'):
                    raw = 'STANDING' if data['present'] else 'EMPTY'
                update('B', raw if data['present'] else 'EMPTY')
        except (ValueError, TypeError):
            return

    client.on_connect = on_connect
    client.on_disconnect = on_disconnect
    client.on_message = on_message
    client.reconnect_delay_set(1, 10)

    pca = None
    i2c = None
    leds = {}
    worker = None
    network_started = False
    try:
        i2c = board.I2C()
        pca = PCA9685(i2c, address=0x40)
        pca.frequency = 1000
        for name, channel in (('A', 15), ('B', 10)):
            leds[name] = pca.channels[channel]
            leds[name].duty_cycle = 0
        if not args.single:
            client.connect_async(args.broker, args.port, keepalive=15)
            client.loop_start()
            network_started = True
        worker = threading.Thread(target=camera_worker, daemon=True)
        worker.start()
        previous = {}
        duties = {}
        last_publish = float('-inf')
        print('Master ready: A=CH15, B=CH10. Ctrl+C to stop.', flush=True)
        while not stop.is_set():
            with lock:
                now = time.monotonic()
                snapshot = {name: room.level(now, args) for name, room in rooms.items()}
            telemetry = {}
            for name, (state, level) in snapshot.items():
                duty = round(65535 * level ** 2)
                if duties.get(name) != duty:
                    leds[name].duty_cycle = duty
                    duties[name] = duty
                telemetry[name] = {'state': state, 'brightness': round(level * 100, 1), 'channel': 15 if name == 'A' else 10}
                if previous.get(name) != state:
                    print(f'Room {name}: {state} | brightness {level:.0%}', flush=True)
                    previous[name] = state
            if client.is_connected() and now - last_publish >= 0.25:
                client.publish(args.dashboard_topic, json.dumps({'rooms': telemetry}), qos=0, retain=False)
                last_publish = now
            stop.wait(0.02)
    except KeyboardInterrupt:
        print('Stopping master...', flush=True)
    finally:
        stop.set()
        for led in leds.values():
            try:
                led.duty_cycle = 0
            except Exception as exc:
                print(f'LED cleanup: {exc}', flush=True)
        if pca is not None:
            pca.deinit()
        if network_started:
            client.disconnect()
            client.loop_stop()
        if worker is not None:
            worker.join(timeout=3)
        if i2c is not None:
            i2c.deinit()


if __name__ == '__main__':
    main()
