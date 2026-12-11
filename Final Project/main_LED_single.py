
import argparse
import time
from pathlib import Path

import cv2
import board
from ultralytics import YOLO
from adafruit_pca9685 import PCA9685


# ==========================================
# Configuration
# ==========================================

parser = argparse.ArgumentParser()

parser.add_argument(
    '--model',
    default=str(
        Path(__file__).resolve().parent.parent
        / 'Lab 5'
        / 'yolo26n_ncnn_model'
    )
)

parser.add_argument('--camera', type=int, default=0)
parser.add_argument('--channel', type=int, choices=range(16), default=15)
parser.add_argument('--hold', type=float, default=2)
parser.add_argument('--fade', type=float, default=5)
parser.add_argument('--conf', type=float, default=0.4)
parser.add_argument('--preview', action='store_true')

args = parser.parse_args()

if args.hold < 0 or args.fade < 0:
    parser.error('Hold and fade must be non-negative')

if not 0 < args.conf <= 1:
    parser.error('Invalid confidence threshold')


# ==========================================
# Initialize variables
# ==========================================

pca = None
cap = None
i2c = None
led = None

last_seen = None
previous_state = None
previous_duty = None


try:

    # ======================================
    # Initialize PCA9685 and LED
    # ======================================

    i2c = board.I2C()

    pca = PCA9685(i2c, address=0x40)
    pca.frequency = 1000

    led = pca.channels[args.channel]
    led.duty_cycle = 0

    print(f'LED initialized on Channel {args.channel}')


    # ======================================
    # Initialize YOLO model and camera
    # ======================================

    print('Loading YOLO model...')

    model = YOLO(args.model, task='detect')

    cap = cv2.VideoCapture(args.camera)

    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

    if not cap.isOpened():
        raise RuntimeError('Could not open camera')

    print('Camera ready.')
    print(f'Hold duration: {args.hold} seconds')
    print(f'Fade duration: {args.fade} seconds')
    print('Press Ctrl+C to stop.', flush=True)


    # ======================================
    # Main detection loop
    # ======================================

    while True:

        ok, frame = cap.read()

        if not ok:
            raise RuntimeError('Camera frame unavailable')

        # Detect people only
        result = model.predict(
            frame,
            imgsz=320,
            conf=args.conf,
            classes=[0],
            verbose=False
        )[0]

        count = len(result.boxes)
        now = time.monotonic()

        # Update last detected time
        if count > 0:
            last_seen = now

        elapsed = (
            float('inf')
            if last_seen is None
            else now - last_seen
        )


        # ==================================
        # Determine room state and brightness
        # ==================================

        if count > 0:

            # Person detected: full brightness
            brightness = 1.0
            state = 'OCCUPIED'

        elif elapsed < args.hold:

            # Temporary detection loss
            brightness = 1.0
            state = 'HOLD'

        elif (
            args.fade > 0
            and elapsed < args.hold + args.fade
        ):

            # Gradual fade-out
            progress = (elapsed - args.hold) / args.fade

            brightness = max(0.0, 1.0 - progress)
            state = 'FADING'

        else:

            # Room is empty
            brightness = 0.0
            state = 'EMPTY'


        # ==================================
        # Update LED brightness
        # ==================================

        # Gamma adjustment for softer visual fading
        duty = round(0xFFFF * brightness ** 2)

        if duty != previous_duty:
            led.duty_cycle = duty
            previous_duty = duty


        # ==================================
        # Terminal output
        # ==================================

        if state != previous_state:

            print(
                f'State: {state} | '
                f'People: {count} | '
                f'Brightness: {brightness * 100:.0f}%',
                flush=True
            )

            previous_state = state


        # ==================================
        # Optional camera preview
        # ==================================

        if args.preview:

            view = result.plot()

            status = (
                f'{state} | '
                f'People: {count} | '
                f'Brightness: {brightness * 100:.0f}%'
            )

            cv2.putText(
                view,
                status,
                (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (255, 255, 255),
                2
            )

            cv2.imshow('Living Pagoda - Single LED', view)

            if cv2.waitKey(1) & 0xFF == ord('q'):
                break


except KeyboardInterrupt:

    print('\nProgram stopped.')


# ==========================================
# Cleanup
# ==========================================

finally:

    if led is not None:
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

    print('Living Pagoda stopped.')
