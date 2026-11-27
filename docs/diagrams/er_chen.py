"""Chen-notation E-R diagram for the 9 MVP entities (DisCharge+).

Hand-placed layout (PlantUML/Graphviz cannot draw Chen notation well), written as SVG and
rendered to PNG with headless Chrome.

    python er_chen.py            -> er-chen.svg + er-chen.png

Entity and attribute names MUST match 08-phase1-data-dictionary.md and er.puml.
The script prints an overlap report; keep it at 0 after moving anything.
"""
import math
import subprocess
from pathlib import Path
from xml.sax.saxutils import escape

from PIL import Image, ImageFont

HERE = Path(__file__).resolve().parent
W, H = 3760, 2560
FONT = "'Times New Roman', Times, serif"
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

# name, centre, fill, border, attrs [(label, key, dx, dy)]  key: PK / FK / U / ''
A, B, C = 640, 1840, 3060
R1, R2, R3 = 430, 1230, 2010
ENTITIES = {
    "USER": ((A, R1), "#FBE0E3", "#C0485A", [
        ("userId", "PK", -340, -170), ("fullName", "", -110, -250), ("phone", "U", 120, -260),
        ("passwordHash", "", 300, -150), ("role", "", -400, -55),
        ("preferredLanguage", "", 330, 140), ("isActive", "", -300, 140)]),
    "PATIENT": ((A, R2), "#DDF1E4", "#3F8F5E", [
        ("patientId", "PK", -340, -120), ("userId", "FK", -390, 20), ("abhaId", "U", -330, 155),
        ("dateOfBirth", "", 400, 60), ("gender", "", 330, 180), ("district", "", -120, 210)]),
    "DISCHARGE_PLAN": ((B, R1), "#E6DEFA", "#6B4FBF", [
        ("planId", "PK", -620, -180), ("patientId", "FK", -400, -235),
        ("clinicianId", "FK", -160, -230), ("admissionDate", "", 130, -300),
        ("primaryDiagnosis", "", 400, -210), ("status", "", 650, -140),
        ("dischargeDate", "", 470, 120), ("followUpProtocol", "", 220, 230),
        ("redFlags", "", -450, 120)]),
    "FOLLOW_UP": ((C, R1), "#FFF1D6", "#C98A1B", [
        ("followUpId", "PK", -330, -170), ("planId", "FK", -100, -250),
        ("scheduledDate", "", 150, -200), ("type", "", 440, -160), ("description", "", 440, 0),
        ("status", "", 330, 140), ("completedDate", "", 30, 180)]),
    "PRESCRIPTION": ((B, R2), "#DCEBFA", "#3C74B3", [
        ("prescriptionId", "PK", -430, -110), ("planId", "FK", -470, 20),
        ("medicationId", "FK", -460, 150), ("dosage", "", -200, -190), ("frequency", "", 170, -190),
        ("timingSlots", "", -170, 200), ("durationDays", "", 130, 200), ("isCritical", "", 420, -110)]),
    "MEDICATION": ((C, R2), "#DAF3F1", "#2F8C86", [
        ("medicationId", "PK", -170, -170), ("genericName", "U", 180, -170),
        ("form", "", 400, 0), ("strength", "", 180, 160)]),
    "SYMPTOM_LOG": ((A, R3), "#FDE6D8", "#C4642C", [
        ("symptomLogId", "PK", -360, -110), ("patientId", "FK", -400, 40),
        ("reportedAt", "", -310, 170), ("symptoms", "", -60, 230), ("severity", "", 180, 230),
        ("triageTier", "", 260, -140), ("triggeredRules", "", 380, 130)]),
    "ESCALATION": ((B, R3), "#FADCE8", "#B23A6E", [
        ("escalationId", "PK", -640, -380), ("patientId", "FK", -340, -380),
        ("symptomLogId", "FK", -40, -380), ("adherenceId", "FK", 260, -380),
        ("assignedClinicianId", "FK", -600, -200), ("source", "", 250, -170), ("tier", "", 430, -150),
        ("createdAt", "", -500, 170), ("acknowledgedAt", "", -200, 230),
        ("resolvedAt", "", 150, 240), ("notes", "", 560, 160),
        ("status", "", 470, 330), ("triggeredRules", "", 700, 290)]),
    "ADHERENCE_RECORD": ((C, R3), "#E4ECD7", "#6A8A2E", [
        ("adherenceId", "PK", 130, -180), ("prescriptionId", "FK", 400, -60),
        ("scheduledAt", "", 400, 90), ("status", "", 180, 190), ("recordedAt", "", -150, 190)]),
}
ASSOCIATIVE = {"PRESCRIPTION"}

