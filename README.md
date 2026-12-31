# Spec Wise

Compare specs and prices of gadgets to make smarter buying decisions (React + FastAPI + Supabase).

## Repository Structure

- `frontend/` — React + TypeScript + Vite web app
- `backend/` — FastAPI backend (`backend/app/main.py`) & Supabase migrations (`backend/supabase/migrations/`)
- `.env.example` — Template for required environment variables (copy to `.env`; never commit `.env`)

## Branch & Environment Strategy

- **Branches:**
  - `main` — Production code only (PRs from `staging` only)
  - `staging` — Shared integration branch
  - `feature/*` — Developer feature branches (e.g., `feature/rohit-price-comparison`, `feature/amisha-product-discovery`)
- **Environments:** Separate Supabase projects and hosting deployments for **Development**, **Staging**, and **Production**.

## Prerequisites

- Node.js LTS + npm
- Python 3.12+ (keep minor version aligned across developers)
- Git

## Local Setup

### 1. Environment Variables
Copy `.env.example` to `.env` in the repository root and fill in the **Development** Supabase values (`SUPABASE_URL`, `SUPABASE_ANON_KEY`, `SUPABASE_SERVICE_ROLE_KEY`, `VITE_API_BASE_URL`, `VITE_SUPABASE_URL`, `VITE_SUPABASE_ANON_KEY`).

### 2. Backend (FastAPI)
```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```
- API Docs: `http://localhost:8000/docs`
- Health Check: `http://localhost:8000/health`

### 3. Frontend (React)
```powershell
cd frontend
npm install
npm run dev
```
- App URL: `http://localhost:5173`