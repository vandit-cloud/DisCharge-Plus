"""UML activity diagrams with swimlanes (sign up / login first), hand-placed so no line crosses a box.

    python activity_draw.py   -> activity.png (deck), activity-patient.png, activity-clinician.png (+ .svg)

UML symbols: filled circle = start, ringed circle = end, rounded box = action, diamond = decision / merge,
thick bar = fork / join (parallel), [guard] on each decision branch. Lines are straight with right-angle bends.
Rendered with headless Chrome like er_chen.py. The script prints a layout check; keep it at 0.
"""
import subprocess
from pathlib import Path
from xml.sax.saxutils import escape

from PIL import Image, ImageFont

HERE = Path(__file__).resolve().parent
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
FS = 46                     # action text
LH = 54                     # line height
GS = 40                     # guard / question text
INK, TEAL, FILL = "#111111", "#0F4C5C", "#E3F0EF"
LINE = 7                    # flow line width: thick and near-black so it survives a projector
BORDER = 5                  # box / lane border width
TTF = ImageFont.truetype("C:/Windows/Fonts/times.ttf", FS)
D = 46                      # diamond half size


class Diagram:
    def __init__(self, name, lanes, W, H):
        self.name, self.lanes, self.W, self.H = name, lanes, W, H   # lanes: [(title, x0, x1)]
        self.nodes, self.svg, self.edges, self.labels = {}, [], [], []

    # ---- nodes ------------------------------------------------------------------------------
    def act(self, k, x, y, text):
        lines = text.split("\n")
        w = max(TTF.getlength(s) for s in lines) + 56
        h = len(lines) * LH + 34
        self.nodes[k] = ("act", x, y, w / 2, h / 2, lines)

    def dec(self, k, x, y, q=None, qpos="ne"):
        self.nodes[k] = ("dec", x, y, D, D, (q, qpos))

    def start(self, k, x, y):
        self.nodes[k] = ("start", x, y, 26, 26, None)

    def end(self, k, x, y):
        self.nodes[k] = ("end", x, y, 30, 30, None)

    def bar(self, k, x0, x1, y):
        self.nodes[k] = ("bar", (x0 + x1) / 2, y, (x1 - x0) / 2, 8, None)

    def port(self, k, p):
        kind, x, y, hw, hh, _ = self.nodes[k]
        return {"t": (x, y - hh), "b": (x, y + hh), "l": (x - hw, y), "r": (x + hw, y)}[p]

    # ---- edges: points are (x, y) or (node, port); a bare number after a point means "same x / same y"
    def edge(self, *pts, guard=None, gpos=None, own=(), arrow=True):
        out = []
        for p in pts:
            if isinstance(p, tuple) and isinstance(p[0], str):
                out.append(self.port(*p))
            elif isinstance(p, tuple):
                out.append(p)
        self.edges.append((out, {p[0] for p in pts if isinstance(p, tuple) and isinstance(p[0], str)} | set(own), arrow))
        if guard:
            (x0, y0), (x1, y1) = out[0], out[1]
            if gpos is None:
                gpos = "above" if y0 == y1 else "right"
            if gpos == "above":
                lx, ly, anc = x0 + (12 if x1 > x0 else -12), y0 - 26, "start" if x1 > x0 else "end"
            elif gpos == "below":
                lx, ly, anc = x0 + (12 if x1 > x0 else -12), y0 + 30, "start" if x1 > x0 else "end"
            elif gpos == "left":
                lx, ly, anc = x0 - 12, y0 + (34 if y1 > y0 else -34), "end"
            else:
                lx, ly, anc = x0 + 12, y0 + (34 if y1 > y0 else -34), "start"
            self.labels.append((lx, ly, guard, anc))

    # ---- output -----------------------------------------------------------------------------
    def text(self, x, y, s, size, anchor="middle", bold=False):
        self.svg.append(f'<text x="{x:.0f}" y="{y:.0f}" font-size="{size}" text-anchor="{anchor}" '
                        f'dominant-baseline="central" fill="{INK}"{" font-weight=\"bold\"" if bold else ""}>'
                        f'{escape(s)}</text>')

    def render(self):
        W, H = self.W, self.H
        # lanes
        top = 20
        x_first, x_last = self.lanes[0][1], self.lanes[-1][2]
        self.svg.append(f'<rect x="{x_first}" y="{top}" width="{x_last - x_first}" height="{H - top - 20}" '
                        f'fill="none" stroke="{TEAL}" stroke-width="{BORDER}"/>')
        self.svg.append(f'<line x1="{x_first}" y1="{top + 90}" x2="{x_last}" y2="{top + 90}" stroke="{TEAL}" '
                        f'stroke-width="{BORDER}"/>')
        for i, (title, x0, x1) in enumerate(self.lanes):
            if i:
                self.svg.append(f'<line x1="{x0}" y1="{top}" x2="{x0}" y2="{H - 20}" stroke="{TEAL}" '
                                f'stroke-width="{BORDER}"/>')
            self.text((x0 + x1) / 2, top + 46, title, 52, bold=True)
        # edges
        for pts, _, arrow in self.edges:
            d = " ".join(f"{x:.0f},{y:.0f}" for x, y in pts)
            mk = ' marker-end="url(#arr)"' if arrow else ""
            self.svg.append(f'<polyline points="{d}" fill="none" stroke="{INK}" stroke-width="{LINE}"{mk}/>')
        # nodes
        for k, (kind, x, y, hw, hh, extra) in self.nodes.items():
            if kind == "act":
                self.svg.append(f'<rect x="{x - hw:.0f}" y="{y - hh:.0f}" width="{2 * hw:.0f}" height="{2 * hh:.0f}" '
                                f'rx="22" fill="{FILL}" stroke="{TEAL}" stroke-width="{BORDER}"/>')
                n = len(extra)
                for j, s in enumerate(extra):
                    self.text(x, y + (j - (n - 1) / 2) * LH, s, FS)
            elif kind == "dec":
                self.svg.append(f'<polygon points="{x},{y - D} {x + D},{y} {x},{y + D} {x - D},{y}" '
                                f'fill="#FFFFFF" stroke="{TEAL}" stroke-width="{BORDER}"/>')
                q, qpos = extra
                if q:
                    dx = {"ne": D + 10, "nw": -D - 10, "e": D + 14, "w": -D - 14}[qpos]
                    dy = {"ne": -D, "nw": -D, "e": 0, "w": 0}[qpos]
                    self.text(x + dx, y + dy, q, GS, anchor="start" if dx > 0 else "end")
            elif kind == "start":
                self.svg.append(f'<circle cx="{x}" cy="{y}" r="26" fill="{INK}"/>')
            elif kind == "end":
                self.svg.append(f'<circle cx="{x}" cy="{y}" r="30" fill="#FFFFFF" stroke="{INK}" stroke-width="{BORDER}"/>'
                                f'<circle cx="{x}" cy="{y}" r="18" fill="{INK}"/>')
            elif kind == "bar":
                self.svg.append(f'<rect x="{x - hw}" y="{y - 8}" width="{2 * hw}" height="16" rx="4" fill="{INK}"/>')
        for lx, ly, s, anc in self.labels:
            self.text(lx, ly, s, GS, anchor=anc)

        # layout check: no edge segment may pass through a node it does not start or end at
        problems = []
        for pts, own, _ in self.edges:
            for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
                for k, (kind, x, y, hw, hh, _) in self.nodes.items():
                    if k in own:
                        continue
                    if kind == "bar" and any(abs(py_ - y) <= 12 and abs(px_ - x) <= hw
                                           for px_, py_ in ((x0, y0), (x1, y1))):
                        continue
                    for t in range(1, 50):
                        px, py = x0 + (x1 - x0) * t / 50, y0 + (y1 - y0) * t / 50
                        if abs(px - x) < hw + 6 and abs(py - y) < hh + 6:
                            problems.append(f"edge {pts[0]}->{pts[-1]} crosses {k}")
                            break
        ks = list(self.nodes.items())
        for i, (a, na) in enumerate(ks):
            for b, nb in ks[i + 1:]:
                if abs(na[1] - nb[1]) < na[3] + nb[3] + 10 and abs(na[2] - nb[2]) < na[4] + nb[4] + 10:
                    problems.append(f"overlap {a} x {b}")
        for k, (kind, x, y, hw, hh, _) in self.nodes.items():
            lane = [l for l in self.lanes if l[1] <= x <= l[2]]
            if kind != "bar" and lane and (x - hw < lane[0][1] + 10 or x + hw > lane[0][2] - 10):
                problems.append(f"{k} sticks out of lane {lane[0][0]}")
        print(f"{self.name}: {W} x {H}, {len(problems)} layout problems")
        for p in sorted(set(problems)):
            print("   ", p)

        doc = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
               f'font-family="\'Times New Roman\', Times, serif"><defs><marker id="arr" viewBox="0 0 20 20" '
               f'refX="19" refY="10" markerWidth="4.2" markerHeight="4.2" orient="auto"><path d="M0,1 L20,10 L0,19 z" '
               f'fill="{INK}"/></marker></defs><rect width="{W}" height="{H}" fill="#FFFFFF"/>'
               + "\n".join(self.svg) + "</svg>")
        (HERE / f"{self.name}.svg").write_text(doc, encoding="utf-8")
        html = HERE / f"_{self.name}.html"
        html.write_text(f'<html><body style="margin:0">{doc}</body></html>', encoding="utf-8")
        subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                        f"--window-size={W},{H + 300}", f"--screenshot={HERE / (self.name + '.png')}",
                        html.as_uri()], check=True, capture_output=True)
        Image.open(HERE / f"{self.name}.png").crop((0, 0, W, H)).save(HERE / f"{self.name}.png")
        html.unlink()


