"use client";

import React from 'react';
import { motion } from 'framer-motion';
import { TrendingUp, TrendingDown, Zap } from 'lucide-react';

interface SectorData {
  sector: string;
  momentum: number;
  status: string;
  leader: string;
  leader_perf: number;
  laggard: string;
  laggard_perf: number;
}

interface SectorHeatmapProps {
  sectors: SectorData[];
}

const SectorHeatmap: React.FC<SectorHeatmapProps> = ({ sectors }) => {
  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
      {sectors.map((s, i) => {
        const isPositive = s.momentum >= 0;
        const colorClass = s.momentum > 5 ? 'border-emerald-500/30 bg-emerald-500/5' : 
                          s.momentum > 0 ? 'border-emerald-500/10 bg-emerald-500/2' :
                          s.momentum > -3 ? 'border-rose-500/10 bg-rose-500/2' :
                          'border-rose-500/30 bg-rose-500/5';
        
        const textColor = isPositive ? 'text-emerald-400' : 'text-rose-400';

        return (
          <motion.div
            key={s.sector}
            initial={{ opacity: 0, scale: 0.95 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ delay: i * 0.05 }}
            className={`card p-5 flex flex-col gap-4 border ${colorClass} hover:border-accent/40 transition-all group`}
          >
            <div className="flex justify-between items-start">
              <div>
                <h3 className="font-display text-lg font-700 text-slate-100 group-hover:text-accent transition-colors">
                  {s.sector}
                </h3>
                <div className="flex items-center gap-2 mt-1">
                  <span className={`text-[10px] px-2 py-0.5 rounded-full font-bold uppercase tracking-wider 
                    ${s.status === 'BREAKOUT' ? 'bg-amber-500/20 text-amber-400' : 'bg-slate-800 text-muted'}`}>
                    {s.status}
                  </span>
                </div>
              </div>
              <div className={`text-2xl font-bold font-mono ${textColor}`}>
                {isPositive ? '+' : ''}{s.momentum}%
              </div>
            </div>

            <div className="grid grid-cols-2 gap-3 mt-2">
              <div className="p-2 rounded-lg bg-white/2 border border-white/5">
                <div className="flex items-center gap-1 mb-1">
                  <TrendingUp className="w-3 h-3 text-emerald-400" />
                  <span className="text-[10px] text-muted uppercase font-bold">Leader</span>
                </div>
                <p className="text-xs font-bold text-slate-200">{s.leader}</p>
                <p className="text-[10px] text-emerald-400">+{s.leader_perf}%</p>
              </div>
              <div className="p-2 rounded-lg bg-white/2 border border-white/5">
                <div className="flex items-center gap-1 mb-1">
                  <TrendingDown className="w-3 h-3 text-rose-400" />
                  <span className="text-[10px] text-muted uppercase font-bold">Laggard</span>
                </div>
                <p className="text-xs font-bold text-slate-200">{s.laggard}</p>
                <p className="text-[10px] text-rose-400">{s.laggard_perf}%</p>
              </div>
            </div>

            <div className="mt-auto pt-3 border-t border-white/5 flex items-center justify-between">
              <div className="flex items-center gap-1 text-[10px] text-muted">
                <Zap className="w-3 h-3" />
                <span>Rotation Radar</span>
              </div>
              <div className="w-20 h-1.5 bg-slate-800 rounded-full overflow-hidden">
                <div 
                  className={`h-full ${isPositive ? 'bg-emerald-500' : 'bg-rose-500'}`}
                  style={{ width: `${Math.min(Math.abs(s.momentum) * 5, 100)}%` }}
                />
              </div>
            </div>
          </motion.div>
        );
      })}
    </div>
  );
};

export default SectorHeatmap;
