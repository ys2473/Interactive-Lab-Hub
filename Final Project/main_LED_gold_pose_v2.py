"""Living Pagoda: one-camera gold figurine pose test, no MQTT or YOLO."""
import argparse
import math
import threading
import time

import cv2
import numpy as np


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
        if self.updated is None or now-self.updated > 3:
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
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--camera', type=int, default=0)
    p.add_argument('--channel', type=int, choices=range(16), default=15)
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
    p.add_argument('--detect-only', action='store_true', help='Do not initialize LED hardware')
    args = p.parse_args()
    if not (min(args.hold,args.fade,args.confirm,args.lost_grace)>=0 and args.lost_grace<=args.hold and args.period>0 and 0<=args.minimum<=1 and args.min_area>0 and args.min_aspect>=1 and 0<=args.lying_angle<args.standing_angle<=90):
        p.error('Invalid timing, brightness, area or angle')
    if any(not 0<=a<=b<=limit for a,b,limit in zip(args.hsv_low,args.hsv_high,[179,255,255])):
        p.error('Invalid HSV range')
    if args.roi and (min(args.roi[:2])<0 or min(args.roi[2:])<=0):
        p.error('Invalid ROI')
    stop = threading.Event()
    lock = threading.Lock()
    room = Room()
    pca = i2c = led = cap = worker = None
    errors = []

    def pwm():
        previous = None
        duty_old = None
        try:
            while not stop.is_set():
                with lock:
                    state, level = room.level(time.monotonic(), args)
                duty = round(65535 * level**2)
                if led is not None and duty != duty_old:
                    led.duty_cycle = duty
                    duty_old = duty
                if previous != state:
                    print(f'State: {state} | brightness {level:.0%}', flush=True)
                    previous = state
                stop.wait(.02)
        except Exception as exc:
            errors.append(exc)
            stop.set()

    try:
        if not args.detect_only:
            import board
            from adafruit_pca9685 import PCA9685
            i2c = board.I2C()
            pca = PCA9685(i2c, address=0x40)
            pca.frequency = 1000
            led = pca.channels[args.channel]
            led.duty_cycle = 0
        cap = cv2.VideoCapture(args.camera)
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        if not cap.isOpened():
            raise RuntimeError('Could not open camera')
        worker = threading.Thread(target=pwm, daemon=True)
        worker.start()
        print('Gold pose test ready. Ctrl+C or q (preview) to stop.', flush=True)
        last_log = -math.inf
        while not stop.is_set():
            ok, frame = cap.read()
            if not ok:
                raise RuntimeError('Camera frame unavailable')
            raw, area, angle, view, mask = detect(frame, args)
            now = time.monotonic()
            with lock:
                room.update(raw, now, args)
                state, level = room.level(now, args)
            angle_text = '--' if angle is None else f'{angle:.1f}'
            status = f'{raw} | angle {angle_text} | area {area:.0f}'
            if now-last_log >= 1:
                print(f'{status} | LED {state} {level:.0%}', flush=True)
                last_log = now
            if args.preview:
                cv2.putText(view,status,(8,25),cv2.FONT_HERSHEY_SIMPLEX,.55,(255,255,255),2)
                cv2.putText(view,f'{state} {level:.0%}',(8,50),cv2.FONT_HERSHEY_SIMPLEX,.65,(255,255,255),2)
                cv2.imshow('Living Pagoda - pose',view)
                cv2.imshow('Gold mask',mask)
                if cv2.waitKey(1)&0xFF == ord('q'):
                    break
        if errors:
            raise RuntimeError(f'LED worker: {errors[0]}')
    except KeyboardInterrupt:
        print('Stopping...',flush=True)
    finally:
        stop.set()
        if worker is not None:
            worker.join()
        if cap is not None:
            cap.release()
        if led is not None:
            led.duty_cycle = 0
        if pca is not None:
            pca.deinit()
        if i2c is not None:
            i2c.deinit()
        if args.preview:
            cv2.destroyAllWindows()


if __name__ == '__main__':
    main()
