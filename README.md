<<<<<<< HEAD
# MarketMind AI - Project README

MarketMind AI is a Decision Intelligence Platform for Indian retail traders (NSE/BSE). It provides uptrend probability, risk scoring, sentiment analysis, and an AI-powered financial assistant.

## 📦 What's in the ZIP?
- `backend/`: FastAPI server, ML models (CNN-LSTM, GRU, XGBoost), and technical indicator logic.
- `frontend/`: Next.js 14 dashboard with real-time charts and Gauge components.
- `run_backend.bat`: Simple Windows utility to launch the backend.
- `startup.md`: Detailed step-by-step technical guide.

## 🏁 Quick Start
1. **Unzip** everything to a folder.
2. **Backend**: Run `run_backend.bat` and select **Demo Mode [2]**. This is the fastest way to see the UI in action without needing API keys immediately.
3. **Frontend**: Go to the `frontend` folder, run `npm install`, then `npm run dev`.
4. Open [http://localhost:3000](http://localhost:3000).

## 🔑 Configuration
If you want to use Real Data (Normal Mode):
1. Rename `backend/.env.example` to `.env` and fill in:
   - `GEMINI_API_KEY` (Get from Google AI Studio)
   - `NEWS_API_KEY` (Get from newsapi.org)
   - `MONGODB_URL` (Your connection string)
2. Ensure the backend is running on **Port 8001**.

## 🏗️ Architecture
- **ML Ensemble**: Combines CNN-LSTM with Attention, GRU, and XGBoost.
- **Sentiment**: FinBERT for analyzing news headlines.
- **Data**: yfinance for historical market data.

---
**Disclaimer**: This platform is for educational purposes only. It does not provide SEBI-registered financial advice.
=======
# Marketmind-AI
MarketMind AI is not another price prediction tool. It is a Decision Intelligence Platform. It tells you the probability of a move, the risk involved, and whether the market environment supports that decision. For beginners, everything is explained in plain English through an integrated AI chatbot.
>>>>>>> a7b57ac56cc10c8589e7b2a6d6da225f54124252
