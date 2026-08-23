"use client";

import { ChatMessage as ChatMessageType } from "@/lib/types";
import SourceCard from "./SourceCard";
import { BookOpen, User, Copy, Check, Sparkles } from "lucide-react";
import { useState } from "react";

interface ChatMessageProps {
  message: ChatMessageType;
}

export default function ChatMessage({ message }: ChatMessageProps) {
  const isAssistant = message.role === "assistant";
  const [copied, setCopied] = useState(false);

  const handleCopy = () => {
    navigator.clipboard.writeText(message.content);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div
      className={`py-4 px-4 sm:px-6 rounded-2xl flex gap-3.5 transition-colors ${
        isAssistant
          ? "bg-white border border-slate-200/80 shadow-sm"
          : "bg-indigo-50/50 border border-indigo-100"
      }`}
    >
      {/* Avatar */}
      <div className="shrink-0">
        {isAssistant ? (
          <div className="w-8 h-8 rounded-xl bg-indigo-600 flex items-center justify-center text-white shadow-sm shadow-indigo-200">
            <Sparkles className="w-4 h-4" />
          </div>
        ) : (
          <div className="w-8 h-8 rounded-xl bg-slate-700 flex items-center justify-center text-white">
            <User className="w-4 h-4" />
          </div>
        )}
      </div>

      {/* Message Content & Sources */}
      <div className="flex-1 min-w-0 space-y-3">
        <div className="flex items-center justify-between gap-2">
          <span className="text-xs font-semibold text-slate-900">
            {isAssistant ? "CampusRAG Assistant" : "You"}
          </span>
          <button
            onClick={handleCopy}
            title="Copy answer"
            className="text-slate-400 hover:text-slate-600 p-1 rounded-md transition-colors"
          >
            {copied ? <Check className="w-3.5 h-3.5 text-green-600" /> : <Copy className="w-3.5 h-3.5" />}
          </button>
        </div>

        <div className="text-sm text-slate-800 leading-relaxed whitespace-pre-wrap">
          {message.content}
        </div>

        {/* Source Cards */}
        {isAssistant && message.sources && message.sources.length > 0 && (
          <div className="mt-4 pt-4 border-t border-slate-100">
            <p className="text-[11px] font-semibold text-slate-500 uppercase tracking-wider mb-2.5 flex items-center gap-1.5">
              <BookOpen className="w-3.5 h-3.5 text-indigo-600" />
              Verified College Sources ({message.sources.length})
            </p>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
              {message.sources.map((src, idx) => (
                <SourceCard key={src.id || idx} source={src} index={idx} />
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
