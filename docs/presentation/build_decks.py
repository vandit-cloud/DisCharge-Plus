"""
Builds the Phase-1 review decks for DisCharge+ from the college's AIT title-slide template.

    python build_decks.py

Outputs (next to this file):
    DisCharge+_Phase1_Review.pptx        the 15 sections of the FINAL college PDF (section 10 = one slide per screen)
    DisCharge+_Architecture_and_DD.pptx  separate: architecture diagram + full data dictionary
    ../08-phase1-data-dictionary.md       the same data dictionary as markdown (source of truth for slides 4 / DD)

Diagrams come from ../diagrams/*.png (rendered from the .puml files with PlantUML).
"""
import copy
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt, Emu
from PIL import Image

HERE = Path(__file__).resolve().parent
DOCS = HERE.parent
TEMPLATE = DOCS / "Minor Project PPT Format.pptx"
DIAGRAMS = DOCS / "diagrams"
SHOTS = DOCS / "documentation" / "screenshots"   # same screenshots as the project report

TITLE = "DisCharge+"
SUBTITLE = "Post-Discharge Continuity-of-Care Platform for Rural Patients"
STUDENTS = [("Vandit Doshi", "243030601029"), ("Smit Gajera", "243030601031")]
GUIDE = "Prof. Meeta Ahuja"

# Arial: installed on every Windows / Mac PC and replaced by a same-width font (Liberation Sans, Arimo) on
# Linux, LibreOffice and Google Slides, so the layout does not move from device to device. Calibri is not on
# those machines, which is why the text used to change. With Times New Roman (title slide, diagrams) = 2 fonts.
FONT = "Arial"
TEAL = RGBColor(0x0F, 0x4C, 0x5C)
TEAL_LIGHT = RGBColor(0xE3, 0xF0, 0xEF)
CORAL = RGBColor(0xC8, 0x55, 0x3D)
INK = RGBColor(0x1F, 0x2A, 0x30)
MUTED = RGBColor(0x5B, 0x6B, 0x72)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
RULE = RGBColor(0xC9, 0xD6, 0xD8)

SLIDE_W, SLIDE_H = 13.333, 7.5
MARGIN = 0.5

# ---------------------------------------------------------------------------
# Data dictionary: the ONE list that slide 4, the supporting deck and the markdown
# all read from. The ER (er.puml) and class (class.puml) diagrams use these names.
# (field, type, size, key, description)
# ---------------------------------------------------------------------------
DD = {
    "User": [
        ("userId", "ObjectId", "12", "PK", "Unique ID of the user"),
        ("fullName", "String", "100", "—", "Full name"),
        ("phone", "String", "13", "Unique", "Login mobile number (+91…)"),
        ("passwordHash", "String", "60", "—", "bcrypt hash, never plain text"),
        ("role", "Enum", "10", "—", "patient / clinician"),
        ("preferredLanguage", "Enum", "2", "—", "en / hi / gu"),
        ("isActive", "Boolean", "1", "—", "Account active flag"),
    ],
    "Patient": [
        ("patientId", "ObjectId", "12", "PK", "Unique ID of the patient"),
        ("userId", "ObjectId", "12", "FK → User", "Login account of the patient"),
        ("abhaId", "String", "14", "Unique", "14-digit ABHA health ID (optional)"),
        ("dateOfBirth", "Date", "8", "—", "Date of birth"),
        ("gender", "Enum", "6", "—", "male / female / other"),
        ("district", "String", "60", "—", "Home district"),
    ],
    "DischargePlan": [
        ("planId", "ObjectId", "12", "PK", "Unique ID of the plan"),
        ("patientId", "ObjectId", "12", "FK → Patient", "Patient being discharged"),
        ("clinicianId", "ObjectId", "12", "FK → User", "Doctor who created the plan"),
        ("admissionDate", "Date", "8", "—", "Date of admission"),
        ("dischargeDate", "Date", "8", "—", "Start date for all schedules"),
        ("primaryDiagnosis", "String", "200", "—", "Main diagnosis"),
        ("redFlags", "Array[String]", "20 items", "—", "Danger signs for this condition"),
        ("followUpProtocol", "Enum", "15", "—", "cardiac / diabetes / ckd / post_surgical / general"),
        ("status", "Enum", "20", "—", "active / completed / readmitted / lost_to_followup"),
    ],
    "Medication": [
        ("medicationId", "ObjectId", "12", "PK", "Unique ID of the medicine"),
        ("genericName", "String", "120", "Unique", "Generic name, e.g. metformin"),
        ("form", "Enum", "10", "—", "tablet / capsule / syrup / injection"),
        ("strength", "String", "30", "—", "Strength per unit, e.g. 500 mg"),
    ],
    "Prescription": [
        ("prescriptionId", "ObjectId", "12", "PK", "Unique ID of the prescription line"),
        ("planId", "ObjectId", "12", "FK → DischargePlan", "Plan this line belongs to"),
        ("medicationId", "ObjectId", "12", "FK → Medication", "Medicine prescribed"),
        ("dosage", "String", "40", "—", "Amount per dose, e.g. 1 tablet"),
        ("frequency", "Enum", "3", "—", "OD / BD / TDS / QID"),
        ("timingSlots", "Array[Enum]", "4 items", "—", "morning / afternoon / evening / night"),
        ("durationDays", "Number", "3", "—", "Number of days to take it"),
        ("isCritical", "Boolean", "1", "—", "Missed dose raises an escalation"),
    ],
    "FollowUp": [
        ("followUpId", "ObjectId", "12", "PK", "Unique ID of the follow-up"),
        ("planId", "ObjectId", "12", "FK → DischargePlan", "Plan that generated it"),
        ("scheduledDate", "Date", "8", "—", "Due date"),
        ("type", "Enum", "15", "—", "in_person / teleconsult / lab_test / phone_check"),
        ("description", "String", "300", "—", "e.g. Serum creatinine test"),
        ("status", "Enum", "12", "—", "scheduled / completed / missed"),
        ("completedDate", "Date", "8", "—", "Actual completion date"),
    ],
    "AdherenceRecord": [
        ("adherenceId", "ObjectId", "12", "PK", "Unique ID of one scheduled dose"),
        ("prescriptionId", "ObjectId", "12", "FK → Prescription", "Prescription line of the dose"),
        ("scheduledAt", "Date", "8", "—", "Date and time the dose is due"),
        ("status", "Enum", "8", "—", "pending / taken / missed"),
        ("recordedAt", "Date", "8", "—", "When the patient marked it"),
    ],
    "SymptomLog": [
        ("symptomLogId", "ObjectId", "12", "PK", "Unique ID of the report"),
        ("patientId", "ObjectId", "12", "FK → Patient", "Patient who reported"),
        ("reportedAt", "Date", "8", "—", "Date and time of report"),
        ("symptoms", "Array[String]", "10 items", "—", "Symptom codes selected"),
        ("severity", "Number", "1", "—", "Overall severity 1–5"),
        ("triageTier", "Enum", "12", "—", "self_care / teleconsult / urgent / emergency"),
        ("triggeredRules", "Array[String]", "10 items", "—", "IDs of red-flag rules that matched"),
    ],
    "Escalation": [
        ("escalationId", "ObjectId", "12", "PK", "Unique ID of the escalation"),
        ("patientId", "ObjectId", "12", "FK → Patient", "Patient concerned"),
        ("symptomLogId", "ObjectId", "12", "FK → SymptomLog", "Source report (null if missed dose)"),
        ("adherenceId", "ObjectId", "12", "FK → AdherenceRecord", "Missed dose (null if symptom)"),
        ("assignedClinicianId", "ObjectId", "12", "FK → User", "Clinician handling it"),
        ("source", "Enum", "20", "—", "symptom_log / missed_critical_dose"),
        ("tier", "Enum", "12", "—", "teleconsult / urgent / emergency"),
        ("triggeredRules", "Array[String]", "10 items", "—", "Why it was raised"),
        ("status", "Enum", "12", "—", "open / acknowledged / resolved"),
        ("createdAt", "Date", "8", "—", "When it was raised"),
        ("acknowledgedAt", "Date", "8", "—", "When a clinician acknowledged it"),
        ("resolvedAt", "Date", "8", "—", "When it was closed"),
        ("notes", "String", "1000", "—", "Action taken by the clinician"),
    ],
}


