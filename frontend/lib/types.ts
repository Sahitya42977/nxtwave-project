export type UserRole = "student" | "admin";

export interface UserProfile {
  id: string;
  email: string;
  full_name: string;
  role: UserRole;
  created_at?: string;
  updated_at?: string;
}

export type DocumentStatus = "PROCESSING" | "READY" | "FAILED";

export interface DocumentItem {
  id: string;
  title: string;
  original_filename: string;
  storage_path: string;
  status: DocumentStatus;
  error_message?: string | null;
  uploaded_by?: string | null;
  page_count?: number | null;
  chunk_count: number;
  created_at: string;
  updated_at: string;
}

export interface SourceCitation {
  id?: string;
  document_id: string;
  document_title: string;
  page_number?: number | null;
  snippet: string;
  similarity_score: number;
}

export interface ChatMessage {
  id: string;
  conversation_id: string;
  role: "user" | "assistant";
  content: string;
  created_at: string;
  sources?: SourceCitation[];
}

export interface Conversation {
  id: string;
  title: string;
  user_id: string;
  created_at: string;
  updated_at: string;
  message_count?: number;
}

export interface ChatRequest {
  conversation_id?: string | null;
  question: string;
}

export interface ChatResponse {
  conversation_id: string;
  message_id: string;
  answer: string;
  sources: SourceCitation[];
  is_unknown?: boolean;
}

export interface AdminStats {
  total_users: number;
  total_documents: number;
  ready_documents: number;
  processing_documents: number;
  failed_documents: number;
  total_chunks: number;
  total_conversations: number;
  total_questions: number;
}
