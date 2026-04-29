"use client";

import { motion } from "framer-motion";
import clsx from "clsx";

interface SectorRow {
  sector: string;
  momentum: number;
  signal: string;
  risk: string;
  reason: string;
  change_pct: number;
}

interface SectorTableProps {
  sectors: SectorRow[];
}

function signalClass(signal: string) {
  if (signal === "STRONG BUY") return "signal-strong-buy";
  if (signal === "BUY") return "signal-buy";
  if (signal === "WAIT") return "signal-wait";
  return "signal-sell";
}

function signalBg(signal: string) {
  if (signal === "STRONG BUY") return "rgba(16,185,129,0.08)";
  if (signal === "BUY") return "rgba(52,211,153,0.06)";
  if (signal === "WAIT") return "rgba(245,158,11,0.06)";
  return "rgba(244,63,94,0.06)";
}

export default function SectorTable({ sectors }: SectorTableProps) {
  return (
    <div className="card overflow-hidden">
      {/* Header */}
      <div className="grid grid-cols-[1fr_80px_90px_80px_1fr] gap-3 px-5 py-3 border-b border-border/40 bg-cardMid">
        {["Sector", "Momentum", "Signal", "Risk", "Reason"].map((h) => (
          <span key={h} className="stat-label uppercase tracking-tighter text-[10px]">{h}</span>
        ))}
      </div>

      {sectors.map((row, i) => (
        <motion.div
          key={row.sector}
          initial={{ opacity: 0, x: -12 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ delay: i * 0.05 }}
          className="grid grid-cols-[1fr_80px_90px_80px_1fr] gap-3 px-5 py-3.5 border-b border-border/20 last:border-0
                     hover:bg-white/[0.02] transition-colors cursor-default items-center"
          style={{ background: i === 0 ? signalBg(row.signal) : undefined }}
        >
          {/* Sector name */}
          <div className="flex items-center gap-2">
            {i === 0 && (
              <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 flex-shrink-0 animate-pulse" />
            )}
            <span className="font-display text-sm text-slate-200 font-600">{row.sector}</span>
          </div>

          {/* Momentum */}
          <span className={clsx("num text-sm font-bold", row.momentum >= 0 ? "text-emerald-400" : "text-rose-400")}>
            {row.momentum >= 0 ? "+" : ""}{row.momentum.toFixed(1)}%
          </span>

          {/* Signal */}
          <span className={clsx("text-[10px] font-mono font-900", signalClass(row.signal))}>
            {row.signal}
          </span>

          {/* Risk */}
          <span className={`badge badge-${row.risk.toLowerCase()} text-[9px] px-2 py-0.5`}>{row.risk}</span>

          {/* Reason */}
          <span className="text-[10px] text-muted truncate">{row.reason}</span>
        </motion.div>
      ))}
    </div>
  );
}
