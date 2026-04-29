"use client";

import { useState, useRef, useEffect, useCallback } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { Send, Loader2, Bot, User } from "lucide-react";
import axios from "axios";

interface Message { role: "user" | "assistant"; content: string; }

const API = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8001/api";

const STARTERS = [
  "What is RSI?",
  "Is Nifty bullish today?",
  "How to read the risk score?",
  "What is FII?",
];

export default function ChatWindow() {
  const [messages, setMessages] = useState<Message[]>([
    {
      role: "assistant",
      content: "Namaste! 🙏 I'm MarketMind AI's financial assistant. I can help you understand stocks, indicators, and market concepts in simple English or Hinglish. What would you like to know?",
    },
  ]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const send = useCallback(async (text: string) => {
    const trimmed = text.trim();
    if (!trimmed || loading) return;

    const userMsg: Message = { role: "user", content: trimmed };
    setMessages((prev) => [...prev, userMsg]);
    setInput("");
    setLoading(true);

    try {
      const history = messages.slice(-10).map((m) => ({ role: m.role, content: m.content }));
      const { data } = await axios.post(`${API}/chat`, { message: trimmed, history });
      setMessages((prev) => [...prev, { role: "assistant", content: data.reply }]);
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        { role: "assistant", content: "Sorry, I'm having trouble connecting right now. Please try again in a moment." },
      ]);
    } finally {
      setLoading(false);
    }
  }, [messages, loading]);

  return (
    <div className="flex flex-col h-full max-h-[calc(100vh-10rem)] card overflow-hidden">
      {/* Header */}
      <div className="flex items-center gap-3 px-5 py-4 border-b border-border/40 bg-cardMid flex-shrink-0">
        <div className="w-9 h-9 rounded-full bg-accent/20 border border-accent/30 flex items-center justify-center">
          <Bot size={18} className="text-accent" />
        </div>
        <div>
          <p className="font-display font-700 text-sm">MarketMind Assistant</p>
          <p className="text-xs text-emerald-400 font-mono">● Online · Powered by Gemini</p>
        </div>
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto px-5 py-4 flex flex-col gap-4 min-h-0">
        <AnimatePresence initial={false}>
          {messages.map((msg, i) => (
            <motion.div
              key={i}
              initial={{ opacity: 0, y: 12, scale: 0.97 }}
              animate={{ opacity: 1, y: 0, scale: 1 }}
              transition={{ duration: 0.25 }}
              className={`flex gap-3 ${msg.role === "user" ? "flex-row-reverse" : "flex-row"}`}
            >
              {/* Avatar */}
              <div className={`flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center border
                ${msg.role === "assistant"
                  ? "bg-accent/10 border-accent/30"
                  : "bg-slate-700 border-slate-600"
                }`}
              >
                {msg.role === "assistant"
                  ? <Bot size={14} className="text-accent" />
                  : <User size={14} className="text-slate-300" />
                }
              </div>

              {/* Bubble */}
              <div
                className={`max-w-[80%] px-4 py-3 rounded-2xl text-sm leading-relaxed
                  ${msg.role === "assistant"
                    ? "bg-card border border-border/40 text-slate-200 rounded-tl-sm"
                    : "bg-accent text-white rounded-tr-sm"
                  }`}
              >
                {msg.content}
              </div>
            </motion.div>
          ))}
        </AnimatePresence>

        {/* Typing indicator */}
        <AnimatePresence>
          {loading && (
            <motion.div
              initial={{ opacity: 0, y: 8 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0 }}
              className="flex gap-3 items-center"
            >
              <div className="w-8 h-8 rounded-full bg-accent/10 border border-accent/30 flex items-center justify-center flex-shrink-0">
                <Bot size={14} className="text-accent" />
              </div>
              <div className="bg-card border border-border/40 rounded-2xl rounded-tl-sm px-4 py-3 flex gap-1.5">
                {[0, 1, 2].map((d) => (
                  <span key={d} className="w-2 h-2 rounded-full bg-muted animate-bounce"
                    style={{ animationDelay: `${d * 0.15}s` }} />
                ))}
              </div>
            </motion.div>
          )}
        </AnimatePresence>
        <div ref={bottomRef} />
      </div>

      {/* Starter chips */}
      {messages.length === 1 && (
        <div className="px-5 pb-3 flex flex-wrap gap-2 flex-shrink-0">
          {STARTERS.map((s) => (
            <button
              key={s}
              onClick={() => send(s)}
              className="btn-ghost text-xs py-1.5 px-3"
            >
              {s}
            </button>
          ))}
        </div>
      )}

      {/* Input */}
      <div className="flex gap-3 px-5 py-4 border-t border-border/40 bg-cardMid flex-shrink-0">
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && !e.shiftKey && send(input)}
          placeholder="Ask anything about markets, stocks, indicators…"
          disabled={loading}
          className="input-field py-2.5 text-sm disabled:opacity-60"
          id="chat-input"
        />
        <button
          onClick={() => send(input)}
          disabled={loading || !input.trim()}
          className="btn-primary px-4 flex-shrink-0 disabled:opacity-50"
          id="chat-send-btn"
        >
          {loading ? <Loader2 size={16} className="animate-spin" /> : <Send size={16} />}
        </button>
      </div>
    </div>
  );
}