def login_block(g, actor_x, sys_x, signup_x, actor_signup=True):
    """Shared start: Open app -> Has an account? -> [Yes] login loop / [No] sign up."""
    g.start("s", actor_x, 170)
    g.act("open", actor_x, 290, "Open DisCharge+")
    g.dec("hasacc", actor_x, 430, "Has an account?", "nw")
    g.act("enter", actor_x, 600, "Enter mobile number\nand password")
    g.act("check", sys_x, 600, "Check credentials")
    g.dec("valid", sys_x, 750, "Valid?", "e")
    g.edge(("s", "b"), ("open", "t"))
    g.edge(("open", "b"), ("hasacc", "t"))
    g.edge(("hasacc", "b"), ("enter", "t"), guard="[Yes]", gpos="left")
    g.edge(("enter", "r"), ("check", "l"))
    g.edge(("check", "b"), ("valid", "t"))
    g.edge(("valid", "l"), (actor_x + 60, 750), (actor_x + 60, g.port("enter", "b")[1]),
           guard="[No] show error", gpos="below", own=("enter",))


# ======================================================================================== deck
g = Diagram("activity", [("Patient", 0, 1250), ("System", 1250, 2120), ("Clinician", 2120, 2760)], 2780, 2270)
login_block(g, 330, 1685, 880)
g.act("signup", 880, 430, "Sign up: name, mobile,\npassword, language")
g.act("create", 1685, 430, "Create account\nand log in")
g.dec("m1", 1685, 890)
g.act("home", 880, 890, "Open Home")
g.act("report", 880, 1040, "Report symptom\nand severity")
g.act("eval", 1685, 1040, "Save SymptomLog and\nevaluate red-flag rules")
g.dec("flag", 1685, 1200, "Red flag found?", "e")
g.act("self", 880, 1200, "See self-care advice")
g.act("esc", 1685, 1395, "Create escalation\n(teleconsult / urgent\n/ emergency)")
g.bar("fork", 700, 2560, 1530)
g.act("alert", 880, 1660, "See \"Clinician alerted\"\nand urgent advice")
g.act("ack", 2440, 1660, "Acknowledge\nescalation")
g.act("resolve", 2440, 1830, "Resolve with\nnotes")
g.bar("join", 700, 2560, 1960)
g.dec("m2", 880, 2060)
g.act("logout", 880, 2160, "Logout")
g.end("e", 420, 2160)
g.edge(("hasacc", "r"), ("signup", "l"), guard="[No]")
g.edge(("signup", "r"), ("create", "l"))
g.edge(("create", "r"), (2010, 430), (2010, 890), ("m1", "r"))
g.edge(("valid", "b"), ("m1", "t"), guard="[Yes]")
g.edge(("m1", "l"), ("home", "r"))
g.edge(("home", "b"), ("report", "t"))
g.edge(("report", "r"), ("eval", "l"))
g.edge(("eval", "b"), ("flag", "t"))
g.edge(("flag", "l"), ("self", "r"), guard="[No]")
g.edge(("flag", "b"), ("esc", "t"), guard="[Yes]")
g.edge(("esc", "b"), (1685, 1522))
g.edge((880, 1538), ("alert", "t"))
g.edge((2440, 1538), ("ack", "t"))
g.edge(("ack", "b"), ("resolve", "t"))
g.edge(("alert", "b"), (880, 1952))
g.edge(("resolve", "b"), (2440, 1952))
g.edge((880, 1968), ("m2", "t"))
g.edge(("self", "l"), (200, 1200), (200, 2060), ("m2", "l"))
g.edge(("m2", "b"), ("logout", "t"))
g.edge(("logout", "l"), ("e", "r"))
g.render()

