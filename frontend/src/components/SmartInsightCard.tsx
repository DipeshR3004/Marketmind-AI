"use client";

import React from 'react';
import { 
  Zap, 
  TrendingUp, 
  TrendingDown, 
  AlertTriangle, 
  Info,
  CheckCircle2,
  XCircle,
  HelpCircle
} from 'lucide-react';

interface SmartInsightCardProps {
  summary?: string;
  recommendation?: string;
  reliability_score?: number;
}

const SmartInsightCard: React.FC<SmartInsightCardProps> = ({ 
  summary = "Analyzing stock data...", 
  recommendation = "NEUTRAL", 
  reliability_score = 0.75 
}) => {
  
  const getRecommendationStyle = (rec: string) => {
    const r = rec.toUpperCase();
    if (r.includes('BUY')) return {
      bg: 'bg-emerald-500/10',
      border: 'border-emerald-500/30',
      text: 'text-emerald-400',
      icon: <TrendingUp className="w-5 h-5" />,
      tag: 'BUY SIGNAL'
    };
    if (r.includes('SELL')) return {
      bg: 'bg-rose-500/10',
      border: 'border-rose-500/30',
      text: 'text-rose-400',
      icon: <TrendingDown className="w-5 h-5" />,
      tag: 'SELL SIGNAL'
    };
    if (r.includes('HOLD') || r.includes('WAIT')) return {
      bg: 'bg-amber-500/10',
      border: 'border-amber-500/30',
      text: 'text-amber-400',
      icon: <Info className="w-5 h-5" />,
      tag: 'NEUTRAL / CAUTION'
    };
    return {
      bg: 'bg-blue-500/10',
      border: 'border-blue-500/30',
      text: 'text-blue-400',
      icon: <HelpCircle className="w-5 h-5" />,
      tag: 'ANALYZING'
    };
  };

  const style = getRecommendationStyle(recommendation);

  return (
    <div className="card overflow-hidden border-faint animate-fade-in mb-6">
      <div className="p-1 bg-gradient-to-r from-indigo-500 via-purple-500 to-emerald-500" />
      <div className="p-6 md:p-8 flex flex-col md:flex-row gap-6 items-start">
        <div className={`flex-shrink-0 w-16 h-16 rounded-2xl ${style.bg} border ${style.border} flex items-center justify-center`}>
          <div className={style.text}>
            {style.icon}
          </div>
        </div>
        
        <div className="flex-1">
          <div className="flex items-center gap-3 mb-2">
            <h3 className="text-sm font-medium tracking-wider text-muted uppercase">AI Smart Insight</h3>
            <span className={`text-[10px] px-2 py-0.5 rounded-full font-bold border ${style.border} ${style.bg} ${style.text}`}>
              {style.tag}
            </span>
            <div className="flex items-center gap-1 px-2 py-0.5 rounded-full bg-slate-800/50 border border-white/5">
              <span className="text-[10px] text-faint uppercase font-bold">Accuracy:</span>
              <span className="text-[10px] text-emerald-400 font-bold">{(reliability_score * 100).toFixed(0)}%</span>
            </div>
          </div>
          
          <p className="text-xl md:text-2xl font-semibold mb-4 text-white leading-tight">
            {recommendation}
          </p>
          
          <p className="text-muted leading-relaxed text-sm md:text-base">
            {summary}
          </p>
          
          <div className="mt-6 flex flex-wrap gap-4">
            <div className="flex items-center gap-2 text-xs text-muted/60">
              <Zap className="w-3.5 h-3.5 text-amber-400" />
              <span>Real-time technical synthesis</span>
            </div>
            <div className="flex items-center gap-2 text-xs text-muted/60">
              <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" />
              <span>Ensemble verification complete</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default SmartInsightCard;
