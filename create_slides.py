"""
create_slides.py
================
Generates a PowerPoint lecture presentation for the Digital Twin demo.

Run:    py create_slides.py
Output: DigitalTwin_Lecture.pptx

Requires:  python-pptx  (pip install python-pptx)
"""

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN


# ── Colour palette ─────────────────────────────────────────────────────────────
C_BG       = RGBColor(0x12, 0x20, 0x3A)   # deep navy background
C_DARKER   = RGBColor(0x08, 0x12, 0x22)   # darker panel / code bg
C_ACCENT   = RGBColor(0x00, 0xB4, 0xFF)   # cyan accent
C_WHITE    = RGBColor(0xFF, 0xFF, 0xFF)
C_LGRAY    = RGBColor(0xBB, 0xCC, 0xEE)   # light blue-grey body text
C_CODE_FG  = RGBColor(0x7D, 0xFF, 0xC8)   # mint-green code text
C_GOLD     = RGBColor(0xFF, 0xC0, 0x3C)   # gold highlight
C_STEP     = RGBColor(0x00, 0x6E, 0xB8)   # step-badge blue
C_GREEN    = RGBColor(0x00, 0xCC, 0x80)   # ok / positive
C_RED      = RGBColor(0xFF, 0x55, 0x55)   # warning
C_HDR      = RGBColor(0x00, 0x4E, 0x90)   # table header
C_ROW_A    = RGBColor(0x0A, 0x1C, 0x34)   # table odd row
C_ROW_B    = RGBColor(0x10, 0x26, 0x44)   # table even row
C_BOX1     = RGBColor(0x00, 0x5A, 0x40)   # green box (twin)
C_BOX2     = RGBColor(0x60, 0x30, 0x00)   # orange box (apps)

SLD_W = Inches(13.33)
SLD_H = Inches(7.5)


# ── Low-level helpers ──────────────────────────────────────────────────────────

def _blank_slide(prs: Presentation):
    """Add a blank slide with the navy background colour."""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = C_BG
    return slide


def _rect(slide, x, y, w, h, fill, border=None, border_pt=0.75):
    """Add a filled rectangle.  Set border=None for no visible border."""
    shp = slide.shapes.add_shape(1, Inches(x), Inches(y), Inches(w), Inches(h))
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill
    if border:
        shp.line.color.rgb = border
        shp.line.width = Pt(border_pt)
    else:
        shp.line.color.rgb = fill   # invisible border
    return shp


def _tb(slide, x, y, w, h, text, sz=15, color=C_WHITE,
        bold=False, italic=False, align=PP_ALIGN.LEFT,
        wrap=True, font="Calibri"):
    """Add a single-paragraph text box."""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = wrap
    p = tf.paragraphs[0]
    p.alignment = align
    r = p.add_run()
    r.text = text
    r.font.name = font
    r.font.size = Pt(sz)
    r.font.color.rgb = color
    r.font.bold = bold
    r.font.italic = italic
    return tb


def _code(slide, x, y, w, h, lines, sz=11):
    """Dark code block with monospace green text."""
    _rect(slide, x, y, w, h, C_DARKER, C_ACCENT, 0.5)
    tb = slide.shapes.add_textbox(
        Inches(x + 0.13), Inches(y + 0.1),
        Inches(w - 0.26), Inches(h - 0.2))
    tf = tb.text_frame
    tf.word_wrap = False
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        r = p.add_run()
        r.text = line
        r.font.name = "Courier New"
        r.font.size = Pt(sz)
        r.font.color.rgb = C_CODE_FG


def _bullets(slide, x, y, w, h, items, sz=13, color=C_LGRAY):
    """Bullet list — items may be plain strings or (text, color, bold) tuples."""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        r = p.add_run()
        if isinstance(item, tuple):
            txt, clr, bld = item
        else:
            txt, clr, bld = item, color, False
        r.text = f"  *  {txt}"
        r.font.name = "Calibri"
        r.font.size = Pt(sz)
        r.font.color.rgb = clr
        r.font.bold = bld


