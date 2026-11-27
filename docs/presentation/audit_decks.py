"""
Checks both decks against the rules in BCA_Sem_5_Project_Presentation_Format_and_Instructions FINAL.pdf.

    python audit_decks.py [main.pptx] [support.pptx]

1. Slide order of the main deck (the FINAL PDF's 15 sections; section 10 = several screenshot slides)
2. Fonts: only 1-2 families; sizes against the PDF's font table
3. Consistency: Data Dictionary <-> ER <-> Class <-> Sequence use the same names
"""
import re
import sys
from collections import Counter
from pathlib import Path

from pptx import Presentation
from pptx.util import Pt

HERE = Path(__file__).resolve().parent
DIAG = HERE.parent / "diagrams"
sys.path.insert(0, str(HERE))
from build_decks import DD, LINE, SLACK, line_count  # noqa: E402  single source of truth

# FINAL PDF order. Data Dictionary (one table per entity) and section 10 (one slide per screen) run over several
# slides, so consecutive slides of those two sections count once.
PDF_SHOTS = "User Interface Design / Screenshots"
RUNS = {"Data Dictionary", PDF_SHOTS}
PDF_ORDER = ["Project Profile", "System Analysis", "Data Dictionary", "Use Case Diagram", "Use Case Diagram",
             "Class Diagram", "Sequence Diagram", "Sequence Diagram", "Activity Diagram", "ER Diagram", PDF_SHOTS,
             "Limitations of the Project", "Future Scope / Further Work", "Conclusion", "References / Bibliography",
             "THANK YOU"]
SHOT_TITLE = re.compile(r"^(Clinician|Patient) Side:")
MIN_SCREENS = 5  # PDF: "a minimum of 5-7 important screens"


def section_of(title):
    if SHOT_TITLE.match(title):
        return PDF_SHOTS
    return next((s for s in PDF_ORDER if s.lower() in title.lower()), title or "(no title)")


MIN_PT = {"title": 28, "table": 16, "body": 18, "reference": 14}
problems = []


def runs_of(slide):
    for sh in slide.shapes:
        frames = []
        if sh.has_text_frame:
            frames.append(("text", sh.text_frame))
        if getattr(sh, "has_table", False) and sh.has_table:
            frames += [("table", c.text_frame) for row in sh.table.rows for c in row.cells]
        for kind, tf in frames:
            for p in tf.paragraphs:
                for r in p.runs:
                    if r.text.strip():
                        yield kind, r


def shot_titles(prs):
    for slide in prs.slides:
        t = "".join(r.text for k, r in runs_of(slide) if r.font.size and r.font.size >= Pt(28)).strip()
        if SHOT_TITLE.match(t):
            yield t


def check_wrap_slack(name, i, slide):
    """A line that only just fits rewraps when another device draws Arial a little wider: the row grows, a word
    drops onto its own line, and the slide looks deformed. Every paragraph must keep its line count at SLACK."""
    from pptx.oxml.ns import qn
    EMU = 914400

    def frames():
        for sh in slide.shapes:
            if sh.has_text_frame and sh.text_frame.word_wrap:
                tf = sh.text_frame
                yield (sh.width - tf.margin_left - tf.margin_right) / EMU, tf
            if getattr(sh, "has_table", False) and sh.has_table:
                cols = [c.width for c in sh.table.columns]
                for row in sh.table.rows:
                    for c, cell in enumerate(row.cells):
                        yield (cols[c] - cell.margin_left - cell.margin_right) / EMU, cell.text_frame

    for width, tf in frames():
        for p in tf.paragraphs:
            runs = [(r.text, {"size": r.font.size.pt if r.font.size else 18, "bold": bool(r.font.bold)})
                    for r in p.runs if r.text]
            if not runs:
                continue
            pPr = p._p.find(qn("a:pPr"))
            indent = int(pPr.get("marL", 0)) / EMU if pPr is not None else 0
            w = width - indent
            if line_count(runs, w * SLACK, 18) != line_count(runs, w, 18):
                text = "".join(t for t, _ in runs)
                problems.append(f"{name} slide {i}: line fills > {SLACK:.0%} of its box, rewraps on a wider "
                                f"font: '{text[:60]}'")


def check_row_heights(name, i, slide):
    """Phone viewers and previews draw a table row at the height stored in the file and do not grow it, so a
    row stored shorter than its text makes the lines overprint the next row. Stored height must be enough."""
    from pptx.oxml.ns import qn
    EMU = 914400
    for sh in slide.shapes:
        if not (getattr(sh, "has_table", False) and sh.has_table):
            continue
        cols = [c.width for c in sh.table.columns]
        for r, row in enumerate(sh.table.rows):
            need = 0.0
            for c, cell in enumerate(row.cells):
                h = cell.margin_top / EMU + cell.margin_bottom / EMU
                for p in cell.text_frame.paragraphs:
                    runs = [(t.text, {"size": t.font.size.pt if t.font.size else 18, "bold": bool(t.font.bold)})
                            for t in p.runs if t.text]
                    if not runs:
                        continue
                    pPr = p._p.find(qn("a:pPr"))
                    indent = int(pPr.get("marL", 0)) / EMU if pPr is not None else 0
                    w = (cols[c] - cell.margin_left - cell.margin_right) / EMU - indent
                    size = max(o["size"] for _, o in runs)
                    h += line_count(runs, w, 18) * LINE * size / 72
                need = max(need, h)
            if row.height / EMU + 0.01 < need:
                problems.append(f"{name} slide {i}: table row {r + 1} stored {row.height / EMU:.2f} in, text needs "
                                f"{need:.2f} in (overprints on phones)")


