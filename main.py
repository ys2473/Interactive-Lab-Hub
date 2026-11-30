import argparse
import time
from pathlib import Path

import cv2
import board
from ultralytics import YOLO
from adafruit_pca9685 import PCA9685

parser = argparse.ArgumentParser()
parser.add_argument('--model', default=str(Path(__file__).resolve().parent.parent / 'Lab 5' / 'yolo26n_ncnn_model'))
parser.add_argument('--camera', type=int, default=0)
parser.add_argument('--occupied-channel', type=int, choices=range(16), default=15)
parser.add_argument('--empty-channel', type=int, choices=range(16), default=None)
parser.add_argument('--hold', type=float, default=5)
parser.add_argument('--conf', type=float, default=0.4)
parser.add_argument('--preview', action='store_true')
args = parser.parse_args()
if args.empty_channel == args.occupied_channel:
    parser.error('LED channels must be different')
if args.hold < 0 or not 0 < args.conf <= 1:
    parser.error('Invalid hold or confidence')

pca = None
cap = None
i2c = None
leds = []
try:
    i2c = board.I2C()
    pca = PCA9685(i2c, address=0x40)
    pca.frequency = 1000
    occupied_led = pca.channels[args.occupied_channel]

    leds.append(occupied_led)
    empty_led = None
    if args.empty_channel is not None:
        empty_led = pca.channels[args.empty_channel]
        leds.append(empty_led)
    for led in leds:
        led.duty_cycle = 0

    model = YOLO(args.model, task='detect')
    cap = cv2.VideoCapture(args.camera)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    if not cap.isOpened():
        raise RuntimeError('Could not open camera')
    last_seen = None
    previous = None
    print('Camera ready. Ctrl+C to stop.', flush=True)
    while True:
        ok, frame = cap.read()
        if not ok:
            raise RuntimeError('Camera frame unavailable')
        result = model.predict(frame, imgsz=320, conf=args.conf, classes=[0], verbose=False)[0]
        count = len(result.boxes)
        now = time.monotonic()
        if count:
            last_seen = now
        occupied = last_seen is not None and (count > 0 or now - last_seen < args.hold)
        state = 'OCCUPIED' if occupied else 'EMPTY'
        if state != previous:
            for led in leds:
                led.duty_cycle = 0
            if occupied:
                occupied_led.duty_cycle = 0xFFFF
            elif empty_led is not None:
                empty_led.duty_cycle = 0xFFFF
            print(f'State: {state} | people: {count}', flush=True)
            previous = state
        if args.preview:
            view = result.plot()
            cv2.putText(view, state, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
            cv2.imshow('Living Pagoda', view)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
except KeyboardInterrupt:
    print('\nStopped')
finally:
    for led in leds:
        try:
            led.duty_cycle = 0
        except Exception as exc:
            print(f'LED cleanup failed: {exc}')
    if pca is not None:
        pca.deinit()
    if cap is not None:
        cap.release()
    if args.preview:
        cv2.destroyAllWindows()
