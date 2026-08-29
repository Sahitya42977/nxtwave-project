from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, status
from sqlalchemy.orm import Session
from typing import List, Optional
from app.db.database import get_db
from app.db.models import Document, DocumentChunk, Profile
from app.core.security import require_admin
from app.schemas.documents import DocumentResponse, DocumentDetailResponse
from app.services.document_service import document_service

ALLOWED_UPLOAD_EXTENSIONS = (".pdf", ".xlsx", ".xlsm")

router = APIRouter(prefix="/documents", tags=["Documents"])

@router.post("/upload", response_model=DocumentResponse)
async def upload_document(
    title: str = Form(...),
    file: UploadFile = File(...),
    current_user: Profile = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    Admin: Upload a PDF or Excel document for text extraction, chunking, embedding, and vector indexing.
    """
    filename = (file.filename or "").lower()
    if not any(filename.endswith(ext) for ext in ALLOWED_UPLOAD_EXTENSIONS):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only PDF and Excel (.xlsx, .xlsm) files are supported."
        )

    file_bytes = await file.read()
    if not file_bytes:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded file is empty."
        )

    doc = await document_service.create_and_ingest_document(
        db=db,
        title=title,
        filename=file.filename,
        file_bytes=file_bytes,
        uploaded_by_id=current_user.id
    )
    return doc

@router.get("", response_model=List[DocumentResponse])
async def list_documents(
    current_user: Profile = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    Admin: List all uploaded documents with processing status and chunk statistics.
    """
    docs = db.query(Document).order_by(Document.created_at.desc()).all()
    return docs

@router.get("/{document_id}", response_model=DocumentDetailResponse)
async def get_document(
    document_id: str,
    current_user: Profile = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    Admin: Retrieve metadata and chunk details for a specific document.
    """
    doc = db.query(Document).filter(Document.id == document_id).first()
    if not doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found."
        )
    return doc

@router.post("/{document_id}/process", response_model=DocumentResponse)
async def reprocess_document(
    document_id: str,
    current_user: Profile = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    Admin: Trigger re-processing and re-indexing of a document.
    """
    try:
        doc = await document_service.reprocess_document(db, document_id)
        return doc
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))

@router.delete("/{document_id}")
async def delete_document(
    document_id: str,
    current_user: Profile = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    Admin: Delete document, chunks, and storage object.
    """
    success = await document_service.delete_document(db, document_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found or could not be deleted."
        )
    return {"message": "Document deleted successfully", "id": document_id}
