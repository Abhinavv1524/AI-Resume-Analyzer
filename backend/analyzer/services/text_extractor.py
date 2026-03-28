import logging
from typing import Optional

from docx import Document

logger = logging.getLogger(__name__)


class TextExtractor:
    def extract_text(self, file_path: str, file_type: str) -> str:
        extractors = {
            "pdf": self._extract_pdf,
            "docx": self._extract_docx,
            "doc": self._extract_doc,
        }

        extractor = extractors.get(file_type.lower())
        if not extractor:
            raise ValueError(f"Unsupported file type: {file_type}")

        return extractor(file_path)

    def _extract_pdf(self, file_path: str) -> str:
        from .pdf_processor import PDFProcessor

        processor = PDFProcessor()
        return processor.extract_text(file_path)

    def _extract_docx(self, file_path: str) -> str:
        try:
            doc = Document(file_path)
            paragraphs = [para.text for para in doc.paragraphs if para.text.strip()]

            tables_text = []
            for table in doc.tables:
                for row in table.rows:
                    row_text = [
                        cell.text.strip() for cell in row.cells if cell.text.strip()
                    ]
                    if row_text:
                        tables_text.append(" | ".join(row_text))

            full_text = "\n".join(paragraphs)
            if tables_text:
                full_text += "\n\n--- Tables ---\n" + "\n".join(tables_text)

            return full_text.strip()
        except Exception as e:
            logger.error(f"Error extracting text from DOCX: {e}")
            raise

    def _extract_doc(self, file_path: str) -> str:
        try:
            import win32com.client
            import pythoncom

            pythoncom.CoInitialize()
            try:
                word = win32com.client.Dispatch("Word.Application")
                word.Visible = False
                doc = word.Documents.Open(file_path)
                text = doc.Content.Text
                doc.Close(False)
                word.Quit()
                return text.strip()
            finally:
                pythoncom.CoUninitialize()
        except ImportError:
            logger.warning("win32com not available, using alternative DOC extraction")
            return self._extract_doc_fallback(file_path)
        except Exception as e:
            logger.error(f"Error extracting text from DOC: {e}")
            return self._extract_doc_fallback(file_path)

    def _extract_doc_fallback(self, file_path: str) -> str:
        try:
            import subprocess

            result = subprocess.run(
                ["antiword", file_path], capture_output=True, text=True
            )
            if result.returncode == 0:
                return result.stdout.strip()
        except FileNotFoundError:
            logger.warning("antiword not installed")
        except Exception as e:
            logger.warning(f"antiword extraction failed: {e}")

        return ""

    def clean_text(self, text: str) -> str:
        import re

        text = re.sub(r"\s+", " ", text)
        text = re.sub(r"[^\x00-\x7F]+", " ", text)
        text = re.sub(r"[\x00-\x08\x0b-\x0c\x0e-\x1f\x7f]", "", text)
        return text.strip()
