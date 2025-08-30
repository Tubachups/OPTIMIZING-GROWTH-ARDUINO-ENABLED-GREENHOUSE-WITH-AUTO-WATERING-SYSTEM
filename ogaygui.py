import time
import threading
import serial
import board
import adafruit_dht
import RPi.GPIO as GPIO
import tkinter as tk
import sqlite3
from tkinter import messagebox
from tkinter import StringVar
from tkinter import Toplevel, ttk
from db_method import get_db_connection, view_database,save_data_loop
from plot_db import plot_dht11_graph, plot_gases_graph

conn, cursor = get_db_connection()


# === Initialize DHT sensor ===
DHT_PIN = board.D12
sensor = adafruit_dht.DHT11(DHT_PIN)

# === Initialize Serial Communication ===
ser = serial.Serial('/dev/ttyUSB0', 115200, timeout=1.0)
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

# === Tkinter GUI Setup ===
root = tk.Tk()
root.title("OGAY: Optimizing Growth Advance Enchancement using RasPi")
root.configure(bg='#e8f7dd')


# Set window size to 480p and center it
window_width = 500
window_height = 300

screen_width = root.winfo_screenwidth()
screen_height = root.winfo_screenheight()

x_position = (screen_width // 2) - (window_width // 2)
y_position = (screen_height // 2) - (window_height // 2)

root.geometry(f"{window_width}x{window_height}+{x_position}+{y_position}")
root.resizable(False, False)  # Optional: disable resizing


# Tkinter Variables
temp_var = StringVar(value="Temp:  °C")
humidity_var = StringVar(value="Humidity: -- %")
moisture_var = StringVar(value="Soil Moisture: -- %")
ph_var = StringVar(value="pH Value: --")
co2_var = StringVar(value="CO2: -- ppm")
nh3_var = StringVar(value="NH3: -- ppm")
nox_var = StringVar(value="N0x: -- ppm")
water_lvl_var = StringVar(value="Water Level: --")
photoresistor_var = StringVar(value="Photoresistor status: --")



# === Header Title ===
header_label = tk.Label(root, text="Smart Monitoring of Greenhouse Effects", font=('Arial', 20, 'bold'), bg='#e8f7dd')
header_label.pack(pady=(10, 20))

# Create a main container frame inside root
main_frame = tk.Frame(root, bg='#e8f7dd')
main_frame.pack(fill='both', expand=True, padx=20, pady=20)

# === Sensor Display Frame (left column) ===
sensor_frame = tk.Frame(main_frame, bg='#e8f7dd')
sensor_frame.grid(row=0, column=0, sticky='nw')  # top-left corner

# === Buttons Frame (right column) ===
button_frame = tk.Frame(main_frame, bg='#e8f7dd')
button_frame.grid(row=0, column=1, sticky='ne', padx=(50,0))  # top-right corner with some padding left

# === pH Color Mapping ===
pH_COLORS = {
    1: "#ff0000",      # Red (unchanged, already high contrast)
    2: "#c71585",      # **Dark Pink (Medium Violet Red)** - Better than light pink
    3: "#ff4500",       # Orange Red (brighter than standard orange)
    4: "#d2b48c",       # Tan (softer than beige, but still visible)
    5: "#b8860b",       # Dark Goldenrod (replaces yellow)
    6: "#32cd32",       # Lime Green (unchanged)
    7: "#006400",       # Dark Green (unchanged)
    8: "#013220",       # Very Dark Green (unchanged)
    9: "#00ced1",       # Dark Turquoise (more contrast than regular turquoise)
    10: "#87ceeb",      # Sky Blue (softer but still visible)
    11: "#0000ff",      # Blue (unchanged)
    12: "#00008b",      # Dark Blue (unchanged)
    13: "#9400d3",      # Dark Violet (unchanged)
    14: "#800080"       # Purple (unchanged)
}

# Put your labels in sensor_frame
tk.Label(sensor_frame, textvariable=temp_var, font=('Arial', 14, 'bold'), anchor='w', justify='left', bg='#e8f7dd').pack(anchor='w')
tk.Label(sensor_frame, textvariable=humidity_var, font=('Arial', 14, 'bold'), anchor='w', justify='left', bg='#e8f7dd').pack(anchor='w')
tk.Label(sensor_frame, textvariable=moisture_var, font=('Arial', 14, 'bold'), anchor='w', justify='left', bg='#e8f7dd').pack(anchor='w')
ph_label = tk.Label(sensor_frame, textvariable=ph_var, font=('Arial', 14, 'bold'), 
                    anchor='w', justify='left', bg='#e8f7dd')
ph_label.pack(anchor='w')
tk.Label(sensor_frame, textvariable=co2_var, font=('Arial', 14, 'bold'), anchor='w', justify='left', bg='#e8f7dd').pack(anchor='w')
tk.Label(sensor_frame, textvariable=nh3_var, font=('Arial', 14, 'bold'), anchor='w', justify='left', bg='#e8f7dd').pack(anchor='w')
tk.Label(sensor_frame, textvariable=nox_var, font=('Arial', 14, 'bold'), anchor='w', justify='left', bg='#e8f7dd').pack(anchor='w')
water_lvl_label = tk.Label(sensor_frame, textvariable=water_lvl_var, font=('Arial', 14, 'bold'), anchor='w', justify='left', bg='#e8f7dd')
water_lvl_label.pack(anchor='w')
photoresistor_label = tk.Label(sensor_frame, textvariable=photoresistor_var, font=('Arial', 14, 'bold'), anchor='w', justify='left', bg='#e8f7dd')
photoresistor_label.pack(anchor='w')



# Put your buttons in button_frame, aligned right
button_style = {
    'font': ('Arial', 14),
    'bd': 2,
    'relief': 'solid',
    'highlightbackground': 'black',
    'highlightthickness': 1,
    'bg': 'white',
    'width': 15,
}

tk.Button(button_frame, text="View Database", command=lambda: view_database(root, cursor, conn), **button_style).pack(pady=5, anchor='e')
tk.Button(button_frame, text="DHT11 Graph", command=plot_dht11_graph, **button_style).pack(pady=5, anchor='e')
tk.Button(button_frame, text="MQ135 Graph", command=plot_gases_graph, **button_style).pack(pady=5, anchor='e')


# === DHT11 Update Loop ===
def dht_loop():         
    while True:
        try:
            temp_c = sensor.temperature
            humidity = sensor.humidity

            temp_var.set(f"Temp: {temp_c:.1f} °C")
            humidity_var.set(f"Humidity: {humidity} %")
            GPIO.output(INTAKE_PIN, GPIO.LOW)
            GPIO.output(EXHAUST_PIN, GPIO.LOW)
            GPIO.output(CIRCULATE_PIN, GPIO.LOW)

        except RuntimeError as e:
            temp_var.set("Temp: -- °C")
            humidity_var.set("Humidity: -- %")
        except Exception as e:
            sensor.exit()
            raise e

        time.sleep(1)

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

# === Serial Read Loop ===
def serial_loop():
    buffer = []
    while True:
        time.sleep(0.01)
        if ser.in_waiting > 0:
            line = ser.readline().decode('utf-8').strip()
            buffer.append(line)

            if "Water Lvl:" in line:
                water_lvl = line.split(":")[1].strip()
                water_lvl_var.set(f"Water Lvl: {water_lvl}")

                # Determine color
                lvl_lower = water_lvl.lower()
                if lvl_lower in ["empty", "--", "none", ""]:
                    color = "red"
                elif lvl_lower in ["low"]:
                    color = "orange"
                else:
                    color = "green"

                # Update label color (use `config` on the label widget)
                water_lvl_label.config(fg=color)


            elif "pH Value:" in line:
                ph_str = line.split(":")[1].strip()
                ph_var.set(f"pH Value: {ph_str}")
                
                try:
                    ph_value = float(ph_str)
                    # Round to nearest integer for color mapping
                    ph_rounded = round(ph_value)
                    # Clamp the value between 1 and 14
                    ph_rounded = max(1, min(14, ph_rounded))
                    # Get the corresponding color
                    color = pH_COLORS.get(ph_rounded, "black")
                    # Update the label color
                    ph_label.config(fg=color)
                except ValueError:
                    # If pH value can't be converted to float, use default color
                    ph_label.config(fg="black")

            elif "Soil Moisture:" in line:
                moisture_str = line.split(":")[1].strip().replace("%", "")
                try:
                    moisture = int(moisture_str)
                    moisture_var.set(f"Soil Moisture: {moisture}%")
                    if moisture < 40:
                        GPIO.output(PUMP_PIN, GPIO.HIGH)
                    elif moisture >= 60:
                        GPIO.output(PUMP_PIN, GPIO.LOW)
                except ValueError:
                    moisture_var.set("Soil Moisture: -- %")

            elif "CO2 (ppm):" in line:
                co2 = line.split(":")[1].strip().replace("ppm", "")
                co2_var.set(f"CO2: {co2} ppm")
                buffer = []

            elif "NH3 (ppm):" in line:
                nh3 = line.split(":")[1].strip().replace("ppm", "")
                nh3_var.set(f"NH3: {nh3} ppm")
                buffer = []

            elif "NOx (ppm):" in line:
                nox = line.split(":")[1].strip().replace("ppm", "")
                nox_var.set(f"NOx: {nox} ppm")
                buffer = []

            elif line.lower() == "dark":
                uv_mode.set()
                photoresistor_var.set("Photoresistor status: Dark")
                photoresistor_label.config(fg='black')
            elif line.lower() == "light":
                GPIO.output(LED_PIN, GPIO.HIGH)
                GPIO.output(UV_PIN, GPIO.HIGH)
                uv_mode.clear()
                photoresistor_var.set("Photoresistor status: Light")
                photoresistor_label.config(fg='orange')

# === Start Threads ===
try:
    threading.Thread(target=dht_loop, daemon=True).start()
    threading.Thread(target=uv_led_alternating_loop, daemon=True).start()
    threading.Thread(target=serial_loop, daemon=True).start()
    threading.Thread(target=lambda: save_data_loop(
        temp_var, humidity_var, moisture_var, ph_var,
        co2_var, nh3_var, nox_var, water_lvl_var,
        conn, cursor), daemon=True).start()

    root.mainloop()

except KeyboardInterrupt:
    print("Shutting down...")
    sensor.exit()
    ser.close()
    GPIO.cleanup()
