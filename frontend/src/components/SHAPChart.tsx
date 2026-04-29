"use client";

import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Cell } from "recharts";

interface SHAPFactor {
  feature: string;
  impact: number;
  direction: "positive" | "negative";
}

interface SHAPChartProps {
  shap_values: SHAPFactor[];
  top_factors?: string[];
}

const CustomTooltip = ({ active, payload }: any) => {
  if (active && payload && payload.length) {
    const d = payload[0].payload;
    return (
      <div className="card p-3 text-xs font-mono">
        <p className="text-slate-200 font-semibold mb-1">{d.feature}</p>
        <p style={{ color: d.direction === "positive" ? "#10b981" : "#f43f5e" }}>
          Impact: {d.impact > 0 ? "+" : ""}{d.impact.toFixed(4)}
        </p>
        <p className="text-muted">{d.direction === "positive" ? "Supports uptrend" : "Signals downside"}</p>
      </div>
    );
  }
  return null;
};

export default function SHAPChart({ shap_values, top_factors }: SHAPChartProps) {
  const data = shap_values
    .slice(0, 8)
    .map((d) => ({ ...d, absImpact: Math.abs(d.impact) }))
    .sort((a, b) => b.absImpact - a.absImpact);

  return (
    <div className="card p-5 flex flex-col gap-4">
      <div>
        <p className="stat-label">SHAP Feature Importance</p>
        <p className="text-xs text-muted mt-0.5">XGBoost explanation — why this prediction was made</p>
      </div>

      <div className="h-56">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart
            data={data}
            layout="vertical"
            margin={{ top: 4, right: 16, left: 8, bottom: 4 }}
          >
            <CartesianGrid horizontal={false} stroke="rgba(30,58,95,0.4)" strokeDasharray="3 3" />
            <XAxis
              type="number"
              tick={{ fill: "#64748b", fontSize: 10, fontFamily: "var(--font-dm-mono)" }}
              axisLine={false}
              tickLine={false}
            />
            <YAxis
              dataKey="feature"
              type="category"
              width={90}
              tick={{ fill: "#94a3b8", fontSize: 10, fontFamily: "var(--font-dm-mono)" }}
              axisLine={false}
              tickLine={false}
            />
            <Tooltip content={<CustomTooltip />} cursor={{ fill: "rgba(59,130,246,0.06)" }} />
            <Bar dataKey="impact" radius={[0, 4, 4, 0]} maxBarSize={16}>
              {data.map((entry, index) => (
                <Cell
                  key={index}
                  fill={entry.direction === "positive" ? "#10b981" : "#f43f5e"}
                  opacity={0.85}
                />
              ))}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </div>

      {/* Top factors legend */}
      {top_factors && top_factors.length > 0 && (
        <div className="border-t border-border/40 pt-3 flex flex-col gap-1.5">
          <p className="stat-label">Key Drivers</p>
          {top_factors.slice(0, 4).map((f, i) => (
            <div key={i} className="flex items-center gap-2 text-xs text-slate-300">
              <span className="w-1.5 h-1.5 rounded-full bg-accent flex-shrink-0" />
              {f}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
