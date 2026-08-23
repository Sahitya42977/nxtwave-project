"use client";

import { SourceCitation } from "@/lib/types";
import { FileText, Bookmark, Percent } from "lucide-react";

interface SourceCardProps {
  source: SourceCitation;
  index: number;
}

export default function SourceCard({ source, index }: SourceCardProps) {
  const matchPercent = Math.min(100, Math.round(source.similarity_score * 100));

  return (
    <div className="rounded-xl border border-indigo-100 bg-gradient-to-br from-indigo-50/70 to-white p-3.5 shadow-sm hover:shadow transition-shadow">
      <div className="flex items-center justify-between gap-2 mb-2">
        <div className="flex items-center gap-1.5 min-w-0">
          <div className="p-1 rounded-md bg-indigo-100 text-indigo-700 shrink-0">
            <FileText className="w-3.5 h-3.5" />
          </div>
          <span className="font-semibold text-xs text-slate-800 truncate" title={source.document_title}>
            {source.document_title}
          </span>
        </div>

        <div className="flex items-center gap-1.5 shrink-0">
          {source.page_number && (
            <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-md bg-indigo-50 border border-indigo-200 text-indigo-700 text-[10px] font-medium">
              <Bookmark className="w-2.5 h-2.5" />
              Page {source.page_number}
            </span>
          )}
          <span className="inline-flex items-center gap-0.5 px-1.5 py-0.5 rounded-md bg-slate-100 text-slate-600 text-[10px] font-medium">
            {matchPercent}% match
          </span>
        </div>
      </div>

      <p className="text-xs text-slate-600 leading-relaxed line-clamp-3 bg-white/80 p-2 rounded-lg border border-slate-100">
        &ldquo;{source.snippet}&rdquo;
      </p>
    </div>
  );
}
