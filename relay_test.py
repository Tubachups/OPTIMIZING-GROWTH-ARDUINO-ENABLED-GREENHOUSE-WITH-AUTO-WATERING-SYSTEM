import RPi.GPIO as GPIO
import time

RELAY_PIN = 21

GPIO.setmode(GPIO.BCM)
GPIO.setup(RELAY_PIN, GPIO.OUT)

print("Turning relay ON")
GPIO.output(RELAY_PIN, GPIO.LOW)
time.sleep(3)

print("Turning relay OFF")
GPIO.output(RELAY_PIN, GPIO.HIGH)

GPIO.cleanup()
