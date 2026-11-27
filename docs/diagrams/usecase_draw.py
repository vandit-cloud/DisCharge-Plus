"""Use case diagrams for DisCharge+ (Patient and Clinician), hand-placed so they read left to right.

    python usecase_draw.py      -> usecase-patient.png, usecase-clinician.png (+ .svg)

Layout (same for both):
    Actor | its use cases (two staggered columns A and B) | use cases the SYSTEM performs (column C) | Scheduler
- Read the actor's use cases top to bottom, zig-zagging A -> B -> A -> B (row 0, 1, 2 ...).
- Every association is made of straight segments only (no curves).
- <<include>> / <<extend>> are dashed arrows into column C.
Rendered to PNG with headless Chrome (same as er_chen.py). The script prints a layout check; keep it at 0.
"""
import subprocess
from pathlib import Path
from xml.sax.saxutils import escape

from PIL import Image, ImageFont

HERE = Path(__file__).resolve().parent
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
FONT_FAMILY = "Times New Roman"
TTF = ImageFont.truetype(r"C:\Windows\Fonts\times.ttf", 50)
TTF_B = ImageFont.truetype(r"C:\Windows\Fonts\timesbd.ttf", 50)

UC_SIZE = 50          # use case text (px)
ACTOR_SIZE = 52       # actor names
LABEL_SIZE = 42       # <<include>> / <<extend>>
TITLE_SIZE = 56       # system boundary name
LINE_H = 56           # line height for two-line use cases
INK, TEAL = "#1F2A30", "#0F4C5C"

PITCH = 118           # vertical distance between consecutive rows (rows alternate column A / B)
X_ACTOR = 150
X_FAN = 420           # where the fan from the actor ends and the horizontal stubs start


def text_w(s, bold=False):
    f = TTF_B if bold else TTF
    return f.getlength(s) * UC_SIZE / 50


def ellipse_size(lines):
    w = max(text_w(s) for s in lines)
    if len(lines) == 1:
        return w / 2 + 70, 52
    return w / 2 + 75, 84


