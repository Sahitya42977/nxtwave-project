from pydantic import BaseModel
from typing import List
from app.schemas.documents import DocumentResponse

class AdminStatsResponse(BaseModel):
    total_users: int
    total_documents: int
    ready_documents: int
    processing_documents: int
    failed_documents: int
    total_chunks: int
    total_conversations: int
    total_questions: int
    recent_documents: List[DocumentResponse] = []
