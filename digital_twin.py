"""
digital_twin.py
===============
Digital Twin of a smart room.

A Digital Twin is a live virtual replica of a physical asset.
This class demonstrates the five core DT capabilities:

  1. State Mirroring    — sync() keeps the twin in step with the physical room
  2. Historical Data    — every sync is stored; the past is queryable
  3. Prediction         — extrapolate future state from recent trends
  4. Simulation         — run "what-if" scenarios without touching hardware
  5. Anomaly Detection  — automated threshold monitoring
  6. Remote Actuation   — send commands back to the physical device

Design principle
----------------
External applications (dashboards, AI models, other services) interact
exclusively with the Digital Twin.  They never need to know the physical
device's network address, protocol, or real-time availability.
"""

from datetime import datetime
from typing import Any

from physical_room import PhysicalRoom, RoomTelemetry


class DigitalTwin:
    """Virtual replica of a PhysicalRoom."""

    # Default safety thresholds (could be loaded from a config store)
    DEFAULT_RULES = {
        "temp_max":  28.0,   # °C
        "temp_min":  16.0,   # °C
        "humidity_max": 70.0,  # %
        "power_max": 3000.0,   # W
    }

    def __init__(self, twin_id: str, physical: PhysicalRoom):
        self.twin_id = twin_id
        self._physical = physical          # reference to the physical asset

        self._current: RoomTelemetry | None = None   # latest known state
        self._history: list[RoomTelemetry] = []       # full audit trail
        self._last_sync: datetime | None = None
        self.rules = dict(self.DEFAULT_RULES)

    # ── 1. STATE MIRRORING ────────────────────────────────────────────────────

    def sync(self) -> RoomTelemetry:
        """
        Pull the latest telemetry from the physical device and store it.

        This is the heartbeat of the Digital Twin.  In a cloud platform it
        would be triggered by an MQTT message arriving on a topic like:
            buildings/room-101/telemetry
        """
        telemetry = self._physical.get_telemetry()
        self._current = telemetry
        self._history.append(telemetry)
        self._last_sync = datetime.now()
        return telemetry

    def get_state(self) -> dict[str, Any]:
        """
        Return a human-readable snapshot of the twin's current state.

        Key point: callers get this from the twin — the physical device
        is never contacted directly.
        """
        if self._current is None:
            return {"error": "Twin not yet synchronised — call sync() first"}

        t = self._current
        return {
            "twin_id":    self.twin_id,
            "synced_at":  self._last_sync.strftime("%H:%M:%S"),
            "temp":       f"{t.temperature} °C",
            "humidity":   f"{t.humidity} %",
            "occupancy":  t.occupancy,
            "hvac":       t.hvac_state,
            "lights":     f"{t.light_level} %",
            "power":      f"{t.power_consumption} W",
        }

    # ── 2. HISTORICAL DATA ────────────────────────────────────────────────────

    def get_history(self, last_n: int = 5) -> list[dict]:
        """
        Return the last N telemetry records from the twin's history store.

        In production this would query a time-series database such as
        InfluxDB, Azure Time Series Insights, or AWS Timestream.
        """
        window = self._history[-last_n:]
        return [
            {
                "time":     t.timestamp.strftime("%H:%M:%S"),
                "temp":     f"{t.temperature} °C",
                "humidity": f"{t.humidity} %",
                "occupancy": t.occupancy,
                "hvac":     t.hvac_state,
                "power":    f"{t.power_consumption} W",
            }
            for t in window
        ]

    def average_temperature(self, last_n: int = 10) -> float:
        """Compute mean temperature over the last N readings."""
        window = self._history[-last_n:] if self._history else []
        if not window:
            return 0.0
        return round(sum(r.temperature for r in window) / len(window), 2)

    # ── 3. PREDICTION ─────────────────────────────────────────────────────────

    def predict_temperature(self, steps_ahead: int = 5) -> list[dict]:
        """
        Predict future temperature using a simple linear trend.

        Real production twins use ML models (LSTM, ARIMA, etc.) trained on
        months of historical data.  This linear extrapolation is enough to
        illustrate the concept clearly.
        """
        if len(self._history) < 2:
            return [{"error": "Need at least 2 history points to predict"}]

        # Calculate trend over the last 5 samples
        window = self._history[-5:]
        trend = (window[-1].temperature - window[0].temperature) / len(window)

        base = self._history[-1].temperature
        results = []
        for i in range(1, steps_ahead + 1):
            predicted = round(base + trend * i, 2)
            direction = (
                "rising"  if trend >  0.01 else
                "falling" if trend < -0.01 else
                "stable"
            )
            results.append({
                "step":        f"t+{i}",
                "temperature": f"{predicted} °C",
                "trend":       direction,
            })
        return results

    # ── 4. SIMULATION ("what-if") ─────────────────────────────────────────────

    def simulate_hvac_scenario(self, hvac_state: str, steps: int = 5) -> list[float]:
        """
        Run a what-if simulation entirely inside the twin.

        The physical device is NOT touched — this is pure virtual modelling.
        Useful for: optimisation, capacity planning, risk assessment.
        """
        if not self._history:
            return []

        sim_temp = self._history[-1].temperature
        outdoor  = 10.0   # simplified fixed outdoor temperature
        results  = [sim_temp]

        hvac_delta = {"heating": +0.5, "cooling": -0.5, "off": 0.0}[hvac_state]

        for _ in range(steps):
            leakage  = (outdoor - sim_temp) * 0.02
            sim_temp = round(sim_temp + leakage + hvac_delta, 2)
            results.append(sim_temp)

        return results

    # ── 5. ANOMALY DETECTION ──────────────────────────────────────────────────

    def detect_anomalies(self) -> list[dict]:
        """
        Compare the current state against configured safety thresholds.

        In a cloud platform this runs continuously and can trigger:
          • alerts (email, PagerDuty, Teams)
          • automated remediation commands
          • work orders for maintenance teams
        """
        if self._current is None:
            return []

        t = self._current
        anomalies = []

        checks = [
            (t.temperature > self.rules["temp_max"],
             "HIGH_TEMP", "WARNING",
             f"Temperature {t.temperature}°C > limit {self.rules['temp_max']}°C"),

            (t.temperature < self.rules["temp_min"],
             "LOW_TEMP", "WARNING",
             f"Temperature {t.temperature}°C < limit {self.rules['temp_min']}°C"),

            (t.humidity > self.rules["humidity_max"],
             "HIGH_HUMIDITY", "WARNING",
             f"Humidity {t.humidity}% > limit {self.rules['humidity_max']}%"),

            (t.power_consumption > self.rules["power_max"],
             "HIGH_POWER", "CRITICAL",
             f"Power {t.power_consumption}W > limit {self.rules['power_max']}W"),
        ]

        for triggered, atype, severity, message in checks:
            if triggered:
                anomalies.append({"type": atype, "severity": severity, "message": message})

        return anomalies

    # ── 6. REMOTE ACTUATION ───────────────────────────────────────────────────

    def send_command(self, command: dict):
        """
        Send an actuation command to the physical device via the twin.

        The caller does not need to know:
          • the device's IP address / MQTT broker
          • the communication protocol
          • whether the device is currently reachable (commands can be queued)

        Flow:  Application → Digital Twin → Message Broker → Physical Device
        """
        print(f"\n    [Twin {self.twin_id}] Forwarding command -> {command}")
        self._physical.receive_command(command)

    def auto_regulate(self):
        """
        Rule-based automatic regulation: the twin decides actuation
        based on the current state, without human intervention.

        This is the foundation of autonomous / self-healing systems.
        Target comfort band: 19 °C – 25 °C
        """
        if self._current is None:
            return

        t    = self._current
        hvac = t.hvac_state

        if t.temperature > 25.0 and hvac != "cooling":
            print(f"    [Twin] {t.temperature}°C too warm -> activating cooling")
            self.send_command({"type": "set_hvac", "state": "cooling"})

        elif t.temperature < 19.0 and hvac != "heating":
            print(f"    [Twin] {t.temperature}°C too cold -> activating heating")
            self.send_command({"type": "set_hvac", "state": "heating"})

        elif 19.0 <= t.temperature <= 25.0 and hvac != "off":
            print(f"    [Twin] {t.temperature}°C comfortable -> HVAC off")
            self.send_command({"type": "set_hvac", "state": "off"})
