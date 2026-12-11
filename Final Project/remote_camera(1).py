"""Living Pagoda: Remote Pi, sends raw gold pose states (no video)."""
import argparse
import json
import os
import time
import math
import numpy as np

import cv2
import paho.mqtt.client as mqtt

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


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--camera', type=int, default=0)
    p.add_argument('--broker', required=True)
    p.add_argument('--port', type=int, default=1883)
    p.add_argument('--topic', default=TOPIC)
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
    args = p.parse_args()
    if not (min(args.hold,args.fade,args.confirm,args.lost_grace)>=0 and args.lost_grace<=args.hold and args.period>0 and 0<=args.minimum<=1 and args.min_area>0 and args.min_aspect>=1 and 0<=args.lying_angle<args.standing_angle<=90):
        p.error('Invalid timing, brightness, area or angle')
    if any(not 0<=a<=b<=limit for a,b,limit in zip(args.hsv_low,args.hsv_high,[179,255,255])):
        p.error('Invalid HSV range')
    if args.roi and (min(args.roi[:2])<0 or min(args.roi[2:])<=0):
        p.error('Invalid ROI')
    offline = json.dumps({'online': False})
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    if os.environ.get('MQTT_USER'):
        client.username_pw_set(os.environ['MQTT_USER'], os.environ.get('MQTT_PASSWORD'))
    client.will_set(args.topic, offline, qos=0, retain=False)
    client.on_connect = lambda c, u, f, rc, props: print(f'MQTT connection: {rc}', flush=True)
    client.reconnect_delay_set(1, 10)
    client.connect_async(args.broker, args.port, keepalive=15)
    client.loop_start()
    try:
        print('Remote camera starting. Ctrl+C to stop.', flush=True)
        while True:
            cap = None
            try:
                cap = cv2.VideoCapture(args.camera)
                cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
                cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
                if not cap.isOpened():
                    raise RuntimeError('Could not open camera')
                previous = None
                last_sent = float('-inf')
                while True:
                    ok, frame = cap.read()
                    if not ok:
                        raise RuntimeError('Camera frame unavailable')
                    raw, area, angle, view, mask = detect(frame, args)
                    now = time.monotonic()
                    if client.is_connected() and (raw != previous or now-last_sent >= 0.10):
                        info = client.publish(args.topic, json.dumps({'online': True, 'present': raw != 'EMPTY', 'pose': raw}), qos=0, retain=False)
                        if info.rc == mqtt.MQTT_ERR_SUCCESS:
                            last_sent = now
                            if raw != previous:
                                print(f'Room B: {raw} | angle {angle} | area {area:.0f}', flush=True)
                            previous = raw
                    if args.preview:
                        cv2.putText(view, raw, (8,25), cv2.FONT_HERSHEY_SIMPLEX, .7, (255,255,255), 2)
                        cv2.imshow('Room B', view)
                        cv2.imshow('Gold mask B', mask)
                        if cv2.waitKey(1)&0xFF == ord('q'):
                            return
            except Exception as exc:
                print(f'Camera error: {exc}; retrying', flush=True)
                if client.is_connected():
                    client.publish(args.topic, offline, qos=0, retain=False)
            finally:
                if cap is not None:
                    cap.release()
                if args.preview:
                    cv2.destroyAllWindows()
            time.sleep(2)
    except KeyboardInterrupt:
        print('Stopping remote...', flush=True)
    finally:
        if client.is_connected():
            try:
                client.publish(args.topic, offline, qos=0, retain=False).wait_for_publish(timeout=2)
            except RuntimeError:
                pass
        client.disconnect()
        client.loop_stop()


if __name__ == '__main__':
    main()
