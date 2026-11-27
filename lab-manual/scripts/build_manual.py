"""Builds FSD-Lab-Manual.docx from the college template in docs/.

Keeps the template's cover page, certificate and List of Experiments, puts a
PAGEREF field in the index's "Page No." column, then adds one section per practical
(Aim, Description, Code, Output) using the code files and screenshots in this folder.

Run:  python scripts/build_manual.py      (then scripts/finish_in_word.ps1 fills in the index page numbers)
"""
import re
import shutil
import struct
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT.parent / "docs" / "format for LAB Manual (1).docx"
OUT = ROOT / "FSD-Lab-Manual.docx"
SHOTS = ROOT / "screenshots"
OUTPUTS = ROOT / "outputs"

BODY_FONT = "Times New Roman"
CODE_FONT = "Consolas"
TEXT_WIDTH_EMU = int(6.2 * 914400)  # A4 minus 1" margins each side ~ 6.27"
MAX_IMG_HEIGHT_EMU = int(8.3 * 914400)

# ---------------------------------------------------------------- practical content

P = [
    {
        "aim": "Write a program to create a website using HTML CSS and JavaScript.",
        "desc": [
            "A one-page website for a cafe named Brew & Bean. HTML gives the structure (navigation bar, hero banner, menu, "
            "about and contact sections), CSS gives the layout and colours using CSS variables, Flexbox and Grid, and "
            "JavaScript adds the behaviour.",
            "JavaScript builds the menu cards from an array of objects, filters them by category, switches between light "
            "and dark mode by toggling a class on the body, and validates the contact form (empty fields and email format) "
            "before showing a thank-you message.",
        ],
        "run": "Open p01-website/index.html in a browser.",
        "code": ["p01-website/index.html", "p01-website/style.css", "p01-website/script.js"],
        "shots": [
            ("p01-1-home", "Home page with navigation bar, hero section and menu"),
            ("p01-2-menu-filter", "Menu filtered to show only Coffee items"),
            ("p01-3-form-error", "Contact form validation: empty message field"),
            ("p01-4-form-success", "Contact form submitted successfully"),
            ("p01-5-dark-mode", "Website after switching to dark mode"),
        ],
    },
    {
        "aim": "Write a program to build a Chat module using HTML CSS and JavaScript.",
        "desc": [
            "A WhatsApp-style chat module with a contact list on the left and the conversation on the right. Messages are "
            "shown as sent (right, green) or received (left, white) bubbles with the time.",
            "All conversations are stored in localStorage, so they remain after a page refresh. The other person is "
            "simulated with setTimeout: the header shows \"typing...\" and an automatic reply arrives after 1.2 seconds. "
            "If a reply arrives while another chat is open, an unread-count badge is shown. Contacts can be searched.",
        ],
        "run": "Open p02-chat/index.html in a browser.",
        "code": ["p02-chat/index.html", "p02-chat/chat.css", "p02-chat/chat.js"],
        "shots": [
            ("p02-1-typing", "Conversation with Aarav while the reply is being typed"),
            ("p02-2-unread-badge", "Chatting with Diya; Aarav's reply shows an unread badge"),
            ("p02-3-search", "Searching the contact list"),
        ],
    },
    {
        "aim": "Build an online MCQ quiz app. The questions and options should be fetched based on the chosen topic from a "
               "NodeJS server. Once the user has answered the questions, the frontend must send the chosen options to the "
               "backend and the backend must identify the right answers and send the score back to the front end. The "
               "frontend must display the score in a separate neatly designed page.",
        "desc": [
            "Backend: a Node.js server using Express. It keeps a question bank for three topics and exposes three REST APIs: "
            "GET /api/topics, GET /api/questions/:topic (questions and options only; the correct answers are never sent to "
            "the browser) and POST /api/submit, which checks the chosen options and returns the score with a review.",
            "Frontend: plain HTML, CSS and JavaScript pages served by the same server. index.html lists the topics, quiz.html "
            "fetches and shows the questions, and after submission the result is passed through sessionStorage to a "
            "separate result.html page that shows the score, a remark and a right/wrong table.",
        ],
        "run": "cd p03-quiz  →  node server.js  →  open http://localhost:3001",
        "code": ["p03-quiz/server.js", "p03-quiz/public/index.html", "p03-quiz/public/quiz.html",
                 "p03-quiz/public/quiz.js", "p03-quiz/public/result.html", "p03-quiz/public/style.css"],
        "text_out": [("p03-console", "Server console"), ("p03-api", "API responses from the Node.js server")],
        "shots": [
            ("p03-1-topics", "Topic selection page (topics fetched from the server)"),
            ("p03-2-quiz", "JavaScript quiz with the options chosen"),
            ("p03-3-result", "Separate result page with the score calculated by the backend"),
        ],
    },
    {
        "aim": "Create a Simple Login form using React JS",
        "desc": [
            "A React login form built with Vite. The form is a controlled component: the email, password and remember-me "
            "values are kept in state with useState and updated by one handleChange function.",
            "On submit the form is validated (required fields, email pattern, minimum password length) and errors are shown "
            "under each field. The password can be shown or hidden. Correct demo credentials (student@ait.ac.in / React@123) "
            "show a welcome screen with a Logout button, using conditional rendering.",
        ],
        "run": "npm create vite@latest (React template)  →  npm install  →  npm run dev",
        "code": ["p04-login/src/main.jsx", "p04-login/src/App.jsx", "p04-login/src/App.css"],
        "shots": [
            ("p04-1-empty-errors", "Validation errors when the form is submitted empty"),
            ("p04-2-invalid-login", "Wrong password entered"),
            ("p04-3-show-password", "Correct password shown using the Show button"),
            ("p04-4-welcome", "Successful login"),
        ],
    },
    {
        "aim": "Take Amazon ecommerce or Facebook social media website/app. Analyze what the API endpoints would have been "
               "used for and how the frontend interacts with the backend. The networks tab in the browser's developer "
               "tools can be used if required",
        "desc": [
            "Website analysed: Amazon India (www.amazon.in). Instead of noting the Network tab entries by hand, a small "
            "Node.js script using Playwright opened amazon.in in Chrome and recorded every Fetch/XHR request (the same "
            "requests the Network tab shows with the Fetch/XHR filter) while a user: (1) opens the home page, (2) types "
            "\"laptop\" in the search box, (3) submits the search and (4) opens the first product.",
            "The log below is the real output of that script, captured on 26-10-2026. Amazon changes its internal APIs "
            "often, so the exact paths may differ on another day.",
        ],
        "run": "node p05-api-analysis/network-logger.mjs",
        "code": ["p05-api-analysis/network-logger.mjs"],
        "text_out": [("../p05-api-analysis/network-log", "Requests recorded by the script")],
        "shots": [("../p05-api-analysis/product-page", "Product page opened in step 4")],
        "analysis": True,
    },
    {
        "aim": "Develop an event management App. The App should suggest venues as per event and size of crowd.",
        "desc": [
            "A React event planner. The user enters the event name, type (company meeting, birthday, wedding, conference, "
            "music concert), number of guests, an optional budget and the date.",
            "The suggestVenues() function keeps only venues that suit the event type, can hold the crowd but are not more "
            "than three times too big, and fit the budget. Results are sorted by how full the venue will be (best fit "
            "first), shown with a fill bar, and can be booked. Booked events appear in a table and can be cancelled.",
        ],
        "run": "npm install  →  npm run dev  (Vite + React project, main.jsx same as Practical 4)",
        "code": ["p06-event-app/src/venues.js", "p06-event-app/src/App.jsx", "p06-event-app/src/App.css"],
        "shots": [
            ("p06-1-birthday-suggestions", "Venue suggestion for a birthday party of 50 guests"),
            ("p06-2-meeting-suggestions", "Suggestion for a 20-person company meeting, after booking two events"),
            ("p06-3-events-and-no-match", "No venue for a 5000-guest wedding; list of booked events"),
        ],
    },
    {
        "aim": "Develop backend as required. Also consider location. Prepare project for company meeting, birthday "
               "celebration, music concert",
        "desc": [
            "This continues Practical 6 by moving the data and logic to a Node.js + Express backend. Each venue now has a "
            "GPS location. The three projects (company meeting, birthday celebration, music concert) are presets that "
            "define the default crowd size, the facilities the venue must have (projector and wifi, decoration and "
            "catering, or stage, sound and parking) and a planning checklist.",
            "GET /api/venues/suggest filters venues by crowd size and facilities, calculates the distance from the user "
            "with the Haversine formula and returns the nearest first. The frontend gets the user's position with "
            "navigator.geolocation (or a city chosen from a list). POST /api/events books a venue and refuses a second "
            "booking of the same venue on the same date (HTTP 409).",
        ],
        "run": "cd p07-event-backend  →  node server.js  →  open http://localhost:3002",
        "code": ["p07-event-backend/data.js", "p07-event-backend/server.js", "p07-event-backend/public/index.html"],
        "text_out": [("p07-console", "Server console"), ("p07-api", "API responses")],
        "shots": [
            ("p07-1-meeting-my-location", "Company meeting venues sorted by distance from the user's location (Gota)"),
            ("p07-2-concert-and-bookings", "Music concert near Gandhinagar; double booking refused; all three projects booked"),
        ],
    },
    {
        "aim": "Build a robust Todo List App with ReactJS",
        "desc": [
            "All changes to the list go through one reducer function (useReducer) with the actions add, toggle, edit, "
            "delete and clearCompleted. The list is saved to localStorage with useEffect and loaded safely on start "
            "(a corrupted value falls back to an empty list).",
            "To make it robust, the input is validated (no empty, over-long or duplicate tasks), an edit cannot leave a task "
            "empty, and every task has a priority and an optional due date. Overdue tasks are highlighted. Tasks can be "
            "filtered (all, active, completed), searched, edited by double-click and sorted by status and priority.",
        ],
        "run": "npm install  →  npm run dev  (Vite + React project)",
        "code": ["p08-todo/src/todoReducer.js", "p08-todo/src/TodoItem.jsx", "p08-todo/src/App.jsx", "p08-todo/src/App.css"],
        "shots": [
            ("p08-1-list-and-duplicate", "Tasks with priority and due dates; duplicate task rejected"),
            ("p08-2-completed-filter", "Completed filter"),
            ("p08-3-search", "Searching tasks (one task was edited)"),
            ("p08-4-after-clear-and-reload", "After Clear completed and a page reload (data kept in localStorage)"),
        ],
    },
    {
        "aim": "Write a program to create a voting application using React JS",
        "desc": [
            "A student council election app with two tabs. On the Vote tab the voter enters a Voter ID and selects a "
            "candidate card. The ID format is checked (3 letters and 7 digits), and each ID can vote only once.",
            "The Results tab (a separate Results component that receives the candidates as props) shows the total votes, "
            "a bar for each candidate with the percentage, and the leader or a tie. The election data is kept in "
            "localStorage and can be reset.",
        ],
        "run": "npm install  →  npm run dev  (Vite + React project)",
        "code": ["p09-voting/src/App.jsx", "p09-voting/src/Results.jsx", "p09-voting/src/App.css"],
        "shots": [
            ("p09-1-vote-success", "Vote recorded"),
            ("p09-2-already-voted", "Same Voter ID trying to vote again"),
            ("p09-3-invalid-id", "Invalid Voter ID"),
            ("p09-4-results", "Results after 5 votes"),
        ],
    },
    {
        "aim": "Develop a travel log App. In which user can view/share travel experiences.",
        "desc": [
            "A full-stack app. The Express backend stores posts in a JSON file and provides APIs to list and search posts, "
            "share a new post, like a post and add a comment. Required fields are validated on the server.",
            "The React frontend (built with Vite and served by Express) shows all experiences newest first, lets the user "
            "search, open a form to share an experience with a rating, like posts and reply with comments. It is split "
            "into App, ShareForm and PostCard components.",
        ],
        "run": "cd p10-travel-log/client → npm run build  →  cd ..  →  node server.js  →  open http://localhost:3003",
        "code": ["p10-travel-log/server.js", "p10-travel-log/client/vite.config.js", "p10-travel-log/client/src/App.jsx",
                 "p10-travel-log/client/src/ShareForm.jsx", "p10-travel-log/client/src/PostCard.jsx",
                 "p10-travel-log/client/src/App.css"],
        "text_out": [("p10-console", "Server console"), ("p10-api", "API responses")],
        "shots": [
            ("p10-1-share-form-error", "Share form submitted empty; error returned by the server"),
            ("p10-2-feed", "New experience shared, liked and commented"),
            ("p10-3-search", "Searching stories for \"waterfall\""),
        ],
    },
    {
        "aim": "Develop an app that recommends the food as per nutrition requirements.",
        "desc": [
            "The user enters age, gender, weight, height, activity level, goal, diet type and whether they are diabetic. "
            "The app calculates BMI, BMR using the Mifflin-St Jeor equation, daily calories (BMR x activity factor, "
            "-500 kcal to lose weight, +300 kcal to gain muscle) and daily protein (1 g per kg, or 1.6 g per kg to gain muscle).",
            "The daily calories are split into breakfast 25%, lunch 35%, snack 10% and dinner 30%. For each meal the foods "
            "are filtered by diet (veg/non-veg) and by low glycaemic index for diabetics, ranked by protein per 100 kcal, "
            "and the portion (1 to 2 servings) is chosen to come close to the meal's calorie target. Two alternatives are shown.",
        ],
        "run": "npm install  →  npm run dev  (Vite + React project)",
        "code": ["p11-food/src/foods.js", "p11-food/src/nutrition.js", "p11-food/src/App.jsx", "p11-food/src/App.css"],
        "shots": [
            ("p11-1-veg-maintain", "21-year-old vegetarian male, maintain weight"),
            ("p11-2-diabetic-weight-loss", "45-year-old diabetic female, lose weight (only low-GI food)"),
            ("p11-3-nonveg-muscle-gain", "22-year-old non-vegetarian male, very active, gain muscle"),
        ],
    },
]

