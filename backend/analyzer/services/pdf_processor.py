import logging
from typing import Optional

import fitz
from PIL import Image
import io

logger = logging.getLogger(__name__)


class PDFProcessor:
    def __init__(self):
        self.supported_formats = ["pdf"]

    def extract_text(self, file_path: str) -> str:
        try:
            text = self._extract_with_pymupdf(file_path)
            if not text or len(text.strip()) < 50:
                logger.info("PyMuPDF extraction returned minimal text, trying fallback")
                text = self._extract_text_blocks(file_path)
            return text.strip()
        except Exception as e:
            logger.error(f"Error extracting text from PDF: {e}")
            raise

    def _extract_with_pymupdf(self, file_path: str) -> str:
        text_parts = []
        doc = fitz.open(file_path)

        for page_num, page in enumerate(doc):
            page_text = page.get_text("text")
            if page_text.strip():
                text_parts.append(page_text)

            blocks = page.get_text("blocks")
            for block in blocks:
                if block[4]:  # block[4] contains the text
                    text_parts.append(block[4])

            images = page.get_images(full=True)
            for img_index, img in enumerate(images):
                try:
                    xref = img[0]
                    pix = fitz.Pixmap(doc, xref)
                    if pix.n - pix.alpha < 4:
                        img_data = pix.tobytes("png")
                    else:
                        img_data = pix.tobytes("jpeg")

                    text_from_image = self._extract_from_image(img_data)
                    if text_from_image:
                        text_parts.append(text_from_image)
                except Exception as e:
                    logger.warning(
                        f"Error extracting from image {img_index} on page {page_num}: {e}"
                    )

        doc.close()
        return "\n".join(text_parts)

    def _extract_text_blocks(self, file_path: str) -> str:
        text_parts = []
        doc = fitz.open(file_path)

        for page in doc:
            blocks = page.get_text("dict", flags=11)["blocks"]
            for block in blocks:
                if "lines" in block:
                    for line in block["lines"]:
                        for span in line["spans"]:
                            text_parts.append(span["text"])

        doc.close()
        return "\n".join(text_parts)

    def _extract_from_image(self, image_data: bytes) -> Optional[str]:
        try:
            import pytesseract
            from PIL import Image

            image = Image.open(io.BytesIO(image_data))
            text = pytesseract.image_to_string(image)
            return text if text.strip() else None
        except ImportError:
            logger.warning("pytesseract not installed, skipping image OCR")
            return None
        except Exception as e:
            logger.warning(f"OCR extraction failed: {e}")
            return None

    def get_metadata(self, file_path: str) -> dict:
        try:
            doc = fitz.open(file_path)
            metadata = {
                "page_count": len(doc),
                "metadata": doc.metadata,
            }
            doc.close()
            return metadata
        except Exception as e:
            logger.error(f"Error getting PDF metadata: {e}")
            return {}

    def is_valid_pdf(self, file_path: str) -> bool:
        try:
            doc = fitz.open(file_path)
            is_valid = len(doc) > 0
            doc.close()
            return is_valid
        except Exception:
            return False