# The same 9 tables as the report shows them (chapter 3.3) and the deck's Data Dictionary slides show them:
# (table, purpose, [(field, data type, constraint, description)]). Field names must match DD (checked below).
DATA_DICTIONARY = [
    ("User", "Login account of a patient or a clinician", [
        ("userId", "ObjectId", "Primary Key", "Unique id of the user"),
        ("fullName", "String(100)", "Not Null", "Full name of the user"),
        ("phone", "String(13)", "Unique, Not Null", "Login mobile number (+91 and 10 digits)"),
        ("passwordHash", "String(60)", "Not Null", "bcrypt hash of the password, never plain text"),
        ("role", "Enum", "Not Null", "patient / clinician"),
        ("preferredLanguage", "Enum", "Not Null", "en / hi / gu (default en)"),
        ("isActive", "Boolean", "Not Null", "Account active flag"),
    ]),
    ("Patient", "Profile of a patient (one per patient user)", [
        ("patientId", "ObjectId", "Primary Key", "Unique id of the patient"),
        ("userId", "ObjectId", "Foreign Key, Unique", "Reference to User (login account)"),
        ("abhaId", "String(14)", "Unique, Null", "14-digit ABHA health id (optional)"),
        ("dateOfBirth", "Date", "Not Null", "Date of birth (age is calculated from it)"),
        ("gender", "Enum", "Not Null", "male / female / other"),
        ("district", "String(60)", "Not Null", "Home district (used for travel distance)"),
    ]),
    ("DischargePlan", "Care plan written by the clinician at discharge", [
        ("planId", "ObjectId", "Primary Key", "Unique id of the plan"),
        ("patientId", "ObjectId", "Foreign Key", "Reference to Patient being discharged"),
        ("clinicianId", "ObjectId", "Foreign Key", "Reference to User (doctor who wrote the plan)"),
        ("admissionDate", "Date", "Not Null", "Date of admission"),
        ("dischargeDate", "Date", "Not Null", "Start date of every schedule"),
        ("primaryDiagnosis", "String(200)", "Not Null", "Main diagnosis"),
        ("redFlags", "Array[Enum]", "Not Null (1-20)", "Danger signs for this condition"),
        ("followUpProtocol", "Enum", "Not Null", "cardiac / diabetes / ckd / post_surgical / general"),
        ("status", "Enum", "Not Null", "active / completed / readmitted / lost_to_followup"),
    ]),
    ("Medication", "Medicine master list", [
        ("medicationId", "ObjectId", "Primary Key", "Unique id of the medicine"),
        ("genericName", "String(120)", "Unique, Not Null", "Generic name, e.g. metformin"),
        ("form", "Enum", "Not Null", "tablet / capsule / syrup / injection"),
        ("strength", "String(30)", "Not Null", "Strength per unit, e.g. 500 mg"),
    ]),
    ("Prescription", "One medicine line of a plan (links DischargePlan and Medication)", [
        ("prescriptionId", "ObjectId", "Primary Key", "Unique id of the prescription line"),
        ("planId", "ObjectId", "Foreign Key", "Reference to DischargePlan"),
        ("medicationId", "ObjectId", "Foreign Key", "Reference to Medication"),
        ("dosage", "String(40)", "Not Null", "Amount per dose, e.g. 1 tablet"),
        ("frequency", "Enum", "Not Null", "OD / BD / TDS / QID (1-4 doses a day)"),
        ("timingSlots", "Array[Enum]", "Not Null", "morning / afternoon / evening / night"),
        ("durationDays", "Number(3)", "Not Null (1-365)", "Number of days to take it"),
        ("isCritical", "Boolean", "Not Null", "A missed dose raises an escalation"),
    ]),
    ("FollowUp", "Follow-up visit, test or call generated from the protocol", [
        ("followUpId", "ObjectId", "Primary Key", "Unique id of the follow-up"),
        ("planId", "ObjectId", "Foreign Key", "Reference to DischargePlan"),
        ("scheduledDate", "Date", "Not Null", "Due date"),
        ("type", "Enum", "Not Null", "in_person / teleconsult / lab_test / phone_check"),
        ("description", "String(300)", "Not Null", "e.g. Serum creatinine test"),
        ("status", "Enum", "Not Null", "scheduled / completed / missed"),
        ("completedDate", "Date", "Null", "Actual completion date"),
    ]),
    ("AdherenceRecord", "One scheduled dose of a prescription", [
        ("adherenceId", "ObjectId", "Primary Key", "Unique id of the dose"),
        ("prescriptionId", "ObjectId", "Foreign Key", "Reference to Prescription"),
        ("scheduledAt", "Date", "Not Null", "Date and time the dose is due"),
        ("status", "Enum", "Not Null", "pending / taken / missed"),
        ("recordedAt", "Date", "Null", "When the patient marked it taken"),
    ]),
    ("SymptomLog", "Symptom report sent by the patient", [
        ("symptomLogId", "ObjectId", "Primary Key", "Unique id of the report"),
        ("patientId", "ObjectId", "Foreign Key", "Reference to Patient"),
        ("reportedAt", "Date", "Not Null", "Date and time of the report"),
        ("symptoms", "Array[Enum]", "Not Null (1-10)", "Symptom codes selected"),
        ("severity", "Number(1)", "Not Null (1-5)", "Overall severity"),
        ("triageTier", "Enum", "Not Null", "self_care / teleconsult / urgent / emergency"),
        ("triggeredRules", "Array[String]", "Null", "Ids of the red-flag rules that matched"),
    ]),
    ("Escalation", "Alert raised to the clinician", [
        ("escalationId", "ObjectId", "Primary Key", "Unique id of the escalation"),
        ("patientId", "ObjectId", "Foreign Key", "Reference to Patient"),
        ("symptomLogId", "ObjectId", "Foreign Key, Null", "Source report (null for a missed dose)"),
        ("adherenceId", "ObjectId", "Foreign Key, Null", "Missed dose (null for a symptom report)"),
        ("assignedClinicianId", "ObjectId", "Foreign Key", "Reference to User (clinician handling it)"),
        ("source", "Enum", "Not Null", "symptom_log / missed_critical_dose"),
        ("tier", "Enum", "Not Null", "teleconsult / urgent / emergency"),
        ("triggeredRules", "Array[String]", "Not Null", "Why it was raised"),
        ("status", "Enum", "Not Null", "open / acknowledged / resolved"),
        ("createdAt", "Date", "Not Null", "When it was raised"),
        ("acknowledgedAt", "Date", "Null", "When a clinician acknowledged it"),
        ("resolvedAt", "Date", "Null", "When it was closed"),
        ("notes", "String(1000)", "Null", "Action taken (required to resolve)"),
    ]),
]
assert [(t, [f[0] for f in fs]) for t, _, fs in DATA_DICTIONARY] == [(t, [f[0] for f in fs]) for t, fs in DD.items()], \
    "DATA_DICTIONARY and DD list different tables or fields"


