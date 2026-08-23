import math
from typing import List, Dict, Any, Tuple
from sqlalchemy.orm import Session
from app.db.models import Document, DocumentChunk
from app.services.embedding_service import embedding_service

def cosine_similarity(v1: List[float], v2: List[float]) -> float:
    if not v1 or not v2 or len(v1) != len(v2):
        return 0.0
    dot = sum(a * b for a, b in zip(v1, v2))
    norm1 = math.sqrt(sum(a * a for a in v1))
    norm2 = math.sqrt(sum(b * b for b in v2))
    if norm1 <= 0 or norm2 <= 0:
        return 0.0
    return dot / (norm1 * norm2)

class RetrievalService:
    def retrieve_relevant_chunks(
        self,
        db: Session,
        query: str,
        top_k: int = 5,
        threshold: float = 0.35
    ) -> List[Dict[str, Any]]:
        """
        Retrieves top_k relevant chunks for a student query matching document chunks.
        Applies a relevance threshold to prevent hallucinated/unrelated context.
        """
        query_embedding = embedding_service.generate_query_embedding(query)
        
        # Get all chunks belonging to READY documents
        chunks_with_doc = (
            db.query(DocumentChunk, Document.title)
            .join(Document, DocumentChunk.document_id == Document.id)
            .filter(Document.status == "READY")
            .all()
        )

        scored_chunks: List[Tuple[float, DocumentChunk, str]] = []
        for chunk, doc_title in chunks_with_doc:
            if not chunk.embedding:
                continue
            sim = cosine_similarity(query_embedding, chunk.embedding)
            if sim >= threshold:
                scored_chunks.append((sim, chunk, doc_title))

        # Sort by similarity score descending
        scored_chunks.sort(key=lambda x: x[0], reverse=True)
        top_results = scored_chunks[:top_k]

        results: List[Dict[str, Any]] = []
        for sim, chunk, doc_title in top_results:
            results.append({
                "chunk_id": chunk.id,
                "document_id": chunk.document_id,
                "document_title": doc_title,
                "page_number": chunk.page_number,
                "content": chunk.content,
                "similarity_score": round(sim, 4),
                "metadata": chunk.chunk_metadata or {}
            })

        return results

retrieval_service = RetrievalService()
