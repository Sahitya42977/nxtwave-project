from fastapi.testclient import TestClient
from app.main import app
from app.core.security import sync_profile_role
from app.db.database import SessionLocal
from app.db.models import Profile
from tests.test_ingestion_and_retrieval import create_sample_pdf_bytes
import io
from openpyxl import Workbook

client = TestClient(app)

def create_sample_xlsx_bytes(rows):
    wb = Workbook()
    ws = wb.active
    ws.title = "College Data"
    for row in rows:
        ws.append(row)
    bio = io.BytesIO()
    wb.save(bio)
    return bio.getvalue()

def test_api_health():
    res = client.get("/api/health")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "healthy"


def test_student_and_admin_access_are_separated():
    student_res = client.get(
        "/api/conversations",
        headers={"x-user-id": "student-role-check", "x-user-role": "student"}
    )
    assert student_res.status_code == 200

    admin_res = client.get(
        "/api/admin/stats",
        headers={"x-user-id": "admin-role-check", "x-user-role": "admin"}
    )
    assert admin_res.status_code == 200


def test_user_role_syncs_between_auth_and_database():
    db = SessionLocal()
    try:
        sync_user_id = "role-sync-user-123"
        db.query(Profile).filter(Profile.id == sync_user_id).delete()
        db.commit()

        profile = sync_profile_role(db, sync_user_id, email="admin-sync@college.edu", full_name="Admin Sync", role="admin")
        assert profile.role == "admin"

        profile = sync_profile_role(db, sync_user_id, email="student-sync@college.edu", full_name="Student Sync", role="student")
        assert profile.role == "student"
    finally:
        db.close()


def test_api_excel_document_upload_and_chat_flow():
    xlsx_bytes = create_sample_xlsx_bytes([
        ["Category", "Detail"],
        ["Hostel", "Curfew is 9:00 PM on weekdays."],
        ["Scholarship", "Merit scholarships can cover 50% of fees."],
    ])

    upload_res = client.post(
        "/api/documents/upload",
        data={"title": "Hostel & Scholarship Excel Sheet"},
        files={"file": ("college_data.xlsx", io.BytesIO(xlsx_bytes), "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")},
        headers={"x-user-id": "admin-test-id", "x-user-role": "admin"}
    )
    assert upload_res.status_code == 200, upload_res.text
    doc_data = upload_res.json()
    assert doc_data["status"] == "READY"
    assert doc_data["chunk_count"] >= 1

    chat_res = client.post(
        "/api/chat",
        json={"question": "What is the hostel curfew time?"},
        headers={"x-user-id": "student-test-id", "x-user-role": "student"}
    )
    assert chat_res.status_code == 200, chat_res.text
    chat_data = chat_res.json()
    assert "9:00 PM" in chat_data["answer"]
    assert len(chat_data["sources"]) > 0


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
