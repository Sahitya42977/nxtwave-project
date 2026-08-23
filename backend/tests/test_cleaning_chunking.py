from app.utils.text_cleaning import clean_extracted_text
from app.utils.chunking import create_page_chunks

def test_text_cleaning():
    raw_text = "Hostel   Curfew\n\n\n\nAll stu-\n dents must return by 9:00 PM.\xa0Thank you."
    cleaned = clean_extracted_text(raw_text)
    assert "Hostel Curfew" in cleaned
    assert "students" in cleaned  # Hyphenation resolved
    assert "\xa0" not in cleaned  # Non-breaking space removed

def test_page_chunking():
    pages = [
        (1, "The annual tuition fee for B.Tech Computer Science is $5,000 per semester. Late payments incur a $50 fine."),
        (2, "Hostel gates close strictly at 9:00 PM. Weekend leaves require prior warden approval.")
    ]
    chunks = create_page_chunks(pages, chunk_size=100, overlap=20)
    assert len(chunks) >= 2
    assert chunks[0]["page_number"] == 1
    assert "B.Tech" in chunks[0]["content"]
    assert chunks[-1]["page_number"] == 2
    assert "Hostel" in chunks[-1]["content"]