# (entity1, card1, verb, entity2, card2)   same as er.puml
RELS = [
    ("USER", "1", "has", "PATIENT", "0..1"),
    ("USER", "1", "authors", "DISCHARGE_PLAN", "0..N"),
    ("PATIENT", "1", "receives", "DISCHARGE_PLAN", "0..N"),
    ("DISCHARGE_PLAN", "1", "schedules", "FOLLOW_UP", "0..N"),
    ("DISCHARGE_PLAN", "1", "contains", "PRESCRIPTION", "1..N"),
    ("MEDICATION", "1", "prescribed in", "PRESCRIPTION", "0..N"),
    ("PRESCRIPTION", "1", "generates", "ADHERENCE_RECORD", "0..N"),
    ("PATIENT", "1", "reports", "SYMPTOM_LOG", "0..N"),
    ("SYMPTOM_LOG", "0..1", "triggers", "ESCALATION", "0..1"),
    ("ADHERENCE_RECORD", "0..1", "triggers", "ESCALATION", "0..1"),
]
# USER --handles-- ESCALATION is routed round the left and bottom edges (orthogonal).
CHANNEL_X, CHANNEL_Y = 70, 2390
HANDLES_AT = (1240, CHANNEL_Y)

EW, EH = 480, 100         # entity box
DW, DH = 190, 80          # diamond half sizes
AF, EF, RF = 40, 48, 40   # font sizes: attribute, entity, relationship
CF = 42                   # cardinality labels
K = 1.0                   # attribute distance scale (lower = closer to the entity)
ARY1, ARY2 = 42, 64       # attribute ellipse ry (one line / two lines)


_TTF = {}


def text_w(s, size):
    f = _TTF.setdefault(size, ImageFont.truetype("C:/Windows/Fonts/timesbd.ttf", size))
    return f.getlength(s)


def attr_geom(label, key):
    sub = {"PK": "(PK)", "FK": "(FK)", "U": "(Unique)"}.get(key, "")
    rx = max(text_w(label, AF), text_w(sub, AF)) / 2 + 30
    return max(rx, 62), (ARY2 if sub else ARY1), sub


svg, shapes, lines = [], [], []   # shapes: (kind, cx, cy, rx, ry, name); lines: (p, q, ends)


def line(p, q, ends, width=2.2, color="#39434A"):
    lines.append((p, q, ends))
    svg.append(f'<line x1="{p[0]:.0f}" y1="{p[1]:.0f}" x2="{q[0]:.0f}" y2="{q[1]:.0f}" '
               f'stroke="{color}" stroke-width="{width}"/>')


def text(x, y, s, size, weight="normal", color="#1F2A30", anchor="middle", deco="", style=""):
    svg.append(f'<text x="{x:.0f}" y="{y:.0f}" font-size="{size}" font-weight="{weight}" '
               f'fill="{color}" text-anchor="{anchor}" dominant-baseline="central" '
               f'text-decoration="{deco}" font-style="{style or "normal"}">{escape(s)}</text>')


def box_exit(c, toward, hw=EW / 2, hh=EH / 2):
    """Point where the ray centre->toward leaves an axis-aligned box."""
    dx, dy = toward[0] - c[0], toward[1] - c[1]
    t = min(hw / abs(dx) if dx else 1e9, hh / abs(dy) if dy else 1e9)
    return c[0] + dx * t, c[1] + dy * t


def card_label(c, toward, s):
    ex, ey = box_exit(c, toward)
    dx, dy = toward[0] - c[0], toward[1] - c[1]
    n = math.hypot(dx, dy)
    ux, uy = dx / n, dy / n
    px, py = -uy, ux                       # perpendicular
    if py > 0 or (py == 0 and px < 0):     # keep label above / right of the line
        px, py = -px, -py
    d = 44
    while True:   # slide along the line until the label clears the entity box
        x, y = ex + ux * d + px * 34, ey + uy * d + py * 34
        if abs(x - c[0]) > EW / 2 + 30 or abs(y - c[1]) > EH / 2 + 24:
            break
        d += 6
    text(x, y, s, CF, "bold", "#1F2A30")


# ---- 1. lines (drawn first so shapes paint over their ends) --------------------------------
diamonds = []
for e1, c1, verb, e2, c2 in RELS:
    p, q = ENTITIES[e1][0], ENTITIES[e2][0]
    m = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
    line(p, q, {e1, e2, verb + str(m)})
    diamonds.append((m, verb, e1, c1, e2, c2))

u, esc = ENTITIES["USER"][0], ENTITIES["ESCALATION"][0]
route = [u, (CHANNEL_X, u[1]), (CHANNEL_X, CHANNEL_Y), (esc[0], CHANNEL_Y), esc]
for p, q in zip(route, route[1:]):
    line(p, q, {"USER", "ESCALATION", "handles" + str(HANDLES_AT)})

for name, (c, fill, border, attrs) in ENTITIES.items():
    for label, key, dx, dy in attrs:
        line(c, (c[0] + dx * K, c[1] + dy * K), {name, name + "." + label}, 2.4, border)

# ---- 2. attributes ---------------------------------------------------------------------------
for name, (c, fill, border, attrs) in ENTITIES.items():
    for label, key, dx, dy in attrs:
        x, y = c[0] + dx * K, c[1] + dy * K
        rx, ry, sub = attr_geom(label, key)
        shapes.append(("ell", x, y, rx, ry, name + "." + label))
        svg.append(f'<ellipse cx="{x}" cy="{y}" rx="{rx:.0f}" ry="{ry}" fill="#FFFFFF" '
                   f'stroke="{border}" stroke-width="2.6"/>')
        style = "italic" if key == "FK" else ""
        if sub:
            text(x, y - 20, label, AF, "bold" if key == "PK" else "normal",
                 deco="underline" if key == "PK" else "", style=style)
            text(x, y + 22, sub, AF - 4, color="#4A555C")
        else:
            text(x, y, label, AF)