# ---------------------------------------------------------------------------
# Drawing helpers
# ---------------------------------------------------------------------------
# Text measuring with the real Arial metrics, so every table row is stored with the height its text needs.
# PowerPoint and WPS grow a row that is too short when they open the file, but phone viewers, previews and
# some lab PCs draw the stored height and let the text spill over the next row: that was the "deformed" table.
# 'Slack' = how much wider a renderer may draw Arial before a line wraps differently (audit_decks.py checks it).
LINE = 1.15          # Arial line height in em (ascent + descent + line gap)
SLACK = 0.92         # lines must still fit when only 92 % of the width is available
_FONT_CACHE = {}


def _font(pt, bold):
    from PIL import ImageFont
    key = (pt, bold)
    if key not in _FONT_CACHE:
        _FONT_CACHE[key] = ImageFont.truetype("arialbd.ttf" if bold else "arial.ttf", round(pt * 20))
    return _FONT_CACHE[key]


def line_count(runs, width_in, size, bold=False):
    """Lines a paragraph needs in a box width_in wide. runs: str or [(text, {opts})]."""
    import re
    parts = [(runs, {})] if isinstance(runs, str) else runs
    words = []                                   # (width in inches of the word + its trailing space)
    for t, o in parts:
        f = _font(o.get("size", size), o.get("bold", bold))
        words += [f.getlength(w) / 20 / 72 for w in re.findall(r"\S+\s*|\s+", t)]
    lines, cur = 1, 0.0
    for w in words:
        if cur and cur + w > width_in:
            lines, cur = lines + 1, w
        else:
            cur += w
    return lines


def blank_layout(prs):
    return next(l for l in prs.slide_layouts if l.name == "Blank")


def set_bg(slide, color=WHITE):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def text(slide, x, y, w, h, runs, size=18, color=INK, bold=False, align=PP_ALIGN.LEFT,
         anchor=MSO_ANCHOR.TOP, italic=False, margin=0.05):
    """runs: str, or list of paragraphs; each paragraph is str or list of (text, {opts})."""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    for side in ("margin_left", "margin_right", "margin_top", "margin_bottom"):
        setattr(tf, side, Inches(margin))
    paras = runs if isinstance(runs, list) else [runs]
    for i, para in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        parts = para if isinstance(para, list) else [(para, {})]
        for t, o in parts:
            r = p.add_run()
            r.text = t
            f = r.font
            f.name = FONT
            f.size = Pt(o.get("size", size))
            f.bold = o.get("bold", bold)
            f.italic = o.get("italic", italic)
            f.color.rgb = o.get("color", color)
        if isinstance(para, list) and para and "space_after" in para[0][1]:
            p.space_after = Pt(para[0][1]["space_after"])
    return tb


def bulletize(tb, first=1, gap=6):
    """Real PowerPoint bullets (not typed characters) on paragraphs[first:]."""
    _bullets(tb.text_frame.paragraphs[first:], gap)


def _bullets(paragraphs, gap=6):
    from pptx.oxml.ns import qn
    for p in paragraphs:
        pPr = p._p.get_or_add_pPr()
        pPr.set("marL", str(Inches(0.28)))
        pPr.set("indent", str(-Inches(0.28)))
        for tag in ("a:buFont", "a:buChar"):
            el = pPr.makeelement(qn(tag), {})
            if tag == "a:buFont":
                el.set("typeface", "Arial")
            else:
                el.set("char", "•")
            pPr.append(el)
        p.space_after = Pt(gap)


def box(slide, x, y, w, h, fill=TEAL_LIGHT, line=None, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.08):
    s = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    s.fill.solid()
    s.fill.fore_color.rgb = fill
    if line is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = line
        s.line.width = Pt(1)
    s.shadow.inherit = False
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        s.adjustments[0] = radius
    return s


def badge(slide, x, y, label, d=0.46, fill=TEAL, size=16):
    c = box(slide, x, y, d, d, fill=fill, shape=MSO_SHAPE.OVAL)
    tf = c.text_frame
    for side in ("margin_left", "margin_right", "margin_top", "margin_bottom"):
        setattr(tf, side, 0)
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    r = p.add_run()
    r.text = label
    r.font.name, r.font.size, r.font.bold, r.font.color.rgb = FONT, Pt(size), True, WHITE
    return c


def title(slide, t, *_):
    text(slide, MARGIN, 0.3, SLIDE_W - 2 * MARGIN, 0.65, t, size=32, bold=True, color=TEAL, anchor=MSO_ANCHOR.MIDDLE, margin=0)


def unify_fonts(prs):
    """Calibri -> Arial everywhere, including the theme and the college title slide, so no text depends on Calibri."""
    import re
    # The 'panose' attribute is a font's fingerprint. Left behind, it says "Calibri Light" next to the name Arial,
    # and a viewer that does not trust the name picks a look-alike from the fingerprint instead. So it goes too.
    calibri = re.compile(rb'typeface="Calibri(?: Light)?"(?: panose="[0-9A-F]+")?')
    parts = [prs.slide_master] + list(prs.slide_layouts) + list(prs.slides)
    for p in parts:
        for el in p._element.iter():
            if el.get("typeface") in ("Calibri", "Calibri Light"):
                el.set("typeface", FONT)
                el.attrib.pop("panose", None)
    # Every theme (slides and notes pages). Fonts are not embedded: PowerPoint does not embed core fonts such as
    # Arial and Times New Roman, because every device has them or a same-width replacement (tried 2026-11-24).
    for part in prs.part.package.iter_parts():
        if "/theme/" in str(part.partname) and hasattr(part, "_element"):   # theme created by python-pptx (notes)
            for el in part._element.iter():
                if el.get("typeface") in ("Calibri", "Calibri Light"):
                    el.set("typeface", FONT)
                    el.attrib.pop("panose", None)
        elif "/theme/" in str(part.partname):                                # theme copied from the college template
            part._blob = calibri.sub(f'typeface="{FONT}"'.encode(), part.blob)


def number_slides(prs):
    """'n / total' on every slide except the college title slide, added last so the total is always right."""
    total = len(prs.slides)
    for n, slide in enumerate(prs.slides, start=1):
        if n > 1:
            text(slide, SLIDE_W - MARGIN - 1.5, 7.02, 1.5, 0.32, f"{n} / {total}", size=14,
                 color=WHITE if n == total else MUTED, align=PP_ALIGN.RIGHT, margin=0)


def picture_fit(slide, path, x, y, w, h, max_px=2600):
    """Fit inside the box keeping aspect; downscale first (PowerPoint 2007 clips very wide bitmaps)."""
    import io
    im = Image.open(path)
    if max(im.size) > max_px:
        k = max_px / max(im.size)
        im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    buf = io.BytesIO(); im.save(buf, "PNG"); buf.seek(0)
    iw, ih = im.size
    s = min(w / iw, h / ih)
    pw, ph = iw * s, ih * s
    return slide.shapes.add_picture(buf, Inches(x + (w - pw) / 2), Inches(y + (h - ph) / 2),
                                    Inches(pw), Inches(ph))


