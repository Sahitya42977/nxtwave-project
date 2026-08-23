# CampusRAG — AI-Powered College Information Assistant

CampusRAG is a production-grade, full-stack Retrieval-Augmented Generation (RAG) system designed to answer student questions strictly from administrator-managed college documents (handbooks, fee structures, academic calendars, hostel rules, exam policies, scholarships, and placements).

---

## 🏛️ System Architecture

```
College Documents (PDF)
  │
  ▼
[PyMuPDF Text Extraction & Cleaning]
  │
  ▼
[Page-Aware Overlapping Chunking]
  │
  ▼
[Google Gemini Vector Embeddings (text-embedding-004)]
  │
  ▼
[Supabase PostgreSQL + pgvector (HNSW Index)]
  │
  ▼
[Cosine Similarity Retrieval (Relevance Threshold Filtering)]
  │
  ▼
[Google Gemini 1.5 Grounded Answer Generation]
  │
  ▼
[Verified Answer + Source Citation Cards (Title, Page #, Snippet)]
```

---

## 🛠️ Technology Stack

- **Frontend**: Next.js 15+ (App Router), React 19, TypeScript, Tailwind CSS, Lucide React, Axios
- **Backend**: Python 3.11+, FastAPI, Pydantic, SQLAlchemy, PyMuPDF (`fitz`), pgvector
- **Database & Storage**: Supabase PostgreSQL with `pgvector` extension, Supabase Storage (`documents` bucket)
- **AI & Embeddings**: Google Gemini API (`gemini-1.5-flash` / `gemini-1.5-pro` and `text-embedding-004`)
- **Authentication**: Supabase Auth (Email & Password with student and admin role support)

---

## 📋 Prerequisites

