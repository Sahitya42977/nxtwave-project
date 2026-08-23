import { BookOpen } from "lucide-react";

export default function Footer() {
  return (
    <footer className="border-t border-slate-200 bg-white py-8">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 flex flex-col sm:flex-row items-center justify-between gap-4 text-sm text-slate-500">
        <div className="flex items-center gap-2">
          <BookOpen className="w-4 h-4 text-indigo-600" />
          <span className="font-medium text-slate-700">CampusRAG</span>
          <span>&copy; {new Date().getFullYear()} Official College AI Assistant.</span>
        </div>
        <p className="text-xs text-slate-400">
          Powered by Gemini LLM &bull; Supabase pgvector &bull; FastAPI &bull; Next.js
        </p>
      </div>
    </footer>
  );
}