def cell_height(val, width_in, size, bold=False):
    """Height a table cell needs: its wrapped lines + the cell margins (0.03 in top and bottom)."""
    lines = val["lines"] if isinstance(val, dict) else [val]
    inner = width_in - 0.16 - (0.28 if isinstance(val, dict) and val.get("bullets") else 0)
    n = sum(line_count(l, inner, size, bold) for l in lines)
    return n * LINE * size / 72 + 0.06


def table(slide, x, y, w, rows, col_w, size=16, header_size=18, row_h=0.36, first_col_bold=False):
    """A cell is a str, a list of (text, opts) runs, or {"lines": [str | runs, ...], "bullets": bool}.
    Each row gets max(row_h, the height its text needs); the shape's total height is returned as .height_in."""
    heights = [max(row_h, *(cell_height(v, cw, header_size if r == 0 else size,
                                        bold=(r == 0 or (c == 0 and first_col_bold)))
                            for c, (v, cw) in enumerate(zip(row, col_w))))
               for r, row in enumerate(rows)]
    shape = slide.shapes.add_table(len(rows), len(rows[0]), Inches(x), Inches(y), Inches(w),
                                   Inches(sum(heights)))
    tbl = shape.table
    tbl.height_in = sum(heights)
    for i, cw in enumerate(col_w):
        tbl.columns[i].width = Inches(cw)
    for r, row in enumerate(rows):
        tbl.rows[r].height = Inches(heights[r])
        for c, val in enumerate(row):
            cell = tbl.cell(r, c)
            cell.margin_left = cell.margin_right = Inches(0.08)
            cell.margin_top = cell.margin_bottom = Inches(0.03)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.fill.solid()
            cell.fill.fore_color.rgb = TEAL if r == 0 else (WHITE if r % 2 else RGBColor(0xF3, 0xF8, 0xF8))
            tf = cell.text_frame
            tf.word_wrap = True
            lines = val["lines"] if isinstance(val, dict) else [val]
            for li, line in enumerate(lines):
                p = tf.paragraphs[0] if li == 0 else tf.add_paragraph()
                parts = line if isinstance(line, list) else [(line, {})]
                for t, o in parts:
                    run = p.add_run()
                    run.text = t
                    run.font.name = FONT
                    run.font.size = Pt(header_size if r == 0 else o.get("size", size))
                    run.font.bold = True if (r == 0 or (c == 0 and first_col_bold)) else o.get("bold", False)
                    run.font.color.rgb = WHITE if r == 0 else (TEAL if c == 0 and first_col_bold else o.get("color", INK))
            if isinstance(val, dict) and val.get("bullets"):
                _bullets(tf.paragraphs, gap=0)
    return tbl


def notes(slide, t):
    slide.notes_slide.notes_text_frame.text = t


def fill_title_slide(slide):
    """Edit the college template's own text boxes in place so its fonts and logo stay untouched."""
    for sh in slide.shapes:
        if not sh.has_text_frame:
            continue
        if sh.text_frame.text.startswith(("Developed By", "Under the Guidance")):
            sh.top = sh.top + Inches(0.3)
        for p in sh.text_frame.paragraphs:
            full = "".join(r.text for r in p.runs)
            if "[PROJECT TITLE NAME]" in full:
                p.runs[0].text = TITLE
                for r in p.runs[1:]:
                    r.text = ""
                # subtitle paragraph right after the title, cloned from the title for font/alignment
                new_p = copy.deepcopy(p._p)
                p._p.addnext(new_p)
                from pptx.text.text import _Paragraph
                sp = _Paragraph(new_p, p._parent)
                sp.runs[0].text = SUBTITLE
                sp.runs[0].font.size = Pt(18)
                sp.runs[0].font.bold = False
            elif "Guide Name" in full:
                p.runs[0].text = f"Guide Name   {GUIDE}"
                for r in p.runs[1:]:
                    r.text = ""
            elif "Sem-" in full:
                p.runs[0].text = full.replace("Sem-IV", "Sem-V")
                for r in p.runs[1:]:
                    r.text = ""
            elif "Team Member Name" in full:
                p.runs[0].text = f"{STUDENTS[0][0]} ({STUDENTS[0][1]})"
                for r in p.runs[1:]:
                    r.text = ""
                new_p = copy.deepcopy(p._p)
                p._p.addnext(new_p)
                from pptx.text.text import _Paragraph
                _Paragraph(new_p, p._parent).runs[0].text = f"{STUDENTS[1][0]} ({STUDENTS[1][1]})"


# ---------------------------------------------------------------------------
# Main deck: the 15 sections of the FINAL college PDF, in its order.
# Section 10 (User Interface Design / Screenshots) runs over several slides, one screen (or one pair of
# phone screens) per slide, filling the slide body; each screen's 3-4 explanation lines are its speaker notes.
# ---------------------------------------------------------------------------
SHOT_TITLE = "User Interface Design / Screenshots"

# (heading, [(file, label, crop box or None)], [3-4 explanation lines])
# crop = (left, top, right, bottom) in source pixels: trims the empty page margins only.
DESK = (190, 0, 1730, None)          # clinician pages: content column of the 1921 px wide shots
SCREENS = [
    ("Login and Registration", [("login.png", "Log in", None), ("register.png", "Create an account", None)], [
        "One login page for patients and clinicians: Mobile number and Password, then “Log in”.",
        "The server reads the role and opens the patient app or the clinician website.",
        "“Create an account” asks for name, mobile, password, date of birth, gender, district, "
        "language and an optional ABHA ID.",
        "Language buttons at the top switch the page to Gujarati, Hindi or English.",
    ]),
    ("Patient Home", [("p-home.png", "English", None), ("p-home-gu.png", "Gujarati", None)], [
        "Today’s medicines are drawn on a sun path: morning, afternoon, evening, night.",
        "The patient taps “I took it” on each dose; the progress shows how many are taken.",
        "The red “I feel unwell” button opens the symptom report.",
        "The same screen in Gujarati: every label and the plan text are translated.",
    ]),
    ("My Medicines and My Care Plan", [("p-medicines.png", "My medicines", None), ("p-plan.png", "My care plan", None)], [
        "My medicines: dosage, timing and the last 7 days of doses, with the week’s % taken.",
        "My care plan: diagnosis, discharge date, the clinician and the danger signs to watch.",
        "“Emergency? Call 108” is always shown on the plan.",
        "The tab bar moves between Home, Medicines, My plan and Check-ups.",
    ]),
    ("Report a Symptom", [("p-report.png", "Step 1: choose symptoms", None), ("p-severity.png", "Step 2: how bad is it?", None)], [
        "Step 1 “How do you feel?”: tap every symptom icon that applies, then “Next”.",
        "Step 2 “How bad is it?”: pick one of five levels, “A little” to “Very bad”.",
        "“Send to my doctor” saves the report and runs the red-flag rule engine.",
        "Icons and short words suit patients who read very little.",
    ]),
    ("Report Result and My Check-ups", [("p-result.png", "Result", None), ("p-followups.png", "My check-ups", None)], [
        "The result gives the triage tier in plain words, e.g. “See a doctor today”.",
        "When a rule matches, an escalation is raised and shown on the clinician’s queue.",
        "My check-ups lists coming and earlier follow-ups: clinic visit, test or phone call.",
        "Each check-up shows Today, Done, Missed or Overdue.",
    ]),
    ("Clinician Dashboard: Overview", [("dashboard.png", "", (190, 0, 1730, 1300))], [
        "Patients who need attention today, with emergency, urgent and overdue counts.",
        "A chart of doses taken over the last 14 days.",
        "“Needs attention” lists patients by risk band (High / Moderate / Low) with the reason.",
        "Open escalations with “Acknowledge”; quick actions for a new plan, the queue or a search.",
    ]),
    ("Clinician Dashboard: Whom to Phone First", [("dashboard.png", "", (190, 1312, 1730, 2372))], [
        "Follow-ups in the next 7 days, ordered by no-show risk from the logistic regression model.",
        "Each bar shows the probability against the Moderate and High cut-offs.",
        "Amber reasons come from rules: missed an earlier follow-up, lives over 100 km away, low adherence.",
        "Left: active patients by risk (ring chart) and open escalations by tier.",
    ]),
    ("Escalation Queue", [("queue.png", "", DESK)], [
        "All escalations, highest tier first, then oldest first; refreshes every 30 seconds.",
        "Filters: Needs action, Open, Acknowledged, Resolved, and by tier.",
        "Each row shows the patient, the source (symptom report or missed critical dose) and the reason.",
        "“Turn on alerts” gives a sound and a notification for every new escalation.",
    ]),
    ("Escalation Detail", [("escalation.png", "", DESK)], [
        "“What was reported”: the symptoms, the severity and the time of the report.",
        "“Why it was raised”: every red-flag rule that matched, with its rule ID.",
        "The clinician presses “Acknowledge”, contacts the patient, then resolves it with a note.",
        "The phone number and “View patient” link help to act quickly.",
    ]),
    ("Patient List", [("patients.png", "", (190, 0, 1730, 1330))], [
        "Patients with a plan written by this clinician, highest risk first.",
        "Search by name, phone or ABHA ID; filter by risk: High, Moderate, Low.",
        "Columns: diagnosis, day after discharge, adherence %, risk band, open escalations.",
        "A row opens Patient Details; “+ New plan” starts a discharge plan.",
    ]),
    ("Patient Details", [("patient-detail.png", "", DESK)], [
        "Header: age, gender, district, language, ABHA ID, risk band and a call button.",
        "Tabs: Plan, Adherence, Symptoms and Escalations.",
        "The plan shows diagnosis, protocol, red flags, medicines and follow-ups.",
        "“Mark done” closes a follow-up; “Close plan” ends the plan.",
    ]),
    ("New Discharge Plan", [("plan-editor.png", "", None)], [
        "1 Admission: admission and discharge dates and the primary diagnosis.",
        "2 Medicines: dosage, frequency, days, timing and the “Critical” tick.",
        "3 Red flags and the follow-up protocol (cardiac, diabetes, CKD, post-surgical, general).",
        "“Save plan” generates every follow-up and every dose automatically.",
    ]),
]


