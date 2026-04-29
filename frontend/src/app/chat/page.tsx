"use client";

import { MessageCircle } from "lucide-react";
import ChatWindow from "@/components/ChatWindow";

export default function ChatPage() {
  return (
    <div className="max-w-4xl mx-auto px-4 py-8 flex flex-col gap-6 h-[calc(100vh-5rem)]">
      {/* Header */}
      <div>
        <div className="flex items-center gap-2 mb-2">
          <MessageCircle size={20} className="text-accent" />
          <p className="stat-label">AI FINANCIAL ASSISTANT</p>
        </div>
        <h1 className="font-display text-3xl font-800 text-slate-100">MarketMind Chat</h1>
        <p className="text-muted text-sm mt-1">
          Ask anything about Indian markets, indicators, or stock concepts. Powered by Gemini.
        </p>
      </div>

      {/* Chat window — fills remaining height */}
      <div className="flex-1 min-h-0">
        <ChatWindow />
      </div>
    </div>
  );
}
