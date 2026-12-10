# GlowGuide

AI-powered skincare assistant app.

## Structure

```text
skincare_new/
frontend/          Vite + React app
  public/
  src/
  package.json
  vite.config.js

backend/           FastAPI app
  main.py
  routes/
  models/
  services/
  requirements.txt
```

## Run frontend

```powershell
cd frontend
npm install
npm run dev
```

## Run backend

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn main:app --reload
```
