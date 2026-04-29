"use client";

import { useState, useCallback } from "react";
import { Search, X, Loader2 } from "lucide-react";
import { motion, AnimatePresence } from "framer-motion";

const POPULAR = ["RELIANCE", "TCS", "HDFCBANK", "INFY", "ICICIBANK", "SBIN", "BAJFINANCE", "TATAMOTORS"];

interface StockSearchProps {
  onSearch: (symbol: string) => void;
  loading?: boolean;
  placeholder?: string;
}

export default function StockSearch({ onSearch, loading = false, placeholder = "e.g. RELIANCE, TCS, HDFCBANK…" }: StockSearchProps) {
  const [value, setValue] = useState("");

  const handleSubmit = useCallback(
    (e: React.FormEvent) => {
      e.preventDefault();
      const sym = value.trim().toUpperCase();
      if (sym.length >= 2) onSearch(sym);
    },
    [value, onSearch]
  );

  const clear = () => setValue("");

  return (
    <div className="w-full max-w-2xl mx-auto">
      <form onSubmit={handleSubmit} className="relative group">
        <Search size={18} className="absolute left-4 top-1/2 -translate-y-1/2 text-muted group-focus-within:text-accent transition-colors" />
        <input
          type="text"
          value={value}
          onChange={(e) => setValue(e.target.value.toUpperCase())}
          placeholder={placeholder}
          disabled={loading}
          className="input-field pl-12 pr-24 py-4 text-base font-mono tracking-wider disabled:opacity-60"
          id="stock-search-input"
          autoComplete="off"
          spellCheck={false}
        />
        <div className="absolute right-3 top-1/2 -translate-y-1/2 flex items-center gap-2">
          <AnimatePresence>
            {value && !loading && (
              <motion.button
                type="button"
                onClick={clear}
                initial={{ opacity: 0, scale: 0.8 }}
                animate={{ opacity: 1, scale: 1 }}
                exit={{ opacity: 0, scale: 0.8 }}
                className="text-muted hover:text-slate-300 transition-colors p-1"
              >
                <X size={14} />
              </motion.button>
            )}
          </AnimatePresence>
          <button
            type="submit"
            disabled={loading || value.trim().length < 2}
            className="btn-primary py-2 px-4 text-sm disabled:opacity-50 disabled:cursor-not-allowed flex items-center gap-1.5"
          >
            {loading ? <Loader2 size={14} className="animate-spin" /> : null}
            {loading ? "Analyzing…" : "Analyze"}
          </button>
        </div>
      </form>

      {/* Quick pick chips */}
      <div className="flex flex-wrap gap-2 mt-3">
        <span className="text-xs text-muted font-mono self-center">Popular:</span>
        {POPULAR.map((sym) => (
          <button
            key={sym}
            onClick={() => { setValue(sym); onSearch(sym); }}
            disabled={loading}
            className="px-2.5 py-1 text-xs font-mono rounded-md bg-card border border-faint text-muted
                       hover:border-accent hover:text-accent-hot transition-colors disabled:opacity-40"
          >
            {sym}
          </button>
        ))}
      </div>
    </div>
  );
}