AMAZON_ENDPOINTS = [
    ("Open home page", "POST /_sec/verify", "Security check that the visitor is a real browser (bot protection)", "JSON"),
    ("Open home page", "GET /hz/rhf", "Recently viewed items / recommendations shown in the page footer", "JSON"),
    ("Open home page, scroll", "POST /dram/renderLazyLoadedStreaming", "Loads the lower parts of the page only when needed (lazy loading)", "Streaming JSON"),
    ("Type in search box", "GET /suggestions?prefix=lap...", "Search autocomplete; called again after every key press", "JSON"),
    ("Search results", "GET /cart/add-to-cart/get-cart-items, patc-config, patc-template", "Cart count and settings for the Add to Cart buttons on the results", "JSON / HTML"),
    ("Product page", "GET /gp/product/ajax/twisterDimensionSlotsDefault", "Product variations (colour, size, RAM) - Amazon calls this the \"twister\"", "Streaming JSON"),
    ("Product page", "GET /gp/product/ajax/emiMenueSVAjaxExperience", "EMI and payment offer details", "HTML fragment"),
    ("Product page", "POST /acp/.../cr-media-carousel", "Photos and videos from customer reviews", "JSON"),
    ("Product page", "POST /vap/ew/componentbuilder, subcomponent/vseplayer", "Builds the product video player", "HTML fragment"),
    ("Product page", "GET m.media-amazon.com/... .m3u8 / .ts", "Product video streamed in small parts (HLS) from the CDN", "Video"),
    ("Every page", "POST unagi.amazon.in/1/events/...", "Analytics: page load timings, search metrics, clicks", "JSON"),
    ("Every page", "sponsored-ads.amazon.in/px, amazon-adsystem.com/x/px, .../ad-events/loaded", "Advertising: records that a sponsored product was shown", "Pixel / 204"),
    ("Add to cart (not recorded - needs a click)", "POST /cart/add-to-cart/...", "Adds the product to the cart and returns the new cart count", "JSON"),
    ("Checkout, orders (not recorded - needs login)", "/gp/buy/..., /your-orders/...", "Address, payment and order history; protected by the session cookie", "HTML / JSON"),
]

