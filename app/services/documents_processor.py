"""
Service for processing documents (PDF extraction)
"""
import fitz  # PyMuPDF
from typing import Optional, List
from pathlib import Path
from app.utils.logger import app_logger


class DocumentProcessor:
    """Handle document text extraction"""

    @staticmethod
    def extract_text_from_pdf(file_path: str) -> tuple[str, int]:
        """
        Extract text from PDF file

        Args:
            file_path: Path to PDF file

        Returns:
            Tuple of (extracted_text, page_count)
        """
        try:
            doc = fitz.open(file_path)
            text_content = []
            page_count = len(doc)

            for page_num in range(page_count):
                page = doc[page_num]
                text = page.get_text()
                text_content.append(text)

            doc.close()

            full_text = "\n\n".join(text_content)
            app_logger.info(f"Extracted {len(full_text)} characters from {page_count} pages")

            return full_text, page_count

        except Exception as e:
            app_logger.error(f"Error extracting text from PDF: {str(e)}")
            raise

    @staticmethod
    def chunk_text(text: str, chunk_size: int = 1000, overlap: int = 200) -> List[str]:
        """
        Split text into chunks for embedding

        Args:
            text: Text to chunk
            chunk_size: Size of each chunk in characters
            overlap: Overlap between chunks

        Returns:
            List of text chunks
        """
        if not text:
            return []

        chunks = []
        start = 0
        text_length = len(text)

        while start < text_length:
            end = start + chunk_size
            chunk = text[start:end]

            # Try to break at sentence boundary
            if end < text_length:
                last_period = chunk.rfind('.')
                last_newline = chunk.rfind('\n')
                break_point = max(last_period, last_newline)

                if break_point > chunk_size * 0.5:  # Only break if > 50% through chunk
                    chunk = chunk[:break_point + 1]
                    end = start + break_point + 1

            chunks.append(chunk.strip())
            start = end - overlap

        app_logger.info(f"Created {len(chunks)} chunks from text")
        return chunks

    @staticmethod
    def validate_pdf(file_path: str) -> bool:
        """
        Validate if file is a valid PDF

        Args:
            file_path: Path to file

        Returns:
            True if valid PDF, False otherwise
        """
        try:
            doc = fitz.open(file_path)
            is_valid = doc.page_count > 0
            doc.close()
            return is_valid
        except Exception as e:
            app_logger.warning(f"Invalid PDF file: {str(e)}")
            return False