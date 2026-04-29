"use client";

import { useState, useCallback } from "react";
import axios from "axios";
import { motion, AnimatePresence } from "framer-motion";
import StockSearch from "@/components/StockSearch";
import ProbabilityGauge from "@/components/ProbabilityGauge";
import RiskScore from "@/components/RiskScore";
import SHAPChart from "@/components/SHAPChart";
import SentimentBadge from "@/components/SentimentBadge";
import SVMTrendCard from "@/components/SVMTrendCard";
import SmartInsightCard from "@/components/SmartInsightCard";
import PeerOpportunityCard from "@/components/PeerOpportunityCard";
import StockChart from "@/components/StockChart";
import { TrendingUp, TrendingDown, Activity, BarChart3 } from "lucide-react";

const API = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8001/api";

function Skeleton({ h = "h-48" }: { h?: string }) {
  return <div className={`skeleton ${h} rounded-xl`} />;
}

export default function AnalyzerPage() {
  const [symbol, setSymbol] = useState("");
  const [loading, setLoading] = useState(false);
  const [quote, setQuote] = useState<any>(null);
  const [prediction, setPrediction] = useState<any>(null);
  const [risk, setRisk] = useState<any>(null);
  const [sentiment, setSentiment] = useState<any>(null);
  const [svmTrend, setSvmTrend] = useState<any>(null);
  const [history, setHistory] = useState<any[]>([]);
  const [error, setError] = useState("");

  const analyze = useCallback(async (sym: string) => {
    setSymbol(sym);
    setLoading(true);
    setError("");
    setQuote(null); setPrediction(null); setRisk(null); setSentiment(null); setSvmTrend(null);

    try {
      const [quoteRes, predRes, riskRes, sentRes, svmTrendRes, historyRes] = await Promise.allSettled([
        axios.get(`${API}/stock/${sym}`),
        axios.post(`${API}/predict/${sym}`),
        axios.get(`${API}/risk/${sym}`),
        axios.get(`${API}/sentiment/${sym}`),
        axios.get(`${API}/predict/trend/${sym}`),
        axios.get(`${API}/stock/${sym}/history`),
      ]);

      if (quoteRes.status === "fulfilled") setQuote(quoteRes.value.data);
      if (predRes.status === "fulfilled") setPrediction(predRes.value.data);
      if (riskRes.status === "fulfilled") setRisk(riskRes.value.data);
      if (sentRes.status === "fulfilled") setSentiment(sentRes.value.data);
      if (svmTrendRes.status === "fulfilled") setSvmTrend(svmTrendRes.value.data);
      if (historyRes.status === "fulfilled") setHistory(historyRes.value.data);

      if (quoteRes.status === "rejected") {
        setError(`Could not load data for ${sym}. Verify it's a valid NSE ticker.`);
      }
    } catch (e) {
      setError("Connection error. Is the MarketMind backend running on port 8001?");
    } finally {
      setLoading(false);
    }
  }, []);

  return (
    <div className="max-w-7xl mx-auto px-4 py-8 flex flex-col gap-8">
      {/* Header */}
      <div>
        <p className="stat-label mb-2">NSE STOCK ANALYZER</p>
        <h1 className="font-display text-3xl font-800 text-slate-100 mb-6">
          Analyze Any NSE Stock
        </h1>
        <StockSearch onSearch={analyze} loading={loading} />
      </div>

      {/* Error */}
      <AnimatePresence>
        {error && (
          <motion.div
            initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}
            className="card p-4 border-rose/30 bg-rose/8 text-rose-300 text-sm"
          >
            {error}
          </motion.div>
        )}
      </AnimatePresence>

      {/* Skeleton */}
      {loading && (
        <div className="flex flex-col gap-4">
          <Skeleton h="h-24" />
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <Skeleton h="h-64" />
            <Skeleton h="h-64" />
            <Skeleton h="h-64" />
          </div>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <Skeleton h="h-72" />
            <Skeleton h="h-72" />
          </div>
        </div>
      )}

      {/* Results */}
      <AnimatePresence>
        {quote && !loading && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            className="flex flex-col gap-6"
          >
            {/* Live price card */}
            <div className="card p-5 flex flex-col md:flex-row md:items-center justify-between gap-4">
              <div>
                <div className="flex items-center gap-3 mb-1">
                  <span className="font-mono text-xs text-muted bg-faint px-2 py-0.5 rounded">NSE</span>
                  <span className="font-display text-2xl font-800 text-slate-100">{quote.symbol}</span>
                </div>
                <p className="text-muted text-sm">{quote.name}</p>
              </div>
              <div className="flex items-end gap-6 flex-wrap">
                <div>
                  <p className="stat-label">Price</p>
                  <p className="num text-3xl font-700 text-slate-100">
                    ₹{quote.current_price.toLocaleString("en-IN")}
                  </p>
                  <p className={`num text-sm ${quote.change >= 0 ? "positive" : "negative"}`}>
                    {quote.change >= 0 ? "▲" : "▼"} {Math.abs(quote.change).toFixed(2)}
                    &nbsp;({quote.change_pct >= 0 ? "+" : ""}{(quote.change_pct * 100).toFixed(2)}%)
                  </p>
                </div>
                <div className="grid grid-cols-3 gap-x-6 gap-y-1 text-sm">
                  {[
                    ["Open", `₹${quote.open}`],
                    ["High", `₹${quote.high}`],
                    ["Low", `₹${quote.low}`],
                    ["52W High", `₹${quote.week_52_high}`],
                    ["52W Low", `₹${quote.week_52_low}`],
                    ["Volume", quote.volume.toLocaleString("en-IN")],
                  ].map(([l, v]) => (
                    <div key={l}>
                      <p className="stat-label">{l}</p>
                      <p className="num text-slate-300">{v}</p>
                    </div>
                  ))}
                </div>
              </div>
            </div>

            {/* NEW: Stock Price Chart */}
            {history && history.length > 0 && (
              <StockChart data={history} symbol={symbol} />
            )}

            {/* AI Smart Insight Card */}
            {prediction && (
              <SmartInsightCard 
                summary={prediction.summary}
                recommendation={prediction.recommendation}
                reliability_score={prediction.reliability_score}
              />
            )}

            {/* Prediction + Risk + Gauge */}
            {prediction && (
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                <ProbabilityGauge
                  uptrend={prediction.uptrend_probability}
                  downtrend={prediction.downtrend_probability}
                  confidence={prediction.confidence}
                />
                {risk && (
                  <RiskScore
                    score={risk.risk_score}
                    label={risk.risk_label}
                    breakdown={risk.breakdown}
                  />
                )}
                {svmTrend && (
                  <SVMTrendCard
                    trend={svmTrend.trend}
                    trend_value={svmTrend.trend_value}
                    probability={svmTrend.probability}
                    strength={svmTrend.strength}
                    adx={svmTrend.adx}
                  />
                )}
                {/* NEW: Sector Peer Opportunities */}
                {prediction && prediction.peers && (
                  <PeerOpportunityCard 
                    peers={prediction.peers} 
                    sector={prediction.symbol} 
                  />
                )}
                {/* Volatility range */}
                <div className="card p-5 flex flex-col gap-3">
                  <p className="stat-label">Volatility Range (10-day ATR)</p>
                  <div className="flex flex-col gap-4 mt-2">
                    <div>
                      <p className="text-xs text-muted mb-1">Expected Range</p>
                      <div className="flex items-center gap-3">
                        <span className="num text-lg negative">{prediction.volatility_range.low}%</span>
                        <div className="flex-1 h-2 rounded-full overflow-hidden bg-faint">
                          <div className="h-full w-1/2 bg-gradient-to-r from-rose-500 to-emerald-500 rounded-full" />
                        </div>
                        <span className="num text-lg positive">+{prediction.volatility_range.high}%</span>
                      </div>
                    </div>
                    <div className="bg-rose/10 border border-rose/20 rounded-lg p-3">
                      <p className="stat-label mb-1">Worst Case</p>
                      <p className="num text-xl negative font-700">{prediction.worst_case}%</p>
                    </div>
                    <div className="border-t border-border/40 pt-3">
                      <p className="stat-label mb-2">Model Breakdown</p>
                      {Object.entries(prediction.model_breakdown).map(([name, val]: any) => (
                        <div key={name} className="flex items-center justify-between text-xs mb-1.5">
                          <span className="font-mono text-muted uppercase">{name}</span>
                          <span className="num" style={{ color: val > 0.5 ? "#10b981" : "#f43f5e" }}>
                            {(val * 100).toFixed(1)}%
                          </span>
                        </div>
                      ))}
                    </div>
                  </div>
                </div>
              </div>
            )}

            {/* SHAP + Sentiment */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {prediction?.shap_values && (
                <SHAPChart shap_values={prediction.shap_values} top_factors={prediction.top_factors} />
              )}
              {sentiment && (
                <SentimentBadge
                  label={sentiment.label}
                  overall_score={sentiment.overall_score}
                  key_event={sentiment.key_event}
                  articles_analyzed={sentiment.articles_analyzed}
                  breakdown={sentiment.breakdown}
                />
              )}
            </div>

            {/* Disclaimer */}
            <div className="card p-4 border-amber/20 bg-amber/5 text-xs text-muted text-center">
              ⚠ This is for educational purposes only. Not SEBI registered advice.
              Probabilities are model estimates, not guarantees.
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Empty state */}
      {!loading && !quote && !error && (
        <div className="flex flex-col items-center gap-4 py-20 text-center">
          <Activity size={48} className="text-faint" />
          <p className="font-display font-700 text-xl text-slate-400">Search for an NSE-listed stock above</p>
          <p className="text-sm text-muted max-w-sm">
            Enter a symbol like RELIANCE, TCS, or HDFCBANK. The AI engine will run a full predictive analysis.
          </p>
        </div>
      )}
    </div>
  );
}