INTERACTION = [
    "1. Server-side rendering first: the first request for a page returns a complete HTML document from the server, so "
    "the product, price and search results appear quickly. These document requests are not Fetch/XHR and are not in the log.",
    "2. Then AJAX for the rest: JavaScript in the page calls the APIs above with fetch()/XMLHttpRequest to load the parts "
    "that are needed later or change often (lazy sections, variations, EMI offers, cart count) and inserts the reply into "
    "the page without a reload.",
    "3. Two kinds of replies: some APIs send JSON data that the frontend turns into HTML (search suggestions), others "
    "send ready HTML fragments that are inserted directly (EMI menu, video player).",
    "4. GET is used to read data (suggestions, cart items) and POST to send data or trigger work on the server "
    "(security check, analytics events, building components).",
    "5. Session and security: requests carry cookies (session-id, ubid) so the backend knows the user and the cart "
    "without a login; /_sec/verify protects the site from bots.",
    "6. Separate services on separate hosts: static files and videos come from the CDN (m.media-amazon.com), analytics go "
    "to unagi.amazon.in and ads to amazon-adsystem.com. This is a microservice design: each backend service has its own API.",
    "7. Speed tricks: autocomplete is called on every key press with a small JSON reply, and lazy loading means the "
    "first page load is small.",
]

