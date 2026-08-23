"use client";

import Link from "next/link";
import { 
  BookOpen, 
  FileSearch, 
  Database, 
  Cpu, 
  CheckCircle2, 
  ArrowRight, 
  ShieldCheck, 
  Sparkles,
  Search,
  School,
  GraduationCap,
  Award
} from "lucide-react";

export default function HomePage() {
  return (
    <div className="flex-1 flex flex-col">
      {/* Hero Section */}
      <section className="relative overflow-hidden pt-16 pb-20 lg:pt-24 lg:pb-28 bg-gradient-to-b from-indigo-50/50 via-white to-slate-50 border-b border-slate-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 text-center relative z-10">
          <div className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full bg-indigo-50 border border-indigo-100 text-indigo-700 text-xs font-semibold uppercase tracking-wider mb-6 shadow-sm">
            <Sparkles className="w-3.5 h-3.5" />
            Ground-Truth AI College Assistant
          </div>

          <h1 className="text-4xl sm:text-5xl lg:text-6xl font-extrabold text-slate-900 tracking-tight max-w-4xl mx-auto leading-tight sm:leading-tight">
            Accurate College Information. <br className="hidden sm:inline" />
            <span className="bg-gradient-to-r from-indigo-600 to-purple-600 bg-clip-text text-transparent">
              Zero Hallucinations.
            </span>
          </h1>

          <p className="mt-6 text-lg sm:text-xl text-slate-600 max-w-2xl mx-auto leading-relaxed">
            CampusRAG answers your questions directly from administrator-verified college documents, fee charts, hostel rules, and academic regulations with exact page citations.
          </p>

          <div className="mt-10 flex flex-col sm:flex-row items-center justify-center gap-4">
            <Link
              href="/register"
              className="w-full sm:w-auto px-8 py-3.5 text-base font-semibold text-white bg-indigo-600 hover:bg-indigo-700 rounded-xl shadow-lg shadow-indigo-200 hover:shadow-xl transition-all flex items-center justify-center gap-2 group"
            >
              Get Started Free
              <ArrowRight className="w-4 h-4 group-hover:translate-x-0.5 transition-transform" />
            </Link>
            <Link
              href="/chat"
              className="w-full sm:w-auto px-8 py-3.5 text-base font-semibold text-slate-700 bg-white hover:bg-slate-50 border border-slate-300 rounded-xl shadow-sm transition-all flex items-center justify-center gap-2"
            >
              <Search className="w-4 h-4 text-slate-500" />
              Try Assistant
            </Link>
          </div>

          {/* Quick Stats Banner */}
          <div className="mt-16 grid grid-cols-2 md:grid-cols-4 gap-4 max-w-4xl mx-auto">
            <div className="p-4 rounded-xl bg-white border border-slate-200 shadow-sm text-center">
              <p className="text-2xl font-bold text-indigo-600">100%</p>
              <p className="text-xs font-medium text-slate-500 mt-1">Grounded in College PDFs</p>
            </div>
            <div className="p-4 rounded-xl bg-white border border-slate-200 shadow-sm text-center">
              <p className="text-2xl font-bold text-indigo-600">&lt; 1s</p>
              <p className="text-xs font-medium text-slate-500 mt-1">pgvector Cosine Search</p>
            </div>
            <div className="p-4 rounded-xl bg-white border border-slate-200 shadow-sm text-center">
              <p className="text-2xl font-bold text-indigo-600">Exact</p>
              <p className="text-xs font-medium text-slate-500 mt-1">Page & Snippet Citations</p>
            </div>
            <div className="p-4 rounded-xl bg-white border border-slate-200 shadow-sm text-center">
              <p className="text-2xl font-bold text-indigo-600">Zero</p>
              <p className="text-xs font-medium text-slate-500 mt-1">Speculative Hallucinations</p>
            </div>
          </div>
        </div>
      </section>

      {/* RAG Pipeline Visualizer */}
      <section className="py-20 bg-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center max-w-3xl mx-auto mb-16">
            <h2 className="text-xs font-bold text-indigo-600 uppercase tracking-wider">How It Works</h2>
            <p className="text-3xl font-extrabold text-slate-900 mt-2">
              The Real-Time RAG Verification Architecture
            </p>
            <p className="text-slate-600 mt-4">
              Unlike generic chatbots that guess answers, CampusRAG adheres to a strict 5-stage retrieval pipeline.
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-5 gap-4 relative">
            <div className="p-5 rounded-2xl bg-slate-50 border border-slate-200 flex flex-col items-center text-center">
              <div className="w-12 h-12 rounded-xl bg-blue-100 text-blue-600 flex items-center justify-center mb-4">
                <BookOpen className="w-6 h-6" />
              </div>
              <h3 className="font-bold text-slate-900 text-sm">1. Official PDF</h3>
              <p className="text-xs text-slate-500 mt-2">
                Admin uploads official handbooks, fees, and rules to Supabase Storage.
              </p>
            </div>

            <div className="p-5 rounded-2xl bg-slate-50 border border-slate-200 flex flex-col items-center text-center">
              <div className="w-12 h-12 rounded-xl bg-indigo-100 text-indigo-600 flex items-center justify-center mb-4">
                <FileSearch className="w-6 h-6" />
              </div>
              <h3 className="font-bold text-slate-900 text-sm">2. Chunking & Meta</h3>
              <p className="text-xs text-slate-500 mt-2">
                PyMuPDF extracts text, cleans noise, and slices into overlapping chunks with page tags.
              </p>
            </div>

            <div className="p-5 rounded-2xl bg-slate-50 border border-slate-200 flex flex-col items-center text-center">
              <div className="w-12 h-12 rounded-xl bg-purple-100 text-purple-600 flex items-center justify-center mb-4">
                <Database className="w-6 h-6" />
              </div>
              <h3 className="font-bold text-slate-900 text-sm">3. pgvector Store</h3>
              <p className="text-xs text-slate-500 mt-2">
                Gemini generates 768-dim embeddings indexed with HNSW in PostgreSQL.
              </p>
            </div>

            <div className="p-5 rounded-2xl bg-slate-50 border border-slate-200 flex flex-col items-center text-center">
              <div className="w-12 h-12 rounded-xl bg-amber-100 text-amber-600 flex items-center justify-center mb-4">
                <Search className="w-6 h-6" />
              </div>
              <h3 className="font-bold text-slate-900 text-sm">4. Semantic Match</h3>
              <p className="text-xs text-slate-500 mt-2">
                Student query is vectorized and compared using cosine distance with strict thresholds.
              </p>
            </div>

            <div className="p-5 rounded-2xl bg-slate-50 border border-slate-200 flex flex-col items-center text-center">
              <div className="w-12 h-12 rounded-xl bg-emerald-100 text-emerald-600 flex items-center justify-center mb-4">
                <Cpu className="w-6 h-6" />
              </div>
              <h3 className="font-bold text-slate-900 text-sm">5. Grounded LLM</h3>
              <p className="text-xs text-slate-500 mt-2">
                Gemini synthesizes the verified answer accompanied by source citation cards.
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* College Topics Covered */}
      <section className="py-16 bg-slate-50 border-t border-slate-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center max-w-2xl mx-auto mb-12">
            <h2 className="text-2xl font-bold text-slate-900">What Can You Ask CampusRAG?</h2>
            <p className="text-sm text-slate-600 mt-2">
              Everything documented in your institution&apos;s administrative guidelines.
            </p>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
            <div className="p-6 rounded-xl bg-white border border-slate-200 shadow-sm flex items-start gap-4">
              <div className="p-2.5 rounded-lg bg-indigo-50 text-indigo-600">
                <School className="w-5 h-5" />
              </div>
              <div>
                <h3 className="font-semibold text-slate-900 text-sm">Hostel & Campus Policies</h3>
                <p className="text-xs text-slate-500 mt-1">Curfew timings, leave applications, mess schedules, and resident guidelines.</p>
              </div>
            </div>

            <div className="p-6 rounded-xl bg-white border border-slate-200 shadow-sm flex items-start gap-4">
              <div className="p-2.5 rounded-lg bg-indigo-50 text-indigo-600">
                <GraduationCap className="w-5 h-5" />
              </div>
              <div>
                <h3 className="font-semibold text-slate-900 text-sm">Academic Calendar & Exams</h3>
                <p className="text-xs text-slate-500 mt-1">Midterm dates, attendance criteria, grading scales, and re-evaluation policies.</p>
              </div>
            </div>

            <div className="p-6 rounded-xl bg-white border border-slate-200 shadow-sm flex items-start gap-4">
              <div className="p-2.5 rounded-lg bg-indigo-50 text-indigo-600">
                <Award className="w-5 h-5" />
              </div>
              <div>
                <h3 className="font-semibold text-slate-900 text-sm">Scholarships & Placements</h3>
                <p className="text-xs text-slate-500 mt-1">Eligibility criteria, application deadlines, placement records, and company visits.</p>
              </div>
            </div>
          </div>
        </div>
      </section>
    </div>
  );
}
