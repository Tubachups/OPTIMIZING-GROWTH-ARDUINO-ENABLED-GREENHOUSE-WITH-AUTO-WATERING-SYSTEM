import time
import serial
import RPi.GPIO as GPIO

# === Serial Setup ===
ser = serial.Serial('/dev/ttyUSB1', 115200, timeout=1.0)
time.sleep(2)
ser.reset_input_buffer()

# === GPIO Setup ===
PUMP_PIN = 6
GPIO.setmode(GPIO.BCM)
GPIO.setup(PUMP_PIN, GPIO.OUT)
GPIO.output(PUMP_PIN, GPIO.HIGH)  # Default OFF (Relay logic may vary)

print("Starting Soil Moisture Monitoring (console output only)...\n")

try:
    while True:
        time.sleep(0.01)
        if ser.in_waiting > 0:
            line = ser.readline().decode('utf-8').strip()

            if "Soil Moisture:" in line:
                moisture_str = line.split(":")[1].strip().replace("%", "")
                try:
                    moisture = int(moisture_str)
                    print(f"Soil Moisture: {moisture}%")

                    # Relay control logic
                    if moisture < 40:
                        GPIO.output(PUMP_PIN, GPIO.HIGH)  # Turn ON pump
                        print("Pump: ON")
                    elif moisture >= 60:
                        GPIO.output(PUMP_PIN, GPIO.LOW)   # Turn OFF pump
                        print("Pump: OFF")

                except ValueError:
                    print("Invalid soil moisture data.")

except KeyboardInterrupt:
    print("\nShutting down...")
    ser.close()
    GPIO.cleanup()