# ---------------------------------------------------------------- XML helpers


def rpr(bold=False, italic=False, size=24, font=BODY_FONT, color=None):
    parts = [f'<w:rFonts w:ascii="{font}" w:hAnsi="{font}" w:cs="{font}" w:eastAsia="{font}"/>']
    if bold:
        parts.append("<w:b/><w:bCs/>")
    if italic:
        parts.append("<w:i/>")
    if color:
        parts.append(f'<w:color w:val="{color}"/>')
    parts.append(f'<w:sz w:val="{size}"/><w:szCs w:val="{size}"/>')
    return "<w:rPr>" + "".join(parts) + "</w:rPr>"


def run(text, **kw):
    return f'<w:r>{rpr(**kw)}<w:t xml:space="preserve">{escape(text)}</w:t></w:r>'


def para(content, jc=None, before=0, after=120, keep_next=False, extra_ppr="", line=276, ind=""):
    ppr = []
    if keep_next:
        ppr.append("<w:keepNext/>")
    ppr.append(extra_ppr)
    ppr.append(f'<w:spacing w:before="{before}" w:after="{after}" w:line="{line}" w:lineRule="auto"/>')
    ppr.append(ind)  # schema order: pBdr, shd, spacing, ind, jc
    if jc:
        ppr.append(f'<w:jc w:val="{jc}"/>')
    return f'<w:p><w:pPr>{"".join(ppr)}</w:pPr>{content}</w:p>'