def draw(name, actor, rows, system_ucs, links, scheduler_on=None):
    """rows: list of (label, col) for the actor's use cases, col 'A' or 'B', in reading order.
    system_ucs: {key: (label, y_row)} in column C.  links: [(from, to, kind)] kind include/extend."""
    svg, shapes, segs, problems = [], {}, [], []

    def text(x, y, s, size, bold=False, anchor="middle", italic=False, color=INK):
        svg.append(f'<text x="{x:.0f}" y="{y:.0f}" font-size="{size}" text-anchor="{anchor}" '
                   f'dominant-baseline="central" fill="{color}"'
                   f'{" font-weight=\"bold\"" if bold else ""}{" font-style=\"italic\"" if italic else ""}>'
                   f'{escape(s)}</text>')

    # --- sizes and columns ----------------------------------------------------------------
    uc = {}                                   # key -> dict(lines, rx, ry, col, row)
    for i, (label, col) in enumerate(rows):
        lines = label.split("\n")
        rx, ry = ellipse_size(lines)
        uc[f"r{i}"] = dict(lines=lines, rx=rx, ry=ry, col=col, row=i)
    for k, (label, row) in system_ucs.items():
        lines = label.split("\n")
        rx, ry = ellipse_size(lines)
        uc[k] = dict(lines=lines, rx=rx, ry=ry, col="C", row=row)
    colw = {c: max([u["rx"] for u in uc.values() if u["col"] == c] + [0]) for c in "ABC"}
    gap_ab, gap_bc = 70, 230
    xa = X_FAN + 60 + colw["A"]
    xb = xa + colw["A"] + gap_ab + colw["B"]
    xc = xb + colw["B"] + gap_bc + colw["C"]
    cx = {"A": xa, "B": xb, "C": xc}
    top = 150                                  # first row centre, below the boundary title
    n_rows = max(u["row"] for u in uc.values()) + 1
    for u in uc.values():
        u["x"], u["y"] = cx[u["col"]], top + 40 + u["row"] * PITCH
    box_x0, box_y0 = X_FAN + 20, 20
    box_x1 = xc + colw["C"] + 50
    box_y1 = top + 40 + (n_rows - 1) * PITCH + max(u["ry"] for u in uc.values()) + 50
    W = box_x1 + (360 if scheduler_on else 60)
    H = box_y1 + 30

    # --- system boundary ----------------------------------------------------------------
    svg.append(f'<rect x="{box_x0}" y="{box_y0}" width="{box_x1 - box_x0}" height="{box_y1 - box_y0}" '
               f'rx="14" fill="none" stroke="{TEAL}" stroke-width="4"/>')
    text((box_x0 + box_x1) / 2, box_y0 + 50, "DisCharge+ System", TITLE_SIZE, bold=True)

    # --- actors ---------------------------------------------------------------------------
    def stick(x, y, label):          # (x, y) = centre of the body
        svg.append(f'<g stroke="{INK}" stroke-width="4" fill="#FFFFFF">'
                   f'<circle cx="{x}" cy="{y - 70}" r="26"/>'
                   f'<line x1="{x}" y1="{y - 44}" x2="{x}" y2="{y + 25}"/>'
                   f'<line x1="{x - 45}" y1="{y - 20}" x2="{x + 45}" y2="{y - 20}"/>'
                   f'<line x1="{x}" y1="{y + 25}" x2="{x - 38}" y2="{y + 80}"/>'
                   f'<line x1="{x}" y1="{y + 25}" x2="{x + 38}" y2="{y + 80}"/></g>')
        text(x, y + 120, label, ACTOR_SIZE)

    actor_rows = [u for u in uc.values() if u["col"] in "AB"]
    ay = (actor_rows[0]["y"] + actor_rows[-1]["y"]) / 2
    stick(X_ACTOR, ay, actor)

    # --- associations: fan from the actor's hand, then a horizontal stub ---------------------
    hand = (X_ACTOR + 50, ay - 20)
    for u in actor_rows:
        end = (u["x"] - u["rx"], u["y"])
        knee = (X_FAN, u["y"])
        segs.append((hand, knee, None))
        segs.append((knee, end, id(u)))
        svg.append(f'<polyline points="{hand[0]},{hand[1]} {knee[0]},{knee[1]:.0f} {end[0]:.0f},{end[1]:.0f}" '
                   f'fill="none" stroke="{INK}" stroke-width="3.2"/>')

    if scheduler_on:
        u = uc[scheduler_on]
        sx = box_x1 + 190
        stick(sx, u["y"] + 20, "Scheduler")
        end = (u["x"] + u["rx"], u["y"])
        segs.append(((sx - 50, u["y"]), end, id(u)))
        svg.append(f'<line x1="{sx - 50}" y1="{u["y"]:.0f}" x2="{end[0]:.0f}" y2="{end[1]:.0f}" '
                   f'stroke="{INK}" stroke-width="3.2"/>')

    # --- include / extend: dashed, open arrowhead, label above (horizontal) or beside (vertical)
    svg.append(f'<defs><marker id="open" viewBox="0 0 20 20" refX="19" refY="10" markerWidth="11" '
               f'markerHeight="11" orient="auto-start-reverse"><path d="M1,2 L19,10 L1,18" fill="none" '
               f'stroke="{INK}" stroke-width="2.6"/></marker></defs>')
    for a, b, kind in links:
        ua, ub = uc[a], uc[b]
        if abs(ua["y"] - ub["y"]) < 1:          # horizontal
            sgn = 1 if ub["x"] > ua["x"] else -1
            p = (ua["x"] + sgn * ua["rx"], ua["y"])
            q = (ub["x"] - sgn * ub["rx"], ub["y"])
            text((p[0] + q[0]) / 2, p[1] - 32, f"\u00ab{kind}\u00bb", LABEL_SIZE)
        else:                                    # vertical (same column)
            sgn = 1 if ub["y"] > ua["y"] else -1
            p = (ua["x"], ua["y"] + sgn * ua["ry"])
            q = (ub["x"], ub["y"] - sgn * ub["ry"])
            text(p[0] + 20, (p[1] + q[1]) / 2, f"\u00ab{kind}\u00bb", LABEL_SIZE, anchor="start")
        segs.append((p, q, (id(ua), id(ub))))
        svg.append(f'<line x1="{p[0]:.0f}" y1="{p[1]:.0f}" x2="{q[0]:.0f}" y2="{q[1]:.0f}" stroke="{INK}" '
                   f'stroke-width="3.2" stroke-dasharray="16 11" marker-end="url(#open)"/>')

    # --- use case ellipses (drawn last, on top of line ends) -------------------------------
    for u in uc.values():
        svg.append(f'<ellipse cx="{u["x"]:.0f}" cy="{u["y"]:.0f}" rx="{u["rx"]:.0f}" ry="{u["ry"]}" '
                   f'fill="#FFFFFF" stroke="{TEAL}" stroke-width="3.6"/>')
        n = len(u["lines"])
        for j, s in enumerate(u["lines"]):
            text(u["x"], u["y"] + (j - (n - 1) / 2) * LINE_H, s, UC_SIZE)

    # --- layout check: ellipses must not overlap; lines must not cut through other ellipses --
    us = list(uc.values())
    for i, p in enumerate(us):
        for q in us[i + 1:]:
            if abs(p["x"] - q["x"]) < p["rx"] + q["rx"] and abs(p["y"] - q["y"]) < p["ry"] + q["ry"] + 8:
                problems.append(f"overlap: {p['lines'][0]} x {q['lines'][0]}")
    for p, q, owner in segs:
        owners = owner if isinstance(owner, tuple) else (owner,)
        for u in us:
            if id(u) in owners:
                continue
            for k in range(1, 100):
                x = p[0] + (q[0] - p[0]) * k / 100
                y = p[1] + (q[1] - p[1]) * k / 100
                if ((x - u["x"]) / (u["rx"] + 12)) ** 2 + ((y - u["y"]) / (u["ry"] + 12)) ** 2 < 1:
                    problems.append(f"line crosses: {u['lines'][0]}")
                    break
    print(f"{name}: {W:.0f} x {H:.0f} px, {len(problems)} layout problems")
    for p in problems:
        print("   ", p)

    W, H = int(W), int(H)
    doc = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
           f'font-family="{FONT_FAMILY}"><rect width="{W}" height="{H}" fill="#FFFFFF"/>'
           + "\n".join(svg) + "</svg>")
    (HERE / f"{name}.svg").write_text(doc, encoding="utf-8")
    html = HERE / f"_{name}.html"
    html.write_text(f'<html><body style="margin:0">{doc}</body></html>', encoding="utf-8")
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                    f"--window-size={W},{H + 300}", f"--screenshot={HERE / (name + '.png')}", html.as_uri()],
                   check=True, capture_output=True)
    Image.open(HERE / f"{name}.png").crop((0, 0, W, H)).save(HERE / f"{name}.png")
    html.unlink()


