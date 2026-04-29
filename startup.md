# MarketMind AI — Startup Guide

Follow these steps to run the MarketMind AI platform on your machine.

## Prerequisites
- **Python 3.11+** (Windows 13 recommended)
- **Node.js 18+** & npm
- **API Keys**: You will need a Gemini API Key and NewsAPI Key (see `.env.example`)

---

## 🚀 Easy Startup (Windows)
1. **Unzip** the project.
2. Double-click `run_backend.bat` in the root folder.
   - Select **[2] DEMO MODE** to see the app working instantly with mock data.
   - Select **[1] NORMAL MODE** for real market data (requires valid API keys).

---

## 🛠️ Manual Startup

### 1. Backend Setup
```powershell
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python fast_train.py  # One-time model initialization
```

### 2. Configure Environment
1. Copy `backend/.env.example` to `backend/.env` and add your keys.
2. Copy `frontend/.env.local.example` to `frontend/.env.local`.

### 3. Run Backend
```powershell
# Port 8001 is mandatory to avoid SSL conflicts on port 8000
uvicorn main:app --host 127.0.0.1 --port 8001
```

### 4. Run Frontend
```powershell
cd frontend
npm install
npm run dev
```

---

## 📍 Access Links
- **Web App**: [http://localhost:3000](http://localhost:3000)
- **API Docs**: [http://localhost:8001/docs](http://localhost:8001/docs)
- **Health Check**: [http://localhost:8001/api/health](http://localhost:8001/api/health)

*(Note: If you are rate-limited by Yahoo Finance, use DEMO_MODE=True in your env or via the bat script.)*
