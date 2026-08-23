"use client";

import { useEffect, useState } from "react";
import { api } from "@/lib/api";
import { DocumentItem } from "@/lib/types";
import DocumentStatusBadge from "@/components/documents/DocumentStatusBadge";
import DocumentUploadModal from "@/components/documents/DocumentUploadModal";
import { 
  FileText, 
  UploadCloud, 
  RefreshCw, 
  Trash2, 
  AlertCircle, 
  Calendar, 
  Layers,
  BookOpen
} from "lucide-react";

export default function AdminDocumentsPage() {
  const [documents, setDocuments] = useState<DocumentItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [uploadModalOpen, setUploadModalOpen] = useState(false);
  const [processingId, setProcessingId] = useState<string | null>(null);

  useEffect(() => {
    loadDocuments();
  }, []);

  const loadDocuments = async () => {
    try {
      setLoading(true);
      const data = await api.getDocuments();
      setDocuments(data || []);
    } catch (err) {
      console.error("Failed to load documents", err);
    } finally {
      setLoading(false);
    }
  };

  const handleReprocess = async (docId: string) => {
    setProcessingId(docId);
    try {
      await api.reprocessDocument(docId);
      await loadDocuments();
    } catch (err) {
      alert("Failed to reprocess document.");
    } finally {
      setProcessingId(null);
    }
  };

  const handleDelete = async (docId: string, title: string) => {
    if (!confirm(`Are you sure you want to delete "${title}"? This will also remove all its vector chunks and citations.`)) {
      return;
    }

    try {
      await api.deleteDocument(docId);
      setDocuments((prev) => prev.filter((d) => d.id !== docId));
    } catch (err) {
      alert("Failed to delete document.");
    }
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900 tracking-tight">
            Document Knowledge Base
          </h1>
          <p className="text-sm text-slate-500 mt-1">
            Upload, inspect, re-process, and manage official college PDFs for RAG retrieval.
          </p>
        </div>

        <button
          onClick={() => setUploadModalOpen(true)}
          className="inline-flex items-center gap-2 px-4 py-2.5 bg-indigo-600 hover:bg-indigo-700 text-white text-xs font-semibold rounded-xl shadow-md shadow-indigo-200 transition-all self-start"
        >
          <UploadCloud className="w-4 h-4" />
          Upload New PDF
        </button>
      </div>

      {/* Documents Table / List */}
      <div className="bg-white rounded-2xl border border-slate-200 shadow-sm overflow-hidden">
        {loading ? (
          <div className="p-8 space-y-4">
            {[1, 2, 3].map((i) => (
              <div key={i} className="h-16 bg-slate-100 rounded-xl animate-pulse" />
            ))}
          </div>
        ) : documents.length === 0 ? (
          <div className="p-12 text-center">
            <div className="w-12 h-12 rounded-2xl bg-indigo-50 text-indigo-600 flex items-center justify-center mx-auto mb-4">
              <BookOpen className="w-6 h-6" />
            </div>
            <h3 className="text-base font-bold text-slate-800">No college documents uploaded</h3>
            <p className="text-xs text-slate-500 max-w-sm mx-auto mt-1">
              Upload your first PDF (Student handbook, Examination guidelines, Hostel rules) to empower CampusRAG.
            </p>
            <button
              onClick={() => setUploadModalOpen(true)}
              className="mt-5 inline-flex items-center gap-2 px-4 py-2 bg-indigo-600 text-white rounded-xl text-xs font-semibold hover:bg-indigo-700 shadow-sm transition-all"
            >
              <UploadCloud className="w-4 h-4" />
              Upload Document
            </button>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead className="bg-slate-50 border-b border-slate-200 text-slate-500 font-semibold uppercase tracking-wider">
                <tr>
                  <th className="py-3.5 px-6">Document</th>
                  <th className="py-3.5 px-4">Status</th>
                  <th className="py-3.5 px-4">Pages</th>
                  <th className="py-3.5 px-4">Chunks</th>
                  <th className="py-3.5 px-4">Uploaded</th>
                  <th className="py-3.5 px-6 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {documents.map((doc) => (
                  <tr key={doc.id} className="hover:bg-slate-50/80 transition-colors">
                    <td className="py-4 px-6">
                      <div className="flex items-center gap-3">
                        <div className="w-9 h-9 rounded-xl bg-indigo-50 text-indigo-600 flex items-center justify-center shrink-0">
                          <FileText className="w-4 h-4" />
                        </div>
                        <div>
                          <p className="font-semibold text-slate-900 line-clamp-1">{doc.title}</p>
                          <p className="text-[11px] text-slate-400 mt-0.5">{doc.original_filename}</p>
                        </div>
                      </div>
                      {doc.error_message && (
                        <p className="text-[11px] text-red-600 mt-1 flex items-center gap-1">
                          <AlertCircle className="w-3 h-3" />
                          {doc.error_message}
                        </p>
                      )}
                    </td>

                    <td className="py-4 px-4 whitespace-nowrap">
                      <DocumentStatusBadge status={doc.status} />
                    </td>

                    <td className="py-4 px-4 whitespace-nowrap text-slate-600 font-medium">
                      {doc.page_count !== null ? `${doc.page_count} pages` : "—"}
                    </td>

                    <td className="py-4 px-4 whitespace-nowrap text-slate-600 font-medium">
                      <span className="inline-flex items-center gap-1">
                        <Layers className="w-3.5 h-3.5 text-slate-400" />
                        {doc.chunk_count}
                      </span>
                    </td>

                    <td className="py-4 px-4 whitespace-nowrap text-slate-400">
                      <span className="inline-flex items-center gap-1">
                        <Calendar className="w-3.5 h-3.5" />
                        {new Date(doc.created_at).toLocaleDateString()}
                      </span>
                    </td>

                    <td className="py-4 px-6 text-right whitespace-nowrap">
                      <div className="inline-flex items-center gap-2">
                        <button
                          onClick={() => handleReprocess(doc.id)}
                          disabled={processingId === doc.id}
                          title="Re-process Document"
                          className="p-1.5 text-slate-500 hover:text-indigo-600 hover:bg-indigo-50 rounded-lg transition-colors disabled:opacity-50"
                        >
                          <RefreshCw className={`w-4 h-4 ${processingId === doc.id ? "animate-spin" : ""}`} />
                        </button>
                        <button
                          onClick={() => handleDelete(doc.id, doc.title)}
                          title="Delete Document"
                          className="p-1.5 text-slate-500 hover:text-red-600 hover:bg-red-50 rounded-lg transition-colors"
                        >
                          <Trash2 className="w-4 h-4" />
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* Upload Modal */}
      <DocumentUploadModal
        isOpen={uploadModalOpen}
        onClose={() => setUploadModalOpen(false)}
        onSuccess={loadDocuments}
      />
    </div>
  );
}
