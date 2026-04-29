"use client";

import React from "react";
import {
  AreaChart,
  Area,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
} from "recharts";

interface HistoryData {
  date: string;
  price: number;
  volume: number;
}

interface StockChartProps {
  data: HistoryData[];
  symbol: string;
}

const CustomTooltip = ({ active, payload }: any) => {
  if (active && payload && payload.length) {
    return (
      <div className="bg-slate-900/90 backdrop-blur-md border border-white/10 p-3 rounded-lg shadow-xl">
        <p className="text-[10px] text-muted uppercase tracking-wider mb-1">
          {payload[0].payload.date}
        </p>
        <p className="text-sm font-bold text-emerald-400">
          ₹{payload[0].value.toLocaleString()}
        </p>
      </div>
    );
  }
  return null;
};

const StockChart: React.FC<StockChartProps> = ({ data, symbol }) => {
  if (!data || data.length === 0) return null;

  // Calculate domain to avoid flat lines
  const prices = data.map((d) => d.price);
  const minPrice = Math.min(...prices);
  const maxPrice = Math.max(...prices);
  const padding = (maxPrice - minPrice) * 0.1;

  return (
    <div className="card p-6 h-[400px] flex flex-col gap-4 animate-fade-in col-span-1 md:col-span-2 lg:col-span-3">
      <div className="flex items-center justify-between">
        <div>
          <h3 className="text-sm font-medium tracking-wider text-muted uppercase">
            Price History (6 Months)
          </h3>
          <p className="text-xs text-faint mt-0.5">{symbol.toUpperCase()} Performance</p>
        </div>
        <div className="flex gap-2">
          <div className="px-2 py-1 rounded bg-emerald-500/10 border border-emerald-500/20 text-[10px] text-emerald-400 font-bold uppercase">
            Live Data
          </div>
        </div>
      </div>

      <div className="flex-1 w-full mt-4">
        <ResponsiveContainer width="100%" height="100%">
          <AreaChart data={data}>
            <defs>
              <linearGradient id="colorPrice" x1="0" y1="0" x2="0" y2="1">
                <stop offset="5%" stopColor="#10b981" stopOpacity={0.3} />
                <stop offset="95%" stopColor="#10b981" stopOpacity={0} />
              </linearGradient>
            </defs>
            <CartesianGrid
              vertical={false}
              strokeDasharray="3 3"
              stroke="rgba(255,255,255,0.03)"
            />
            <XAxis
              dataKey="date"
              axisLine={false}
              tickLine={false}
              tick={{ fill: "rgba(255,255,255,0.3)", fontSize: 10 }}
              minTickGap={50}
              tickFormatter={(str) => {
                const date = new Date(str);
                return date.toLocaleDateString("en-IN", { month: "short", day: "numeric" });
              }}
            />
            <YAxis
              hide
              domain={[minPrice - padding, maxPrice + padding]}
            />
            <Tooltip content={<CustomTooltip />} />
            <Area
              type="monotone"
              dataKey="price"
              stroke="#10b981"
              strokeWidth={2}
              fillOpacity={1}
              fill="url(#colorPrice)"
              animationDuration={1500}
            />
          </AreaChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
};

export default StockChart;
