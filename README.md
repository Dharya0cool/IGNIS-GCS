# IGNIS-GCS

A desktop G.C.S (means *Ground control station*) used to monitor , Control, analyze signals from the custom flight computers **Ignis** aerospace hardware series ( It contain *IGNIS-FROST* and future P.C.B *IGNIS VAYU FC* which is for drone or quadcopter ).
Features
- **Live Serial Telemetry**:- Connects over USB/COM ports to read real-time altitude, pitch, roll, yaw, acceleration, and battery voltage.
- **Simulated Telemetry Mode:** Built-in flight data simulator for bench testing UI layouts and graphs without hardware connected.
- **Flight Log Recorder & Analyzer:** Exports incoming telemetry to timestamped `.csv` logs and highlights peak altitude, G-force spikes, and low-voltage alerts.
- **Command & Calibration Interface:** Sends serial commands back to the flight controller for sensor calibration and pre-flight checks.
