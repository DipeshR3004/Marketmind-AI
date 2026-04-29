"use client";

import { useEffect, useRef } from "react";
import { motion, useAnimationFrame } from "framer-motion";

interface ProbabilityGaugeProps {
  uptrend: number;   // 0.0 – 1.0
  downtrend: number; // 0.0 – 1.0
  confidence: string;
  label?: string;
}

function getColor(prob: number) {
  if (prob >= 0.60) return "#10b981"; // green
  if (prob >= 0.40) return "#f59e0b"; // amber
  return "#f43f5e";                    // red
}

export default function ProbabilityGauge({ uptrend, downtrend, confidence, label }: ProbabilityGaugeProps) {
  const size = 180;
  const strokeWidth = 12;
  const r = (size - strokeWidth) / 2;
  const cx = size / 2;
  const cy = size / 2;

  // Semi-circle arc (180°) for gauge look
  const startAngle = -180;
  const endAngle = 0;
  const totalArc = endAngle - startAngle; // 180°
  const pct = uptrend;

  function polarToXY(deg: number, radius: number) {
    const rad = (deg * Math.PI) / 180;
    return {
      x: cx + radius * Math.cos(rad),
      y: cy + radius * Math.sin(rad),
    };
  }

  function arcPath(from: number, to: number, rad: number) {
    const s = polarToXY(from, rad);
    const e = polarToXY(to, rad);
    const large = to - from > 180 ? 1 : 0;
    return `M ${s.x} ${s.y} A ${rad} ${rad} 0 ${large} 1 ${e.x} ${e.y}`;
  }

  const fillEnd = startAngle + totalArc * pct;
  const color = getColor(pct);

  return (
    <div className="card p-5 flex flex-col items-center gap-2">
      <p className="stat-label">{label ?? "Uptrend Probability"}</p>

      <div className="relative" style={{ width: size, height: size / 2 + strokeWidth }}>
        <svg width={size} height={size / 2 + strokeWidth} viewBox={`0 0 ${size} ${size / 2 + strokeWidth}`}>
          {/* Track arc */}
          <path
            d={arcPath(-180, 0, r)}
            fill="none"
            stroke="rgba(30,41,59,0.8)"
            strokeWidth={strokeWidth}
            strokeLinecap="round"
          />
          {/* Fill arc */}
          <motion.path
            d={arcPath(-180, fillEnd, r)}
            fill="none"
            stroke={color}
            strokeWidth={strokeWidth}
            strokeLinecap="round"
            initial={{ pathLength: 0 }}
            animate={{ pathLength: 1 }}
            transition={{ duration: 1.2, ease: "easeOut" }}
            style={{ filter: `drop-shadow(0 0 6px ${color}80)` }}
          />
        </svg>

        {/* Center label */}
        <div className="absolute bottom-0 left-1/2 -translate-x-1/2 text-center">
          <motion.p
            className="num text-3xl font-700 leading-none"
            style={{ color }}
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ delay: 0.6 }}
          >
            {(pct * 100).toFixed(0)}%
          </motion.p>
          <p className="text-xs text-muted mt-0.5 font-mono">uptrend</p>
        </div>
      </div>

      {/* Downtrend row */}
      <div className="flex items-center gap-3 text-sm w-full justify-between px-2">
        <span className="num" style={{ color: getColor(1 - downtrend) }}>
          ▲ {(uptrend * 100).toFixed(1)}%
        </span>
        <span className={`badge badge-${confidence.toLowerCase() === "high" ? "low" : confidence.toLowerCase() === "medium" ? "medium" : "high"}`}>
          {confidence} confidence
        </span>
        <span className="num" style={{ color: "#f43f5e" }}>
          ▼ {(downtrend * 100).toFixed(1)}%
        </span>
      </div>

      <p className="text-xs text-muted text-center max-w-[200px]">
        This is a probability estimate, not a price target.
      </p>
    </div>
  );
}