def page_break():
    return '<w:p><w:r><w:br w:type="page"/></w:r></w:p>'


def heading(text, size=28, before=200, after=80):
    return para(run(text, bold=True, size=size), before=before, after=after, keep_next=True)


BOX = ('<w:pBdr><w:top w:val="single" w:sz="4" w:space="4" w:color="A6A6A6"/>'
       '<w:left w:val="single" w:sz="4" w:space="4" w:color="A6A6A6"/>'
       '<w:bottom w:val="single" w:sz="4" w:space="4" w:color="A6A6A6"/>'
       '<w:right w:val="single" w:sz="4" w:space="4" w:color="A6A6A6"/></w:pBdr>'
       '<w:shd w:val="clear" w:color="auto" w:fill="F2F2F2"/>')
BOX_IND = '<w:ind w:left="113" w:right="113"/>'


def code_block(text, size=17):
    """Each line is its own paragraph; identical borders on consecutive paragraphs merge into one box."""
    lines = text.rstrip("\n").replace("\t", "  ").split("\n")
    out = []
    for line in lines:
        out.append(para(run(line if line else " ", size=size, font=CODE_FONT), after=0, line=240, extra_ppr=BOX, ind=BOX_IND))
    out.append(para("", after=120))
    return "".join(out)


# ---------------------------------------------------------------- images

