import uuid
from typing import List, Optional
from sqlalchemy.orm import Session
from app.db.models import Document, DocumentChunk
from app.services.storage_service import storage_service
from app.services.ingestion_service import ingestion_service
from app.services.embedding_service import embedding_service

class DocumentService:
    def _get_ingestion_method(self, filename: str):
        lowered = filename.lower()
        if lowered.endswith(".pdf"):
            return ingestion_service.process_pdf_into_chunks
        if lowered.endswith((".xlsx", ".xlsm")):
            return ingestion_service.process_excel_into_chunks
        raise ValueError("Unsupported file type. Only PDF and Excel (.xlsx, .xlsm) are supported.")

    async def create_and_ingest_document(
        self,
        db: Session,
        title: str,
        filename: str,
        file_bytes: bytes,
        uploaded_by_id: Optional[str] = None
    ) -> Document:
        """
        Creates document record, saves PDF or Excel file to storage, extracts text, chunks, embeds, and stores vectors.
        """
        doc_id = str(uuid.uuid4())
        unique_filename = f"{doc_id}_{filename}"

        storage_path = await storage_service.upload_file(file_bytes, unique_filename, content_type="application/octet-stream")

        doc_record = Document(
            id=doc_id,
            title=title,
            original_filename=filename,
            storage_path=storage_path,
            status="PROCESSING",
            uploaded_by=uploaded_by_id,
            chunk_count=0
        )
        db.add(doc_record)
        db.commit()
        db.refresh(doc_record)

        try:
            process_method = self._get_ingestion_method(filename)
            page_count, chunks_data = process_method(file_bytes)
            doc_record.page_count = page_count

            for chunk_dict in chunks_data:
                embedding_vector = embedding_service.generate_embedding(chunk_dict["content"])
                chunk_record = DocumentChunk(
                    id=str(uuid.uuid4()),
                    document_id=doc_id,
                    chunk_index=chunk_dict["chunk_index"],
                    page_number=chunk_dict["page_number"],
                    content=chunk_dict["content"],
                    embedding=embedding_vector,
                    chunk_metadata=chunk_dict.get("metadata", {})
                )
                db.add(chunk_record)

            doc_record.chunk_count = len(chunks_data)
            doc_record.status = "READY"
            doc_record.error_message = None
            db.commit()
            db.refresh(doc_record)

        except Exception as e:
            db.rollback()
            doc_record.status = "FAILED"
            doc_record.error_message = str(e)
            db.commit()
            db.refresh(doc_record)
            print(f"Error ingesting document {doc_id}: {e}")

        return doc_record

    async def reprocess_document(self, db: Session, document_id: str, file_bytes: Optional[bytes] = None) -> Document:
        """
        Re-process an existing document by re-chunking and re-embedding.
        """
        doc_record = db.query(Document).filter(Document.id == document_id).first()
        if not doc_record:
            raise ValueError("Document not found")

        # Delete existing chunks
        db.query(DocumentChunk).filter(DocumentChunk.document_id == document_id).delete()
        doc_record.status = "PROCESSING"
        db.commit()

        # If file_bytes not supplied, read from local or storage
        if not file_bytes:
            # Check local fallback
            import os
            clean_name = doc_record.storage_path.replace("local://", "").replace("raw/", "")
            local_path = os.path.join(storage_service.local_storage_dir, clean_name)
            if os.path.exists(local_path):
                with open(local_path, "rb") as f:
                    file_bytes = f.read()

        if file_bytes:
            try:
                page_count, chunks_data = ingestion_service.process_pdf_into_chunks(file_bytes)
                doc_record.page_count = page_count
                for chunk_dict in chunks_data:
                    embedding_vector = embedding_service.generate_embedding(chunk_dict["content"])
                    chunk_record = DocumentChunk(
                        id=str(uuid.uuid4()),
                        document_id=document_id,
                        chunk_index=chunk_dict["chunk_index"],
                        page_number=chunk_dict["page_number"],
                        content=chunk_dict["content"],
                        embedding=embedding_vector,
                        chunk_metadata=chunk_dict.get("metadata", {})
                    )
                    db.add(chunk_record)

                doc_record.chunk_count = len(chunks_data)
                doc_record.status = "READY"
                doc_record.error_message = None
                db.commit()
                db.refresh(doc_record)
            except Exception as e:
                db.rollback()
                doc_record.status = "FAILED"
                doc_record.error_message = str(e)
                db.commit()
                db.refresh(doc_record)
        else:
            doc_record.status = "FAILED"
            doc_record.error_message = "Source file unavailable for re-processing"
            db.commit()
            db.refresh(doc_record)

        return doc_record

    async def delete_document(self, db: Session, document_id: str) -> bool:
        """
        Deletes document, chunks, and storage asset.
        """
        doc_record = db.query(Document).filter(Document.id == document_id).first()
        if not doc_record:
            return False

        # Delete from storage
        await storage_service.delete_file(doc_record.storage_path)

        # Delete from DB
        db.delete(doc_record)
        db.commit()
        return True

document_service = DocumentService()
