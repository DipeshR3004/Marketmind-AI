/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    "./src/pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/components/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        // ── MarketMind Design Tokens ──────────────────────────────────
        bg: "#0a0f1e",          // Deepest background
        surface: "#0f172a",          // Main surface
        card: "#1e293b",          // Card background
        cardMid: "#162032",          // Mid-level card
        border: "#1e3a5f",          // Border / separator
        accent: "#3b82f6",          // Primary accent — electric blue
        accentHot: "#60a5fa",          // Lighter accent for hover
        emerald: "#10b981",          // Positive / bullish
        rose: "#f43f5e",          // Negative / bearish
        amber: "#f59e0b",          // Warning / medium risk
        muted: "#64748b",          // Muted text
        faint: "#334155",          // Very faint UI
      },
      fontFamily: {
        display: ["var(--font-sora)", "system-ui", "sans-serif"],
        body: ["var(--font-dm-sans)", "system-ui", "sans-serif"],
        mono: ["var(--font-dm-mono)", "monospace"],
      },
      backgroundImage: {
        "grid-pattern":
          "radial-gradient(circle at 1px 1px, rgba(59,130,246,0.08) 1px, transparent 0)",
        "accent-glow":
          "radial-gradient(ellipse at top, rgba(59,130,246,0.15) 0%, transparent 70%)",
      },
      backgroundSize: {
        "grid-pattern": "28px 28px",
      },
      boxShadow: {
        glow: "0 0 20px rgba(59,130,246,0.3)",
        "glow-sm": "0 0 10px rgba(59,130,246,0.2)",
        card: "0 4px 24px rgba(0,0,0,0.4)",
      },
      animation: {
        "pulse-slow": "pulse 3s cubic-bezier(0.4,0,0.6,1) infinite",
        "fade-up": "fadeUp 0.5s ease forwards",
        "fade-in": "fadeIn 0.4s ease forwards",
        "slide-in-r": "slideInR 0.35s ease forwards",
        "spin-slow": "spin 8s linear infinite",
      },
      keyframes: {
        fadeUp: { "0%": { opacity: "0", transform: "translateY(16px)" }, "100%": { opacity: "1", transform: "translateY(0)" } },
        fadeIn: { "0%": { opacity: "0" }, "100%": { opacity: "1" } },
        slideInR: { "0%": { opacity: "0", transform: "translateX(20px)" }, "100%": { opacity: "1", transform: "translateX(0)" } },
      },
    },
  },
  plugins: [],
};
