from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.db.models import Profile
from app.core.security import get_current_user
from app.schemas.chat import ChatRequest, ChatResponse
from app.services.chat_service import chat_service

router = APIRouter(prefix="/chat", tags=["Chat"])

@router.post("", response_model=ChatResponse)
async def chat_with_campus_rag(
    payload: ChatRequest,
    current_user: Profile = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Student/User: Send a question. 
    CampusRAG retrieves top matching document chunks, generates a strictly grounded answer, 
    persists chat history, and returns the response with source citation cards.
    """
    question = payload.question.strip()
    if not question:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Question cannot be empty."
        )

    response = chat_service.process_chat_message(
        db=db,
        user=current_user,
        question=question,
        conversation_id=payload.conversation_id
    )
    return response
