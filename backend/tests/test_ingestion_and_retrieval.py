import pymupdf as fitz
from app.services.ingestion_service import ingestion_service
from app.services.embedding_service import embedding_service
from app.services.retrieval_service import cosine_similarity

def create_sample_pdf_bytes(text_page_1: str, text_page_2: str) -> bytes:
    doc = fitz.open()
    p1 = doc.new_page()
    p1.insert_text((50, 50), text_page_1)
    p2 = doc.new_page()
    p2.insert_text((50, 50), text_page_2)
    pdf_bytes = doc.tobytes()
    doc.close()
    return pdf_bytes

def test_pdf_extraction_and_chunking():
    pdf_bytes = create_sample_pdf_bytes(
        "Academic Handbook 2026: Students must maintain 75% attendance to be eligible for final examinations.",
        "Hostel Rules: Silence hours start at 10:00 PM. Cooking inside hostel rooms is strictly prohibited."
    )
    page_count, chunks = ingestion_service.process_pdf_into_chunks(pdf_bytes)
    assert page_count == 2
    assert len(chunks) >= 2
    assert any("75% attendance" in c["content"] for c in chunks)
    assert any("Silence hours" in c["content"] for c in chunks)

def test_embeddings_and_cosine_similarity():
    v1 = embedding_service.generate_embedding("attendance criteria for exams")
    v2 = embedding_service.generate_query_embedding("attendance criteria for exams")
    v3 = embedding_service.generate_embedding("swimming pool operating hours")

    sim_high = cosine_similarity(v1, v2)
    sim_low = cosine_similarity(v1, v3)

    assert sim_high > 0.8
    assert sim_high > sim_low
