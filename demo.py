"""
demo.py
=======
Digital Twin -- Step-by-Step Lecture Demonstration
Cloud-Native Architecture | Computer Science

Run:  py demo.py

Seven steps, each illustrating one core Digital Twin concept.
No external libraries required -- pure Python standard library.
"""

import time
from physical_room import PhysicalRoom
from digital_twin import DigitalTwin


# ------------------------------------------------------------------------------
# Helpers
# ------------------------------------------------------------------------------

W = 62  # console width

def section(title: str):
    print(f"\n{'=' * W}")
    print(f"  {title}")
    print(f"{'=' * W}")

def pause(s: float = 0.8):
    time.sleep(s)

def table_row(*cols, widths=(10, 10, 10, 10, 12, 10)):
    row = "  "
    for val, w in zip(cols, widths):
        row += str(val).ljust(w)
    print(row)


# ------------------------------------------------------------------------------
# Introduction
# ------------------------------------------------------------------------------

print(f"""
+{'=' * W}+
|{'DIGITAL TWIN -- PYTHON DEMONSTRATION'.center(W)}|
|{'Cloud-Native Architecture  |  CS Lecture'.center(W)}|
+{'=' * W}+

What is a Digital Twin?
  A Digital Twin (DT) is a continuously-updated virtual replica
  of a physical object or system.  It mirrors real-world state,
  stores history, enables simulation, and provides a uniform
  control interface -- regardless of the underlying hardware.

Architecture overview:

  +------------------+  telemetry   +------------------+
  |  Physical Room   | -----------> |  Digital Twin    | <-- queries
  |  (IoT sensors)   | <----------- |  (cloud / edge)  | --> commands
  +------------------+  commands    +------------------+

We will walk through 7 steps, each demonstrating one DT concept.
""")

pause(1)


# ------------------------------------------------------------------------------
# STEP 1 -- The Physical Asset
# ------------------------------------------------------------------------------

section("STEP 1 -- The Physical Asset (IoT Sensors)")

print("""
  We have a smart room fitted with:
    - Temperature & humidity sensors
    - Occupancy sensor (people counter)
    - HVAC system (heating / cooling / off)
    - Smart lighting
    - Power meter

  The room starts cold (15 C) and is currently empty.
  Sensors report readings every second (simulated here).
""")

room = PhysicalRoom(room_id="ROOM-101", initial_temp=15.0)
room.occupancy = 0

print("  Live sensor readings from the physical room:")
print()
table_row("Time", "Temp", "Humidity", "Occupancy", "HVAC", "Power",
          widths=(10, 10, 10, 12, 10, 10))
print(f"  {'-' * 56}")

for _ in range(4):
    t = room.get_telemetry()
    table_row(
        t.timestamp.strftime("%H:%M:%S"),
        f"{t.temperature}C",
        f"{t.humidity}%",
        t.occupancy,
        t.hvac_state,
        f"{t.power_consumption}W",
        widths=(10, 10, 10, 12, 10, 10),
    )
    pause(0.5)

pause()


# ------------------------------------------------------------------------------
# STEP 2 -- Creating the Digital Twin
# ------------------------------------------------------------------------------

section("STEP 2 -- Creating & Synchronising the Digital Twin")

print("""
  The Digital Twin is instantiated in the cloud platform.
  It connects to the physical room and begins synchronising.

  After this point, applications query the TWIN -- not the
  physical device.  Benefits:
    [+] Decouples consumers from hardware protocols
    [+] Twin stays available even if the device goes offline
    [+] Uniform API regardless of device vendor / protocol
""")

twin = DigitalTwin(twin_id="DT-ROOM-101", physical=room)

print("  Synchronising (8 cycles) ...")
for _ in range(8):
    twin.sync()
    pause(0.3)

print("\n  Current Twin State (from twin, not physical device):")
print()
for key, val in twin.get_state().items():
    print(f"    {key:<12} {val}")

pause()


# ------------------------------------------------------------------------------
# STEP 3 -- Historical Data
# ------------------------------------------------------------------------------

section("STEP 3 -- Historical Data & Analytics")

print("""
  Unlike a physical device (which only knows NOW), the Digital
  Twin maintains a complete time-series of past states.

  Scenario: people arrive in the room.
""")

room.occupancy = 3
print("  Collecting more telemetry with 3 occupants ...")
for _ in range(6):
    twin.sync()
    pause(0.3)

print("\n  Last 5 telemetry records stored in the twin:")
print()
table_row("Time", "Temp", "Humidity", "Occupants", "HVAC", "Power",
          widths=(10, 10, 10, 12, 10, 10))
print(f"  {'-' * 56}")
for h in twin.get_history(last_n=5):
    table_row(h["time"], h["temp"], h["humidity"],
              h["occupancy"], h["hvac"], h["power"],
              widths=(10, 10, 10, 12, 10, 10))

avg = twin.average_temperature()
print(f"\n  Average temperature over last 10 readings: {avg} C")

pause()


# ------------------------------------------------------------------------------
# STEP 4 -- Prediction & Simulation
# ------------------------------------------------------------------------------

section("STEP 4 -- Prediction & What-If Simulation")

print("""
  Digital Twins can predict future behaviour and run virtual
  experiments -- without touching the physical device.

  In production: ML models (LSTM, ARIMA) trained on months of
  data.  Here we use linear trend extrapolation to illustrate.
""")

print("  -- Temperature forecast (next 5 steps) --")
for p in twin.predict_temperature(steps_ahead=5):
    print(f"    {p['step']:>4}  ->  {p['temperature']}  ({p['trend']})")

