"use client";

import { useEffect, useState } from "react";
import axios from "axios";
import { motion } from "framer-motion";
import { Layers, RefreshCw } from "lucide-react";
import SectorTable from "@/components/SectorTable";

const API = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8001/api";

function Skeleton() {
  return (
    <div className="flex flex-col gap-2">
      {[...Array(9)].map((_, i) => (
        <div key={i} className="skeleton h-12 rounded-lg" style={{ animationDelay: `${i * 0.05}s` }} />
      ))}
    </div>
  );
}

export default function SectorsPage() {
  const [sectors, setSectors] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [lastFetched, setLastFetched] = useState<Date | null>(null);

  const load = async () => {
    setLoading(true); setError("");
    try {
      const { data } = await axios.get(`${API}/sectors`);
      setSectors(data);
      setLastFetched(new Date());
    } catch (e) {
      setError("Could not load sector data. Is the backend running?");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { load(); }, []);

  const top = sectors[0];
  const weak = sectors[sectors.length - 1];

  return (
    <div className="max-w-7xl mx-auto px-4 py-8 flex flex-col gap-8">
      {/* Header */}
      <div className="flex items-start justify-between flex-wrap gap-4">
        <div>
          <div className="flex items-center gap-2 mb-2">
            <Layers size={20} className="text-accent" />
            <p className="stat-label">SECTOR INTELLIGENCE</p>
          </div>
          <h1 className="font-display text-3xl font-800 text-slate-100">Sector Rankings</h1>
          <p className="text-muted text-sm mt-1">9 NSE sectors ranked by 2-month price momentum</p>
        </div>
        <button onClick={load} disabled={loading} className="btn-ghost flex items-center gap-2 text-sm">
          <RefreshCw size={14} className={loading ? "animate-spin" : ""} />
          {lastFetched ? `Updated ${lastFetched.toLocaleTimeString()}` : "Refresh"}
        </button>
      </div>

      {/* Summary cards */}
      {!loading && sectors.length > 0 && (
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <motion.div initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }}
            className="card p-5 border-emerald/20 bg-emerald/5">
            <p className="stat-label mb-2">Top Sector</p>
            <p className="font-display text-xl font-700 text-emerald-400">{top?.sector}</p>
            <p className="num text-sm positive mt-1">+{top?.momentum.toFixed(1)}% momentum</p>
            <p className="text-xs text-muted mt-1">{top?.reason}</p>
          </motion.div>

          <motion.div initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.05 }}
            className="card p-5">
            <p className="stat-label mb-2">Sectors with BUY Signal</p>
            <p className="num text-4xl font-700 text-accent">
              {sectors.filter(s => s.signal.includes("BUY")).length}
            </p>
            <p className="text-xs text-muted mt-1">out of 9 sectors</p>
          </motion.div>

          <motion.div initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.10 }}
            className="card p-5 border-rose/20 bg-rose/5">
            <p className="stat-label mb-2">Weakest Sector</p>
            <p className="font-display text-xl font-700 text-rose-400">{weak?.sector}</p>
            <p className={`num text-sm mt-1 ${weak?.momentum < 0 ? "negative" : "positive"}`}>
              {weak?.momentum.toFixed(1)}% momentum
            </p>
            <p className="text-xs text-muted mt-1">{weak?.reason}</p>
          </motion.div>
        </div>
      )}

      {/* Error */}
      {error && (
        <div className="card p-4 border-rose/30 bg-rose/8 text-rose-300 text-sm">{error}</div>
      )}

      {/* Table */}
      {loading ? <Skeleton /> : sectors.length > 0 ? (
        <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ delay: 0.15 }}>
          <SectorTable sectors={sectors} />
        </motion.div>
      ) : null}

      <p className="text-xs text-muted text-center">
        Momentum based on 5 representative NSE stocks per sector. Not SEBI registered advice.
      </p>
    </div>
  );
}
