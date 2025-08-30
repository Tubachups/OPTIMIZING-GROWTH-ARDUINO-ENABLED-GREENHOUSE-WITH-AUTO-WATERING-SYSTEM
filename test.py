import time
import threading
import serial
import board
import adafruit_dht
import RPi.GPIO as GPIO
from db_method import get_db_connection, save_data_loop
from datetime import datetime

# === Database Connection ===
conn, cursor = get_db_connection()

# === Initialize DHT Sensor ===
DHT_PIN = board.D26
sensor = adafruit_dht.DHT11(DHT_PIN)

# === Initialize Serial Communication ===
ser = serial.Serial('/dev/ttyUSB1', 115200, timeout=1.0)
time.sleep(2)
ser.reset_input_buffer()

# === Setup GPIO for Relay ===
PUMP_PIN = 6
LED_PIN = 13
UV_PIN = 19
CIRCULATE_PIN = 16
EXHAUST_PIN = 20
INTAKE_PIN = 21

GPIO.setmode(GPIO.BCM)
GPIO.setup(LED_PIN, GPIO.OUT)
GPIO.setup(PUMP_PIN, GPIO.OUT)
GPIO.setup(UV_PIN, GPIO.OUT)
GPIO.setup(INTAKE_PIN, GPIO.OUT)
GPIO.setup(EXHAUST_PIN, GPIO.OUT)
GPIO.setup(CIRCULATE_PIN, GPIO.OUT)

GPIO.output(LED_PIN, GPIO.HIGH)
GPIO.output(PUMP_PIN, GPIO.HIGH)
GPIO.output(UV_PIN, GPIO.HIGH)
GPIO.output(INTAKE_PIN, GPIO.HIGH)
GPIO.output(EXHAUST_PIN, GPIO.HIGH)
GPIO.output(CIRCULATE_PIN, GPIO.HIGH)

uv_mode = threading.Event()
uv_mode.clear()

# === Shared Variables ===
shared_data = {
    "temp": "--",
    "humidity": "--",
    "moisture": "--",
    "ph": "--",
    "co2": "--",
    "nh3": "--",
    "nox": "--",
    "water_lvl": "--",
    "photoresistor": "--"
}

# === Print Status ===
def print_status():
    while True:
        print("\n" + "=" * 40)
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}]")
        print(f"Temp: {shared_data['temp']} °C")
        print(f"Humidity: {shared_data['humidity']} %")
        print(f"Soil Moisture: {shared_data['moisture']} %")
        print(f"pH Value: {shared_data['ph']}")
        print(f"CO2: {shared_data['co2']} ppm")
        print(f"NH3: {shared_data['nh3']} ppm")
        print(f"NOx: {shared_data['nox']} ppm")
        print(f"Water Level: {shared_data['water_lvl']}")
        print(f"Photoresistor: {shared_data['photoresistor']}")
        print("=" * 40)
        time.sleep(2)

# === DHT11 Loop ===
def dht_loop():
    while True:
        try:
            temp_c = sensor.temperature
            humidity = sensor.humidity
            shared_data["temp"] = f"{temp_c:.1f}"
            shared_data["humidity"] = f"{humidity:.1f}"
            GPIO.output(INTAKE_PIN, GPIO.LOW)
            GPIO.output(EXHAUST_PIN, GPIO.LOW)
            GPIO.output(CIRCULATE_PIN, GPIO.LOW)
        except RuntimeError:
            shared_data["temp"] = "--"
            shared_data["humidity"] = "--"
        except Exception as e:
            sensor.exit()
            raise e
        time.sleep(2)

# === UV/LED Alternating Mode ===
def uv_led_alternating_loop():
    UV_DURATION = 15
    LED_DURATION = 45
    INTERVAL = 0.1

    while True:
        uv_mode.wait()
        GPIO.output(UV_PIN, GPIO.LOW)
        GPIO.output(LED_PIN, GPIO.HIGH)
        elapsed = 0
        while uv_mode.is_set() and elapsed < UV_DURATION:
            time.sleep(INTERVAL)
            elapsed += INTERVAL

        GPIO.output(UV_PIN, GPIO.HIGH)
        if not uv_mode.is_set():
            continue

        GPIO.output(LED_PIN, GPIO.LOW)
        elapsed = 0
        while uv_mode.is_set() and elapsed < LED_DURATION:
            time.sleep(INTERVAL)
            elapsed += INTERVAL

        GPIO.output(LED_PIN, GPIO.HIGH)

# === Serial Loop ===
def serial_loop():
    while True:
        time.sleep(0.01)
        if ser.in_waiting > 0:
            line = ser.readline().decode('utf-8').strip()

            if "Water Lvl:" in line:
                shared_data["water_lvl"] = line.split(":")[1].strip()

            elif "pH Value:" in line:
                ph_value = line.split(":")[1].strip()
                shared_data["ph"] = ph_value

            elif "Soil Moisture:" in line:
                try:
                    moisture = int(line.split(":")[1].strip().replace("%", ""))
                    shared_data["moisture"] = str(moisture)
                    if moisture < 40:
                        GPIO.output(PUMP_PIN, GPIO.HIGH)
                    elif moisture >= 60:
                        GPIO.output(PUMP_PIN, GPIO.LOW)
                except ValueError:
                    shared_data["moisture"] = "--"

            elif "CO2 (ppm):" in line:
                shared_data["co2"] = line.split(":")[1].strip().replace("ppm", "")

            elif "NH3 (ppm):" in line:
                shared_data["nh3"] = line.split(":")[1].strip().replace("ppm", "")

            elif "NOx (ppm):" in line:
                shared_data["nox"] = line.split(":")[1].strip().replace("ppm", "")

            elif line.lower() == "dark":
                uv_mode.set()
                shared_data["photoresistor"] = "Dark"

            elif line.lower() == "light":
                uv_mode.clear()
                GPIO.output(LED_PIN, GPIO.HIGH)
                GPIO.output(UV_PIN, GPIO.HIGH)
                shared_data["photoresistor"] = "Light"

# === Start Threads ===
try:
    threading.Thread(target=dht_loop, daemon=True).start()
    threading.Thread(target=uv_led_alternating_loop, daemon=True).start()
    threading.Thread(target=serial_loop, daemon=True).start()
    threading.Thread(target=print_status, daemon=True).start()

    # Save data every 30s
    threading.Thread(target=lambda: save_data_loop(
        lambda: shared_data["temp"],
        lambda: shared_data["humidity"],
        lambda: shared_data["moisture"],
        lambda: shared_data["ph"],
        lambda: shared_data["co2"],
        lambda: shared_data["nh3"],
        lambda: shared_data["nox"],
        lambda: shared_data["water_lvl"],
        conn, cursor), daemon=True).start()

    while True:
        time.sleep(1)

except KeyboardInterrupt:
    print("Shutting down...")
    sensor.exit()
    ser.close()
    GPIO.cleanup()