print()
print("  -- What-If Simulation: which HVAC setting works best? --")
print()

for mode in ("heating", "off", "cooling"):
    temps = twin.simulate_hvac_scenario(mode, steps=5)
    arrow = " -> ".join(f"{v}C" for v in temps)
    print(f"    HVAC={mode:<8}  {arrow}")

print()
print("  Note: the physical room was NOT affected by any of the above.")

pause()


# ------------------------------------------------------------------------------
# STEP 5 -- Anomaly Detection
# ------------------------------------------------------------------------------

section("STEP 5 -- Anomaly Detection & Monitoring")

print("""
  The twin continuously compares the current state against
  safety thresholds.  Alerts can trigger:
    - Notifications (email, Teams, PagerDuty)
    - Automated remediation commands
    - Maintenance work orders
""")

# Normal check
print("  Check 1 -- normal operating conditions:")
anomalies = twin.detect_anomalies()
if not anomalies:
    print("    [OK] All values within safe range -- no anomalies.")
else:
    for a in anomalies:
        print(f"    [!] [{a['severity']}] {a['message']}")

# Inject an anomaly
print()
print("  Injecting anomaly: forcing room temperature to 32 C ...")
room.temperature = 32.0
for _ in range(2):
    twin.sync()
    pause(0.3)

print()
print("  Check 2 -- after anomaly injection:")
anomalies = twin.detect_anomalies()
if anomalies:
    for a in anomalies:
        tag = "[CRITICAL]" if a["severity"] == "CRITICAL" else "[WARNING] "
        print(f"    {tag} {a['message']}")
else:
    print("    [OK] No anomalies.")

pause()


# ------------------------------------------------------------------------------
# STEP 6 -- Remote Actuation (Physical <- Twin)
# ------------------------------------------------------------------------------

section("STEP 6 -- Remote Actuation (Bidirectional Sync)")

print("""
  The twin is not read-only.  Commands flow from applications
  through the twin to the physical device:

    Application -> Digital Twin -> Message Broker -> Physical Device

  The application never needs the device's IP or protocol.
""")

print(f"  Current state: temp={room.temperature}C, HVAC={room.hvac_state}")
print("  Action: send 'activate cooling' command via the twin ...")

twin.send_command({"type": "set_hvac", "state": "cooling"})

print()
print("  Room recovering (5 sync cycles):")
table_row("Sync", "Temp", "HVAC", widths=(8, 12, 10))
print(f"  {'-' * 30}")
for i in range(5):
    twin.sync()
    t = twin.get_state()
    table_row(f"#{i+1}", t["temp"], t["hvac"], widths=(8, 12, 10))
    pause(0.5)

pause()


# ------------------------------------------------------------------------------
# STEP 7 -- Intelligent Auto-Regulation
# ------------------------------------------------------------------------------

section("STEP 7 -- Intelligent Auto-Regulation")

print("""
  Advanced twins include autonomous decision logic:
  the twin monitors state and issues commands automatically,
  without any human in the loop.

  This is the foundation of self-healing, autonomous systems.
  Target comfort band: 19 C -- 25 C
""")

# Reset to a cold room
room.temperature = 13.0
room.hvac_state  = "off"
room.occupancy   = 0

print("  Auto-regulation loop (12 cycles) ...")
print()
table_row("Cycle", "Temp", "HVAC before", "Decision", widths=(8, 10, 14, 24))
print(f"  {'-' * 56}")

for cycle in range(1, 13):
    twin.sync()
    t           = twin.get_state()
    hvac_before = room.hvac_state
    twin.auto_regulate()
    hvac_after  = room.hvac_state

    decision = (
        f"-> switched to {hvac_after}" if hvac_after != hvac_before
        else "-> no change"
    )
    table_row(cycle, t["temp"], hvac_before, decision, widths=(8, 10, 14, 24))
    pause(0.5)

pause()


# ------------------------------------------------------------------------------
# Summary
# ------------------------------------------------------------------------------

section("SUMMARY -- Digital Twin Concepts Covered")

total = len(twin._history)

print(f"""
  Step  Concept              Demonstrated by
  ----  -------------------  -----------------------------------------------
   1    Physical Asset       PhysicalRoom with IoT sensors
   2    State Mirroring      DigitalTwin.sync() <- get_telemetry()
   3    Historical Data      twin.get_history()  / average_temperature()
   4    Prediction           twin.predict_temperature()
   4    Simulation           twin.simulate_hvac_scenario()
   5    Anomaly Detection    twin.detect_anomalies()
   6    Remote Actuation     twin.send_command() -> physical device
   7    Auto-Regulation      twin.auto_regulate() autonomous loop

  Total sync events recorded in twin history: {total}

  -- Cloud-Native Context -------------------------------------------------
  In production, each layer maps to a cloud service:

  IoT Sensors        ->  MQTT / AMQP to Azure IoT Hub / AWS IoT Core
  Message Broker     ->  Kafka / Azure Service Bus / AWS SQS
  Digital Twin       ->  Azure Digital Twins / AWS IoT TwinMaker
  Time-Series Store  ->  InfluxDB / Azure TSI / AWS Timestream
  Dashboards & AI    ->  Grafana / Power BI / custom ML pipelines

  Real-World Platforms
  --------------------
    Azure Digital Twins   (Microsoft)
    AWS IoT TwinMaker     (Amazon)
    FIWARE NGSI-LD        (Open standard -- EU)
    Siemens MindSphere
    GE Predix
""")
