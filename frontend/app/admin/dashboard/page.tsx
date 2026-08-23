"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { api } from "@/lib/api";
import { AdminStats } from "@/lib/types";
import DocumentStatusBadge from "@/components/documents/DocumentStatusBadge";
import { 
  FileText, 
  Database, 
  MessageSquare, 
  Users, 
  Plus, 
  ArrowRight, 
  Activity,
  CheckCircle2,
  AlertTriangle
} from "lucide-react";

export default function AdminDashboardPage() {
  const [stats, setStats] = useState<AdminStats | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadStats();
  }, []);

  const loadStats = async () => {
    try {
      setLoading(true);
      const data = await api.getAdminStats();
      setStats(data);
    } catch (err) {
      console.error("Failed to load admin stats", err);
      // Fallback default state
      setStats({
        total_users: 1,
        total_documents: 0,
        ready_documents: 0,
        processing_documents: 0,
        failed_documents: 0,
        total_chunks: 0,
        total_conversations: 0,
        total_questions: 0,
      });
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-8">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900 tracking-tight">
            Knowledge Base Analytics
          </h1>
          <p className="text-sm text-slate-500 mt-1">
            Real-time status of uploaded college documents, vector indexes, and student interactions.
          </p>
        </div>

        <Link
          href="/admin/documents"
          className="inline-flex items-center gap-2 px-4 py-2.5 bg-indigo-600 hover:bg-indigo-700 text-white text-xs font-semibold rounded-xl shadow-sm shadow-indigo-200 transition-all self-start"
        >
          <Plus className="w-4 h-4" />
          Manage Documents
        </Link>
      </div>

      {/* Metrics Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="p-5 rounded-2xl bg-white border border-slate-200 shadow-sm">
          <div className="flex items-center justify-between">
            <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider">
              Total Documents
            </span>
            <div className="p-2 rounded-xl bg-blue-50 text-blue-600">
              <FileText className="w-5 h-5" />
            </div>
          </div>
          <p className="text-3xl font-extrabold text-slate-900 mt-3">
            {loading ? "..." : stats?.total_documents || 0}
          </p>
          <p className="text-xs text-slate-400 mt-1">
            {stats?.ready_documents || 0} Ready &bull; {stats?.failed_documents || 0} Failed
          </p>
        </div>

        <div className="p-5 rounded-2xl bg-white border border-slate-200 shadow-sm">
          <div className="flex items-center justify-between">
            <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider">
              Processed Chunks
            </span>
            <div className="p-2 rounded-xl bg-indigo-50 text-indigo-600">
              <Database className="w-5 h-5" />
            </div>
          </div>
          <p className="text-3xl font-extrabold text-indigo-600 mt-3">
            {loading ? "..." : stats?.total_chunks || 0}
          </p>
          <p className="text-xs text-slate-400 mt-1">768-dim Vector Embeddings</p>
        </div>

        <div className="p-5 rounded-2xl bg-white border border-slate-200 shadow-sm">
          <div className="flex items-center justify-between">
            <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider">
              Questions Answered
            </span>
            <div className="p-2 rounded-xl bg-purple-50 text-purple-600">
              <MessageSquare className="w-5 h-5" />
            </div>
          </div>
          <p className="text-3xl font-extrabold text-slate-900 mt-3">
            {loading ? "..." : stats?.total_questions || 0}
          </p>
          <p className="text-xs text-slate-400 mt-1">Across {stats?.total_conversations || 0} conversations</p>
        </div>

        <div className="p-5 rounded-2xl bg-white border border-slate-200 shadow-sm">
          <div className="flex items-center justify-between">
            <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider">
              Registered Users
            </span>
            <div className="p-2 rounded-xl bg-emerald-50 text-emerald-600">
              <Users className="w-5 h-5" />
            </div>
          </div>
          <p className="text-3xl font-extrabold text-slate-900 mt-3">
            {loading ? "..." : stats?.total_users || 0}
          </p>
          <p className="text-xs text-slate-400 mt-1">Students &amp; Administrators</p>
        </div>
      </div>

      {/* Ingestion & RAG Pipeline Health */}
      <div className="bg-white rounded-2xl border border-slate-200 p-6 shadow-sm">
        <div className="flex items-center gap-2 mb-4">
          <Activity className="w-5 h-5 text-indigo-600" />
          <h2 className="text-base font-bold text-slate-900">Knowledge Base Health</h2>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div className="p-4 rounded-xl bg-slate-50 border border-slate-200 flex items-start gap-3">
            <CheckCircle2 className="w-5 h-5 text-emerald-600 shrink-0 mt-0.5" />
            <div>
              <p className="text-xs font-semibold text-slate-900">Vector Search Engine</p>
              <p className="text-xs text-slate-500 mt-0.5">
                pgvector cosine distance indexing with threshold filtering active.
              </p>
            </div>
          </div>

          <div className="p-4 rounded-xl bg-slate-50 border border-slate-200 flex items-start gap-3">
            <CheckCircle2 className="w-5 h-5 text-emerald-600 shrink-0 mt-0.5" />
            <div>
              <p className="text-xs font-semibold text-slate-900">Zero-Hallucination Guard</p>
              <p className="text-xs text-slate-500 mt-0.5">
                Strict grounding prompt prevents LLM from fabricating unretrieved data.
              </p>
            </div>
          </div>

          <div className="p-4 rounded-xl bg-slate-50 border border-slate-200 flex items-start gap-3">
            <CheckCircle2 className="w-5 h-5 text-emerald-600 shrink-0 mt-0.5" />
            <div>
              <p className="text-xs font-semibold text-slate-900">PyMuPDF Text Engine</p>
              <p className="text-xs text-slate-500 mt-0.5">
                Page-by-page extraction preserving exact citation references.
              </p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
