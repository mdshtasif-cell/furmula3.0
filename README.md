# FurMula3 Management System

A Pet Adoption, Veterinary & Pet Shop Management System built with **FastAPI** (backend), **Streamlit** (admin dashboard), and **MySQL** (database).

## Project Structure

- `main.py` — FastAPI REST API server
- `app.py` — Streamlit web dashboard
- `schema.sql` — MySQL database schema (`FurMula3`)
- `requirements.txt` — Python dependencies
- `.env.example` — Environment variables template
- `Procfile` — Process start command for cloud hosting (Render / Railway / Heroku)

---

## Deploying Live (Outside Localhost)

To run this as a live public website instead of `localhost`, deploy the 3 parts separately:

### Step 1: Cloud MySQL Database
1. Create a free MySQL database on **Aiven**, **Railway**, **Clever Cloud**, or **FreeSQLDatabase**.
2. Import `schema.sql` into that database to create the `FurMula3` tables.
3. Note down the connection details: `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD`, `DB_NAME`.

### Step 2: Deploy FastAPI Backend (`main.py`)
Deploy this GitHub repository to **Render** (Web Service) or **Railway**:
- **Build Command:** `pip install -r requirements.txt`
- **Start Command:** `uvicorn main:app --host 0.0.0.0 --port $PORT`
- **Environment Variables:**
  - `DB_HOST`
  - `DB_PORT`
  - `DB_USER`
  - `DB_PASSWORD`
  - `DB_NAME`
- After deployment, copy your live backend URL (e.g. `https://furmula3-api.onrender.com`).

### Step 3: Deploy Streamlit Website (`app.py`)
Deploy this same repository on **Streamlit Community Cloud** (`https://share.streamlit.io`):
- **Main file path:** `app.py`
- **Secrets** (in App Settings -> Secrets):
  ```toml
  API_BASE_URL = "https://furmula3-api.onrender.com"
  ```
- Now your Streamlit dashboard will run as a separate live website connected to your live FastAPI backend and Cloud MySQL database!

---

## Local Setup (Optional)

1. Start MySQL (XAMPP) and import `schema.sql`.
2. Install dependencies:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```
3. Run backend and frontend:
   ```bash
   uvicorn main:app --reload
   streamlit run app.py
   ```

### Default Admin Login (`app.py`)
- **Username:** `admin`
- **Password:** `1234`