# ======================================================================================== patient
SX, SX2, BUS = 2150, 2500, 2770
g = Diagram("activity-patient", [("Patient", 0, 1700), ("System", 1700, 2820)], 2840, 2730)
login_block(g, 330, SX, 880)
g.act("signup", 880, 430, "Sign up: name, mobile,\npassword, language")
g.act("create", SX, 430, "Create account\nand log in")
g.dec("m1", SX, 890)
g.act("load", SX, 1020, "Load today's\nmedicines")
g.dec("m3", 800, 1020)
g.act("home", 800, 1140, "View Home")
g.dec("action", 800, 1280, "Action?", "ne")
cols = {"plan": 250, "dose": 650, "lang": 1060, "sym": 1470}
g.act("plan", cols["plan"], 1430, "View care plan\n& check-ups")
g.act("dose", cols["dose"], 1430, "Mark dose\ntaken")
g.act("lang", cols["lang"], 1430, "Change\nlanguage")
g.act("sym", cols["sym"], 1430, "Report symptom\nand severity")
g.act("eval", SX, 1430, "Evaluate red-flag\nrules")
g.dec("flag", SX, 1590, "Red flag found?", "nw")
g.act("esc", SX2 + 40, 1590, "Create escalation,\nalert clinician")
g.act("self", SX, 1760, "Show self-care\nadvice")
g.act("pref", SX, 1910, "Save language")
g.act("adh", SX, 2050, "Save adherence\nrecord")
g.act("loadplan", SX, 2210, "Load care plan\nand check-ups")
g.dec("m4", SX, 2350)
g.dec("again", SX, 2480, "Another action?", "e")
g.act("logout", 800, 2610, "Logout")
g.end("e", 330, 2610)
g.edge(("hasacc", "r"), ("signup", "l"), guard="[No]")
g.edge(("signup", "r"), ("create", "l"))
g.edge(("create", "r"), (2450, 430), (2450, 890), ("m1", "r"))
g.edge(("valid", "b"), ("m1", "t"), guard="[Yes]")
g.edge(("m1", "b"), ("load", "t"))
g.edge(("load", "l"), ("m3", "r"))
g.edge(("m3", "b"), ("home", "t"))
g.edge(("home", "b"), ("action", "t"))
g.edge(("action", "l"), (cols["plan"], 1280), ("plan", "t"))
g.labels.append((cols["plan"] - 12, 1316, "[Plan]", "end"))
g.edge(("action", "l"), (cols["dose"], 1280), ("dose", "t"))
g.labels.append((cols["dose"] - 12, 1316, "[Dose]", "end"))
g.edge(("action", "r"), (cols["sym"], 1280), ("sym", "t"))
g.labels.append((cols["sym"] + 12, 1316, "[Symptom]", "start"))
g.edge(("action", "r"), (cols["lang"], 1280), ("lang", "t"))
g.labels.append((cols["lang"] + 12, 1316, "[Language]", "start"))
g.edge(("sym", "r"), ("eval", "l"))
g.edge(("eval", "b"), ("flag", "t"))
g.edge(("flag", "r"), ("esc", "l"), guard="[Yes]")
g.edge(("flag", "b"), ("self", "t"), guard="[No]")
g.edge(("lang", "b"), (cols["lang"], 1910), ("pref", "l"))
g.edge(("dose", "b"), (cols["dose"], 2050), ("adh", "l"))
g.edge(("plan", "b"), (cols["plan"], 2210), ("loadplan", "l"))
for k in ("esc", "self", "pref", "adh", "loadplan"):      # each branch runs into the bus line on the right
    g.edge((k, "r"), (BUS, g.port(k, "r")[1]), arrow=False)