Make sure you have the following installed on your machine:
- **Node.js**: `v18.0.0` or higher (Recommended: Node `v20+` or `v24+`)
- **Python**: `3.11` or higher
- **Git**: Installed and available on `PATH`
- **Supabase Account**: Free project created on [supabase.com](https://supabase.com)
- **Google Gemini API Key**: Free or paid API key from [Google AI Studio](https://aistudio.google.com/)

---

## 🚀 Quickstart Guide

### 1. Clone & Inspect Project Structure

```bash
git clone <repository-url>
cd nxtwave_project
```

The repository is structured into `backend` and `frontend`:
```
nxtwave_project/
├── backend/            # FastAPI backend application
│   ├── app/            # Application logic, routes, services, models
│   ├── tests/          # Pytest automated test suites
│   ├── requirements.txt# Python dependencies
│   ├── run.py          # Backend server launcher
│   └── .env.example    # Backend environment template
├── frontend/           # Next.js 15 frontend application
│   ├── app/            # App Router pages and layouts
│   ├── components/     # Reusable UI, chat, and document components
│   ├── lib/            # API client, Supabase client, TypeScript types
│   ├── package.json    # Frontend dependencies
│   └── .env.example    # Frontend environment template
└── spec.md             # Project master specification
```

---

### 2. Backend Setup

#### Step 2.1 — Navigate to backend directory
```bash
cd backend
```

#### Step 2.2 — (Optional but recommended) Create Python Virtual Environment
```bash
# Windows:
python -m venv venv
venv\Scripts\activate

# macOS / Linux:
python3 -m venv venv
source venv/bin/activate
```

#### Step 2.3 — Install Dependencies
```bash
pip install -r requirements.txt
```

#### Step 2.4 — Configure Environment Variables
Copy `.env.example` to `.env`:
```bash
# Windows PowerShell:
Copy-Item .env.example .env

# Bash / macOS / Linux:
cp .env.example .env
```

Open `backend/.env` and update the keys with your credentials:
```env
# Supabase Configuration
SUPABASE_URL=https://your-project-id.supabase.co
SUPABASE_SERVICE_ROLE_KEY=your-supabase-service-role-key
SUPABASE_ANON_KEY=your-supabase-anon-key
DATABASE_URL=postgresql://postgres:your-db-password@db.your-project-id.supabase.co:5432/postgres

# Google Gemini API
GEMINI_API_KEY=your-gemini-api-key
GEMINI_MODEL=gemini-1.5-flash
EMBEDDING_MODEL=models/text-embedding-004

# Application Settings
FRONTEND_URL=http://localhost:3000
JWT_SECRET=your-secret-jwt-key-minimum-32-chars-long
ENVIRONMENT=development
PORT=8000
HOST=0.0.0.0
```

---

### 3. Frontend Setup

#### Step 3.1 — Navigate to frontend directory
Open a new terminal window or tab:
```bash
cd frontend
```

#### Step 3.2 — Install Dependencies
```bash
npm install
```

#### Step 3.3 — Configure Frontend Environment Variables
Copy `.env.example` to `.env.local`:
```bash
# Windows PowerShell:
Copy-Item .env.example .env.local

# Bash / macOS / Linux:
cp .env.example .env.local
```

Open `frontend/.env.local` and add your client-safe keys:
```env
# Supabase Client-Safe Configuration (Anon key only)
NEXT_PUBLIC_SUPABASE_URL=https://your-project-id.supabase.co
NEXT_PUBLIC_SUPABASE_ANON_KEY=your-supabase-anon-key

# Backend API Endpoint
NEXT_PUBLIC_API_URL=http://localhost:8000/api
```

> ⚠️ **Security Reminder**: Never expose `SUPABASE_SERVICE_ROLE_KEY` or `GEMINI_API_KEY` in frontend `.env.local`.

---

### 4. Database & Vector Storage Setup (Supabase)

1. Go to your Supabase Project Dashboard -> **SQL Editor**.
2. Run the following SQL to enable `pgvector` and initialize the schema:

```sql
-- 1. Enable pgvector
CREATE EXTENSION IF NOT EXISTS vector;

-- 2. User Profiles
CREATE TABLE profiles (
    id UUID PRIMARY KEY REFERENCES auth.users(id) ON DELETE CASCADE,
    full_name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    role TEXT NOT NULL CHECK (role IN ('student', 'admin')) DEFAULT 'student',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- 3. Documents
CREATE TABLE documents (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    title TEXT NOT NULL,
    original_filename TEXT NOT NULL,
    storage_path TEXT NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('PROCESSING', 'READY', 'FAILED')) DEFAULT 'PROCESSING',
    error_message TEXT,
    uploaded_by UUID REFERENCES profiles(id) ON DELETE SET NULL,
    page_count INT,
    chunk_count INT DEFAULT 0,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- 4. Document Chunks (768-dim Gemini Embeddings)
CREATE TABLE document_chunks (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    document_id UUID NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    chunk_index INT NOT NULL,
    page_number INT,
    content TEXT NOT NULL,
    embedding VECTOR(768),
    metadata JSONB DEFAULT '{}'::jsonb,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- 5. HNSW Vector Index for Cosine Similarity Search
CREATE INDEX IF NOT EXISTS document_chunks_embedding_idx 
ON document_chunks USING hnsw (embedding vector_cosine_ops);

-- 6. Conversations
CREATE TABLE conversations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES profiles(id) ON DELETE CASCADE,
    title TEXT NOT NULL DEFAULT 'New Conversation',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- 7. Messages
CREATE TABLE messages (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    conversation_id UUID NOT NULL REFERENCES conversations(id) ON DELETE CASCADE,
    user_id UUID NOT NULL REFERENCES profiles(id) ON DELETE CASCADE,
    role TEXT NOT NULL CHECK (role IN ('user', 'assistant')),
    content TEXT NOT NULL,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- 8. Message Sources (Grounded Citations)
CREATE TABLE message_sources (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    message_id UUID NOT NULL REFERENCES messages(id) ON DELETE CASCADE,
    document_id UUID REFERENCES documents(id) ON DELETE SET NULL,
    chunk_id UUID REFERENCES document_chunks(id) ON DELETE SET NULL,
    page_number INT,
    snippet TEXT NOT NULL,
    similarity_score FLOAT NOT NULL,
    created_at TIMESTAMPTZ DEFAULT NOW()
);
```

3. Go to **Storage** -> Create a new bucket named `documents` (set to Private).

---

## 🏃 Running the Application Locally

### Start Backend Server

From the `backend/` directory:
```bash
python run.py
```
*Or using uvicorn directly:*
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```
- **Backend API URL**: `http://localhost:8000`
- **Interactive Swagger Docs**: `http://localhost:8000/api/docs`
- **Health Check Endpoint**: `http://localhost:8000/api/health`

### Start Frontend Application

From the `frontend/` directory:
```bash
npm run dev
```
- **Frontend App URL**: `http://localhost:3000`

---

## 🧪 Testing & Verification

### Run Backend Automated Tests
From the `backend/` directory:
```bash
python -m pytest -v
```

### Validate Frontend Build
From the `frontend/` directory:
```bash
npm run build
```

---

## 📡 API Contract Overview

| Method | Endpoint | Access | Description |
|---|---|---|---|
| `GET` | `/api/health` | Public | Check service & integration health |
| `POST` | `/api/chat` | Authenticated | Send student question, retrieve chunks, generate grounded answer |
| `GET` | `/api/conversations` | Authenticated | List conversations of the logged-in user |
| `POST` | `/api/conversations` | Authenticated | Create a new conversation session |
| `GET` | `/api/conversations/{id}/messages` | Authenticated | Retrieve conversation chat history with source citations |
| `DELETE`| `/api/conversations/{id}` | Authenticated | Delete a conversation |
| `GET` | `/api/documents` | Admin | List all uploaded documents with processing status |
| `POST` | `/api/documents/upload` | Admin | Upload a PDF for chunking, embedding, and indexing |
| `POST` | `/api/documents/{id}/process` | Admin | Re-process a document |
| `DELETE`| `/api/documents/{id}` | Admin | Delete a document, chunks, and storage object |
| `GET` | `/api/admin/stats` | Admin | Fetch knowledge base and system metrics |

---

## 🔐 Security & Grounding Principles

1. **Zero Hallucination Grounding**: The LLM prompt strictly prevents making speculative claims about fees, dates, or rules not present in retrieved context chunks.
2. **Explicit Fallback**: If query similarity falls below the relevance threshold, CampusRAG informs the student that the information is unavailable in the official documents.
3. **Source Transparency**: Every verified response provides the document name, page number, and snippet so students can verify the source.
4. **Role Protection**: Admin endpoints (document uploads, deletions, statistics) are protected with role verification.
