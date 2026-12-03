# Permanent Website Hosting, GitHub & LinkedIn Guide

Your project now runs in **Dual-Mode**:
- **Local / Cloud Python Mode (`python app.py`):** Uses Python + SQLite backend (`predictor.py`, `database.py`, `server.py`).
- **Permanent Static Web Mode:** When hosted on **GitHub Pages** or **Netlify**, `static/script.js` automatically runs in the browser with `localStorage` persistence—every button, chart, What-If simulator, Undo, and CSV export works live without localhost!

---

## 1. Push to GitHub & Get a Permanent GitHub Pages URL (Free)

1. Create a new **empty** repository on GitHub named `smart-attendance-predictor` (do not initialize with README/license).
2. Open PowerShell inside `Smart_Attendance_Predictor` and run:
```bash
git init
git add .
git commit -m "Initial commit: Smart Attendance Predictor (Dual-Mode Web + Python)"
git branch -M main
git remote add origin https://github.com/<YOUR-USERNAME>/smart-attendance-predictor.git
git push -u origin main
```
3. In your GitHub repository, open **Settings -> Pages -> Build and deployment -> Source** and select **GitHub Actions**.
4. Wait ~30 seconds for `.github/workflows/pages.yml` to finish. Your permanent public website will go live at:
   `https://<YOUR-USERNAME>.github.io/smart-attendance-predictor/`

---

## 2. Alternative Permanent URLs (Optional)
- **Fastest 10-Second URL (Netlify Drop):** Visit `https://app.netlify.com/drop` and drag-and-drop the `static/` folder to get an instant permanent `https://<name>.netlify.app` URL.
- **Live Python + SQLite Cloud URL (Render):** Connect your GitHub repo on `https://render.com` — `render.yaml` is already included, giving you a permanent `https://smart-attendance-predictor.onrender.com` URL running `python app.py`.

---

## 3. LinkedIn Post Template (Include Both Live Website & GitHub!)

> Excited to share our 1st-Year B.Tech CSE Python Project: **Smart Attendance Predictor**!
>
> Maintaining the mandatory **75% attendance rule** across 6+ subjects can get stressful—especially figuring out *"Can I safely miss tomorrow's lecture?"* or *"How many classes in a row do I need to recover?"*
>
> We built a **zero-dependency Python + SQLite web app** with a **live interactive website**:
>
> - **Live Website:** `https://paraskharband0.github.io/smart-attendance-predictor/`
> - **GitHub Source Code:** `https://github.com/paraskharband0/smart-attendance-predictor`
>
> **Key Features:**
> - Exact **Safe Bunk** & **Consecutive Recovery** predictions
> - Live **"What-If" Simulator** with interactive sliders
> - One-click **`+ Present` / `+ Absent`** tracking, **Undo**, **Dark Mode**, and **CSV Export**
> - Automated unit & API tests (`unittest`)
>
> **Team Members:**
> - **Paras** (`S26CSEU2330`) — Prediction Engine (`predictor.py`)
> - **Ankita** (`S26CSEU2339`) — SQLite Database (`database.py`)
> - **Sriyansh** (`S26CSEU2403`) — HTTP Server & API (`server.py`, `app.py`)
> - **Riddhish** (`S26CSEU2354`) — Dashboard UI (`static/`)
>
> `#Python #BTechCSE #StudentProject #WebDevelopment #SQLite #OpenSource #FirstYearProject`
