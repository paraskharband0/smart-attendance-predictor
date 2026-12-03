# Smart Attendance Predictor

![Python](https://img.shields.io/badge/Python-3.8%2B-3776AB?logo=python&logoColor=white)
![Dependencies](https://img.shields.io/badge/Dependencies-Zero%20(Stdlib%20Only)-10B981)
![Database](https://img.shields.io/badge/Database-SQLite3-003B57?logo=sqlite&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-4F46E5)

**Course:** B.Tech Computer Science & Engineering (1st Year) — Python Programming Project  
**Selected Topic:** #3 — Smart Attendance Predictor

## Features
- **Overall Attendance Ring Gauge:** Instant percentage overview with Safe / Borderline / Shortage breakdown.
- **Exact Bunk & Recovery Predictor:** Calculates exact classes you can safely skip (`can_skip`) or consecutive classes needed (`must_attend`) for any configurable target % (default `75%`).
- **Live "What-If" Simulator:** Interactive sliders to preview your projected percentage before attending or missing upcoming lectures.
- **One-Click Attendance & Undo:** `+ Present` / `+ Absent` updates `sqlite3` in real time with full action history and Undo support.
- **Comparison Chart, Dark/Light Theme & CSV Export:** Export full reports via `/api/export/csv`.

## Project Structure
```text
Smart_Attendance_Predictor/
├── app.py                        # Entry point (auto-selects port & opens browser)
├── predictor.py                  # Core math, risk classifier & What-If simulator
├── database.py                   # SQLite schema, CRUD operations, undo & demo seed
├── server.py                     # ThreadingHTTPServer, REST API & CSV export
├── static/
│   ├── index.html                # Dashboard layout
│   ├── styles.css                # Light/Dark theme & responsive styling
│   └── script.js                 # Frontend state & interactive UI controller
├── tests/
│   └── test_predictor.py         # Unit & HTTP API integration tests
├── Project_Report.docx           # Formal Microsoft Word project report
├── Project_Report.html           # Printable / PDF-ready HTML report
├── LINKEDIN_AND_GITHUB_GUIDE.md  # Git push commands & LinkedIn post templates
├── requirements.txt              # Zero external dependencies note
├── run_project.bat               # One-click Windows launcher
├── LICENSE                       # MIT License
└── .gitignore
```

## Team Members
| S.No | Name | Enrollment No. | Assigned Module |
| :--- | :--- | :--- | :--- |
| 1 | **Paras** | `S26CSEU2330` | Core Prediction Engine (`predictor.py`) |
| 2 | **Ankita** | `S26CSEU2339` | SQLite Database & Seeding (`database.py`) |
| 3 | **Sriyansh** | `S26CSEU2403` | Built-in Web Server & REST API (`server.py`, `app.py`) |
| 4 | **Riddhish** | `S26CSEU2354` | Modern Interactive Dashboard UI (`static/`) |

---

## Why This Project?
- **Zero External Dependencies:** Built 100% with the Python Standard Library (`http.server`, `sqlite3`, `json`, `csv`, `math`, `webbrowser`) + HTML/CSS/JavaScript. No `pip install` needed on lab computers!
- **Instant Live Demo:** Preloaded with 6 realistic 1st-year B.Tech CSE subjects showing **Safe Zone**, **Borderline**, and **Shortage Risk** states immediately on launch.
- **Practical Math:** Clearly predicts exact **Safe Bunks Available** and **Consecutive Classes Required** to satisfy the mandatory 75% attendance criterion.

---

## How to Run
### Option 1: Permanent Live Website (No Localhost Needed)
- **GitHub Pages (Live Website):** https://paraskharband0.github.io/smart-attendance-predictor/
- **GitHub Repository:** https://github.com/paraskharband0/smart-attendance-predictor
- **Netlify Drop:** Drag and drop the `static/` folder onto `https://app.netlify.com/drop` for an instant HTTPS link.
- **Render (Python Server):** Deploy directly via `render.yaml`.

### Option 2: Double-Click Locally (Windows)
Double-click `run_project.bat` inside the project folder. Your default browser will open automatically.

### Option 3: Command Line / Terminal
```bash
python app.py
```
Then open `http://127.0.0.1:8000/` in any browser (if it doesn't open automatically).

### Run Automated Tests
```bash
python -m unittest discover -s tests -v
```

---

## 5-Minute Live Presentation Script (1 Minute Per Member + Q&A)

### 1. Paras (`S26CSEU2330`) — Problem & Prediction Math (~1 min)
- **Say:** "Good morning! Our project is the **Smart Attendance Predictor**. Every B.Tech student must maintain 75% attendance, and calculating how many classes we can miss or must attend manually for 6 subjects is tedious. In `predictor.py`, I implemented two simple formulas:
  - When attendance is above 75%, `can_skip = floor((100*A - R*T) / R)` tells how many classes you can safely bunk.
  - When attendance is below 75%, `must_attend = ceil((R*T - 100*A) / (100 - R))` tells how many consecutive classes you must attend to recover."
- **Show:** Point to **PHY104 (Engineering Physics at 66.67%)** and **CSE101 (87.5%)** on screen.

### 2. Ankita (`S26CSEU2339`) — Database & Persistence (~1 min)
- **Say:** "In `database.py`, I used Python's built-in `sqlite3` database so attendance records, target settings, and action logs are saved permanently in `attendance.db`. Every click updates SQLite and creates a timestamped entry in `attendance_logs`, which also enables our **Undo** and **Reset Demo** features."
- **Show:** Click **+ Present** twice on Physics (`PHY104`) to show the percentage rising live, then click **Undo** to revert it cleanly.

### 3. Sriyansh (`S26CSEU2403`) — Web Server & API (~1 min)
- **Say:** "To avoid installation issues on lab PCs, `server.py` uses Python's built-in `ThreadingHTTPServer` to serve both our frontend and JSON REST APIs—including `/api/dashboard`, `/api/simulate`, and `/api/export/csv`—with zero external libraries."
- **Show:** Click **Export CSV** to download `attendance_report.csv` and briefly mention `app.py` auto-selects an open port and opens the browser.

### 4. Riddhish (`S26CSEU2354`) — Interactive Dashboard & Simulator (~1 min)
- **Say:** "In `static/`, I designed a responsive dashboard featuring an SVG attendance ring gauge, subject comparison bars with a 75% threshold marker, status filters, light/dark theme toggle, and a live **What-If Predictor**."
- **Show:** Move the **"What-If" Predictor** sliders (e.g., *Attend next 8 classes* for Physics) to show it reaching 75%, and toggle the Dark/Light mode icon.

---

## Common Viva Questions & Short Answers
1. **Why did you use `http.server` instead of Flask/Django?**  
   Because `http.server` is part of Python's standard library, so our project runs immediately on any computer with Python installed without needing internet or `pip install`.
2. **Why did you choose SQLite?**  
   SQLite (`sqlite3`) is serverless, built into Python, stores everything in a single portable `attendance.db` file, and supports SQL queries and foreign keys.
3. **How do you prevent division-by-zero when a subject has 0 classes?**  
   In `predictor.py`, `analyze_subject()` checks `if total == 0:` first and returns `0.0%` with status `NO_DATA`.
4. **How is the bunk prediction formula derived?**  
   We solve $\frac{A}{T + k} \ge \frac{R}{100}$ for integer $k$, giving $k = \lfloor (100A - RT)/R \rfloor$.