images = []  # (rId, target name, source path)


def png_size(path):
    with open(path, "rb") as f:
        head = f.read(24)
    return struct.unpack(">II", head[16:24])


def image(path, caption, fig_no):
    rid = f"rIdImg{len(images) + 1}"
    name = f"lab_{len(images) + 1}.png"
    images.append((rid, name, path))
    w, h = png_size(path)
    cx = TEXT_WIDTH_EMU
    cy = int(cx * h / w)
    if cy > MAX_IMG_HEIGHT_EMU:
        cy = MAX_IMG_HEIGHT_EMU
        cx = int(cy * w / h)
    n = len(images)
    drawing = (
        f'<w:r><w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0">'
        f'<wp:extent cx="{cx}" cy="{cy}"/><wp:docPr id="{1000 + n}" name="Picture {n}"/>'
        '<wp:cNvGraphicFramePr><a:graphicFrameLocks xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" noChangeAspect="1"/></wp:cNvGraphicFramePr>'
        '<a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">'
        '<a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
        '<pic:pic xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture">'
        f'<pic:nvPicPr><pic:cNvPr id="{1000 + n}" name="{name}"/><pic:cNvPicPr/></pic:nvPicPr>'
        f'<pic:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
        f'<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>'
        '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom>'
        '<a:ln w="6350"><a:solidFill><a:srgbClr val="A6A6A6"/></a:solidFill></a:ln></pic:spPr>'
        "</pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r>"
    )
    return (para(drawing, jc="center", after=60, keep_next=True)
            + para(run(f"Figure {fig_no}: {caption}", italic=True, size=20), jc="center", after=240))


# ---------------------------------------------------------------- tables

def table(rows, widths, header_fill="D9D9D9", size=18):
    total = sum(widths)
    grid = "".join(f'<w:gridCol w:w="{w}"/>' for w in widths)
    border = ('<w:tblBorders>' + "".join(
        f'<w:{s} w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
        for s in ("top", "left", "bottom", "right", "insideH", "insideV")) + "</w:tblBorders>")
    xml = [f'<w:tbl><w:tblPr><w:tblW w:w="{total}" w:type="dxa"/><w:jc w:val="center"/>{border}'
           '<w:tblLayout w:type="fixed"/><w:tblCellMar><w:left w:w="80" w:type="dxa"/><w:right w:w="80" w:type="dxa"/>'
           f'</w:tblCellMar></w:tblPr><w:tblGrid>{grid}</w:tblGrid>']
    for i, row in enumerate(rows):
        head = i == 0
        xml.append("<w:tr>" + ('<w:trPr><w:tblHeader/></w:trPr>' if head else ""))
        for text, w in zip(row, widths):
            shd = f'<w:shd w:val="clear" w:color="auto" w:fill="{header_fill}"/>' if head else ""
            xml.append(f'<w:tc><w:tcPr><w:tcW w:w="{w}" w:type="dxa"/>{shd}</w:tcPr>'
                       + para(run(text, bold=head, size=size), after=40, before=40, line=240) + "</w:tc>")
        xml.append("</w:tr>")
    xml.append("</w:tbl>")
    return "".join(xml) + para("", after=120)


# ---------------------------------------------------------------- practical sections