g.edge((BUS, g.port("esc", "r")[1]), (BUS, 2350), ("m4", "r"), own=("esc",))   # bus line down to the merge
g.edge(("m4", "b"), ("again", "t"))
g.edge(("again", "l"), (60, 2480), (60, 1020), ("m3", "l"), guard="[Yes]")
g.edge(("again", "b"), (SX, 2610), ("logout", "r"), guard="[No]")
g.edge(("logout", "l"), ("e", "r"))
g.render()

# ======================================================================================== clinician
g = Diagram("activity-clinician", [("Clinician", 0, 1700), ("System", 1700, 2820)], 2840, 2620)
login_block(g, 330, SX, 880)
g.act("admin", 880, 430, "Ask the hospital admin\nfor an account")
g.end("e0", 1250, 430)
g.act("dash", SX, 950, "Load dashboard (risk,\ntrend, no-show list)")
g.dec("m3", 800, 950)
g.act("view", 800, 1050, "View dashboard")
g.dec("action", 800, 1180, "Action?", "ne")
cols = {"call": 250, "fu": 650, "esc": 1060, "plan": 1470}
g.act("call", cols["call"], 1370, "Phone patients\nwith high\nno-show risk")
g.act("fu", cols["fu"], 1370, "Mark follow-up\ndone or\nclose plan")
g.act("esc", cols["esc"], 1370, "Acknowledge\nand resolve\nescalation")
g.act("find", cols["plan"], 1370, "Find patient\nby mobile /\nABHA ID")
g.act("search", SX, 1370, "Search patient")
g.dec("found", SX, 1510, "Patient found?", "nw")
g.act("nf", SX2, 1640, "Show \"not\nregistered\"")
g.act("create", cols["plan"], 1670, "Create\ndischarge plan")
g.act("gen", SX, 1810, "Generate follow-ups\nand dose schedule")
g.act("upesc", SX, 1970, "Update escalation\nstatus")
g.act("upplan", SX, 2130, "Update plan\nstatus")
g.dec("m4", SX, 2260)
g.dec("again", SX, 2380, "Another action?", "e")
g.act("logout", 800, 2510, "Logout")
g.end("e", 330, 2510)
g.edge(("hasacc", "r"), ("admin", "l"), guard="[No]")
g.edge(("admin", "r"), ("e0", "l"))
g.edge(("valid", "b"), ("dash", "t"), guard="[Yes]")
g.edge(("dash", "l"), ("m3", "r"))
g.edge(("m3", "b"), ("view", "t"))
g.edge(("view", "b"), ("action", "t"))
g.edge(("action", "l"), (cols["call"], 1180), ("call", "t"))
g.labels.append((cols["call"] - 12, 1226, "[No-show]", "end"))
g.edge(("action", "l"), (cols["fu"], 1180), ("fu", "t"))
g.labels.append((cols["fu"] - 12, 1226, "[Follow-up]", "end"))
g.edge(("action", "r"), (cols["plan"], 1180), ("find", "t"))
g.labels.append((cols["plan"] + 12, 1226, "[New plan]", "start"))
g.edge(("action", "r"), (cols["esc"], 1180), ("esc", "t"))
g.labels.append((cols["esc"] + 12, 1226, "[Escalation]", "start"))
g.edge(("find", "r"), ("search", "l"))
g.edge(("search", "b"), ("found", "t"))
g.edge(("found", "r"), (SX2, 1510), ("nf", "t"), guard="[No]")
g.edge(("found", "b"), (SX, 1590), (cols["plan"], 1590), ("create", "t"), guard="[Yes]", gpos="right")
g.edge(("create", "b"), (cols["plan"], 1810), ("gen", "l"))
g.edge(("esc", "b"), (cols["esc"], 1970), ("upesc", "l"))
g.edge(("fu", "b"), (cols["fu"], 2130), ("upplan", "l"))
g.edge(("call", "b"), (cols["call"], 2260), ("m4", "l"))
for k in ("nf", "gen", "upesc", "upplan"):               # each branch runs into the bus line on the right
    g.edge((k, "r"), (BUS, g.port(k, "r")[1]), arrow=False)
g.edge((BUS, g.port("nf", "r")[1]), (BUS, 2260), ("m4", "r"), own=("nf",))     # bus line down to the merge
g.edge(("m4", "b"), ("again", "t"))
g.edge(("again", "l"), (60, 2380), (60, 950), ("m3", "l"), guard="[Yes]")
g.edge(("again", "b"), (SX, 2510), ("logout", "r"), guard="[No]")
g.edge(("logout", "l"), ("e", "r"))
g.render()
