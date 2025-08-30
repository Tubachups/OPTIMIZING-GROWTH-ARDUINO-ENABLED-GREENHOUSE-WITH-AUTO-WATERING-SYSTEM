import time
import board
import adafruit_dht
import RPi.GPIO as GPIO

# === Setup GPIO for Relay ===
CIRCULATE_PIN = 16
EXHAUST_PIN = 20
INTAKE_PIN = 21

GPIO.setmode(GPIO.BCM)
GPIO.setup(INTAKE_PIN, GPIO.OUT)
GPIO.setup(EXHAUST_PIN, GPIO.OUT)
GPIO.setup(CIRCULATE_PIN, GPIO.OUT)

GPIO.output(INTAKE_PIN, GPIO.HIGH)
GPIO.output(EXHAUST_PIN, GPIO.HIGH)
GPIO.output(CIRCULATE_PIN, GPIO.HIGH)

# Use GPIO4 (Pin 7 on Pi header) – change as needed
DHT_PIN = board.D12  # This corresponds to GPIO4

# Initialize DHT11 device
dht_device = adafruit_dht.DHT11(DHT_PIN)


try:
    while True:
        try:
            # Read temperature and humidity
            temp = dht_device.temperature
            humidity = dht_device.humidity

            if temp is not None and humidity is not None:
                print(f"Temp: {temp:.1f}°C | Humidity: {humidity:.1f}%")
            
            else:
                print("Failed to retrieve data from DHT11 sensor")
            GPIO.output(INTAKE_PIN, GPIO.LOW)
            GPIO.output(EXHAUST_PIN, GPIO.LOW)
            GPIO.output(CIRCULATE_PIN, GPIO.LOW)

            

        except RuntimeError as error:
            # Common for DHTs to have occasional read errors
            print(f"RuntimeError: {error}")
            time.sleep(0.5)
            continue

        time.sleep(0.5)

except KeyboardInterrupt:
    print("Exiting gracefully")
    dht_device.exit()
    GPIO.cleanup()