# Sections 11 and 12. The project report (documentation/scripts/build_report.py) imports these, SCREENS and
# shot_image, so the deck and the report always say the same thing.
LIMITATIONS = [
    ("No-show model accuracy", "Trained on 2016 public appointments from Brazil, not Gujarat follow-ups; test AUC is only 0.595."),
    ("Rules not clinically validated", "Red-flag rules and risk-band thresholds come from published guidelines; a clinician must still review them."),
    ("Internet and smartphone needed", "There is no offline mode, SMS or voice, so patients with a basic phone cannot use it."),
    ("Reminders only on Android", "Dose reminders are local notifications in the Android app; website users get none."),
    ("Only two roles", "Caregivers and ASHA workers cannot log in or report for a patient."),
    ("Free cloud hosting", "The API sleeps after 15 idle minutes, so the first request after a pause is slow."),
]
FUTURE = [
    ("Retrain the ML model", "Retrain no-show prediction on DisCharge+ records; add readmission risk with explanations."),
    ("Offline field screening", "Health-worker role that works with no network and syncs later."),
    ("ASHA & family roles", "Family members or ASHA workers report for the patient and receive alerts."),
    ("SMS & WhatsApp", "Reminders on basic phones; text-to-speech for patients who cannot read."),
    ("ABDM integration", "FHIR record exchange using the ABHA ID, consent management and an audit log."),
    ("Schemes & education", "PM-JAY scheme eligibility check; audio health education in Hindi and Gujarati."),
]


def shot_image(name, crop):
    im = Image.open(SHOTS / name).convert("RGB")
    if crop:
        l, t, r, b = crop
        im = im.crop((l, t, min(r, im.width), im.height if b is None else min(b, im.height)))
    return im


def picture_img(slide, im, x, y, w, h, border=True):
    """Like picture_fit, for a PIL image; returns (left, top, width, height) in inches."""
    import io
    if max(im.size) > 2600:
        k = 2600 / max(im.size)
        im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    buf = io.BytesIO(); im.save(buf, "PNG"); buf.seek(0)
    s = min(w / im.width, h / im.height)
    pw, ph = im.width * s, im.height * s
    px, py = x + (w - pw) / 2, y + (h - ph) / 2
    pic = slide.shapes.add_picture(buf, Inches(px), Inches(py), Inches(pw), Inches(ph))
    if border:
        pic.line.color.rgb = RULE
        pic.line.width = Pt(1)
    return px, py, pw, ph


# Section 10 in the deck: clinician screens first (with their own login), then the patient's.
# (side, screen name, SCREENS heading the images come from, or a list of (file, crop))
DECK_SCREENS = [
    ("Clinician", "Login", [("login-clinician.png", None)]),
    ("Clinician", "Registration", [("register-clinician.png", None)]),
    ("Clinician", "Dashboard Overview", "Clinician Dashboard: Overview"),
    ("Clinician", "Whom to Phone First", "Clinician Dashboard: Whom to Phone First"),
    ("Clinician", "Escalation Queue", "Escalation Queue"),
    ("Clinician", "Escalation Detail", "Escalation Detail"),
    ("Clinician", "Patient List", "Patient List"),
    ("Clinician", "Patient Details", "Patient Details"),
    ("Clinician", "New Discharge Plan (1 of 2)", [("plan-editor.png", (0, 0, 99999, 1540))]),
    ("Clinician", "New Discharge Plan (2 of 2)", [("plan-editor.png", (0, 1550, 99999, None))]),
    ("Patient", "Login", [("login.png", None)]),
    # the long form cut in two at the District field, shown side by side so it stays readable
    ("Patient", "Registration", [("register.png", (0, 0, 99999, 1040)), ("register.png", (0, 1040, 99999, None))]),
    ("Patient", "Home (English and Gujarati)", "Patient Home"),
    ("Patient", "My Medicines and My Care Plan", "My Medicines and My Care Plan"),
    ("Patient", "Report a Symptom", "Report a Symptom"),
    ("Patient", "Report Result and My Check-ups", "Report Result and My Check-ups"),
]


def deck_screens():
    by_heading = {h: [(f, crop) for f, _, crop in imgs] for h, imgs, _ in SCREENS}
    return [(side, name, src if isinstance(src, list) else by_heading[src]) for side, name, src in DECK_SCREENS]


