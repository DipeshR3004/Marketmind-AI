"use client";

import { TrendingUp, TrendingDown, Minus } from "lucide-react";

interface SentimentArticle { title: string; sentiment: string; score: number; }
interface SentimentBadgeProps {
  label: string;              // Bullish | Bearish | Neutral
  overall_score: number;      // -1 to +1
  key_event: string;
  articles_analyzed: number;
  breakdown?: SentimentArticle[];
}

function labelColor(label: string) {
  if (label === "Bullish") return "badge-bullish";
  if (label === "Bearish") return "badge-bearish";
  return "badge-neutral";
}

export default function SentimentBadge({ label, overall_score, key_event, articles_analyzed, breakdown }: SentimentBadgeProps) {
  const Icon = label === "Bullish" ? TrendingUp : label === "Bearish" ? TrendingDown : Minus;
  const scoreColor = overall_score > 0.2 ? "#10b981" : overall_score < -0.2 ? "#f43f5e" : "#64748b";

  return (
    <div className="card p-5 flex flex-col gap-3">
      <div className="flex items-center justify-between">
        <p className="stat-label">News Sentiment</p>
        <span className="text-xs text-muted font-mono">{articles_analyzed} articles · FinBERT</span>
      </div>

      <div className="flex items-center gap-3">
        <div className="w-12 h-12 rounded-xl flex items-center justify-center"
          style={{ backgroundColor: `${scoreColor}15`, border: `1px solid ${scoreColor}30` }}>
          <Icon size={22} style={{ color: scoreColor }} />
        </div>
        <div>
          <div className="flex items-center gap-2 mb-1">
            <span className={`badge ${labelColor(label)}`}>{label}</span>
            <span className="num text-lg font-700" style={{ color: scoreColor }}>
              {overall_score > 0 ? "+" : ""}{(overall_score * 100).toFixed(1)}
            </span>
          </div>
          <p className="text-xs text-muted">score range −100 to +100</p>
        </div>
      </div>

      {/* Key event */}
      <div className="bg-cardMid rounded-lg p-3 border border-border/30">
        <p className="stat-label mb-1">Key Event</p>
        <p className="text-sm text-slate-300 leading-relaxed">{key_event}</p>
      </div>

      {/* Mini article breakdown */}
      {breakdown && breakdown.length > 0 && (
        <div className="flex flex-col gap-1.5">
          {breakdown.slice(0, 3).map((art, i) => (
            <div key={i} className="flex items-start gap-2 text-xs">
              <span className={`badge mt-0.5 flex-shrink-0 ${art.sentiment === "Bullish" ? "badge-bullish" : art.sentiment === "Bearish" ? "badge-bearish" : "badge-neutral"
                }`}>
                {art.sentiment.slice(0, 4)}
              </span>
              <span className="text-muted leading-relaxed line-clamp-1">{art.title}</span>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
