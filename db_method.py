import sqlite3
import time
import tkinter as tk
from tkinter import Toplevel, ttk
from tkinter import messagebox  # Add this if not already imported
import threading

def get_db_connection():
    
    conn = sqlite3.connect("greenhouse_data.db", check_same_thread=False)
    cursor = conn.cursor()

    cursor.execute('''CREATE TABLE IF NOT EXISTS sensor_data (
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
        temperature TEXT,
        humidity TEXT,
        moisture TEXT,
        ph TEXT,
        co2 TEXT,
        nh3 TEXT,
        nox TEXT,
        water_level TEXT
    )''')
    conn.commit()

    return conn, cursor

def clear_database(conn, cursor):
    cursor.execute("DELETE FROM sensor_data")
    conn.commit()

def view_database(root, cursor, conn):
    if hasattr(root, 'view_window') and root.view_window.winfo_exists():
        return

    root.view_window = Toplevel(root)
    root.view_window.title("Sensor Data History")

    window_width = 1200
    window_height = 450
    root.view_window.geometry(f"{window_width}x{window_height}")
    root.view_window.resizable(False, False)

    frame = tk.Frame(root.view_window)
    frame.pack(fill='both', expand=True)

    # Treeview setup (unchanged)
    tree_scroll_y = tk.Scrollbar(frame, orient='vertical')
    tree_scroll_y.pack(side='right', fill='y')

    tree = ttk.Treeview(frame,
        columns=('timestamp', 'temperature', 'humidity', 'moisture', 'ph', 'co2', 'nh3', 'nox', 'water'),
        show='headings',
        yscrollcommand=tree_scroll_y.set,
    )
    tree.pack(fill='both', expand=True)
    tree_scroll_y.config(command=tree.yview)

    column_labels = {
        'timestamp': 'Timestamp',
        'temperature': 'Temperature',
        'humidity': 'Humidity',
        'moisture': 'Soil Moisture',
        'ph': 'pH Value',
        'co2': 'CO2 (ppm)',
        'nh3': 'NH3 (ppm)',
        'nox': 'NOx (ppm)',
        'water': 'Water Level'
    }

    for col in tree["columns"]:
        tree.heading(col, text=column_labels.get(col, col))
        tree.column(col, width=130, anchor='center')

    def update_table():
        for i in tree.get_children():
            tree.delete(i)
        cursor.execute("SELECT * FROM sensor_data ORDER BY timestamp DESC LIMIT 50")
        rows = cursor.fetchall()
        for row in rows:
            tree.insert('', 'end', values=row)
        root.view_window.after(15000, update_table)

    update_table()

    # Add Clear Database button inside this window
    def clear_db_threaded():
        def task():
            clear_database(conn, cursor)
            root.after(0, lambda: [
                update_table(),  # Refresh table
                messagebox.showinfo("Database", "Database cleared successfully!")
            ])
        threading.Thread(target=task, daemon=True).start()

    btn_frame = tk.Frame(root.view_window)
    btn_frame.pack(pady=10)
    tk.Button(btn_frame, text="Clear Database", command=clear_db_threaded, fg='red', font=('Arial', 12)).pack()

def save_data_loop(temp_var, humidity_var, moisture_var, ph_var,
                   co2_var, nh3_var, nox_var, water_lvl_var,
                   conn, cursor):
    while True:
        time.sleep(15)
        cursor.execute("INSERT INTO sensor_data (temperature, humidity, moisture, ph, co2, nh3, nox, water_level) VALUES (?, ?, ?, ?, ?, ?, ?, ?)", (
            temp_var.get(),
            humidity_var.get(),
            moisture_var.get(),
            ph_var.get(),
            co2_var.get(),
            nh3_var.get(),
            nox_var.get(),
            water_lvl_var.get()
        ))
        conn.commit()