# ---------------------------------------------------------------- Patient
draw("usecase-patient", "Patient",
     rows=[("Register", "A"),
           ("Login", "B"),
           ("Choose Language\n(English / Hindi / Gujarati)", "A"),
           ("View Today's Medicines", "B"),
           ("Mark Dose Taken", "A"),
           ("Receive Dose Reminder", "B"),
           ("View Care Plan", "A"),
           ("Report Symptom", "B"),          # row 7 -> include into column C
           ("View Check-ups", "A"),
           ("Logout", "B")],
     system_ucs={"eval": ("Evaluate Red-Flag\nRules", 7),
                 "raise": ("Raise Escalation", 9.4)},
     links=[("r7", "eval", "include"), ("raise", "eval", "extend")])

# ---------------------------------------------------------------- Clinician
draw("usecase-clinician", "Clinician",
     rows=[("Login", "A"),
           ("View Dashboard", "B"),          # row 1 -> include Predict
           ("Find Patient", "A"),
           ("Create Discharge Plan", "B"),   # row 3 -> include Generate
           ("View Patient Details", "A"),
           ("Manage Escalation Queue", "B"),  # row 5 <- extend Acknowledge / Resolve
           ("Mark Follow-up Done\n/ Close Plan", "A"),
           ("Receive Escalation Alert", "B"),
           ("Logout", "A")],
     system_ucs={"predict": ("Predict Follow-up\nNo-show Risk", 1),
                 "gen": ("Generate Follow-up\n& Dose Schedule", 3),
                 "ack": ("Acknowledge /\nResolve Escalation", 5),
                 "detect": ("Detect Missed\nCritical Dose", 7),
                 "raise": ("Raise Escalation", 9.2)},
     links=[("r1", "predict", "include"), ("r3", "gen", "include"), ("ack", "r5", "extend"),
            ("raise", "detect", "extend")],
     scheduler_on="detect")
