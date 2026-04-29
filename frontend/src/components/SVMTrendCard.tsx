"use client";

import { motion } from "framer-motion";
import { TrendingUp, TrendingDown, ShieldCheck, Activity } from "lucide-react";

interface SVMTrendProps {
  trend: string;
  trend_value: number;
  probability: number;
  strength: string;
  adx: number;
}

export default function SVMTrendCard({ trend, trend_value, probability, strength, adx }: SVMTrendProps) {
  const isUptrend = trend_value === 1;
  const isNeutral = trend_value === -1;

  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.95 }}
      animate={{ opacity: 1, scale: 1 }}
      className="card p-5 flex flex-col gap-4 relative overflow-hidden"
    >
      {/* Background Glow */}
      <div 
        className={`absolute -top-10 -right-10 w-32 h-32 blur-[60px] opacity-20 pointer-events-none ${
          isUptrend ? "bg-emerald-500" : isNeutral ? "bg-slate-500" : "bg-rose-500"
        }`}
      />

      <div className="flex items-center justify-between">
        <p className="stat-label flex items-center gap-2">
          <ShieldCheck size={14} className="text-accent" />
          SVM REGIME DETECTOR
        </p>
        <span className={`text-[10px] font-mono px-2 py-0.5 rounded-full border ${
          strength === "STRONG" 
            ? "border-emerald/30 bg-emerald/10 text-emerald-400" 
            : "border-slate/30 bg-slate/10 text-slate-400"
        }`}>
          {strength} TREND
        </span>
      </div>

      <div className="flex items-center gap-4 mt-2">
        <div className={`w-14 h-14 rounded-2xl flex items-center justify-center border-2 ${
          isUptrend 
            ? "border-emerald/30 bg-emerald/5 text-emerald-400" 
            : isNeutral 
              ? "border-slate/30 bg-slate/5 text-slate-400"
              : "border-rose/30 bg-rose/5 text-rose-400"
        }`}>
          {isUptrend ? <TrendingUp size={32} /> : isNeutral ? <Activity size={32} /> : <TrendingDown size={32} />}
        </div>
        
        <div>
          <h3 className={`font-display text-2xl font-800 leading-none mb-1 ${
            isUptrend ? "text-emerald-400" : isNeutral ? "text-slate-400" : "text-rose-400"
          }`}>
            {trend}
          </h3>
          <p className="text-xs text-muted">
            Confidence: <span className="num font-700">{(probability * 100).toFixed(1)}%</span>
          </p>
        </div>
      </div>

      <div className="grid grid-cols-2 gap-3 mt-2">
        <div className="bg-faint p-3 rounded-xl border border-border/20">
          <p className="text-[10px] text-muted mb-1 uppercase tracking-wider font-mono">Trend Strength</p>
          <div className="flex items-end justify-between">
            <span className="num text-lg font-700 text-slate-200">{adx}</span>
            <span className="text-[9px] text-muted mb-1">ADX</span>
          </div>
        </div>
        <div className="bg-faint p-3 rounded-xl border border-border/20">
          <p className="text-[10px] text-muted mb-1 uppercase tracking-wider font-mono">Regime Value</p>
          <div className="flex items-end justify-between">
            <span className="num text-lg font-700 text-slate-200">{trend_value}</span>
            <span className="text-[9px] text-muted mb-1">BINARY</span>
          </div>
        </div>
      </div>

      <p className="text-[10px] text-muted leading-relaxed mt-1 italic">
        SVM uses price slope & MACD histogram sign to identify the current market bias.
      </p>
    </motion.div>
  );
}
