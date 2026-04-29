"use client";

import React from 'react';
import { Layers, ArrowRight, TrendingUp } from 'lucide-react';

interface Peer {
  symbol: string;
  probability: number;
  better: boolean;
}

interface PeerOpportunityCardProps {
  peers: Peer[];
  sector: string;
}

const PeerOpportunityCard: React.FC<PeerOpportunityCardProps> = ({ peers, sector }) => {
  const hasPeers = peers && peers.length > 0;

  return (
    <div className="card p-6 flex flex-col gap-4 animate-fade-in min-h-[220px]">
      <div className="flex items-center gap-3">
        <div className="w-8 h-8 rounded-lg bg-indigo-500/10 flex items-center justify-center border border-indigo-500/20">
          <Layers className="w-4 h-4 text-indigo-400" />
        </div>
        <div>
          <h3 className="text-sm font-medium tracking-wider text-muted uppercase">Sector Peers</h3>
          <p className="text-[10px] text-faint uppercase font-bold">{sector} Sector</p>
        </div>
      </div>

      <div className="flex flex-col gap-3 mt-2 flex-1">
        {hasPeers ? (
          peers.map((peer) => (
            <div 
              key={peer.symbol}
              className="group flex items-center justify-between p-3 rounded-xl bg-faint/20 border border-white/5 hover:border-indigo-500/30 transition-all cursor-pointer"
            >
              <div className="flex flex-col">
                <span className="text-sm font-bold text-slate-100">{peer.symbol}</span>
                <div className="flex items-center gap-2">
                  <span className="text-[10px] text-muted">AI Score:</span>
                  <span className={`text-[10px] font-bold ${peer.probability > 0.6 ? 'text-emerald-400' : 'text-amber-400'}`}>
                    {(peer.probability * 100).toFixed(0)}%
                  </span>
                </div>
              </div>

              <div className="flex items-center gap-3">
                {peer.better && (
                  <div className="px-2 py-0.5 rounded-full bg-emerald-500/10 border border-emerald-500/20 text-[8px] text-emerald-400 font-bold uppercase animate-pulse">
                    Stronger Signal
                  </div>
                )}
                <div className="w-8 h-8 rounded-full bg-slate-800 flex items-center justify-center text-muted group-hover:bg-indigo-500/20 group-hover:text-indigo-400 transition-all">
                  <ArrowRight className="w-4 h-4" />
                </div>
              </div>
            </div>
          ))
        ) : (
          <div className="flex-1 flex flex-col items-center justify-center text-center p-4 border border-dashed border-white/5 rounded-xl bg-white/2">
            <TrendingUp className="w-8 h-8 text-muted/20 mb-2" />
            <p className="text-xs text-muted">No sector peers found for this symbol.</p>
          </div>
        )}
      </div>

      <p className="text-[10px] text-muted/60 italic mt-auto">
        AI automatically scans sector peers to find high-probability setups.
      </p>
    </div>
  );
};

export default PeerOpportunityCard;
