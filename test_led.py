
import time
import board
from adafruit_pca9685 import PCA9685

i2c = board.I2C()
pca = PCA9685(i2c, address=0x40)
pca.frequency = 1000

led = pca.channels[15]

try:
    while True:
        led.duty_cycle = 0xFFFF
        print("LED ON")
        time.sleep(2)

        led.duty_cycle = 0
        print("LED OFF")
        time.sleep(2)

except KeyboardInterrupt:
    print("\nTest stopped")

finally:
    led.duty_cycle = 0
    pca.deinit()
