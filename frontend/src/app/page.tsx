"use client";

import { useEffect, useState } from "react";
import { motion } from "framer-motion";
import axios from "axios";
import MarketMoodBanner from "@/components/MarketMoodBanner";
import Link from "next/link";
import { ArrowRight } from "lucide-react";

const API = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8001/api";

function Skeleton({ h = "h-32", w = "w-full" }: { h?: string; w?: string }) {
  return <div className={`skeleton ${h} ${w} rounded-xl`} />;
}

export default function DashboardPage() {
  const [dashboard, setDashboard] = useState<any>(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const load = async () => {
      try {
        const { data } = await axios.get(`${API}/market/dashboard`);
        setDashboard(data);
      } catch (e) {
        setError("Could not connect to MarketMind backend. Start the FastAPI server at port 8001.");
      } finally {
        setLoading(false);
      }
    };
    load();
    const interval = setInterval(load, 60000); // refresh every 60s
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="max-w-7xl mx-auto px-4 py-8 flex flex-col gap-8">
      {/* Hero */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        className="text-center py-10"
      >
        <p className="stat-label mb-3">NSE &amp; BSE DECISION INTELLIGENCE</p>
        <h1 className="font-display text-5xl md:text-6xl font-800 text-slate-100 leading-tight mb-4"
          style={{ letterSpacing: "-0.03em" }}>
          Don't just predict<br />
          <span className="text-accent">the market.</span>
        </h1>
        <p className="text-lg text-muted max-w-xl mx-auto">
          AI-driven probability, risk, and sentiment analysis for Indian retail traders.
          No price targets. Ever.
        </p>
        <Link href="/analyze" className="btn-primary inline-flex items-center gap-2 mt-6 text-base py-3 px-6">
          Analyze a Stock <ArrowRight size={16} />
        </Link>
      </motion.div>

      {/* Market Dashboard */}
      <section>
        <h2 className="font-display text-xl font-700 mb-4">Live Market Overview</h2>
        {loading ? (
          <div className="flex flex-col gap-3">
            <Skeleton h="h-16" />
            <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
              {[0, 1, 2, 3].map(i => <Skeleton key={i} h="h-28" />)}
            </div>
          </div>
        ) : error ? (
          <div className="card p-6 border border-rose/30 bg-rose/5 text-rose-300 text-sm">{error}</div>
        ) : dashboard ? (
          <MarketMoodBanner {...dashboard} />
        ) : null}
      </section>

      {/* Feature cards */}
      <section>
        <h2 className="font-display text-xl font-700 mb-4">Platform Features</h2>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          {[
            {
              title: "Stock Analyzer",
              desc: "Ensemble ML probability + SHAP explainability for any NSE stock.",
              href: "/analyze",
              accent: "#3b82f6",
            },
            {
              title: "Sector Rankings",
              desc: "9 sectors ranked by 2-month momentum. Know where the money flows.",
              href: "/sectors",
              accent: "#10b981",
            },
            {
              title: "FX Impact",
              desc: "USD/INR, EUR/INR, JPY/INR and their effects on Indian markets.",
              href: "/fx",
              accent: "#f59e0b",
            },
          ].map((feat, i) => (
            <motion.div
              key={feat.title}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.1 + i * 0.08 }}
            >
              <Link href={feat.href} className="card card-hover p-6 flex flex-col gap-3 block">
                <div className="w-10 h-10 rounded-lg flex items-center justify-center"
                  style={{ background: `${feat.accent}15`, border: `1px solid ${feat.accent}30` }}>
                  <ArrowRight size={18} style={{ color: feat.accent }} />
                </div>
                <h3 className="font-display font-700 text-base text-slate-100">{feat.title}</h3>
                <p className="text-sm text-muted">{feat.desc}</p>
              </Link>
            </motion.div>
          ))}
        </div>
      </section>

      {/* Disclaimer */}
      <div className="card p-4 border-amber/20 bg-amber/5 text-xs text-muted text-center">
        ⚠ MarketMind AI provides probability estimates for educational purposes only.
        This is <strong>not SEBI registered financial advice</strong>. Do not trade based solely on this tool.
      </div>
    </div>
  );
}
