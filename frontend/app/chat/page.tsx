"use client";

import { useState, useEffect, useRef } from "react";
import { api } from "@/lib/api";
import { Conversation, ChatMessage as ChatMessageType } from "@/lib/types";
import ConversationList from "@/components/chat/ConversationList";
import ChatMessage from "@/components/chat/ChatMessage";
import ChatInput from "@/components/chat/ChatInput";
import { BookOpen, Sparkles, AlertCircle, Loader2 } from "lucide-react";
import RouteGuard from "@/components/auth/RouteGuard";

export default function ChatPage() {
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [activeConversationId, setActiveConversationId] = useState<string | null>(null);
  const [messages, setMessages] = useState<ChatMessageType[]>([]);
  const [loadingHistory, setLoadingHistory] = useState(false);
  const [sending, setSending] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  // Load conversations on mount
  useEffect(() => {
    loadConversations();
  }, []);

  // Load messages whenever active conversation changes
  useEffect(() => {
    if (activeConversationId) {
      loadMessages(activeConversationId);
    } else {
      setMessages([]);
    }
  }, [activeConversationId]);

  // Scroll to bottom when messages update
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, sending]);

  const loadConversations = async () => {
    try {
      setLoadingHistory(true);
      const data = await api.getConversations();
      setConversations(data || []);
      if (data && data.length > 0 && !activeConversationId) {
        setActiveConversationId(data[0].id);
      }
    } catch (err: any) {
      console.error("Failed to load conversations:", err);
    } finally {
      setLoadingHistory(false);
    }
  };

  const loadMessages = async (convId: string) => {
    try {
      setLoadingHistory(true);
      setError(null);
      const msgs = await api.getMessages(convId);
      setMessages(msgs || []);
    } catch (err: any) {
      setError("Failed to load message history.");
    } finally {
      setLoadingHistory(false);
    }
  };

  const handleSendMessage = async (text: string) => {
    if (!text.trim() || sending) return;

    setError(null);
    const tempUserMsg: ChatMessageType = {
      id: "temp-" + Date.now(),
      conversation_id: activeConversationId || "new",
      role: "user",
      content: text,
      created_at: new Date().toISOString(),
    };

    // Optimistically append user message
    setMessages((prev) => [...prev, tempUserMsg]);
    setSending(true);

    try {
      const response = await api.sendQuestion(text, activeConversationId);
      
      const asstMsg: ChatMessageType = {
        id: response.message_id,
        conversation_id: response.conversation_id,
        role: "assistant",
        content: response.answer,
        sources: response.sources || [],
        created_at: response.created_at || new Date().toISOString(),
      };

      setMessages((prev) => [...prev, asstMsg]);

      // If this was a new conversation, update active ID and list
      if (!activeConversationId || activeConversationId !== response.conversation_id) {
        setActiveConversationId(response.conversation_id);
        loadConversations();
      }
    } catch (err: any) {
      setError(err.response?.data?.detail || "Failed to get an answer. Please verify server connectivity.");
    } finally {
      setSending(false);
    }
  };

  const handleNewConversation = () => {
    setActiveConversationId(null);
    setMessages([]);
    setError(null);
  };

  const handleDeleteConversation = async (convId: string, e: React.MouseEvent) => {
    e.stopPropagation();
    if (!confirm("Are you sure you want to delete this conversation?")) return;

    try {
      await api.deleteConversation(convId);
      setConversations((prev) => prev.filter((c) => c.id !== convId));
      if (activeConversationId === convId) {
        handleNewConversation();
      }
    } catch (err) {
      alert("Failed to delete conversation.");
    }
  };

  return (
    <RouteGuard>
    <div className="flex-1 flex flex-col sm:flex-row h-[calc(100vh-4rem)] overflow-hidden bg-slate-50">
      {/* Sidebar Conversations */}
      <ConversationList
        conversations={conversations}
        activeId={activeConversationId}
        onSelect={(id) => setActiveConversationId(id)}
        onNew={handleNewConversation}
        onDelete={handleDeleteConversation}
        loading={loadingHistory && conversations.length === 0}
      />

      {/* Main Chat Area */}
      <div className="flex-1 flex flex-col h-full bg-slate-50 min-w-0">
        {/* Messages Scroll Area */}
        <div className="flex-1 overflow-y-auto p-4 sm:p-6 space-y-4 max-w-4xl mx-auto w-full">
          {error && (
            <div className="p-4 rounded-xl bg-red-50 border border-red-200 text-red-700 text-sm flex items-start gap-3">
              <AlertCircle className="w-5 h-5 text-red-500 shrink-0 mt-0.5" />
              <span>{error}</span>
            </div>
          )}

          {messages.length === 0 && !sending ? (
            /* Empty State Hero */
            <div className="h-full flex flex-col items-center justify-center text-center p-8 my-auto">
              <div className="w-16 h-16 rounded-2xl bg-indigo-600 flex items-center justify-center text-white shadow-lg shadow-indigo-200 mb-6">
                <BookOpen className="w-8 h-8" />
              </div>
              <h2 className="text-2xl font-bold text-slate-900 tracking-tight">
                Ask CampusRAG
              </h2>
              <p className="text-sm text-slate-500 max-w-md mt-2 leading-relaxed">
                Your AI assistant is grounded in official college handbooks, fee guidelines, academic calendars, and hostel policies.
              </p>
              <div className="mt-6 flex items-center gap-2 text-xs text-indigo-700 bg-indigo-50 border border-indigo-100 px-3.5 py-1.5 rounded-full font-medium">
                <Sparkles className="w-3.5 h-3.5" />
                Select a sample prompt below or type your question
              </div>
            </div>
          ) : (
            messages.map((m) => <ChatMessage key={m.id} message={m} />)
          )}

          {/* Loading Indicator when streaming/synthesizing */}
          {sending && (
            <div className="py-4 px-6 rounded-2xl bg-white border border-slate-200 shadow-sm flex items-center gap-3 text-slate-500 text-sm">
              <Loader2 className="w-4 h-4 text-indigo-600 animate-spin" />
              <span>Searching knowledge base and synthesizing grounded answer...</span>
            </div>
          )}

          <div ref={messagesEndRef} />
        </div>

        {/* Chat Input Bar */}
        <ChatInput onSendMessage={handleSendMessage} loading={sending} />
      </div>
    </div>
    </RouteGuard>
  );
}
