from pydantic import BaseModel, ConfigDict
from typing import Optional, List
from datetime import datetime

class SourceCitation(BaseModel):
    id: Optional[str] = None
    document_id: str
    document_title: str
    page_number: Optional[int] = None
    snippet: str
    similarity_score: float

    model_config = ConfigDict(from_attributes=True)

class ChatRequest(BaseModel):
    conversation_id: Optional[str] = None
    question: str

class ChatResponse(BaseModel):
    conversation_id: str
    message_id: str
    question: str
    answer: str
    sources: List[SourceCitation] = []
    is_grounded: bool = True
    is_unknown: bool = False
    created_at: Optional[datetime] = None
