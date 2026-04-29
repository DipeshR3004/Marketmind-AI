"use client";

import { motion } from "framer-motion";

interface RiskScoreProps {
  score: number;   // 1 – 10
  label: string;   // LOW | MEDIUM | HIGH | EXTREME
  breakdown?: Array<{ component: string; score: number; description: string }>;
}

function getColor(score: number): string {
  if (score <= 3) return "#10b981";
  if (score <= 6) return "#f59e0b";
  if (score <= 8) return "#f97316";
  return "#f43f5e";
}

function getLabel(score: number): string {
  if (score <= 3) return "LOW";
  if (score <= 6) return "MEDIUM";
  if (score <= 8) return "HIGH";
  return "EXTREME";
}

export default function RiskScore({ score, label, breakdown }: RiskScoreProps) {
  const color = getColor(score);
  const pct = (score / 10) * 100;

  return (
    <div className="card p-5 flex flex-col gap-4">
      <div className="flex items-center justify-between">
        <p className="stat-label">Risk Score</p>
        <span className={`badge badge-${label.toLowerCase()}`}>{label}</span>
      </div>

      {/* Dial visual */}
      <div className="flex items-center gap-4">
        <div className="relative w-20 h-20 flex-shrink-0">
          <svg viewBox="0 0 80 80" className="w-full h-full -rotate-90">
            <circle cx="40" cy="40" r="32" fill="none" stroke="rgba(30,41,59,0.9)" strokeWidth="8" />
            <motion.circle
              cx="40" cy="40" r="32"
              fill="none"
              stroke={color}
              strokeWidth="8"
              strokeLinecap="round"
              strokeDasharray={`${2 * Math.PI * 32}`}
              strokeDashoffset={2 * Math.PI * 32 * (1 - pct / 100)}
              initial={{ strokeDashoffset: 2 * Math.PI * 32 }}
              animate={{ strokeDashoffset: 2 * Math.PI * 32 * (1 - pct / 100) }}
              transition={{ duration: 1, ease: "easeOut" }}
              style={{ filter: `drop-shadow(0 0 4px ${color}80)` }}
            />
          </svg>
          <motion.span
            className="absolute inset-0 flex items-center justify-center num font-700 text-xl"
            style={{ color }}
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ delay: 0.7 }}
          >
            {score.toFixed(1)}
          </motion.span>
        </div>

        <div className="flex flex-col gap-1 flex-1">
          <p className="text-slate-300 text-sm font-semibold font-display">{label} Risk</p>
          <div className="h-2 rounded-full bg-faint overflow-hidden">
            <motion.div
              className="h-full rounded-full"
              style={{ backgroundColor: color }}
              initial={{ width: 0 }}
              animate={{ width: `${pct}%` }}
              transition={{ duration: 1, ease: "easeOut" }}
            />
          </div>
          <p className="text-xs text-muted">{score.toFixed(1)} / 10</p>
        </div>
      </div>

      {/* Component breakdown */}
      {breakdown && breakdown.length > 0 && (
        <div className="border-t border-border/40 pt-3 flex flex-col gap-2">
          <p className="stat-label">Breakdown</p>
          {breakdown.slice(0, 5).map((item, i) => (
            <div key={i} className="flex items-center gap-2 text-xs">
              <span className="text-muted w-36 truncate font-mono">{item.component}</span>
              <div className="flex-1 h-1.5 rounded-full bg-faint overflow-hidden">
                <div
                  className="h-full rounded-full"
                  style={{ width: `${(item.score / 10) * 100}%`, backgroundColor: getColor(item.score) }}
                />
              </div>
              <span className="num w-6 text-right" style={{ color: getColor(item.score) }}>
                {item.score.toFixed(0)}
              </span>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
