from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.db.models import Document, DocumentChunk, Conversation, Message, Profile
from app.core.security import require_admin
from app.schemas.admin import AdminStatsResponse
from app.schemas.documents import DocumentResponse

router = APIRouter(prefix="/admin", tags=["Admin"])

@router.get("/stats", response_model=AdminStatsResponse)
async def get_admin_stats(
    current_user: Profile = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    Admin: Get statistics for documents, chunks, conversations, and user interactions.
    """
    total_users = db.query(Profile).count()
    total_docs = db.query(Document).count()
    ready_docs = db.query(Document).filter(Document.status == "READY").count()
    processing_docs = db.query(Document).filter(Document.status == "PROCESSING").count()
    failed_docs = db.query(Document).filter(Document.status == "FAILED").count()
    total_chunks = db.query(DocumentChunk).count()
    total_conversations = db.query(Conversation).count()
    total_questions = db.query(Message).filter(Message.role == "user").count()

    recent_docs = db.query(Document).order_by(Document.created_at.desc()).limit(5).all()

    return AdminStatsResponse(
        total_users=total_users,
        total_documents=total_docs,
        ready_documents=ready_docs,
        processing_documents=processing_docs,
        failed_documents=failed_docs,
        total_chunks=total_chunks,
        total_conversations=total_conversations,
        total_questions=total_questions,
        recent_documents=[DocumentResponse.model_validate(d) for d in recent_docs]
    )