def audit_deck(path, check_order):
    prs = Presentation(str(path))
    print(f"\n=== {path.name}: {len(prs.slides)} slides")
    fonts = Counter()
    sections = []
    for i, slide in enumerate(prs.slides, 1):
        title = "".join(r.text for k, r in runs_of(slide) if r.font.size and r.font.size >= Pt(28)).strip()
        print(f"  {i:>2}. {title or '(no title)'}")
        if i > 1:
            sections.append(section_of(title))
            check_wrap_slack(path.name, i, slide)
            check_row_heights(path.name, i, slide)
        if i == 1:
            continue  # college template: its fonts and sizes are the college's own
        for kind, r in runs_of(slide):
            size = r.font.size.pt if r.font.size else None
            fonts[r.font.name] += 1
            if size is None:
                continue
            is_ref = size < 16 and kind == "text"
            limit = MIN_PT["table"] if kind == "table" else (MIN_PT["reference"] if is_ref else 16)
            if size < limit:
                problems.append(f"{path.name} slide {i}: {size:g} pt {kind} text '{r.text[:40]}'")
    if check_order:
        collapsed = [sec for j, sec in enumerate(sections) if not (sec in RUNS and j and sections[j - 1] == sec)]
        if collapsed != PDF_ORDER:
            problems.append(f"{path.name}: section order {collapsed} != FINAL PDF {PDF_ORDER}")
        screens = sections.count(PDF_SHOTS)
        sides = [SHOT_TITLE.match(t).group(1) for t in shot_titles(prs)]
        print(f"  screenshot slides: {screens} ({sides.count('Clinician')} clinician, then {sides.count('Patient')} patient)")
        if screens < MIN_SCREENS:
            problems.append(f"{path.name}: {screens} screenshot slides, the PDF asks for at least {MIN_SCREENS}")
        if sides != sorted(sides):           # "Clinician" < "Patient": every clinician slide must come first
            problems.append(f"{path.name}: clinician screenshots must all come before the patient ones")
    print("  fonts on content slides:", dict(fonts))
    if len(fonts) > 1:
        problems.append(f"{path.name}: {len(fonts)} fonts on content slides {list(fonts)}")


def puml_names(fname, pattern):
    return set(re.findall(pattern, (DIAG / fname).read_text(encoding="utf-8"), re.M))


def audit_consistency():
    print("\n=== Consistency")
    dd_fields = {t: {f[0] for f in fs} for t, fs in DD.items()}
    er = (DIAG / "er.puml").read_text(encoding="utf-8")
    blocks = dict(re.findall(r'entity "([A-Z_]+)[^"]*" as \w+ \{(.*?)\n\}', er, re.S))
    er_map = {"USER": "User", "PATIENT": "Patient", "DISCHARGE_PLAN": "DischargePlan", "MEDICATION": "Medication",
              "PRESCRIPTION": "Prescription", "FOLLOW_UP": "FollowUp", "ADHERENCE_RECORD": "AdherenceRecord",
              "SYMPTOM_LOG": "SymptomLog", "ESCALATION": "Escalation"}
    for er_name, body in blocks.items():
        t = er_map[er_name]
        names = set(re.findall(r"^\s*(?:<[bi]>)?(\w+)", body, re.M)) - {"b", "i"}
        if names != dd_fields[t]:
            problems.append(f"ER {er_name} vs DD {t}: only in ER {names - dd_fields[t]}, only in DD {dd_fields[t] - names}")
    print(f"  ER entities checked: {len(blocks)} / DD tables: {len(DD)}")

    cl = (DIAG / "class.puml").read_text(encoding="utf-8")
    classes = dict(re.findall(r"^class (\w+)(?: <<\w+>>)? \{(.*?)^\}", cl, re.S | re.M))
    for t, fs in DD.items():
        attrs = set(re.findall(r"^\s*- (\w+) :", classes.get(t, ""), re.M))
        non_fk = {f[0] for f in fs if not f[3].startswith("FK")}
        if attrs != non_fk:
            problems.append(f"Class {t} vs DD (FKs excluded): only in class {attrs - non_fk}, only in DD {non_fk - attrs}")
    methods = {m for body in classes.values() for m in re.findall(r"^\s*\+ (\w+)\(", body, re.M)}
    print(f"  classes: {sorted(classes)}")

    seq = (DIAG / "sequence.puml").read_text(encoding="utf-8")
    participants = re.findall(r'participant "(?::)?([^"]+)"', seq)
    for p in participants:
        p = p.split("\\n")[0].strip()
        if p not in classes and p not in ("DisCharge+",):
            problems.append(f"Sequence participant '{p}' is not a class")
    calls = re.findall(r"-> (?:Log|RE|Esc) : (\w+)\(", seq)
    for c in calls:
        if c not in methods:
            problems.append(f"Sequence message {c}() is not a method in the class diagram")
    print(f"  sequence participants: {participants}; method calls checked: {calls}")

    words = {"doctor": 0}
    for f in ["sequence.puml", "activity_draw.py", "usecase_draw.py"]:
        words["doctor"] += len(re.findall(r"\bdoctor\b", (DIAG / f).read_text(encoding="utf-8"), re.I))
    if words["doctor"]:
        problems.append(f"Terminology: 'Doctor' used {words['doctor']}x in diagrams; slides say 'Clinician'")


if __name__ == "__main__":
    main = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "DisCharge+_Phase1_Review.pptx"
    sup = Path(sys.argv[2]) if len(sys.argv) > 2 else HERE / "DisCharge+_Architecture_and_DD.pptx"
    audit_deck(main, check_order=True)
    audit_deck(sup, check_order=False)
    audit_consistency()
    print("\n=== Problems:", len(problems))
    for p in problems:
        print("  -", p)