def practical(no, p, fig):
    x = [page_break()]
    x.append(f'<w:p><w:pPr><w:pBdr><w:bottom w:val="single" w:sz="8" w:space="4" w:color="000000"/></w:pBdr>'
             f'<w:spacing w:after="200"/><w:jc w:val="center"/></w:pPr>'
             f'<w:bookmarkStart w:id="{100 + no}" w:name="Practical{no}"/>'
             f'{run(f"PRACTICAL - {no}", bold=True, size=32)}<w:bookmarkEnd w:id="{100 + no}"/></w:p>')
    x.append(para(run("Aim: ", bold=True) + run(p["aim"]), jc="both", after=160))

    x.append(heading("Description:", size=24, before=80))
    for d in p["desc"]:
        x.append(para(run(d), jc="both"))
    x.append(para(run("How to run: ", bold=True) + run(p["run"], font=CODE_FONT, size=20), after=160))

    x.append(heading("Code:", size=24))
    for rel in p["code"]:
        text = (ROOT / rel).read_text(encoding="utf-8")
        x.append(para(run(rel.split("/", 1)[1] if "/" in rel else rel, bold=True, size=22, color="1F3864"),
                      after=60, before=120, keep_next=True))
        x.append(code_block(text))

    x.append(page_break())
    x.append(heading("Output:", size=24, before=0))
    for name, label in p.get("text_out", []):
        x.append(para(run(label, bold=True, size=22), after=60, keep_next=True))
        x.append(code_block((OUTPUTS / f"{name}.txt").read_text(encoding="utf-8"), size=16))
    for name, caption in p["shots"]:
        x.append(image(SHOTS / f"{name}.png", caption, fig))
        fig += 1

    if p.get("analysis"):
        x.append(heading("Analysis of the API endpoints:", size=24))
        rows = [("User action", "Endpoint (method and path)", "Used for", "Reply")] + AMAZON_ENDPOINTS
        x.append(table(rows, [1700, 2900, 3200, 1200]))
        x.append(heading("How the frontend interacts with the backend:", size=24))
        for line in INTERACTION:
            x.append(para(run(line), jc="both"))
        x.append(para(run("Conclusion: ", bold=True) + run(
            "Amazon is not one big API. The page is rendered on the server and then many small APIs, each owned by a "
            "different backend service, fill in the details with AJAX calls. The Network tab (or a script like the one "
            "above) shows the method, URL, status and response type of each call, which tells us what each endpoint is for."),
            jc="both"))
    return "".join(x), fig


# ---------------------------------------------------------------- assemble

