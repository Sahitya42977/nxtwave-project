import uuid
from typing import Optional, Dict, Any
from sqlalchemy.orm import Session
from app.db.models import Conversation, Message, MessageSource, Profile
from app.services.retrieval_service import retrieval_service
from app.services.rag_service import rag_service
from app.schemas.chat import ChatResponse, SourceCitation

class ChatService:
    def process_chat_message(
        self,
        db: Session,
        user: Profile,
        question: str,
        conversation_id: Optional[str] = None
    ) -> ChatResponse:
        """
        Executes end-to-end RAG chat pipeline:
        1. Ensure/create conversation session.
        2. Persist user question message.
        3. Retrieve relevant document chunks via vector similarity.
        4. Synthesize grounded answer via RAGService.
        5. Persist assistant response & citations in message_sources.
        6. Return complete ChatResponse.
        """
        # 1. Resolve conversation
        if conversation_id:
            conv = db.query(Conversation).filter(
                Conversation.id == conversation_id,
                Conversation.user_id == user.id
            ).first()
            if not conv:
                conv = Conversation(
                    id=conversation_id,
                    user_id=user.id,
                    title=question[:40] + ("..." if len(question) > 40 else "")
                )
                db.add(conv)
                db.commit()
                db.refresh(conv)
        else:
            conv = Conversation(
                id=str(uuid.uuid4()),
                user_id=user.id,
                title=question[:40] + ("..." if len(question) > 40 else "")
            )
            db.add(conv)
            db.commit()
            db.refresh(conv)

        # 2. Persist user message
        user_msg = Message(
            id=str(uuid.uuid4()),
            conversation_id=conv.id,
            user_id=user.id,
            role="user",
            content=question
        )
        db.add(user_msg)
        db.commit()

        # 3. Retrieve relevant chunks
        chunks = retrieval_service.retrieve_relevant_chunks(db, question, top_k=4, threshold=0.30)

        # 4. Generate grounded answer
        answer_text, is_grounded, is_unknown = rag_service.generate_grounded_answer(question, chunks)

        # 5. Persist assistant response
        asst_msg_id = str(uuid.uuid4())
        asst_msg = Message(
            id=asst_msg_id,
            conversation_id=conv.id,
            user_id=user.id,
            role="assistant",
            content=answer_text
        )
        db.add(asst_msg)
        db.commit()

        # 6. Persist source citations
        source_citations = []
        if not is_unknown and chunks:
            for chunk in chunks:
                snippet_text = chunk["content"][:240] + ("..." if len(chunk["content"]) > 240 else "")
                src = MessageSource(
                    id=str(uuid.uuid4()),
                    message_id=asst_msg_id,
                    document_id=chunk["document_id"],
                    chunk_id=chunk["chunk_id"],
                    page_number=chunk.get("page_number"),
                    snippet=snippet_text,
                    similarity_score=chunk["similarity_score"]
                )
                db.add(src)
                source_citations.append(
                    SourceCitation(
                        id=src.id,
                        document_id=chunk["document_id"],
                        document_title=chunk["document_title"],
                        page_number=chunk.get("page_number"),
                        snippet=snippet_text,
                        similarity_score=chunk["similarity_score"]
                    )
                )
            db.commit()

        return ChatResponse(
            conversation_id=conv.id,
            message_id=asst_msg_id,
            question=question,
            answer=answer_text,
            sources=source_citations,
            is_grounded=is_grounded,
            is_unknown=is_unknown,
            created_at=asst_msg.created_at
        )

chat_service = ChatService()
