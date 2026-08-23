import pymupdf as fitz
from typing import List, Tuple, Dict, Any
from app.utils.text_cleaning import clean_extracted_text
from app.utils.chunking import create_page_chunks

class IngestionService:
    def extract_text_from_pdf_bytes(self, pdf_bytes: bytes) -> Tuple[int, List[Tuple[int, str]]]:
        """
        Extracts text from PDF bytes page by page.
        Returns:
            (total_pages, [(page_num_1_indexed, cleaned_text), ...])
        """
        doc = fitz.open(stream=pdf_bytes, filetype="pdf")
        total_pages = len(doc)
        pages_text: List[Tuple[int, str]] = []

        for page_idx in range(total_pages):
            page = doc.load_page(page_idx)
            raw_text = page.get_text("text")
            cleaned = clean_extracted_text(raw_text)
            if cleaned:
                pages_text.append((page_idx + 1, cleaned))

        doc.close()
        return total_pages, pages_text

    def process_pdf_into_chunks(self, pdf_bytes: bytes) -> Tuple[int, List[Dict[str, Any]]]:
        """
        Extracts, cleans, and chunks PDF content.
        Returns (page_count, chunks_list).
        """
        page_count, pages_text = self.extract_text_from_pdf_bytes(pdf_bytes)
        chunks = create_page_chunks(pages_text, chunk_size=650, overlap=120)
        return page_count, chunks

ingestion_service = IngestionService()
