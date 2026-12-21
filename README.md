# CivicFix

Needs Python 3.10+ and Node 18+.

## Backend (terminal 1)
    cd backend
    python -m venv venv
    venv\Scripts\activate        (Mac/Linux: source venv/bin/activate)
    pip install -r requirements.txt
    uvicorn app.main:app --reload
API docs: http://127.0.0.1:8000/docs

## Frontend (terminal 2)
    cd frontend
    npm install
    npm run dev
Open http://localhost:5173

## Officer account
Register in the app, then in backend (venv active): python make_officer.py you@example.com

## Model (optional at first)
Add photos as described in ml/train.py, then inside the backend venv:
    pip install -r ../ml/requirements.txt
    python ../ml/train.py
Restart the backend. Without a model the AI label is "unsure".

## PostgreSQL (later)
    pip install "psycopg[binary]"
Set DATABASE_URL=postgresql+psycopg://USER:PASSWORD@localhost:5432/civicfix

## Not included yet
PostGIS, database migrations, status history, after-photos, admin role, Docker, deployment, tests.