# ---- 3. relationships ------------------------------------------------------------------------
def diamond(m, verb):
    x, y = m
    shapes.append(("dia", x, y, DW, DH, verb + str(m)))
    svg.append(f'<polygon points="{x},{y - DH} {x + DW},{y} {x},{y + DH} {x - DW},{y}" '
               f'fill="#EEE6FB" stroke="#6B4FBF" stroke-width="2.2"/>')
    text(x, y, verb, RF, "bold", "#3A2A73")


for m, verb, e1, c1, e2, c2 in diamonds:
    diamond(m, verb)
    card_label(ENTITIES[e1][0], m, c1)
    card_label(ENTITIES[e2][0], m, c2)
diamond(HANDLES_AT, "handles")
card_label(u, (CHANNEL_X, u[1]), "1")
text(esc[0] + 26, esc[1] + EH / 2 + 50, "0..N", CF, "bold", anchor="start")

# ---- 4. entities -----------------------------------------------------------------------------
for name, (c, fill, border, attrs) in ENTITIES.items():
    x, y = c[0] - EW / 2, c[1] - EH / 2
    shapes.append(("box", c[0], c[1], EW / 2, EH / 2, name))
    svg.append(f'<rect x="{x}" y="{y}" width="{EW}" height="{EH}" fill="{fill}" '
               f'stroke="{border}" stroke-width="3"/>')
    if name in ASSOCIATIVE:   # Chen associative entity: diamond inside the rectangle
        svg.append(f'<polygon points="{c[0]},{y + 5} {x + EW - 8},{c[1]} {c[0]},{y + EH - 5} '
                   f'{x + 8},{c[1]}" fill="none" stroke="{border}" stroke-width="1.8"/>')
    ef = EF
    while text_w(name, ef) > EW - 40:
        ef -= 1
    text(c[0], c[1], name, ef, "bold", "#1F2A30")

# ---- 7. overlap report -----------------------------------------------------------------------
def bbox(s):
    _, x, y, rx, ry, _ = s
    return x - rx, y - ry, x + rx, y + ry


def inside(s, x, y, pad=4):
    kind, cx, cy, rx, ry, _ = s
    if kind == "box":
        return abs(x - cx) < rx + pad and abs(y - cy) < ry + pad
    if kind == "dia":
        return abs(x - cx) / (rx + pad) + abs(y - cy) / (ry + pad) < 1
    return ((x - cx) / (rx + pad)) ** 2 + ((y - cy) / (ry + pad)) ** 2 < 1


problems = []
for i, a in enumerate(shapes):
    for b in shapes[i + 1:]:
        ax0, ay0, ax1, ay1 = bbox(a)
        bx0, by0, bx1, by1 = bbox(b)
        if ax0 < bx1 and bx0 < ax1 and ay0 < by1 and by0 < ay1:
            # bbox overlap; confirm by sampling a's outline against b
            pts = [(a[1] + a[3] * math.cos(t / 20 * math.pi), a[2] + a[4] * math.sin(t / 20 * math.pi))
                   for t in range(40)]
            if any(inside(b, x, y, 6) for x, y in pts) or inside(b, a[1], a[2]):
                problems.append(f"overlap: {a[5]}  x  {b[5]}")
for p, q, ends in lines:
    for s in shapes:
        if s[5] in ends:
            continue
        for k in range(1, 60):
            x, y = p[0] + (q[0] - p[0]) * k / 60, p[1] + (q[1] - p[1]) * k / 60
            if inside(s, x, y, 2):
                problems.append(f"line {sorted(ends)[0]}..  crosses  {s[5]}")
                break
print(f"{len(problems)} layout problems")
for p in problems:
    print("  ", p)

# ---- 8. write + render -----------------------------------------------------------------------
doc = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
       f'font-family="{FONT}"><rect width="{W}" height="{H}" fill="#FFFFFF"/>' + "\n".join(svg) + "</svg>")
(HERE / "er-chen.svg").write_text(doc, encoding="utf-8")
html = HERE / "_er-chen.html"
html.write_text(f'<html><body style="margin:0">{doc}</body></html>', encoding="utf-8")
subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                f"--window-size={W},{H + 300}", f"--screenshot={HERE / 'er-chen.png'}", html.as_uri()],
               check=True, capture_output=True)
im = Image.open(HERE / "er-chen.png").convert("RGB").crop((0, 0, W, H))
box = Image.eval(im, lambda v: 255 - v).getbbox()            # trim empty margins, keep 30 px
im.crop((max(box[0] - 30, 0), max(box[1] - 30, 0), min(box[2] + 30, W), min(box[3] + 30, H))).save(HERE / "er-chen.png")
html.unlink()
print("wrote er-chen.svg, er-chen.png")
