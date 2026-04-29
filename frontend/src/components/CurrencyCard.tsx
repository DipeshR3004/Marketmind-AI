"use client";

import { TrendingUp, TrendingDown } from "lucide-react";
import { motion } from "framer-motion";

interface FXRate {
  pair: string;
  rate: number;
  change_pct: number;
  impact: string;
}

interface CurrencyCardProps {
  rate: FXRate;
  index: number;
}

const FLAG_MAP: Record<string, string> = {
  "USD/INR": "🇺🇸",
  "EUR/INR": "🇪🇺",
  "GBP/INR": "🇬🇧",
  "JPY/INR": "🇯🇵",
  "CNY/INR": "🇨🇳",
};

export default function CurrencyCard({ rate, index }: CurrencyCardProps) {
  const positive = rate.change_pct >= 0;
  const color = positive ? "#10b981" : "#f43f5e";
  const Icon = positive ? TrendingUp : TrendingDown;

  return (
    <motion.div
      initial={{ opacity: 0, y: 16 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay: index * 0.08 }}
      className="card card-hover p-5 flex flex-col gap-3"
    >
      {/* Header */}
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2">
          <span className="text-2xl">{FLAG_MAP[rate.pair] ?? "🌐"}</span>
          <span className="font-mono text-sm font-600 text-slate-200">{rate.pair}</span>
        </div>
        <div
          className="flex items-center gap-1 text-xs font-mono"
          style={{ color }}
        >
          <Icon size={12} />
          {positive ? "+" : ""}{rate.change_pct.toFixed(3)}%
        </div>
      </div>

      {/* Rate */}
      <div>
        <span className="num text-2xl font-700 text-slate-100">
          ₹{rate.rate.toFixed(4)}
        </span>
        <p className="text-xs text-muted mt-0.5">per {rate.pair.split("/")[0]}</p>
      </div>

      {/* Divider */}
      <div className="divider my-0" />

      {/* Impact */}
      <p className="text-xs text-muted leading-relaxed">{rate.impact}</p>
    </motion.div>
  );
}
