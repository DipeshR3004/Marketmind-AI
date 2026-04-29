"use client";

import { useEffect, useState } from "react";
import axios from "axios";
import { motion } from "framer-motion";
import { Globe, RefreshCw } from "lucide-react";
import CurrencyCard from "@/components/CurrencyCard";

const API = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8001/api";

function Skeleton() {
  return (
    <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-5 gap-4">
      {[...Array(5)].map((_, i) => (
        <div key={i} className="skeleton h-52 rounded-xl" style={{ animationDelay: `${i * 0.06}s` }} />
      ))}
    </div>
  );
}

export default function FXPage() {
  const [fx, setFx] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const load = async () => {
    setLoading(true); setError("");
    try {
      const { data } = await axios.get(`${API}/fx/rates`);
      setFx(data);
    } catch (e) {
      setError("Could not load FX data. Check the backend connection.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { load(); }, []);

  return (
    <div className="max-w-7xl mx-auto px-4 py-8 flex flex-col gap-8">
      {/* Header */}
      <div className="flex items-start justify-between flex-wrap gap-4">
        <div>
          <div className="flex items-center gap-2 mb-2">
            <Globe size={20} className="text-accent" />
            <p className="stat-label">CURRENCY IMPACT</p>
          </div>
          <h1 className="font-display text-3xl font-800 text-slate-100">FX & INR Impact</h1>
          <p className="text-muted text-sm mt-1">
            Live exchange rates vs INR and their impact on Indian market sectors
          </p>
        </div>
        <div className="flex items-center gap-3">
          {fx && (
            <p className="text-xs text-muted font-mono">
              Updated: {new Date(fx.last_updated).toLocaleString()}
            </p>
          )}
          <button onClick={load} disabled={loading} className="btn-ghost flex items-center gap-2 text-sm">
            <RefreshCw size={14} className={loading ? "animate-spin" : ""} />
            Refresh
          </button>
        </div>
      </div>

      {/* Context banner */}
      <div className="card p-5 border-accent/20 bg-accent/5">
        <p className="text-sm text-slate-300 leading-relaxed">
          <strong className="text-accent">Why FX matters for Indian traders:</strong> A weaker INR increases import costs
          (oil, metals, electronics), hurts companies with dollar-denominated debt, and affects FII inflows.
          A stronger INR can compress IT company revenues earned in USD.
        </p>
      </div>

      {/* Error */}
      {error && (
        <div className="card p-4 border-rose/30 bg-rose/8 text-rose-300 text-sm">{error}</div>
      )}

      {/* Currency cards */}
      {loading ? <Skeleton /> : fx?.rates ? (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-5 gap-4">
          {fx.rates.map((rate: any, i: number) => (
            <CurrencyCard key={rate.pair} rate={rate} index={i} />
          ))}
        </div>
      ) : null}

      {/* Interpretation guide */}
      <motion.div
        initial={{ opacity: 0, y: 12 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.3 }}
        className="card p-5"
      >
        <h2 className="font-display font-700 text-base mb-4">Reading FX Impact</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
          {[
            { emoji: "📉", title: "INR weakening (USD/INR rising)", desc: "Higher import costs → inflation pressure. Auto, Pharma (API imports) affected. Good for export-oriented IT and software." },
            { emoji: "📈", title: "INR strengthening (USD/INR falling)", desc: "Import costs ease. Hurts IT exporters like TCS/Infosys (USD revenues shrink in INR). Oil companies benefit." },
            { emoji: "🇯🇵", title: "JPY weakness", desc: "Risk-off signal globally. Japanese yen carry trade unwinds can cause sharp sell-offs in emerging markets like India." },
            { emoji: "🇨🇳", title: "CNY movement", desc: "Stronger CNY = Chinese goods costlier → competitive advantage for Indian exporters. Watch metals sector." },
          ].map((item) => (
            <div key={item.title} className="flex gap-3">
              <span className="text-2xl">{item.emoji}</span>
              <div>
                <p className="font-600 text-slate-200 mb-0.5">{item.title}</p>
                <p className="text-muted text-xs leading-relaxed">{item.desc}</p>
              </div>
            </div>
          ))}
        </div>
      </motion.div>

      <p className="text-xs text-muted text-center">
        Rates via ExchangeRate API. For educational purposes only. Not SEBI registered advice.
      </p>
    </div>
  );
}