def _table(slide, x, y, w, h, headers, rows, font_sz=12):
    """Styled table with dark header row."""
    ncols = len(headers)
    nrows = len(rows) + 1
    tbl = slide.shapes.add_table(
        nrows, ncols,
        Inches(x), Inches(y), Inches(w), Inches(h)
    ).table
    tbl.first_row = False

    col_w = Inches(w / ncols)
    for c in range(ncols):
        tbl.columns[c].width = col_w
    row_h = Inches(h / nrows)
    for r in range(nrows):
        tbl.rows[r].height = row_h

    for c, hdr in enumerate(headers):
        cell = tbl.cell(0, c)
        cell.fill.solid()
        cell.fill.fore_color.rgb = C_HDR
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        run = p.add_run()
        run.text = hdr
        run.font.name = "Calibri"
        run.font.size = Pt(font_sz)
        run.font.color.rgb = C_WHITE
        run.font.bold = True

    for r, row in enumerate(rows):
        bg = C_ROW_A if r % 2 == 0 else C_ROW_B
        for c, val in enumerate(row):
            cell = tbl.cell(r + 1, c)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if c == 0 else PP_ALIGN.CENTER
            run = p.add_run()
            if isinstance(val, tuple):
                v, clr = val
            else:
                v, clr = val, C_WHITE
            run.text = str(v)
            run.font.name = "Calibri"
            run.font.size = Pt(font_sz - 1)
            run.font.color.rgb = clr


# ── Composite helpers ──────────────────────────────────────────────────────────

def _top_bar(slide):
    """Thin cyan strip at very top of slide."""
    _rect(slide, 0, 0, 13.33, 0.07, C_ACCENT)


def _heading(slide, text, y=0.18, sz=30):
    _tb(slide, 0.45, y, 12.4, 0.75, text, sz=sz, bold=True)


def _divider(slide, y=1.05):
    _rect(slide, 0, y, 13.33, 0.04, C_STEP)


def _step_badge(slide, num):
    """Numbered circle in top-left corner."""
    _rect(slide, 0.35, 0.15, 0.55, 0.55, C_STEP)
    _tb(slide, 0.35, 0.17, 0.55, 0.52, str(num),
        sz=22, bold=True, align=PP_ALIGN.CENTER)


def _label_box(slide, x, y, w, h, header, body,
                hdr_color=C_STEP, body_color=C_DARKER):
    """Two-part box: coloured header strip + dark body."""
    _rect(slide, x, y, w, h, body_color, C_ACCENT, 0.75)
    _rect(slide, x, y, w, 0.40, hdr_color)
    _tb(slide, x + 0.12, y + 0.05, w - 0.2, 0.35, header,
        sz=13, bold=True)
    _tb(slide, x + 0.12, y + 0.48, w - 0.2, h - 0.55, body,
        sz=12, color=C_LGRAY, wrap=True)


# ══════════════════════════════════════════════════════════════════════════════
# BUILD SLIDES
# ══════════════════════════════════════════════════════════════════════════════

prs = Presentation()
prs.slide_width  = SLD_W
prs.slide_height = SLD_H


# ── Slide 1: Title ─────────────────────────────────────────────────────────────
s = _blank_slide(prs)

_rect(s, 0, 0, 0.14, 7.5, C_ACCENT)              # left colour bar
_rect(s, 0, 5.85, 13.33, 0.08, C_ACCENT)         # bottom accent line
_rect(s, 0, 5.93, 13.33, 1.57, C_DARKER)         # dark footer

_tb(s, 0.5, 1.0, 12.5, 1.4, "Digital Twins",
    sz=80, bold=True)
_tb(s, 0.5, 2.55, 12.5, 0.75,
    "Introduction & Python Demonstration",
    sz=30, color=C_ACCENT)
_tb(s, 0.5, 3.4, 12.5, 0.5,
    "Cloud-Native Architecture  |  Computer Science",
    sz=20, color=C_LGRAY)
_tb(s, 0.5, 4.1, 12.5, 0.45,
    "7 steps  |  No external libraries  |  Pure Python standard library",
    sz=16, color=C_LGRAY, italic=True)
_tb(s, 0.5, 6.12, 9.0, 0.4,
    "Files:  physical_room.py   digital_twin.py   demo.py   create_slides.py",
    sz=13, color=C_LGRAY, font="Courier New")


# ── Slide 2: What is a Digital Twin? ──────────────────────────────────────────
s = _blank_slide(prs)
_top_bar(s)
_heading(s, "What is a Digital Twin?")
_divider(s)

_rect(s, 0.4, 1.15, 12.5, 1.15, C_DARKER, C_ACCENT, 0.75)
_tb(s, 0.6, 1.25, 12.1, 1.05,
    "A Digital Twin is a continuously-updated virtual replica of a physical object or "
    "system.  It mirrors real-world state, stores history, enables simulation, and "
    "provides a uniform control interface regardless of the underlying hardware or protocol.",
    sz=14, color=C_WHITE, wrap=True)

