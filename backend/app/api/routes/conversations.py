import uuid
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.db.database import get_db
from app.db.models import Conversation, Message, MessageSource, Profile, Document
from app.core.security import get_current_user
from app.schemas.conversations import ConversationCreate, ConversationResponse, MessageResponse
from app.schemas.chat import SourceCitation

router = APIRouter(prefix="/conversations", tags=["Conversations"])

@router.get("", response_model=List[ConversationResponse])
async def list_conversations(
    current_user: Profile = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    List all conversations belonging to the authenticated user.
    """
    convs = (
        db.query(Conversation)
        .filter(Conversation.user_id == current_user.id)
        .order_by(Conversation.updated_at.desc())
        .all()
    )
    results = []
    for c in convs:
        count = db.query(Message).filter(Message.conversation_id == c.id).count()
        results.append(
            ConversationResponse(
                id=c.id,
                title=c.title,
                user_id=c.user_id,
                created_at=c.created_at,
                updated_at=c.updated_at,
                message_count=count
            )
        )
    return results

@router.post("", response_model=ConversationResponse)
async def create_conversation(
    payload: ConversationCreate,
    current_user: Profile = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Create a new conversation session.
    """
    conv = Conversation(
        id=str(uuid.uuid4()),
        user_id=current_user.id,
        title=payload.title or "New Conversation"
    )
    db.add(conv)
    db.commit()
    db.refresh(conv)
    return ConversationResponse(
        id=conv.id,
        title=conv.title,
        user_id=conv.user_id,
        created_at=conv.created_at,
        updated_at=conv.updated_at,
        message_count=0
    )

@router.get("/{conversation_id}/messages", response_model=List[MessageResponse])
async def get_conversation_messages(
    conversation_id: str,
    current_user: Profile = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Retrieve message history and sources for a conversation owned by the current user.
    """
    conv = (
        db.query(Conversation)
        .filter(Conversation.id == conversation_id, Conversation.user_id == current_user.id)
        .first()
    )
    if not conv:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found or access denied."
        )

    messages = (
        db.query(Message)
        .filter(Message.conversation_id == conversation_id)
        .order_by(Message.created_at.asc())
        .all()
    )

    results = []
    for msg in messages:
        # Load sources if assistant
        sources_list = []
        if msg.role == "assistant":
            sources = (
                db.query(MessageSource, Document.title)
                .outerjoin(Document, MessageSource.document_id == Document.id)
                .filter(MessageSource.message_id == msg.id)
                .all()
            )
            for src, doc_title in sources:
                sources_list.append(
                    SourceCitation(
                        id=src.id,
                        document_id=src.document_id or "",
                        document_title=doc_title or "Official Document",
                        page_number=src.page_number,
                        snippet=src.snippet,
                        similarity_score=src.similarity_score
                    )
                )

        results.append(
            MessageResponse(
                id=msg.id,
                conversation_id=msg.conversation_id,
                role=msg.role,
                content=msg.content,
                created_at=msg.created_at,
                sources=sources_list
            )
        )
    return results

@router.delete("/{conversation_id}")
async def delete_conversation(
    conversation_id: str,
    current_user: Profile = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Delete a conversation owned by the authenticated user.
    """
    conv = (
        db.query(Conversation)
        .filter(Conversation.id == conversation_id, Conversation.user_id == current_user.id)
        .first()
    )
    if not conv:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found or access denied."
        )

    db.delete(conv)
    db.commit()
    return {"message": "Conversation deleted successfully", "id": conversation_id}