def screenshot_slide(prs, blank, side, name, images):
    """Only the title ("Clinician Side: ...") and the screenshot(s), as large as the slide body allows.
    No captions under the pictures and no speaker notes (student, 2026-11-27)."""
    s = prs.slides.add_slide(blank); set_bg(s)
    text(s, MARGIN, 0.3, SLIDE_W - 2 * MARGIN, 0.65, [[(f"{side} Side: ", {"color": CORAL}), (name, {})]],
         size=28, bold=True, color=TEAL, anchor=MSO_ANCHOR.MIDDLE, margin=0)
    ims = [shot_image(f, crop) for f, crop in images]
    gap = 0.4
    ix, iy, iw, ih = MARGIN, 1.05, SLIDE_W - 2 * MARGIN, 5.9
    widths = [ih * im.width / im.height for im in ims]
    k_fit = min(1.0, (iw - gap * (len(ims) - 1)) / sum(widths))
    total = sum(widths) * k_fit + gap * (len(ims) - 1)
    ph = ih * k_fit                                      # wide desktop pictures are width-limited, so shorter
    cx = ix + (iw - total) / 2                           # centre the group on the slide
    y0 = iy + (ih - ph) / 2
    for im, w in zip(ims, widths):
        picture_img(s, im, cx, y0, w * k_fit, ph)
        cx += w * k_fit + gap
    return s


DD_COLS = ["Field Name", "Data Type", "Constraint", "Description"]
DD_COL_W = [2.45, 1.55, 2.4, 5.93]       # = 12.33 in; every value fits on one line with SLACK to spare
DD_TOP, DD_BOTTOM = 1.0, 7.0             # body area: under the title, down to the slide number line
DD_HEAD_H, DD_GAP = 0.38, 0.12           # "User (purpose)" line above each table; space after a table
# Tables per slide (two small or one large), in the order of the report; checked to fit below.
DD_PAGES = [["User", "Patient"], ["DischargePlan", "Medication"], ["Prescription", "AdherenceRecord"],
            ["FollowUp", "SymptomLog"], ["Escalation"]]


def data_dictionary_slides(prs, blank):
    """Every entity of DATA_DICTIONARY as its own table, in order, as many per slide as fit at 16 pt."""
    probe = prs.slides.add_slide(blank)                  # measuring only; removed below
    blocks = []
    for name, purpose, fields in DATA_DICTIONARY:
        rows = [DD_COLS] + [list(f) for f in fields]
        t = table(probe, 0, 0, 12.33, rows, DD_COL_W, size=16, header_size=16, row_h=0.3, first_col_bold=True)
        blocks.append((name, purpose, rows, DD_HEAD_H + t.height_in))
    sld_ids = prs.slides._sldIdLst
    prs.part.drop_rel(sld_ids[-1].rId)
    sld_ids.remove(sld_ids[-1])

    by_name = {blk[0]: blk for blk in blocks}
    pages = [[by_name[n] for n in names] for names in DD_PAGES]
    assert sorted(n for names in DD_PAGES for n in names) == sorted(by_name), "DD_PAGES must list every table once"
    for page in pages:
        h = sum(blk[3] for blk in page) + DD_GAP * (len(page) - 1)
        assert h <= DD_BOTTOM - DD_TOP, f"{[blk[0] for blk in page]} need {h:.2f} in, only {DD_BOTTOM - DD_TOP:.2f} in"

    for i, page in enumerate(pages, start=1):
        s = prs.slides.add_slide(blank); set_bg(s)
        title(s, f"Data Dictionary ({i} of {len(pages)})")
        y = DD_TOP
        for name, purpose, rows, h in page:
            text(s, MARGIN, y, 12.33, DD_HEAD_H,
                 [[(f"{name}  ", {"bold": True, "color": TEAL, "size": 20}), (f"— {purpose}", {"color": MUTED})]],
                 size=16, anchor=MSO_ANCHOR.MIDDLE, margin=0)
            table(s, MARGIN, y + DD_HEAD_H, 12.33, rows, DD_COL_W, size=16, header_size=16, row_h=0.3,
                  first_col_bold=True)
            y += h + DD_GAP
        notes(s, "Same tables as chapter 3.3 of the report: the 9 MongoDB collections = the 9 entities of the ER and "
                 "class diagrams. Every document gets an ObjectId as its primary key; a foreign key holds the ObjectId "
                 "of the referenced document. Prescription links DischargePlan and Medication (many-to-many). The no-show "
                 "probability and the risk band are calculated when the dashboard opens, so they are not stored.")


