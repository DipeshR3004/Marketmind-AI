"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { motion } from "framer-motion";
import { TrendingUp, BarChart2, Globe, MessageCircle, Layers } from "lucide-react";
import clsx from "clsx";

const NAV_ITEMS = [
  { label: "Dashboard", href: "/", icon: BarChart2 },
  { label: "Analyzer", href: "/analyze", icon: TrendingUp },
  { label: "Sectors", href: "/sectors", icon: Layers },
  { label: "FX Impact", href: "/fx", icon: Globe },
  { label: "AI Chat", href: "/chat", icon: MessageCircle },
];

export default function Navbar() {
  const pathname = usePathname();

  return (
    <header className="fixed top-0 left-0 right-0 z-50 h-20">
      <div className="absolute inset-0 glass border-b border-border/30" />
      <div className="relative max-w-7xl mx-auto px-4 h-full flex items-center justify-between">
        {/* Logo */}
        <Link href="/" className="flex items-center gap-2.5 group">
          <div className="w-8 h-8 rounded-lg bg-accent/20 border border-accent/40 flex items-center justify-center
                          group-hover:bg-accent/30 transition-colors glow-accent">
            <TrendingUp size={16} className="text-accent" />
          </div>
          <div>
            <span className="font-display font-800 text-sm text-slate-100 leading-none block">
              MarketMind
            </span>
            <span className="font-mono text-[10px] text-accent leading-none block tracking-wider">
              AI
            </span>
          </div>
        </Link>

        {/* Nav links */}
        <nav className="flex items-center gap-1">
          {NAV_ITEMS.map(({ label, href, icon: Icon }) => {
            const active = pathname === href || (href !== "/" && pathname.startsWith(href));
            return (
              <Link
                key={href}
                href={href}
                className={clsx(
                  "relative flex items-center gap-1.5 px-3.5 py-2 rounded-lg text-sm transition-colors font-body",
                  active
                    ? "text-accent-hot"
                    : "text-muted hover:text-slate-300"
                )}
              >
                {active && (
                  <motion.span
                    layoutId="nav-pill"
                    className="absolute inset-0 rounded-lg bg-accent/10 border border-accent/20"
                    transition={{ type: "spring", stiffness: 400, damping: 30 }}
                  />
                )}
                <Icon size={14} className="relative z-10" />
                <span className="relative z-10 font-medium">{label}</span>
              </Link>
            );
          })}
        </nav>

        {/* Live badge */}
        <div className="flex items-center gap-2 text-xs font-mono text-muted">
          <span className="relative flex h-2 w-2">
            <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75" />
            <span className="relative inline-flex rounded-full h-2 w-2 bg-emerald-500" />
          </span>
          NSE LIVE
        </div>
      </div>
    </header>
  );
}
