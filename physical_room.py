"""
physical_room.py
================
Simulates a physical smart room with IoT sensors.

In a real deployment this module would be replaced by actual hardware
communicating via MQTT, HTTP webhooks, or another IoT protocol.
The rest of the demo is completely unaware of this detail — it only
talks to the Digital Twin.
"""

import math
import random
from dataclasses import dataclass
from datetime import datetime


# ──────────────────────────────────────────────────────────────────────────────
# Data model: one packet of sensor readings
# ──────────────────────────────────────────────────────────────────────────────

@dataclass
class RoomTelemetry:
    """A single snapshot of all sensor readings from the physical room."""
    timestamp: datetime
    temperature: float       # °C
    humidity: float          # %
    occupancy: int           # number of people detected
    hvac_state: str          # "heating" | "cooling" | "off"
    light_level: int         # 0–100 %
    power_consumption: float # Watts


# ──────────────────────────────────────────────────────────────────────────────
# Physical asset simulation
# ──────────────────────────────────────────────────────────────────────────────

class PhysicalRoom:
    """
    Simulates a physical smart room with IoT sensors and actuators.

    Key behaviours modelled
    -----------------------
    * Temperature drifts toward the outdoor temperature (thermal leakage).
    * HVAC (heating/cooling) actively pushes temperature toward the set-point.
    * Each occupant adds a small heat load.
    * Gaussian sensor noise is added to every reading.
    * Outdoor temperature follows a sinusoidal day/night cycle.
    * Lighting and power consumption are tracked.

    Public interface
    ----------------
    get_telemetry()      → RoomTelemetry   (sensors → data)
    receive_command(cmd) → None            (actuators ← commands)
    """

    def __init__(self, room_id: str, initial_temp: float = 22.0):
        self.room_id = room_id

        # ── Sensor state ──────────────────────────────────────────────────────
        self.temperature = initial_temp  # °C
        self.humidity = 45.0             # %
        self.occupancy = 0
        self.hvac_state = "off"
        self.light_on = False
        self.light_level = 0
        self.power_consumption = 50.0    # Watts (standby)

        # ── Physics parameters ────────────────────────────────────────────────
        self.outdoor_temp = 10.0         # °C (updated each tick)
        self._tick = 0                   # simulation time counter

    # ── Internal physics engine ───────────────────────────────────────────────

    def _step_physics(self):
        """Advance the room physics by one time step."""
        self._tick += 1

        # Outdoor temperature: 24-hour sine wave (compressed to 240 ticks)
        hour = (self._tick % 240) / 10.0
        self.outdoor_temp = 8.0 + 7.0 * math.sin(math.pi * (hour - 6) / 12)

        # Thermal leakage: room drifts toward outdoor temperature
        leakage = (self.outdoor_temp - self.temperature) * 0.02

        # HVAC contribution
        hvac_delta = {"heating": +0.5, "cooling": -0.5, "off": 0.0}[self.hvac_state]

        # Power consumption
        base_power = {"heating": 1500.0, "cooling": 1200.0, "off": 50.0}[self.hvac_state]

        # Occupancy: each person adds heat and humidity
        occupancy_heat = self.occupancy * 0.1
        if self.occupancy > 0:
            self.humidity = min(75.0, self.humidity + 0.1 * self.occupancy)
        else:
            self.humidity = max(30.0, self.humidity - 0.05)

        # Apply effects + sensor noise
        self.temperature += leakage + hvac_delta + occupancy_heat
        self.temperature += random.gauss(0, 0.05)   # realistic sensor noise
        self.temperature = round(self.temperature, 2)
        self.humidity = round(self.humidity, 1)

        # Lighting
        if self.light_on:
            self.light_level = 80 + random.randint(-5, 5)
            base_power += 100.0
        else:
            self.light_level = 0

        self.power_consumption = round(base_power, 1)

    # ── Public interface ──────────────────────────────────────────────────────

    def get_telemetry(self) -> RoomTelemetry:
        """
        Read all sensors and return a telemetry packet.

        In a real system this is triggered by:
          • periodic polling (REST/CoAP)
          • event-driven push (MQTT publish)
        """
        self._step_physics()
        return RoomTelemetry(
            timestamp=datetime.now(),
            temperature=self.temperature,
            humidity=self.humidity,
            occupancy=self.occupancy,
            hvac_state=self.hvac_state,
            light_level=self.light_level,
            power_consumption=self.power_consumption,
        )

    def receive_command(self, command: dict):
        """
        Execute an actuation command sent from the Digital Twin.

        Supported commands
        ------------------
        {"type": "set_hvac",       "state": "heating"|"cooling"|"off"}
        {"type": "set_occupancy",  "count": <int>}
        {"type": "set_lights",     "on": True|False}

        In a real system this arrives as an MQTT message or REST call
        to the device's local agent.
        """
        cmd = command.get("type")

        if cmd == "set_hvac":
            self.hvac_state = command["state"]
            print(f"    [HW {self.room_id}] HVAC -> {self.hvac_state}")

        elif cmd == "set_occupancy":
            self.occupancy = command["count"]
            print(f"    [HW {self.room_id}] Occupancy -> {self.occupancy}")

        elif cmd == "set_lights":
            self.light_on = command["on"]
            state = "ON" if self.light_on else "OFF"
            print(f"    [HW {self.room_id}] Lights -> {state}")

        else:
            print(f"    [HW {self.room_id}] Unknown command: {command}")
