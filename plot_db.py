import tkinter as tk
from tkinter import Toplevel
import sqlite3
import matplotlib.pyplot as plt
from datetime import datetime
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

graph_window = None
canvas = None
fig = None
ax = None

def update_plot():
    global ax, canvas, fig, graph_window

    try:
        conn = sqlite3.connect("greenhouse_data.db")
        cursor = conn.cursor()

        cursor.execute("SELECT timestamp, temperature, humidity FROM sensor_data ORDER BY timestamp DESC LIMIT 50")
        rows = cursor.fetchall()
        conn.close()

        rows.reverse()  # chronological order

        timestamps = []
        temperatures = []
        humidities = []

        for ts, temp_str, hum_str in rows:
            try:
                temp_val = float(temp_str.replace("Temp:", "").replace("°C", "").strip())
                hum_val = float(hum_str.replace("Humidity:", "").replace("%", "").strip())
                timestamps.append(datetime.strptime(ts, "%Y-%m-%d %H:%M:%S"))
                temperatures.append(temp_val)
                humidities.append(hum_val)
            except:
                continue

        if not timestamps or not temperatures or not humidities:
            print("No valid temperature or humidity data found.")
            return

        ax.clear()  # Clear previous data

        ax.plot(timestamps, temperatures, marker='o', linestyle='-', color='blue', label='Temperature (°C)')
        ax.plot(timestamps, humidities, marker='x', linestyle='--', color='green', label='Humidity (%)')

        ax.set_title("Greenhouse Temperature and Humidity Over Time")
        ax.set_xlabel("Timestamp")
        ax.set_ylabel("Value")
        ax.legend()
        ax.grid(True)
        fig.autofmt_xdate()

        canvas.draw()

    except Exception as e:
        print("Error updating temperature and humidity plot:", e)

    # Schedule next update in 10 seconds (10000 ms)
    if graph_window and graph_window.winfo_exists():
        graph_window.after(10000, update_plot)

def plot_dht11_graph():
    global graph_window, canvas, fig, ax

    if graph_window is not None and graph_window.winfo_exists():
        graph_window.lift()
        return

    graph_window = Toplevel()
    graph_window.title("DHT 11 graph")

    # When window closes, reset graph_window to None
    def on_close():
        global graph_window
        graph_window.destroy()
        graph_window = None
    graph_window.protocol("WM_DELETE_WINDOW", on_close)

    fig = Figure(figsize=(10, 5))
    ax = fig.add_subplot(111)

    canvas = FigureCanvasTkAgg(fig, master=graph_window)
    canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    update_plot()  # initial plot and schedule updates


gases_graph_window = None
gases_canvas = None
gases_fig = None
gases_ax = None

def update_gases_plot():
    global gases_ax, gases_canvas, gases_fig, gases_graph_window

    try:
        conn = sqlite3.connect("greenhouse_data.db")
        cursor = conn.cursor()

        cursor.execute("SELECT timestamp, co2, nh3, nox FROM sensor_data ORDER BY timestamp DESC LIMIT 50")
        rows = cursor.fetchall()
        conn.close()

        rows.reverse()  # chronological order

        timestamps = []
        co2_ppm = []
        nh3_ppm = []
        nox_ppm = []

        for ts, co2_str, nh3_str, nox_str in rows:
            try:
                co2_val = float(co2_str.replace("CO2:", "").replace("ppm", "").strip())
                nh3_val = float(nh3_str.replace("NH3:", "").replace("ppm", "").strip())
                nox_val = float(nox_str.replace("NOx:", "").replace("ppm", "").strip())

                timestamps.append(datetime.strptime(ts, "%Y-%m-%d %H:%M:%S"))
                co2_ppm.append(co2_val)
                nh3_ppm.append(nh3_val)
                nox_ppm.append(nox_val)
            except Exception as e:
                # skip bad data points
                continue

        if not timestamps:
            print("No valid gas ppm data found.")
            return

        gases_ax.clear()

        gases_ax.plot(timestamps, co2_ppm, marker='o', linestyle='-', color='red', label='CO2 (ppm)')
        gases_ax.plot(timestamps, nh3_ppm, marker='x', linestyle='--', color='orange', label='NH3 (ppm)')
        gases_ax.plot(timestamps, nox_ppm, marker='s', linestyle='-.', color='purple', label='NOx (ppm)')

        gases_ax.set_title("Greenhouse Gas Concentrations Over Time")
        gases_ax.set_xlabel("Timestamp")
        gases_ax.set_ylabel("Concentration (ppm)")
        gases_ax.legend()
        gases_ax.grid(True)
        gases_fig.autofmt_xdate()

        gases_canvas.draw()

    except Exception as e:
        print("Error updating gases plot:", e)

    if gases_graph_window and gases_graph_window.winfo_exists():
        gases_graph_window.after(10000, update_gases_plot)  # refresh every 10s

def plot_gases_graph():
    global gases_graph_window, gases_canvas, gases_fig, gases_ax

    if gases_graph_window is not None and gases_graph_window.winfo_exists():
        gases_graph_window.lift()
        return

    gases_graph_window = Toplevel()
    gases_graph_window.title("Greenhouse Gas Concentrations")

    def on_close():
        global gases_graph_window
        gases_graph_window.destroy()
        gases_graph_window = None

    gases_graph_window.protocol("WM_DELETE_WINDOW", on_close)

    gases_fig = Figure(figsize=(10, 5))
    gases_ax = gases_fig.add_subplot(111)

    gases_canvas = FigureCanvasTkAgg(gases_fig, master=gases_graph_window)
    gases_canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    update_gases_plot()  # initial plot and schedule updates