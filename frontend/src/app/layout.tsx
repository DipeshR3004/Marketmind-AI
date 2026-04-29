import type { Metadata } from "next";
import { Sora, DM_Sans, DM_Mono } from "next/font/google";
import "./globals.css";
import Navbar from "@/components/Navbar";

const sora = Sora({
  subsets: ["latin"],
  variable: "--font-sora",
  display: "swap",
  weight: ["400", "500", "600", "700", "800"],
});

const dmSans = DM_Sans({
  subsets: ["latin"],
  variable: "--font-dm-sans",
  display: "swap",
  weight: ["400", "500", "600"],
});

const dmMono = DM_Mono({
  subsets: ["latin"],
  variable: "--font-dm-mono",
  display: "swap",
  weight: ["400", "500"],
});

export const metadata: Metadata = {
  metadataBase: new URL("http://localhost:3000"),
  title: "MarketMind AI — Decision Intelligence for Indian Traders",
  description:
    "Don't just predict the market. Understand it. AI-powered probability, risk, and sentiment analysis for NSE & BSE retail traders.",
  keywords: ["NSE", "BSE", "stock analysis", "India", "AI trading", "SEBI", "Nifty"],
  openGraph: {
    title: "MarketMind AI",
    description: "Decision Intelligence Platform for Indian retail traders.",
    type: "website",
  },
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" className={`${sora.variable} ${dmSans.variable} ${dmMono.variable}`} suppressHydrationWarning>
      <body className="bg-surface text-slate-100 font-body antialiased min-h-screen">
        {/* Ambient background glow */}
        <div className="fixed inset-0 pointer-events-none z-0">
          <div className="absolute inset-0 bg-grid-pattern bg-grid-pattern opacity-100" />
          <div className="absolute top-0 left-1/2 -translate-x-1/2 w-[900px] h-[500px] bg-accent/10 rounded-full blur-[120px]" />
          <div className="absolute bottom-0 right-0 w-[600px] h-[400px] bg-emerald/5 rounded-full blur-[100px]" />
        </div>

        <div className="relative z-10">
          <Navbar />
          <main className="pt-20 min-h-screen">{children}</main>
        </div>

        {/* Disclaimer bar */}
        <footer className="relative z-10 border-t border-border/40 py-3 px-4 text-center text-xs text-muted font-mono">
          MarketMind AI is for educational purposes only. Not SEBI registered advice.
          &nbsp;|&nbsp; NSE & BSE data via yfinance.
        </footer>
      </body>
    </html>
  );
}
