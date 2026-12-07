# ATS Resume Analyzer

A lightweight Django web application that evaluates how well a resume matches a job description using **spaCy** (`en_core_web_sm`) for keyword/entity extraction and **scikit-learn TF-IDF cosine similarity** for content alignment—designed to run comfortably on low-resource hosting (512 MB RAM tiers).

## Features

- **User Accounts & Profiles:** Registration, sign-in/sign-out, editable profile (`target_role`, `bio`), personal ATS stats, and one-click history cleanup.
- **User-Scoped Resume History:** Searchable and score-filtered history (`80%+`, `60–79%`, `<60%`) with pagination and individual record deletion.
- **ATS Score & TF-IDF Similarity:** Combines keyword coverage (70%) and n-gram TF-IDF cosine similarity (30%) without heavy PyTorch/Transformer memory overhead.
- **Keyword Gap Detection:** Highlights matched and missing skills/terms (including punctuation-sensitive terms like `C++`, `C#`, `.NET`, and `CI/CD`) with click-to-copy tags.
- **Candidate Info Extraction:** Detects candidate name, email, and US/international phone numbers.
- **Multi-Format Parsing:** Supports `.pdf` (`pypdf`), `.docx` (paragraphs + tables via `python-docx`), and `.txt` (with encoding fallbacks).
- **Stateless JSON API & Health Check:** `POST /api/analyze/` for programmatic analysis and `GET /health/` for deployment probes.

---

## Project Structure

```text
ATS-resume-Analyzer/
├── .gitignore
├── README.md
├── render.yaml                  # One-click Render Blueprint (web + free PostgreSQL)
└── ats_optimizer/
    ├── .env.example
    ├── Procfile
    ├── build.sh
    ├── manage.py
    ├── requirements.txt
    ├── ats_optimizer/
    │   ├── settings/
    │   │   ├── __init__.py
    │   │   ├── base.py
    │   │   ├── dev.py
    │   │   └── prod.py
    │   ├── urls.py
    │   ├── wsgi.py
    │   └── asgi.py
    ├── accounts/                # Auth, registration, and user profile management
    │   ├── forms/
    │   ├── migrations/
    │   ├── tests/
    │   ├── views/
    │   ├── models.py
    │   ├── signals.py
    │   └── urls.py
    ├── analyzer/                # Resume parsing, NLP matching, scoring & history
    │   ├── forms/
    │   ├── migrations/
    │   ├── tests/
    │   ├── utils/
    │   │   ├── extractors/
    │   │   ├── nlp/
    │   │   └── scoring/
    │   ├── views/
    │   ├── models.py
    │   ├── services.py
    │   └── urls.py
    ├── static/
    │   ├── css/
    │   └── js/
    └── templates/
        ├── accounts/
        ├── analyzer/
        ├── base/
        └── partials/
```

---

## How to Start the App Locally

### Prerequisites
- Python **3.10+**
- `pip` and `venv`

### Step-by-Step Local Startup

1. **Clone the repository and open the project folder:**
   ```bash
   git clone https://github.com/sreejit14/ATS-resume-Analyzer.git
   cd ATS-resume-Analyzer
   ```

2. **Create and activate a virtual environment:**
   - **Windows (PowerShell):**
     ```powershell
     python -m venv .venv
     .venv\Scripts\Activate.ps1
     ```
   - **macOS / Linux:**
     ```bash
     python3 -m venv .venv
     source .venv/bin/activate
     ```

3. **Install dependencies and download the small spaCy model:**
   ```bash
   cd ats_optimizer
   pip install -r requirements.txt
   python -m spacy download en_core_web_sm
   ```

4. **Apply database migrations:**
   ```bash
   python manage.py migrate
   ```

5. **(Optional) Create an admin superuser for `/admin/`:**
   ```bash
   python manage.py createsuperuser
   ```

6. **Start the development server:**
   ```bash
   python manage.py runserver
   ```

7. **Open in your browser:**
   - Landing page: `http://127.0.0.1:8000/`
   - Sign up / Create profile: `http://127.0.0.1:8000/accounts/register/`
   - Sign in: `http://127.0.0.1:8000/accounts/login/`
   - Upload & analyze resume: `http://127.0.0.1:8000/upload/`
   - Analysis history: `http://127.0.0.1:8000/history/`
   - Health check: `http://127.0.0.1:8000/health/`

8. **Run the automated test suite:**
   ```bash
   python manage.py test -v 2
   ```

---

## How to Deploy a Live Demo Link (Render)

This repository includes [render.yaml](render.yaml), [ats_optimizer/build.sh](ats_optimizer/build.sh), and [ats_optimizer/Procfile](ats_optimizer/Procfile) preconfigured for low-resource deployment on **Render** (512 MB RAM free tier).

### Option A: Blueprint Deploy (Recommended)
1. **Commit and push** all your changes to GitHub (`main` branch).
2. Sign in to [Render](https://render.com) with your GitHub account.
3. Click **New + → Blueprint** and select your `ATS-resume-Analyzer` repository.
4. Render automatically reads `render.yaml`, provisions a free PostgreSQL database (`ats-analyzer-db`) and web service (`ats-resume-analyzer`), sets `DJANGO_ENV=production` and `SECRET_KEY`, runs `bash build.sh`, and starts Gunicorn.
5. Once the build finishes, Render gives you a live HTTPS URL (e.g., `https://ats-resume-analyzer.onrender.com`) you can share on your resume, GitHub README, and interview!

### Option B: Manual Web Service on Render
If deploying manually instead of via Blueprint:
- **Root Directory:** `ats_optimizer`
- **Build Command:** `bash build.sh`
- **Start Command:** `gunicorn ats_optimizer.wsgi:application --workers 1 --threads 2 --max-requests 200 --max-requests-jitter 20 --timeout 120`
- **Health Check Path:** `/health/`
- **Environment Variables:**
  - `DJANGO_ENV=production`
  - `SECRET_KEY=<long-random-secret>`
  - `DATABASE_URL=<postgres-connection-url>` (recommended; otherwise SQLite resets on redeploy)
  - `RENDER_EXTERNAL_HOSTNAME` (set automatically by Render) or `ALLOWED_HOSTS` (comma-separated)

### Interview Demo Tips
- **Warm up the free instance before your interview:** Render's free tier sleeps after 15 minutes of inactivity and takes ~30–50 seconds on the first request. Open `/health/` or `/` 2–3 minutes before your interview call so the live link loads instantaneously.
- **Pre-create a demo account:** Register a test profile on the live URL beforehand and run 1–2 sample resume analyses so your history page and profile stats are ready to showcase immediately.
