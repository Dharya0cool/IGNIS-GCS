from email.mime import text
import tkinter as tk
import serial
import random
import serial.tools.list_ports
import csv
from datetime import datetime
from pathlib import Path


root = tk.Tk()
root.title("IGNIS GCS")
root.geometry("600x400")
root.configure(bg="#0f172a")

title_label = tk.Label(
    root,
    text="IGNIS GROUND CONTROL STATION",
    bg="#0f172a",
    fg="#f8fafc",
    font=("Consolas", 16, "bold"),
)
title_label.pack(pady=10)

port_frame = tk.Frame(root, bg="#0f172a")
port_frame.pack(pady=10)

telemetry_frame = tk.Frame(root, bg="#0f172a")
telemetry_frame.pack(pady=10)


def make_metric_box(parent, label_text, initial_val="0.0"):
    box = tk.Frame(
        parent,
        bg="#1e293b",
        highlightbackground="#334155",
        highlightthickness=1,
        padx=10,
        pady=8,
    )
    box.pack(side=tk.LEFT, padx=8)

    lbl = tk.Label(
        box,
        text=label_text,
        bg="#1e293b",
        fg="#94a3b8",
        font=("Consolas", 9, "bold"),
    )
    lbl.pack()

    val = tk.Label(
        box,
        text=initial_val,
        bg="#1e293b",
        fg="#38bdf8",
        font=("Consolas", 16, "bold"),
    )
    val.pack()

    return val


alt_val = make_metric_box(telemetry_frame, "ALTITUDE (m)", "0.0 m")
vel_val = make_metric_box(telemetry_frame, "ACCEL / VEL", "0.0")
pkt_val = make_metric_box(telemetry_frame, "PACKETS", "0")

log_text = tk.Text(
    root,
    height=6,
    width=68,
    bg="#1e293b",
    fg="#e2e8f0",
    insertbackground="#f8fafc",
    font=("Consolas", 9),
    state=tk.DISABLED,
    relief=tk.FLAT,
    highlightbackground="#334155",
    highlightthickness=1,
    padx=8,
    pady=6,
)
log_text.pack(pady=(4, 8))


port_label = tk.Label(
    port_frame,
    text="COM Port:",
    bg="#0f172a",
    fg="#f8fafc",
    font=("Consolas", 12, "bold"),
)
port_label.pack(side=tk.LEFT, padx=5)

port_entry = tk.Entry(port_frame, width=10)
port_entry.insert(0, "COM3")
port_entry.pack(side=tk.LEFT, padx=5)

refresh_btn = tk.Button(port_frame, text="Refresh", command=lambda: refresh_ports(), bg="#1e293b", fg="#f8fafc", font=("Consolas", 10, "bold"))
refresh_btn.pack(side=tk.LEFT, padx=5)

use_serial = True
ser = None
telemetry_active = False
packet_count = 0
sim_altitude = 0.0
sim_velocity = 0.0
after_job = None


def open_serial_port(port_name, baud=115200):
    global ser
    ser = serial.Serial(port_name, baudrate=baud, timeout=0.05)


def close_serial_port():
    global ser
    if ser is not None:
        try:
            if ser.is_open:
                ser.close()
        except serial.SerialException:
            pass
        ser = None

def log_packet(msg):
    log_text.config(state=tk.NORMAL)
    log_text.insert(tk.END, msg + "\n")
    lines = int(log_text.index("end-1c").split(".")[0])
    if lines > 100:
        log_text.delete("1.0", "2.0")
    log_text.see(tk.END)
    log_text.config(state=tk.DISABLED)

csv_file = None
csv_writer = None
current_log_path = None

