import io
from typing import List, Tuple, Dict, Any

import pymupdf as fitz
from openpyxl import load_workbook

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

    def extract_text_from_excel_bytes(self, excel_bytes: bytes) -> List[Tuple[int, str]]:
        """
        Extracts tabular workbook text into a single synthetic page for RAG ingestion.
        """
        workbook = load_workbook(filename=io.BytesIO(excel_bytes), read_only=True, data_only=True)
        rows_text: List[str] = []

        for sheet in workbook.worksheets:
            for row in sheet.iter_rows(values_only=True):
                cleaned_row = [str(cell).strip() for cell in row if cell is not None and str(cell).strip()]
                if cleaned_row:
                    rows_text.append(" | ".join(cleaned_row))

        workbook.close()
        combined_text = "\n".join(rows_text)
        cleaned = clean_extracted_text(combined_text)
        return [(1, cleaned)] if cleaned else []

    def process_pdf_into_chunks(self, pdf_bytes: bytes) -> Tuple[int, List[Dict[str, Any]]]:
        """
        Extracts, cleans, and chunks PDF content.
        Returns (page_count, chunks_list).
        """
        page_count, pages_text = self.extract_text_from_pdf_bytes(pdf_bytes)
        chunks = create_page_chunks(pages_text, chunk_size=650, overlap=120)
        return page_count, chunks

    def process_excel_into_chunks(self, excel_bytes: bytes) -> Tuple[int, List[Dict[str, Any]]]:
        """
        Extracts, cleans, and chunks Excel worksheet content.
        Returns (page_count, chunks_list).
        """
        pages_text = self.extract_text_from_excel_bytes(excel_bytes)
        if not pages_text:
            return 0, []
        chunks = create_page_chunks(pages_text, chunk_size=650, overlap=120)
        return 1, chunks

ingestion_service = IngestionService()