def build():
    work = ROOT / ".build"
    shutil.rmtree(work, ignore_errors=True)
    with zipfile.ZipFile(TEMPLATE) as z:
        z.extractall(work)
    doc_path = work / "word" / "document.xml"
    doc = doc_path.read_text(encoding="utf-8")

    # Index: put a PAGEREF field in the "Page No." cell of rows 1-11
    def fill_row(m):
        row = m.group(0)
        num = int(re.search(r"<w:t>(\d+)\.</w:t>", row).group(1))
        cells = re.findall(r"<w:tc>.*?</w:tc>", row, re.S)
        page_cell = cells[2]
        field = (f'<w:fldSimple w:instr=" PAGEREF Practical{num} \\h ">{run("0", size=24)}</w:fldSimple>')
        new_cell = page_cell.replace("</w:pPr></w:p>", "</w:pPr>" + field + "</w:p>", 1)
        new_cell = new_cell.replace('<w:pStyle w:val="TableParagraph"/>', '<w:pStyle w:val="TableParagraph"/><w:jc w:val="center"/>', 1)
        return row.replace(page_cell, new_cell, 1)

    doc = re.sub(r"<w:tr [^>]*>(?:(?!</w:tr>).)*?<w:t>\d+\.</w:t>.*?</w:tr>", fill_row, doc, flags=re.S)
    assert doc.count("PAGEREF") == 11, doc.count("PAGEREF")

    # Section 1 (cover, certificate, index) ends here; section 2 (practicals) gets header, footer and page numbers from 1
    body_end = doc.rindex("<w:sectPr")
    sect1 = ('<w:p><w:pPr><w:sectPr><w:pgSz w:w="11906" w:h="16838"/>'
             '<w:pgMar w:top="851" w:right="1440" w:bottom="1440" w:left="1440" w:header="708" w:footer="708" w:gutter="0"/>'
             '<w:cols w:space="708"/><w:docGrid w:linePitch="360"/></w:sectPr></w:pPr></w:p>')

    fig = 1
    sections = []
    for i, p in enumerate(P, start=1):
        xml, fig = practical(i, p, fig)
        sections.append(xml)
    content = "".join(sections)
    content = content.replace(page_break(), "", 1)  # the new section already starts on a new page

    final_sect = ('<w:sectPr><w:headerReference w:type="default" r:id="rIdHdr1"/>'
                  '<w:footerReference w:type="default" r:id="rIdFtr1"/>'
                  '<w:pgSz w:w="11906" w:h="16838"/>'
                  '<w:pgMar w:top="1134" w:right="1440" w:bottom="1134" w:left="1440" w:header="567" w:footer="567" w:gutter="0"/>'
                  '<w:pgNumType w:start="1"/><w:cols w:space="708"/><w:docGrid w:linePitch="360"/></w:sectPr>')
    doc = doc[:body_end] + sect1 + content + final_sect + "</w:body></w:document>"
    doc_path.write_text(doc, encoding="utf-8")

    ns = ('xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
          'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"')
    rule = '<w:pBdr><w:bottom w:val="single" w:sz="4" w:space="1" w:color="000000"/></w:pBdr>'
    header = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:hdr {ns}>'
              f'<w:p><w:pPr><w:pStyle w:val="Header"/>{rule}<w:tabs><w:tab w:val="clear" w:pos="4513"/><w:tab w:val="right" w:pos="9026"/></w:tabs></w:pPr>'
              f'{run("Ahmedabad Institute of Technology", size=18, italic=True)}<w:r><w:tab/></w:r>'
              f'{run("Full Stack Development (BC05001051)", size=18, italic=True)}</w:p></w:hdr>')
    footer = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:ftr {ns}>'
              f'<w:p><w:pPr><w:pStyle w:val="Footer"/><w:pBdr><w:top w:val="single" w:sz="4" w:space="1" w:color="000000"/></w:pBdr>'
              f'<w:tabs><w:tab w:val="clear" w:pos="4513"/><w:tab w:val="right" w:pos="9026"/></w:tabs></w:pPr>'
              f'{run("Enrolment No.: ________________", size=18)}<w:r><w:tab/></w:r>{run("Page ", size=18)}'
              f'<w:fldSimple w:instr=" PAGE ">{run("1", size=18)}</w:fldSimple></w:p></w:ftr>')
    (work / "word" / "header1.xml").write_text(header, encoding="utf-8")
    (work / "word" / "footer1.xml").write_text(footer, encoding="utf-8")

    media = work / "word" / "media"
    rels = []
    for rid, name, src in images:
        shutil.copy(src, media / name)
        rels.append(f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/{name}"/>')
    rels.append('<Relationship Id="rIdHdr1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/header" Target="header1.xml"/>')
    rels.append('<Relationship Id="rIdFtr1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/footer" Target="footer1.xml"/>')
    rels_path = work / "word" / "_rels" / "document.xml.rels"
    rels_path.write_text(rels_path.read_text(encoding="utf-8").replace("</Relationships>", "".join(rels) + "</Relationships>"),
                         encoding="utf-8")

    ct_path = work / "[Content_Types].xml"
    ct = ct_path.read_text(encoding="utf-8")
    ct = ct.replace('<Default Extension="jpeg"', '<Default Extension="png" ContentType="image/png"/><Default Extension="jpeg"')
    ct = ct.replace("</Types>",
                    '<Override PartName="/word/header1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.header+xml"/>'
                    '<Override PartName="/word/footer1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml"/>'
                    "</Types>")
    ct_path.write_text(ct, encoding="utf-8")

    if OUT.exists():
        OUT.unlink()
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(work.rglob("*")):
            if f.is_file():
                z.write(f, f.relative_to(work).as_posix())
    shutil.rmtree(work)
    print(f"Wrote {OUT} with {len(images)} screenshots")


if __name__ == "__main__":
    build()
