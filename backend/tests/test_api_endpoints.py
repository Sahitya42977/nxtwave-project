from fastapi.testclient import TestClient
from app.main import app
from tests.test_ingestion_and_retrieval import create_sample_pdf_bytes
import io

client = TestClient(app)

def test_api_health():
    res = client.get("/api/health")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "healthy"

def test_api_document_upload_and_chat_flow():
    # 1. Upload sample college PDF as admin
    pdf_bytes = create_sample_pdf_bytes(
        "Examination Rules: The passing mark for all semester modules is 50%. Students who score below 50% must take a supplementary exam.",
        "Scholarship Guidelines: Merit scholarships of 50% fee waiver are awarded to students with a GPA above 9.0."
    )
    
    upload_res = client.post(
        "/api/documents/upload",
        data={"title": "Official Exam & Scholarship Guidelines 2026"},
        files={"file": ("guidelines.pdf", io.BytesIO(pdf_bytes), "application/pdf")},
        headers={"x-user-id": "admin-test-id", "x-user-role": "admin"}
    )
    assert upload_res.status_code == 200
    doc_data = upload_res.json()
    doc_id = doc_data["id"]
    assert doc_data["status"] == "READY"
    assert doc_data["chunk_count"] >= 2

    # 2. List documents
    list_res = client.get("/api/documents", headers={"x-user-id": "admin-test-id", "x-user-role": "admin"})
    assert list_res.status_code == 200
    docs = list_res.json()
    assert len(docs) >= 1

    # 3. Student asks grounded question
    chat_res = client.post(
        "/api/chat",
        json={"question": "What is the passing mark for semester modules?"},
        headers={"x-user-id": "student-test-id", "x-user-role": "student"}
    )
    assert chat_res.status_code == 200
    chat_data = chat_res.json()
    assert "50%" in chat_data["answer"]
    assert len(chat_data["sources"]) > 0
    assert chat_data["is_grounded"] is True
    conv_id = chat_data["conversation_id"]

    # 4. Check conversation messages
    msgs_res = client.get(
        f"/api/conversations/{conv_id}/messages",
        headers={"x-user-id": "student-test-id", "x-user-role": "student"}
    )
    assert msgs_res.status_code == 200
    msgs = msgs_res.json()
    assert len(msgs) == 2  # user question + assistant answer

    # 5. Check admin stats
    stats_res = client.get("/api/admin/stats", headers={"x-user-id": "admin-test-id", "x-user-role": "admin"})
    assert stats_res.status_code == 200
    stats = stats_res.json()
    assert stats["total_documents"] >= 1
    assert stats["total_chunks"] >= 2
    assert stats["total_questions"] >= 1