def start_csv_log(mode_tag):
    global csv_file, csv_writer, current_log_path
    stop_csv_log()

    logs_dir = Path("logs")
    logs_dir.mkdir(exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    current_log_path = logs_dir / f"ignis_telemetry_{mode_tag}_{stamp}.csv"

    csv_file = open(current_log_path, mode="w", newline="", encoding="utf-8")
    csv_writer = csv.writer(csv_file)
    csv_writer.writerow(["timestamp_iso", "mode", "altitude_m", "accel_vel_mps", "packet"])


def write_csv_row(mode_tag, alt, vel, pkt):
    if csv_writer is not None and csv_file is not None and not csv_file.closed:
        ts = datetime.now().isoformat(timespec="milliseconds")
        csv_writer.writerow([ts, mode_tag, alt, vel, pkt])
        csv_file.flush()


def stop_csv_log():
    global csv_file, csv_writer
    if csv_file is not None:
        try:
            if not csv_file.closed:
                csv_file.close()
        except OSError:
            pass
    csv_file = None
    csv_writer = None


    

def update_telemetry():
    global telemetry_active, packet_count, sim_altitude, sim_velocity, after_job

    if not telemetry_active:
        return

    if use_serial and ser is not None and ser.is_open:
        try:
            raw_line = ser.readline().decode("utf-8", errors="ignore").strip()
            if raw_line:
                parts = raw_line.split(",")
                if len(parts) >= 3:
                    alt = float(parts[0])
                    vel = float(parts[1])
                    pkt = parts[2].strip()

                    alt_val.config(text=f"{alt:.1f} m")
                    vel_val.config(text=f"{vel:+.1f} m/s")
                    pkt_val.config(text=pkt)
        except (ValueError, serial.SerialException):
            pass
    else:
        packet_count += 1
        sim_velocity = round(random.uniform(-4.5, 18.0), 1)
        sim_altitude = max(0.0, round(sim_altitude + sim_velocity * 0.5, 1))

        alt_val.config(text=f"{sim_altitude:.1f} m")
        vel_val.config(text=f"{sim_velocity:+.1f} m/s")
        pkt_val.config(text=str(packet_count))

    after_job = root.after(50 if use_serial else 500, update_telemetry)


status_label = tk.Label(
    root,
    text="STATUS: NOT READY",
    bg="#0f172a",
    fg="#f8fafc",
    font=("Consolas", 20, "bold"),
)
status_label.pack(pady=15)

def refresh_ports():
    ports = [p.device for p in serial.tools.list_ports.comports()]
    if ports:
        current = port_entry.get().strip()
        if current not in ports:
            port_entry.delete(0, tk.END)
            port_entry.insert(0, ports[0])
        status_label.config(text=f"PORTS FOUND: {', '.join(ports)}", fg="#38bdf8")
        log_packet(f"PORTS FOUND: {', '.join(ports)}")
    else:
        status_label.config(text="NO COM PORTS DETECTED", fg="#f87171")
        log_packet("NO COM PORTS DETECTED")

def on_close():
    global telemetry_active, after_job
    telemetry_active = False
    if after_job is not None:
        root.after_cancel(after_job)
        after_job = None
    close_serial_port()
    root.destroy()

def toggle_serial_mode():
    global use_serial
    if telemetry_active:
        status_label.config(text="STOP TELEMETRY BEFORE SWITCHING MODE", fg="#f87171")
        return

    use_serial = not use_serial
    if use_serial:
        mode_btn.config(text="Mode: SERIAL", fg="#38bdf8")
        status_label.config(text="MODE SET TO SERIAL (115200 BAUD)", fg="#f8fafc")
    else:
        mode_btn.config(text="Mode: SIM", fg="#4ade80")
        status_label.config(text="MODE SET TO SIMULATION", fg="#f8fafc")

mode_btn = tk.Button(
    port_frame,
    text="Mode: SERIAL",
    command=toggle_serial_mode,
    bg="#1e293b",
    fg="#38bdf8",
    font=("Consolas", 10, "bold"),
)
mode_btn.pack(side=tk.LEFT, padx=5)



def on_button_click():
    global telemetry_active, after_job

    if telemetry_active:
        telemetry_active = False
        if after_job is not None:
            root.after_cancel(after_job)
            after_job = None
        close_serial_port()
        status_label.config(text="STATUS: NOT READY", fg="red")
        start_btn.config(text="Start Telemetry")
        return

    port = port_entry.get().strip() or "COM3"
    if use_serial:
        try:
            open_serial_port(port, baud=115200)
        except serial.SerialException as exc:
            msg = str(exc)
            if "FileNotFoundError" in msg or "cannot find the file" in msg:
                friendly_error = f"PORT {port} NOT FOUND OR NOT CONNECTED TO PCB"
            elif "PermissionError" in msg or "Access is denied" in msg:
                friendly_error = f"PORT {port} BUSY / ACCESS DENIED"
            else:
                friendly_error = f"SERIAL ERROR ON {port}"
            status_label.config(text=friendly_error, fg="#f87171")
            return
        status_label.config(text=f"STATUS: GOOD TO GO ({port})", fg="#4ade80")
    else:
        status_label.config(text="STATUS: GOOD TO GO (SIMULATION)", fg="#4ade80")

    telemetry_active = True
    start_btn.config(text="Stop Telemetry")
    update_telemetry()


start_btn = tk.Button(
    root,
    text="Start Telemetry",
    command=on_button_click,
    bg="#0f172a",
    fg="#f8fafc",
    font=("Consolas", 15, "bold"),
)
start_btn.pack(pady=15)

root.protocol("WM_DELETE_WINDOW", on_close)

root.mainloop()