def build_main():
    prs = Presentation(str(TEMPLATE))
    blank = blank_layout(prs)
    B = {"bold": True}

    # 1 - Project Title (college template)
    s1 = prs.slides[0]
    fill_title_slide(s1)
    notes(s1, "Introduce the team and guide. One line: DisCharge+ keeps rural patients connected to their "
              "clinician after they leave hospital.")

    # 2 - Project Profile: the PDF's six numbered sections as a Section | Details table
    s = prs.slides.add_slide(blank); set_bg(s)
    title(s, "Project Profile")
    text(s, MARGIN, 0.98, 12.33, 0.45,
         [[("Project Title:  ", {"bold": True, "color": TEAL}), (f"{TITLE} — {SUBTITLE}", {})]], size=20, margin=0)
    table(s, MARGIN, 1.5, 12.33, [
        ["Section", "Details"],
        ["1. Project Objectives", {"bullets": True, "lines": [
            "Turn each discharge into a digital care plan with follow-ups and doses",
            "Track doses, remind patients on Android, detect missed critical doses",
            "Let patients report symptoms in English, Hindi or Gujarati using icons",
            "Escalate red flags to a triaged clinician queue with sound alerts",
            "Help clinicians choose whom to call first (risk band, ML no-show model)",
        ]}],
        ["2. Problem Statement", "Rural patients lose contact with care after discharge; missed medicines, missed "
                                 "follow-ups and warning signs go unnoticed until they become emergencies."],
        # one group per line, separated by " · ": no runs of spaces used as columns (they break on a wider font)
        ["3. Tools & Technologies", {"lines": [
            [("Languages: ", B), ("JavaScript, Python 3.12  ·  ", {}), ("Mobile: ", B), ("Capacitor 8", {})],
            [("Frontend: ", B), ("React 19, Vite 8, Tailwind CSS 4", {})],
            [("Backend: ", B), ("Node.js 24 LTS, Express 5  ·  ", {}), ("Database: ", B), ("MongoDB 8.2, Mongoose 9", {})],
            [("ML: ", B), ("pandas 3, scikit-learn 1.9  ·  ", {}), ("IDE: ", B), ("VS Code, Android Studio", {})],
        ]}],
        ["4. External Tools / Services", "MongoDB Atlas (cloud DB), Vercel and Render (hosting), Kaggle “Medical "
                                         "Appointment No Shows” dataset (ML training). No paid APIs."],
        ["5. Target Users", "Discharged patients (rural Gujarat) and hospital clinicians"],
        ["6. Project Type / Platform", "Web app + Android app (client–server, MERN) with an ML prediction module"],
    ], col_w=[3.35, 8.98], size=16, header_size=18, row_h=0.4, first_col_bold=True)
    notes(s, "Objectives map one to one to the Key Features on the next slide and to the use cases. "
             "The ML model is trained once in Python; the server only applies its exported weights, so no Python runs online.")

    # 3 - System Analysis: the PDF's format for a NEW system (no invented existing system)
    s = prs.slides.add_slide(blank); set_bg(s)
    title(s, "System Analysis")
    table(s, MARGIN, 1.1, 12.33, [
        ["Section", "Content"],
        ["Problem Statement", "After discharge, rural patients rarely see their clinician until something goes wrong. "
                              "Paper instructions, often not in their language, missed follow-ups and unnoticed "
                              "warning signs lead to avoidable readmissions."],
        ["Proposed System", {"bullets": True, "lines": [
            "A web and Android application that turns each discharge into a tracked care plan",
            "The patient follows the plan and reports symptoms in their own language",
            "A rule engine alerts the clinician on a red flag or a missed critical dose",
            "An ML model ranks upcoming follow-ups by the risk of a no-show",
        ]}],
        ["Key Features", {"bullets": True, "lines": [
            "Discharge plan editor that generates follow-ups and the dose schedule",
            "Dose tracker with Android reminders and missed-dose detection",
            "Icon-based symptom report in English, Hindi and Gujarati",
            "23 red-flag rules, 4 triage tiers and an escalation queue with alerts",
            "Dashboard: risk band, adherence trend and “whom to phone first” (ML)",
        ]}],
        ["Target Users", {"lines": [
            [("Patient: ", B), ("views the care plan, marks doses, reports symptoms", {})],
            [("Clinician: ", B), ("creates plans, handles escalations, monitors patients", {})],
        ]}],
    ], col_w=[2.9, 9.43], size=16, header_size=18, row_h=0.4, first_col_bold=True)
    notes(s, "DisCharge+ is a new system, so per the college format we do not invent an existing system. "
             "Today the discharge is a paper summary plus verbal advice. Each Key Feature matches an objective on slide 2.")

    # 4 - Data Dictionary: one 4-column table per entity, exactly as the report shows it (chapter 3.3)
    data_dictionary_slides(prs, blank)

    # 5-9 - diagrams
    # No guide line under the diagrams (removed 2026-11-23): the notation is explained aloud / in the notes.
    diagram_slides = [
        ("Use Case Diagram: Patient", "usecase-patient.png",
         "Read left to right: the Patient, what the patient does, then what the system does by itself. "
         "Report Symptom always includes the red-flag rule check; Raise Escalation extends it only when a red flag "
         "is found. «include» = always performed, «extend» = only when the condition holds."),
        ("Use Case Diagram: Clinician", "usecase-clinician.png",
         "The Clinician on the left, the system's own use cases on the right. Viewing the dashboard always includes "
         "the no-show prediction; creating a plan always generates the follow-up and dose schedule. The Scheduler "
         "(a system timer) detects missed critical doses, which can raise an escalation."),
        ("UML Class Diagram", "class.png",
         "Nine domain classes (one per database collection, the same 9 as the data dictionary) plus two classes marked "
         "<<service>>: RuleEngine (used in the sequence diagram) and NoShowModel (the ML prediction). The services hold "
         "logic only and store nothing, so they have no table. Foreign keys are shown as associations, not attributes. "
         "Filled diamond = composition, arrow = association, - private, + public."),
        ("UML Sequence Diagram: Sign up / Log in", "sequence.png",
         "Every session starts here. alt = two cases: a new patient signs up (User and Patient are saved, the password "
         "only as a bcrypt hash); an existing user logs in. The loop repeats until the mobile number and password are "
         "right; opt = the error is shown only when they are wrong. The server answers with a JWT token. "
         "The numbering continues on the next slide (same diagram, page 2)."),
        ("UML Sequence Diagram: Report Symptom", "sequence_001.png",
         "Page 2 of the same diagram (messages 12-31). Walk top to bottom: the report is saved first, then evaluated, so "
         "even a self-care report is kept for auditing. The alt frame shows the two outcomes; dashed = return message."),
        ("UML Activity Diagram", "activity.png",
         "Main workflow in swimlanes (Patient, System, Clinician). It starts with sign up or login (wrong password loops "
         "back), then a symptom report. Diamonds are decisions with [guards] or merges; the fork bar sends the patient "
         "message and the clinician's work in parallel, and the join bar waits for both."),
        ("ER Diagram", "er-chen.png",
         "Chen notation. PRESCRIPTION is the associative entity that resolves the M:N between DISCHARGE_PLAN and "
         "MEDICATION. Cardinalities: a user has at most one patient profile; a plan has one or more prescriptions; "
         "a symptom log or missed dose triggers at most one escalation."),
    ]
    for t, img, note in diagram_slides:
        s = prs.slides.add_slide(blank); set_bg(s)
        title(s, t)
        picture_fit(s, DIAGRAMS / img, MARGIN, 1.0, 12.33, 5.95)
        notes(s, note)

    # 10 - User Interface Design / Screenshots (one slide per screen or phone pair)
    for side, name, images in deck_screens():
        screenshot_slide(prs, blank, side, name, images)

    # 11 - Limitations of the Project (only limits that exist in the built system)
    s = prs.slides.add_slide(blank); set_bg(s)
    title(s, "Limitations of the Project")
    table(s, MARGIN, 1.15, 12.33, [["Limitation", "Explanation"]] + [list(r) for r in LIMITATIONS],
          col_w=[3.95, 8.38], size=18, header_size=20, row_h=0.72, first_col_bold=True)
    notes(s, "Each limitation is true of the system as built today. How we would remove them is on the next slide.")

    # 12 - Future Scope / Further Work
    s = prs.slides.add_slide(blank); set_bg(s)
    title(s, "Future Scope / Further Work")
    fw_items = FUTURE
    gw, gh = (12.33 - 0.5) / 3, 2.5
    for i, (h, b) in enumerate(fw_items):
        gx = MARGIN + (i % 3) * (gw + 0.25)
        gy = 1.2 + (i // 3) * (gh + 0.25)
        box(s, gx, gy, gw, gh, fill=TEAL_LIGHT)
        badge(s, gx + 0.25, gy + 0.28, str(i + 1), d=0.5, fill=CORAL, size=17)
        text(s, gx + 0.85, gy + 0.25, gw - 0.9, 0.6, h, size=18, bold=True, color=TEAL, anchor=MSO_ANCHOR.MIDDLE, margin=0)
        text(s, gx + 0.25, gy + 0.98, gw - 0.5, gh - 1.1, b, size=18)
    notes(s, "Each item answers a limitation on the previous slide, and most already have a design in docs 01-06.")

    # 13 - Conclusion (one slide)
    s = prs.slides.add_slide(blank); set_bg(s)
    title(s, "Conclusion")
    text(s, MARGIN, 1.0, 12.33, 0.75,
         "DisCharge+ turns a hospital discharge into a tracked care plan, so rural patients stay connected "
         "to their clinician after they go home.", size=20, color=INK, margin=0)
    colw = (12.33 - 0.3) / 2
    tb = text(s, MARGIN, 1.85, colw, 4.6, [
        [("Key Achievements", {"bold": True, "color": TEAL, "size": 22})],
        "All five objectives met: care plans, dose tracking, multilingual symptom report, triaged escalations, dashboard",
        "23 red-flag rules and a missed-dose check every 15 minutes",
        "ML no-show prediction and Android dose reminders",
        "Live on Vercel, Render and MongoDB Atlas; 98 automated tests pass",
    ], size=18)
    bulletize(tb, first=1, gap=8)
    tb = text(s, MARGIN + colw + 0.3, 1.85, colw, 4.6, [
        [("Benefits", {"bold": True, "color": TEAL, "size": 22})],
        "Danger signs reach the clinician early",
        "Clinicians know whom to call first",
        "Patients use the app in their own language",
        [("What we learned", {"bold": True, "color": TEAL, "size": 22})],
        "Full-stack MERN development, REST APIs and JWT security",
        "Rule engines, basic machine learning, testing and cloud deployment",
    ], size=18)
    bulletize(tb, first=1, gap=8)
    paras = tb.text_frame.paragraphs
    for p in (paras[4],):  # second heading: no bullet
        pPr = p._p.get_or_add_pPr()
        for el in list(pPr):
            if el.tag.endswith("}buChar") or el.tag.endswith("}buFont"):
                pPr.remove(el)
        pPr.set("marL", "0"); pPr.set("indent", "0")
        p.space_before = Pt(10)
    text(s, MARGIN, 6.45, 12.33, 0.45,
         [[("Technologies: ", {"bold": True, "color": TEAL}),
           ("React, Node.js, Express, MongoDB, Python (scikit-learn), Capacitor", {})]], size=18, margin=0)
    notes(s, "Overall outcome: the objectives on slide 2 are all implemented and running live with synthetic demo data.")

    # 14 - References / Bibliography (14 pt, as the PDF allows for references)
    s = prs.slides.add_slide(blank); set_bg(s)
    title(s, "References / Bibliography")
    left = [
        "Meta, React documentation — https://react.dev",
        "Vite documentation — https://vite.dev/guide/",
        "Tailwind Labs, Tailwind CSS docs — https://tailwindcss.com/docs",
        "TanStack Query docs — https://tanstack.com/query",
        "i18next documentation — https://www.i18next.com",
        "OpenJS Foundation, Express.js — https://expressjs.com",
        "MongoDB manual — https://www.mongodb.com/docs/",
        "Mongoose documentation — https://mongoosejs.com/docs/",
        "Zod documentation — https://zod.dev",
        "Capacitor documentation — https://capacitorjs.com/docs",
        "scikit-learn, Logistic regression — https://scikit-learn.org/stable/modules/linear_model.html",
        "PlantUML — https://plantuml.com  ·  Graphviz — https://graphviz.org",
    ]
    right = [
        "J. Hoppen, Medical Appointment No Shows (Kaggle, CC BY-NC-SA 4.0) — "
        "https://www.kaggle.com/datasets/joniarroba/noshowappointments",
        "National Health Authority, Ayushman Bharat Digital Mission (ABHA) — https://abdm.gov.in",
        "NICE CG95 Chest pain; CG109 Transient loss of consciousness — https://www.nice.org.uk/guidance",
        "NICE NG106 Chronic heart failure; NG51 Sepsis; NG125 Surgical site infections — https://www.nice.org.uk/guidance",
        "ESC 2021 Guidelines for heart failure — https://www.escardio.org/Guidelines",
        "American Diabetes Association, Standards of Care in Diabetes 2025 — https://diabetesjournals.org/care",
        "KDIGO 2024 Clinical Practice Guideline for CKD — https://kdigo.org/guidelines/",
    ]
    for col, (items, start) in enumerate(((left, 1), (right, len(left) + 1))):
        tb = text(s, MARGIN + col * 6.3, 1.05, 6.03, 5.85,
                  [[(f"[{start + i}] ", {"bold": True, "color": TEAL}), (t, {})] for i, t in enumerate(items)], size=14)
        for p in tb.text_frame.paragraphs:
            p.space_after = Pt(5)
    notes(s, "Only sources we actually used: the framework docs, the Kaggle dataset the model is trained on, and the "
             "clinical guidelines each red-flag rule cites in server/src/rules/redFlagRules.js.")

    # 15 - THANK YOU
    s = prs.slides.add_slide(blank); set_bg(s, TEAL)
    text(s, MARGIN, 2.3, 12.33, 1.3, "THANK YOU", size=60, bold=True, color=WHITE, align=PP_ALIGN.CENTER,
         anchor=MSO_ANCHOR.MIDDLE, margin=0)
    text(s, MARGIN, 3.7, 12.33, 0.6, f"{TITLE} — {SUBTITLE}", size=22, color=WHITE, align=PP_ALIGN.CENTER, margin=0)
    text(s, MARGIN, 4.5, 12.33, 0.5, "  ·  ".join(f"{n} ({e})" for n, e in STUDENTS) + f"  ·  Guide: {GUIDE}",
         size=18, color=WHITE, align=PP_ALIGN.CENTER, margin=0)
    text(s, MARGIN, 5.4, 12.33, 0.5, "Questions?", size=24, bold=True, color=WHITE, align=PP_ALIGN.CENTER, margin=0)

    number_slides(prs)
    unify_fonts(prs)
    out = HERE / "DisCharge+_Phase1_Review.pptx"
    prs.save(str(out))
    return out


# ---------------------------------------------------------------------------
# Supporting deck: architecture + full data dictionary (review item 2 and item 5 in detail)
# ---------------------------------------------------------------------------
def build_support():
    prs = Presentation(str(TEMPLATE))
    blank = blank_layout(prs)
    fill_title_slide(prs.slides[0])
    pages = [["User"], ["Patient"], ["DischargePlan"], ["Medication", "AdherenceRecord"], ["Prescription"],
             ["FollowUp"], ["SymptomLog"], ["Escalation"]]
    total = 2 + len(pages)
    deck = "Architecture & Data Dictionary"

    s = prs.slides.add_slide(blank); set_bg(s)
    title(s, "Architecture Diagram", 2, total, deck)
    picture_fit(s, DIAGRAMS / "architecture.png", MARGIN, 1.1, 12.33, 5.2)
    text(s, MARGIN, 6.4, 10.8, 0.55,
         "Three tiers: React website and Android app → Express REST API (JWT, role + ownership checks) → MongoDB Atlas. "
         "The rule engine and the missed-dose job raise escalations; the no-show model scores follow-ups.",
         size=14, color=MUTED, margin=0)
    notes(s, "Two deployable services in the MVP: client/ on Vercel and server/ on Render, plus MongoDB Atlas. "
             "The Python ML service from the full design is future scope.")

    for n, group in enumerate(pages, start=3):
        s = prs.slides.add_slide(blank); set_bg(s)
        title(s, "Data Dictionary — " + " & ".join(group), n, total, deck)
        y = 1.1
        rh = 0.34
        for tname in group:
            text(s, MARGIN, y, 6, 0.4, f"Table: {tname}", size=20, bold=True, color=TEAL, margin=0)
            y += 0.45
            rows = [["Field Name", "Data Type", "Size", "Key", "Description"]]
            rows += [list(f) for f in DD[tname]]
            table(s, MARGIN, y, 12.33, rows, col_w=[2.6, 1.85, 1.1, 2.5, 4.28], size=16, header_size=17, row_h=rh)
            y += rh * len(rows) + 0.3
        text(s, MARGIN, 6.62, 10.5, 0.34,
             "Size = max characters (String/Enum), digits (Number), bytes (ObjectId, Date), items (Array)",
             size=14, color=MUTED, margin=0)

    number_slides(prs)
    unify_fonts(prs)
    out = HERE / "DisCharge+_Architecture_and_DD.pptx"
    prs.save(str(out))
    return out


def write_markdown():
    lines = ["# 8. Phase-1 Data Dictionary (MVP, 9 collections)", "",
             "> Generated by `presentation/build_decks.py` — edit the `DD` table there and re-run.",
             "> Must stay consistent with `diagrams/er.puml` and `diagrams/class.puml`.", "",
             "Size = max characters (String/Enum), digits (Number), bytes (ObjectId, Date) or max items (Array).", ""]
    for tname, fields in DD.items():
        lines += [f"## {tname}", "", "| Field Name | Data Type | Size | Key | Description |", "|---|---|---|---|---|"]
        lines += [f"| `{f[0]}` | {f[1]} | {f[2]} | {f[3]} | {f[4]} |" for f in fields]
        lines.append("")
    (DOCS / "08-phase1-data-dictionary.md").write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    print(build_main())
    print(build_support())
    write_markdown()