props = [
    ("Real-Time Mirroring",
     "The digital model always reflects the current physical state.  "
     "Sensor data is pushed or polled continuously."),
    ("Historical Data Store",
     "Every sync is persisted.  Complete time-series audit trail for "
     "analytics, trend analysis, and compliance."),
    ("Simulation & Prediction",
     "Run what-if scenarios and forecast future behaviour entirely "
     "inside the virtual model — zero hardware impact."),
    ("Bidirectional Control",
     "Commands flow from applications through the twin to the physical "
     "device.  The app never needs the device address or protocol."),
]
for i, (title, desc) in enumerate(props):
    col, row = i % 2, i // 2
    _label_box(s,
               x=0.4 + col * 6.47, y=2.50 + row * 1.95,
               w=6.15, h=1.80,
               header=title, body=desc)


# ── Slide 3: Architecture Overview ────────────────────────────────────────────
s = _blank_slide(prs)
_top_bar(s)
_heading(s, "System Architecture")
_divider(s)

_tb(s, 0.4, 1.12, 12.5, 0.35,
    "Applications interact with the Digital Twin only — never directly with hardware.",
    sz=13, color=C_LGRAY)

# Three main boxes
boxes = [
    (0.45,  "Physical Room\n(IoT Hardware)",  C_STEP),
    (5.05,  "Digital Twin\n(Cloud / Edge)",   C_BOX1),
    (9.65,  "Applications\n& Dashboards",     C_BOX2),
]
for bx, label, bc in boxes:
    _rect(s, bx, 1.6, 3.2, 1.5, bc, C_WHITE, 1.0)
    _tb(s, bx, 1.75, 3.2, 1.2, label, sz=15, bold=True,
        align=PP_ALIGN.CENTER)

# Arrows
for ax in (3.72, 8.32):
    _tb(s, ax, 1.70, 1.28, 0.42, "  ---->", sz=14, color=C_ACCENT, bold=True)
    _tb(s, ax, 2.05, 1.28, 0.35, "  <----", sz=14, color=C_GOLD, bold=True)
for ax, lbl1, lbl2 in ((3.68, "telemetry", "commands"),
                        (8.28, "queries",   "commands")):
    _tb(s, ax, 1.95, 1.35, 0.28, lbl1, sz=9, color=C_LGRAY, italic=True)
    _tb(s, ax, 2.30, 1.35, 0.28, lbl2, sz=9, color=C_LGRAY, italic=True)

