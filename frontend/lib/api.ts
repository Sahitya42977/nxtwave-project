import axios from "axios";
import { supabase } from "./supabase";

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api";

export const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    "Content-Type": "application/json",
  },
});

// Attach Supabase access token to requests
apiClient.interceptors.request.use(async (config) => {
  try {
    const { data } = await supabase.auth.getSession();
    const token = data.session?.access_token;
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
  } catch (err) {
    console.warn("Could not retrieve auth session token", err);
  }
  return config;
});

export const api = {
  // Health
  getHealth: async () => {
    const res = await apiClient.get("/health");
    return res.data;
  },

  // Chat
  sendQuestion: async (question: string, conversation_id?: string | null) => {
    const res = await apiClient.post("/chat", { question, conversation_id });
    return res.data;
  },

  // Conversations
  getConversations: async () => {
    const res = await apiClient.get("/conversations");
    return res.data;
  },
  createConversation: async (title?: string) => {
    const res = await apiClient.post("/conversations", { title });
    return res.data;
  },
  getMessages: async (conversationId: string) => {
    const res = await apiClient.get(`/conversations/${conversationId}/messages`);
    return res.data;
  },
  deleteConversation: async (conversationId: string) => {
    const res = await apiClient.delete(`/conversations/${conversationId}`);
    return res.data;
  },

  // Documents (Admin)
  getDocuments: async () => {
    const res = await apiClient.get("/documents");
    return res.data;
  },
  uploadDocument: async (formData: FormData) => {
    const res = await apiClient.post("/documents/upload", formData, {
      headers: { "Content-Type": "multipart/form-data" },
    });
    return res.data;
  },
  reprocessDocument: async (documentId: string) => {
    const res = await apiClient.post(`/documents/${documentId}/process`);
    return res.data;
  },
  deleteDocument: async (documentId: string) => {
    const res = await apiClient.delete(`/documents/${documentId}`);
    return res.data;
  },

  // Admin Stats
  getAdminStats: async () => {
    const res = await apiClient.get("/admin/stats");
    return res.data;
  },
};
