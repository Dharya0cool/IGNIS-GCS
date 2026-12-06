# IGNIS-GCS (Ignis Ground Control Station)

A lightweight desktop ground station written in Python. It lets you watch, simulate, and log live flight data from **Ignis Frost** (a model rocket flight computer) and **Ignis Vayu** (a drone flight controller).

![IGNIS-GCS Running](<img width="1639" height="861" alt="78" src="https://github.com/user-attachments/assets/0b32c9ce-7926-40c7-a7fb-7ae0040b7772" />
)

---

## Why I made this

When I was building Frost and Vayu, I kept running into the same problems with a plain serial terminal. Raw output scrolls past too fast to spot trends. A USB cable coming loose mid-test could crash things. And getting a clean flight log for after the launch meant copying and pasting by hand.

So I built a ground station that fixes those problems without piling on extras:

- It parses altitude, velocity, and packet count cleanly, in real time.
- It has a built-in **SIM mode**, so you can check the parsing and CSV logging on your desk with no hardware connected.
- It packs into a single `.exe`, so anyone on Windows can run it without setting up Python.

---

## How it's built

- **Python 3 and Tkinter.** The dark-themed interface uses Tkinter, so there are no heavy UI frameworks to install.
- **pyserial.** It reads comma-separated frames (`ALT,VEL,PKT`) at **115200 baud**. It scans for COM ports on its own and handles the cable getting unplugged mid-stream.
- **Standard library logging.** `csv`, `datetime`, and `pathlib` create timestamped flight logs in a local `logs/` folder.
- **PyInstaller.** This bundles everything into the standalone `IGNIS-GCS.exe`.

---

## Getting started

### Option 1: Windows executable (recommended, no Python needed)

1. Open the [**Releases**](https://github.com/Dharya0cool/IGNIS-GCS/releases) page and download **`IGNIS-GCS.exe`** from the latest release (`v0.1.0`).
2. Double-click it to launch.
   *(If Windows SmartScreen warns you about an unrecognized app, click **More info**, then **Run anyway**.)*

### Option 2: Run from source

1. **Clone the repo:**
   
   git clone https://github.com/Dharya0cool/IGNIS-GCS.git
   cd IGNIS-GCS
   ```