# Benefits strip
_rect(s, 0.4, 3.35, 12.5, 0.38, C_HDR)
_tb(s, 0.6, 3.39, 3.0, 0.33, "Key Design Benefits", sz=13, bold=True)
benefits = [
    ("Decoupling",   "Apps don't need device IP, protocol, or location"),
    ("Resilience",   "Twin serves cached data even if the device goes offline"),
    ("Uniform API",  "One interface regardless of vendor or protocol"),
    ("Scalability",  "One twin platform manages thousands of physical assets"),
]
for i, (t_lbl, t_desc) in enumerate(benefits):
    bx = 0.4 + (i % 2) * 6.47
    by = 3.88 + (i // 2) * 1.5
    _rect(s, bx, by, 0.28, 1.25, C_ACCENT)
    _tb(s, bx + 0.42, by + 0.04, 5.8, 0.35, t_lbl, sz=13, bold=True, color=C_ACCENT)
    _tb(s, bx + 0.42, by + 0.42, 5.8, 0.75, t_desc, sz=12, color=C_LGRAY, wrap=True)


# ── Slide 4: Step 1 — Physical Asset ──────────────────────────────────────────
s = _blank_slide(prs)
_top_bar(s)
_step_badge(s, 1)
_heading(s, "Step 1 — The Physical Asset  (IoT Sensors)", y=0.19, sz=26)
_divider(s)

_tb(s, 0.4, 1.12, 5.6, 0.35,
    "IoT Sensors & Actuators", sz=13, color=C_ACCENT, bold=True)
sensors = [
    "Temperature sensor  (deg C)",
    "Humidity sensor  (%)",
    "Occupancy sensor  (people count)",
    "HVAC actuator  (heating | cooling | off)",
    "Smart lighting  (0 - 100%)",
    "Power meter  (Watts)",
]
for i, sensor in enumerate(sensors):
    by = 1.5 + i * 0.52
    _rect(s, 0.4, by, 0.28, 0.38, C_STEP)
    _tb(s, 0.82, by + 0.05, 5.1, 0.35, sensor, sz=13, color=C_LGRAY)

_rect(s, 0.4, 5.3, 5.6, 1.6, C_DARKER, C_ACCENT, 0.75)
_tb(s, 0.58, 5.4, 5.3, 1.45,
    "In production: sensors communicate via MQTT, HTTP, or OPC-UA to "
    "a cloud IoT hub (e.g. Azure IoT Hub).  "
    "In this demo a Python class simulates the physics.",
    sz=12, color=C_LGRAY, wrap=True)

_code(s, 6.2, 1.12, 6.75, 5.75, [
    "# physical_room.py",
    "",
    "@dataclass",
    "class RoomTelemetry:",
    "    timestamp:         datetime",
    "    temperature:       float    # deg C",
    "    humidity:          float    # %",
    "    occupancy:         int",
    "    hvac_state:        str      # heating|cooling|off",
    "    power_consumption: float    # Watts",
    "",
    "class PhysicalRoom:",
    "    def get_telemetry(self) -> RoomTelemetry:",
    "        self._step_physics()   # simulate sensor noise",
    "        return RoomTelemetry(",
    "            timestamp   = datetime.now(),",
    "            temperature = self.temperature,",
    "            ...)",
    "",
    "    def receive_command(self, command: dict):",
    "        # MQTT downlink in production",
    "        if command['type'] == 'set_hvac':",
    "            self.hvac_state = command['state']",
], sz=11)


# ── Slide 5: Step 2 — State Mirroring ─────────────────────────────────────────
s = _blank_slide(prs)
_top_bar(s)
_step_badge(s, 2)
_heading(s, "Step 2 — State Mirroring", y=0.19, sz=26)
_divider(s)

# Mini flow
for bx, label, bc in ((0.4, "Physical Room", C_STEP),
                       (4.2, "Digital Twin",  C_BOX1)):
    _rect(s, bx, 1.15, 3.0, 0.8, bc, C_WHITE, 0.75)
    _tb(s, bx, 1.28, 3.0, 0.6, label, sz=14, bold=True, align=PP_ALIGN.CENTER)
_tb(s, 3.44, 1.28, 0.72, 0.5, " ---->", sz=16, color=C_ACCENT, bold=True)
_tb(s, 3.38, 1.58, 0.85, 0.28, "telemetry", sz=9, color=C_LGRAY, italic=True,
    align=PP_ALIGN.CENTER)

insights = [
    "sync() is the DT heartbeat — called on each sensor event",
    "get_state() serves data from the twin — no hardware contact",
    "Twin can return last-known state when device is temporarily offline",
    "In production: sync() triggered by MQTT message on telemetry topic",
]
_tb(s, 0.4, 2.1, 6.0, 0.35, "Key Insights", sz=13, color=C_ACCENT, bold=True)
for i, ins in enumerate(insights):
    by = 2.5 + i * 0.57
    _rect(s, 0.4, by, 0.28, 0.4, C_ACCENT)
    _tb(s, 0.82, by + 0.05, 5.7, 0.4, ins, sz=12, color=C_LGRAY)

_code(s, 6.5, 1.12, 6.45, 3.2, [
    "def sync(self) -> RoomTelemetry:",
    "    # Pull state from physical device",
    "    telemetry = self._physical.get_telemetry()",
    "    self._current  = telemetry",
    "    self._history.append(telemetry)",
    "    self._last_sync = datetime.now()",
    "    return telemetry",
    "",
    "def get_state(self) -> dict:",
    "    # Return twin state (no hw contact needed)",
    "    t = self._current",
    "    return {",
    "        'twin_id':  self.twin_id,",
    "        'temp':     f'{t.temperature} C',",
    "        'humidity': f'{t.humidity} %',",
    "        'hvac':      t.hvac_state, ...",
    "    }",
], sz=11)

_tb(s, 6.5, 4.4, 6.45, 0.35, "Demo output:", sz=12, color=C_ACCENT, bold=True)
_code(s, 6.5, 4.78, 6.45, 2.1, [
    "  twin_id      DT-ROOM-101",
    "  synced_at    10:44:22",
    "  temp         12.17 C",
    "  humidity     45.0 %",
    "  occupancy    0",
    "  hvac         off",
    "  power        50.0 W",
], sz=12)


# ── Slide 6: Step 3 — Historical Data ─────────────────────────────────────────
s = _blank_slide(prs)
_top_bar(s)
_step_badge(s, 3)
_heading(s, "Step 3 — Historical Data & Analytics", y=0.19, sz=26)
_divider(s)

_tb(s, 0.4, 1.12, 12.5, 0.35,
    "A physical device only reports its CURRENT state.  "
    "The Digital Twin maintains a complete time-series of every past state.",
    sz=13, color=C_LGRAY)

_table(s, 0.4, 1.55, 12.5, 3.05,
    ["Time", "Temperature", "Humidity", "Occupancy", "HVAC", "Power"],
    [
        ["10:44:24", "12.30 C", "45.6%", "3", "off", "50.0 W"],
        ["10:44:24", "12.39 C", "45.9%", "3", "off", "50.0 W"],
        ["10:44:25", "12.42 C", "46.2%", "3", "off", "50.0 W"],
        ["10:44:25", "12.50 C", "46.5%", "3", "off", "50.0 W"],
        ["10:44:25", "12.54 C", "46.8%", "3", "off", "50.0 W"],
    ], font_sz=13)

_tb(s, 0.4, 4.72, 12.5, 0.35,
    "Analytics methods available from the twin:", sz=13, color=C_ACCENT, bold=True)
analytics = [
    "twin.get_history(last_n=N)              Query any window of past records",
    "twin.average_temperature(last_n=10)     Rolling statistical average",
    "Production: InfluxDB / Azure Time Series Insights / AWS Timestream",
]
for i, a in enumerate(analytics):
    by = 5.1 + i * 0.57
    _rect(s, 0.4, by, 0.28, 0.4, C_STEP)
    _tb(s, 0.82, by + 0.05, 12.0, 0.4, a, sz=12, color=C_LGRAY,
        font="Courier New")


# ── Slide 7: Step 4 — Prediction & Simulation ─────────────────────────────────
s = _blank_slide(prs)
_top_bar(s)
_step_badge(s, 4)
_heading(s, "Step 4 — Prediction & What-If Simulation", y=0.19, sz=26)
_divider(s)

# Left: Prediction
_rect(s, 0.4, 1.12, 6.1, 0.38, C_HDR)
_tb(s, 0.55, 1.16, 5.8, 0.32, "Temperature Forecast", sz=13, bold=True)
_code(s, 0.4, 1.53, 6.1, 2.4, [
    "def predict_temperature(steps_ahead=5):",
    "    window = self._history[-5:]",
    "    trend  = (window[-1].temperature",
    "              - window[0].temperature)",
    "              / len(window)",
    "    base = self._history[-1].temperature",
    "    for i in range(1, steps_ahead + 1):",
    "        predicted = round(base + trend * i, 2)",
    "        # append {step, predicted_temp, direction}",
], sz=11)
_tb(s, 0.4, 4.02, 6.1, 0.35, "Output:", sz=12, color=C_ACCENT, bold=True)
_code(s, 0.4, 4.4, 6.1, 2.5, [
    "  t+1  ->  12.59 C  (rising)",
    "  t+2  ->  12.64 C  (rising)",
    "  t+3  ->  12.68 C  (rising)",
    "  t+4  ->  12.73 C  (rising)",
    "  t+5  ->  12.78 C  (rising)",
    "",
    "  Production: LSTM / ARIMA / Prophet ML models",
], sz=12)

# Right: Simulation
_rect(s, 6.82, 1.12, 6.1, 0.38, C_BOX1)
_tb(s, 6.97, 1.16, 5.8, 0.32,
    "What-If Simulation  (hardware NOT contacted!)", sz=13, bold=True)
_code(s, 6.82, 1.53, 6.1, 2.4, [
    "def simulate_hvac_scenario(hvac, steps=5):",
    "    # Runs entirely on virtual state",
    "    # Physical device is NOT involved",
    "    sim_temp = self._history[-1].temperature",
    "    hvac_delta = {",
    "        'heating': +0.5,",
    "        'cooling': -0.5, 'off': 0.0",
    "    }[hvac]",
    "    for _ in range(steps):",
    "        sim_temp += (outdoor-sim_temp)*0.02 + hvac_delta",
], sz=11)
_tb(s, 6.82, 4.02, 6.1, 0.35, "Output:", sz=12, color=C_ACCENT, bold=True)
_code(s, 6.82, 4.4, 6.1, 2.5, [
    "  HVAC=heating  12.8 -> 13.2 -> 13.7 -> 14.1 ...",
    "  HVAC=off      12.8 -> 12.7 -> 12.6 -> 12.5 ...",
    "  HVAC=cooling  12.8 -> 12.2 -> 11.7 -> 11.2 ...",
    "",
    "  Physical device untouched throughout.",
    "  Use case: energy optimisation, capacity planning.",
], sz=12)


# ── Slide 8: Step 5 — Anomaly Detection ───────────────────────────────────────
s = _blank_slide(prs)
_top_bar(s)
_step_badge(s, 5)
_heading(s, "Step 5 — Anomaly Detection & Monitoring", y=0.19, sz=26)
_divider(s)

_tb(s, 0.4, 1.12, 12.5, 0.35,
    "The twin continuously compares current state against configurable safety thresholds.",
    sz=13, color=C_LGRAY)

_table(s, 0.4, 1.52, 5.6, 2.2,
    ["Parameter", "Min", "Max", "Unit"],
    [
        ["Temperature", "16.0", "28.0", "deg C"],
        ["Humidity",    "20.0", "70.0", "%"],
        ["Power",       "--",   "3000", "Watts"],
    ], font_sz=13)

_tb(s, 6.2, 1.52, 6.7, 0.35, "Detection Output", sz=13, color=C_ACCENT, bold=True)
_code(s, 6.2, 1.9, 6.7, 1.7, [
    "  Check 1 — normal:    [OK] All values in range",
    "",
    "  Force room.temperature = 32.0 ...",
    "",
    "  Check 2 — anomaly detected:",
    "  [WARNING] Temp 31.46 C > limit 28.0 C",
], sz=12)

_tb(s, 0.4, 3.87, 12.5, 0.35,
    "What happens when an anomaly is detected?", sz=13, color=C_ACCENT, bold=True)
actions = [
    ("Notification",       "Email / Teams / PagerDuty alert sent to operations team"),
    ("Auto-Command",       "Twin sends remediation command to physical device (Step 6)"),
    ("Maintenance Ticket", "ITSM work order created for the responsible team"),
    ("Audit Log Entry",    "Anomaly timestamped in immutable event store for compliance"),
]
for i, (t_title, t_desc) in enumerate(actions):
    bx = 0.4 + (i % 2) * 6.47
    by = 4.3 + (i // 2) * 1.45
    _rect(s, bx, by, 0.28, 1.25, C_RED)
    _tb(s, bx + 0.42, by + 0.05, 5.8, 0.38, t_title, sz=13, bold=True, color=C_GOLD)
    _tb(s, bx + 0.42, by + 0.48, 5.8, 0.65, t_desc, sz=12, color=C_LGRAY, wrap=True)


# ── Slide 9: Step 6 — Remote Actuation ────────────────────────────────────────
s = _blank_slide(prs)
_top_bar(s)
_step_badge(s, 6)
_heading(s, "Step 6 — Remote Actuation  (Bidirectional Sync)", y=0.19, sz=26)
_divider(s)

_tb(s, 0.4, 1.12, 12.5, 0.35,
    "Commands flow from applications through the Twin to the physical device. "
    "The caller never needs the device's IP address or protocol.",
    sz=13, color=C_LGRAY)

# Command flow
flow = [
    ("Application",     C_DARKER),
    ("Digital Twin",    C_BOX1),
    ("Message Broker",  RGBColor(0x55, 0x2A, 0x00)),
    ("Physical Device", C_STEP),
]
for i, (label, bc) in enumerate(flow):
    bx = 0.4 + i * 3.13
    _rect(s, bx, 1.55, 2.75, 0.8, bc, C_WHITE, 0.75)
    _tb(s, bx, 1.68, 2.75, 0.6, label, sz=13, bold=True, align=PP_ALIGN.CENTER)
    if i < 3:
        _tb(s, bx + 2.78, 1.75, 0.32, 0.45, "->", sz=16, color=C_GOLD, bold=True)
_tb(s, 0.4, 2.48, 12.5, 0.32,
    "twin.send_command({'type': 'set_hvac', 'state': 'cooling'})",
    sz=12, color=C_CODE_FG, font="Courier New")

_code(s, 0.4, 2.9, 5.95, 3.0, [
    "def send_command(self, command: dict):",
    "    # Caller needs no device details!",
    "    print(f'Forwarding -> {command}')",
    "    self._physical.receive_command(command)",
    "",
    "# Usage:",
    "twin.send_command({",
    "    'type':  'set_hvac',",
    "    'state': 'cooling'",
    "})",
], sz=11)

_tb(s, 6.55, 2.9, 6.45, 0.35,
    "Temperature recovery after command:", sz=12, color=C_ACCENT, bold=True)
_code(s, 6.55, 3.28, 6.45, 1.85, [
    "  Sync #1   30.7 C    cooling",
    "  Sync #2   29.9 C    cooling",
    "  Sync #3   29.1 C    cooling",
    "  Sync #4   28.4 C    cooling",
    "  Sync #5   27.7 C    cooling",
], sz=12)

bens = [
    ("Protocol abstraction",
     "Apps send logical commands; the twin handles MQTT / REST translation"),
    ("Command queuing",
     "Commands are buffered if the device is temporarily unreachable"),
    ("Complete audit trail",
     "Every command is timestamped and logged inside the twin"),
]
for i, (t_b, d_b) in enumerate(bens):
    bx = 0.4 + i * 4.27
    _rect(s, bx, 5.28, 4.0, 1.1, C_DARKER, C_STEP, 0.75)
    _tb(s, bx + 0.15, 5.35, 3.7, 0.35, t_b, sz=12, bold=True, color=C_ACCENT)
    _tb(s, bx + 0.15, 5.73, 3.7, 0.58, d_b, sz=11, color=C_LGRAY, wrap=True)


# ── Slide 10: Step 7 — Auto-Regulation ────────────────────────────────────────
s = _blank_slide(prs)
_top_bar(s)
_step_badge(s, 7)
_heading(s, "Step 7 — Intelligent Auto-Regulation", y=0.19, sz=26)
_divider(s)

_tb(s, 0.4, 1.12, 12.5, 0.35,
    "The twin monitors state and issues commands automatically — no human in the loop.  "
    "Target comfort band: 19 C - 25 C",
    sz=13, color=C_LGRAY)

_code(s, 0.4, 1.52, 5.9, 3.55, [
    "def auto_regulate(self):",
    "    t    = self._current",
    "    hvac = t.hvac_state",
    "",
    "    if t.temperature > 25.0 and hvac != 'cooling':",
    "        self.send_command({",
    "            'type': 'set_hvac',",
    "            'state': 'cooling'})",
    "",
    "    elif t.temperature < 19.0 and hvac != 'heating':",
    "        self.send_command({",
    "            'type': 'set_hvac',",
    "            'state': 'heating'})",
    "",
    "    elif 19.0 <= t.temperature <= 25.0:",
    "        self.send_command({",
    "            'type': 'set_hvac', 'state': 'off'})",
], sz=11)

_table(s, 6.55, 1.52, 6.4, 3.55,
    ["Cycle", "Temperature", "HVAC Before", "Decision"],
    [
        ["1",  "12.82 C", "off",     "-> switched to heating"],
        ["2",  "13.09 C", "heating", "-> no change"],
        ["5",  "13.98 C", "heating", "-> no change"],
        ["8",  "14.77 C", "heating", "-> no change"],
        ["12", "15.90 C", "heating", "-> no change"],
    ], font_sz=12)

_tb(s, 0.4, 5.18, 12.5, 0.35,
    "Real-World Applications:", sz=13, color=C_ACCENT, bold=True)
apps = [
    ("Energy Optimisation",    "HVAC scheduling driven by occupancy forecast and weather data"),
    ("Predictive Maintenance", "Service alert when readings deviate from the physical model"),
    ("Self-Healing Systems",   "Detect failure mode, switch to backup component automatically"),
    ("Regulatory Compliance",  "Enforce temperature/air-quality rules without manual checks"),
]
for i, (t_a, d_a) in enumerate(apps):
    bx = 0.4 + (i % 2) * 6.47
    by = 5.6 + (i // 2) * 0.9
    _rect(s, bx, by, 0.28, 0.7, C_GOLD)
    _tb(s, bx + 0.42, by + 0.02, 5.8, 0.32, t_a, sz=13, bold=True, color=C_GOLD)
    _tb(s, bx + 0.42, by + 0.35, 5.8, 0.32, d_a, sz=12, color=C_LGRAY)


# ── Slide 11: Cloud-Native Mapping ────────────────────────────────────────────
s = _blank_slide(prs)
_top_bar(s)
_heading(s, "Cloud-Native Architecture Mapping")
_divider(s)

_tb(s, 0.4, 1.12, 12.5, 0.35,
    "Each layer of the Digital Twin stack maps directly to managed cloud services.",
    sz=13, color=C_LGRAY)

_table(s, 0.4, 1.55, 12.5, 5.25,
    ["DT Layer", "Role", "Azure", "AWS", "Open Source"],
    [
        ["IoT Sensors",
         "Collect & transmit data",
         "Azure IoT Hub",
         "AWS IoT Core",
         "Mosquitto (MQTT)"],
        ["Message Broker",
         "Route telemetry events",
         "Azure Service Bus",
         "AWS SQS / Kafka",
         "Apache Kafka"],
        ["Digital Twin",
         "Virtual asset management",
         "Azure Digital Twins",
         "AWS IoT TwinMaker",
         "FIWARE NGSI-LD"],
        ["Time-Series Store",
         "Historical analytics",
         "Azure TSI",
         "AWS Timestream",
         "InfluxDB"],
        ["Dashboard",
         "Visualisation & alerting",
         "Power BI / Azure Monitor",
         "Amazon Grafana",
         "Grafana OSS"],
        ["ML / AI",
         "Prediction & optimisation",
         "Azure Machine Learning",
         "AWS SageMaker",
         "MLflow / scikit-learn"],
    ], font_sz=11)

_tb(s, 0.4, 6.88, 12.5, 0.42,
    "All layers communicate via event-driven messaging — each can be scaled or "
    "replaced independently (cloud-native principle).",
    sz=13, color=C_LGRAY, italic=True)


# ── Slide 12: Real-World Platforms ────────────────────────────────────────────
s = _blank_slide(prs)
_top_bar(s)
_heading(s, "Real-World Digital Twin Platforms")
_divider(s)

platforms = [
    ("Azure Digital Twins",
     "Microsoft",
     "DTDL (JSON-LD) models, spatial asset graph, native Azure TSI integration. "
     "Used in smart buildings, manufacturing, and energy management."),
    ("AWS IoT TwinMaker",
     "Amazon",
     "Compose twins from IoT data, 3-D scene visualisation via Scene Composer. "
     "Integrates natively with Grafana and Timestream."),
    ("FIWARE NGSI-LD",
     "EU Open Standard",
     "ETSI standard context broker.  Widely adopted across European smart-city "
     "projects.  Vendor-neutral data model."),
    ("Siemens MindSphere",
     "Siemens",
     "Industrial IoT OS connecting PLCs and OPC-UA machines.  "
     "Focus: manufacturing, energy, infrastructure."),
    ("GE Predix",
     "General Electric",
     "Physics-based + ML hybrid models for jet engines, gas turbines, and "
     "power grids.  High-fidelity industrial twins."),
    ("Eclipse Ditto",
     "Eclipse Foundation",
     "Open-source twin framework.  REST + WebSocket API.  "
     "Lightweight — runs on edge or cloud.  Ideal for self-hosted deployments."),
]
for i, (name, vendor, desc) in enumerate(platforms):
    col, row = i % 2, i // 2
    bx = 0.4 + col * 6.47
    by = 1.2 + row * 1.97
    _label_box(s, bx, by, 6.15, 1.82,
               header=f"{name}  ({vendor})", body=desc,
               hdr_color=C_STEP)


# ── Slide 13: Summary ─────────────────────────────────────────────────────────
s = _blank_slide(prs)
_top_bar(s)
_heading(s, "Summary — 7 Core Digital Twin Concepts")
_divider(s)

_table(s, 0.4, 1.15, 12.5, 5.52,
    ["#", "Concept", "Python Demo", "Cloud / Production"],
    [
        ["1", "Physical Asset",
         "PhysicalRoom + RoomTelemetry",
         "IoT sensors, OPC-UA, SCADA systems"],
        ["2", "State Mirroring",
         "twin.sync()  <-  get_telemetry()",
         "MQTT subscriptions, event-driven updates"],
        ["3", "Historical Data",
         "twin.get_history()  /  average_temperature()",
         "InfluxDB, Azure TSI, AWS Timestream"],
        ["4", "Prediction",
         "twin.predict_temperature()  (linear trend)",
         "LSTM, ARIMA, Prophet ML models"],
        ["4", "Simulation",
         "twin.simulate_hvac_scenario()  (what-if)",
         "Digital-first testing, capacity planning"],
        ["5", "Anomaly Detection",
         "twin.detect_anomalies()  (threshold rules)",
         "Azure Monitor alerts, PagerDuty"],
        ["6", "Remote Actuation",
         "twin.send_command()  ->  physical device",
         "MQTT publish, IoT Hub direct methods"],
        ["7", "Auto-Regulation",
         "twin.auto_regulate()  (rule-based loop)",
         "AI-driven closed-loop control systems"],
    ], font_sz=11)

_rect(s, 0.4, 6.77, 12.5, 0.55, C_DARKER, C_ACCENT, 0.75)
_tb(s, 0.58, 6.84, 12.0, 0.42,
    "Run:  py demo.py          Source:  physical_room.py  |  digital_twin.py  |  demo.py",
    sz=13, color=C_ACCENT, font="Courier New")


# ── Save ───────────────────────────────────────────────────────────────────────
OUTPUT = "DigitalTwin_Lecture.pptx"
prs.save(OUTPUT)
print(f"Saved  {OUTPUT}  ({len(prs.slides)} slides)")
