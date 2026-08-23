from app.services.rag_service import rag_service

def test_rag_grounded_answer():
    chunks = [
        {
            "chunk_id": "c-1",
            "document_id": "d-1",
            "document_title": "Hostel Policy Manual 2026",
            "page_number": 3,
            "content": "Hostel resident curfew is strictly 9:00 PM on weekdays. Late entry requests must be signed by the warden.",
            "similarity_score": 0.88,
            "metadata": {}
        }
    ]
    answer, is_grounded, is_unknown = rag_service.generate_grounded_answer("What are hostel curfew timings?", chunks)
    assert is_grounded is True
    assert is_unknown is False
    assert "Hostel Policy Manual 2026" in answer
    assert "9:00 PM" in answer

def test_rag_unknown_question_fallback():
    # Empty context chunks simulates no relevant documents in knowledge base
    answer, is_grounded, is_unknown = rag_service.generate_grounded_answer("What is the cafeteria lunch menu on Mars campus?", [])
    assert is_grounded is False
    assert is_unknown is True
    assert "cannot find this information" in answer.lower() or "knowledge base" in answer.lower()
