"use client";

import { motion, AnimatePresence } from "framer-motion";
import { AlertTriangle, TrendingUp, TrendingDown, Minus, Ban } from "lucide-react";

interface MarketIndex {
  name: string;
  symbol: string;
  current: number;
  change: number;
  change_pct: number;
}

interface MarketMoodBannerProps {
  indices: MarketIndex[];
  market_mood: string;
  vix: number;
  do_not_trade: boolean;
  mood_reason: string;
}

const MOOD_CONFIG: Record<string, { color: string; bg: string; icon: typeof TrendingUp }> = {
  Bull: { color: "#10b981", bg: "rgba(16,185,129,0.08)", icon: TrendingUp },
  Bear: { color: "#f43f5e", bg: "rgba(244,63,94,0.08)", icon: TrendingDown },
  Sideways: { color: "#f59e0b", bg: "rgba(245,158,11,0.06)", icon: Minus },
  Choppy: { color: "#f97316", bg: "rgba(249,115,22,0.08)", icon: AlertTriangle },
};

export default function MarketMoodBanner({ indices, market_mood, vix, do_not_trade, mood_reason }: MarketMoodBannerProps) {
  const cfg = MOOD_CONFIG[market_mood] ?? MOOD_CONFIG["Sideways"];
  const MoodIcon = cfg.icon;

  return (
    <div className="flex flex-col gap-3">
      {/* Do not trade warning */}
      <AnimatePresence>
        {do_not_trade && (
          <motion.div
            initial={{ opacity: 0, y: -12 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -12 }}
            className="flex items-center gap-3 px-5 py-3 rounded-xl border border-rose/30 bg-rose/10"
          >
            <Ban size={20} className="text-rose-400 flex-shrink-0" />
            <div>
              <p className="text-sm font-display font-700 text-rose-400">⚠ DO NOT TRADE</p>
              <p className="text-xs text-muted">India VIX {vix.toFixed(1)} &gt; 20 with {market_mood} market — extreme volatility risk</p>
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Mood bar */}
      <div
        className="flex items-center justify-between px-5 py-4 rounded-xl border"
        style={{ background: cfg.bg, borderColor: `${cfg.color}30` }}
      >
        <div className="flex items-center gap-3">
          <MoodIcon size={22} style={{ color: cfg.color }} />
          <div>
            <p className="font-display font-700 text-base" style={{ color: cfg.color }}>
              {market_mood} Market
            </p>
            <p className="text-xs text-muted">{mood_reason}</p>
          </div>
        </div>
        <div className="flex items-center gap-2">
          <span className="stat-label">VIX</span>
          <span className={`num font-700 text-lg ${vix > 20 ? "text-rose-400" : "text-emerald-400"}`}>
            {vix.toFixed(2)}
          </span>
        </div>
      </div>

      {/* Indices grid */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
        {indices.map((idx) => (
          <div key={idx.symbol} className="card card-hover p-4">
            <p className="stat-label truncate">{idx.name}</p>
            <p className="num text-xl font-700 text-slate-100 mt-1">
              {idx.current.toLocaleString("en-IN", { maximumFractionDigits: 2 })}
            </p>
            <p className={`num text-sm mt-0.5 ${idx.change >= 0 ? "positive" : "negative"}`}>
              {idx.change >= 0 ? "+" : ""}{idx.change.toFixed(2)} ({idx.change_pct >= 0 ? "+" : ""}{idx.change_pct.toFixed(2)}%)
            </p>
          </div>
        ))}
      </div>
    </div>
  );
}
