# Full Stack Development (BC05001051) – Lab Manual

`FSD-Lab-Manual.docx` (and `.pdf`) is the lab manual. It is built on the college template
`docs/format for LAB Manual (1).docx` and covers all 11 practicals, each with Aim, Description, Code and Output.

| # | Folder | Stack |
|---|--------|-------|
| 1 | `p01-website` | HTML, CSS, JavaScript |
| 2 | `p02-chat` | HTML, CSS, JavaScript (localStorage) |
| 3 | `p03-quiz` | Node.js + Express API, HTML/JS frontend |
| 4 | `p04-login` | React (Vite) |
| 5 | `p05-api-analysis` | Playwright script that records amazon.in API calls |
| 6 | `p06-event-app` | React |
| 7 | `p07-event-backend` | Node.js + Express, geolocation, HTML/JS frontend |
| 8 | `p08-todo` | React (useReducer, localStorage) |
| 9 | `p09-voting` | React |
| 10 | `p10-travel-log` | Express API + React client |
| 11 | `p11-food` | React |

## Running a practical

```bash
npm install                       # once, in lab-manual/ (shared by all practicals)
npx vite p04-login                # any React practical: dev server
node p03-quiz/server.js           # Node practicals: 3001 quiz, 3002 events, 3003 travel log
npx vite build p10-travel-log/client && node p10-travel-log/server.js
```

## Rebuilding the manual

```bash
for p in p04-login p06-event-app p08-todo p09-voting p10-travel-log/client p11-food; do npx vite build $p; done
node scripts/capture.mjs          # screenshots/ and outputs/ (needs Google Chrome)
python scripts/build_manual.py    # writes FSD-Lab-Manual.docx
```

Then run the commands in `scripts/finish_in_word.ps1` in PowerShell. They make Word fill in the index page
numbers and export the PDF. `node p05-api-analysis/network-logger.mjs > p05-api-analysis/network-log.txt`
re-records the Amazon log (Chrome opens in a visible window).

Fill in the student name, enrolment number, class, term and the certificate blanks by hand
(the footer also has an "Enrolment No." blank).
