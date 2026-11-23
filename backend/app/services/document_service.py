"""
Document Ingestion, Page-by-Page Extraction, OCR Verification, and Hierarchical Chunking.
"""
import hashlib
import shutil
import fitz  # PyMuPDF
from typing import List, Dict, Any, Tuple, Optional
from backend.app.core.config import settings
import logging

logger = logging.getLogger(__name__)

class ExtractedPageData:
    def __init__(self, page_number: int, text: str, is_ocr: bool = False, is_scanned_unreadable: bool = False):
        self.page_number = page_number
        self.text = text.strip()
        self.char_count = len(self.text)
        self.is_ocr = is_ocr
        self.is_scanned_unreadable = is_scanned_unreadable

class DocumentChunk:
    def __init__(self, chunk_id: str, text: str, page_numbers: List[int], token_estimate: int):
        self.chunk_id = chunk_id
        self.text = text
        self.page_numbers = page_numbers
        self.token_estimate = token_estimate

class DocumentProcessorService:
    @staticmethod
    def calculate_checksum(content_bytes: bytes) -> str:
        return hashlib.sha256(content_bytes).hexdigest()

    @staticmethod
    def check_ocr_availability() -> Dict[str, Any]:
        """Verifies if Tesseract OCR is available in the current environment."""
        tesseract_bin = shutil.which("tesseract")
        return {
            "available": tesseract_bin is not None,
            "executable_path": tesseract_bin or "Not Found in PATH"
        }

    @classmethod
    def extract_from_pdf(cls, file_bytes: bytes, filename: str) -> Tuple[List[ExtractedPageData], str, bool]:
        """
        Extracts text from PDF page by page using PyMuPDF.
        Includes non-blocking OCR detection for image-based scanned pages.
        """
        pages_data: List[ExtractedPageData] = []
        doc_hash = cls.calculate_checksum(file_bytes)
        has_scanned_pages = False
        ocr_info = cls.check_ocr_availability()

        try:
            doc = fitz.open(stream=file_bytes, filetype="pdf")
            for page_index in range(len(doc)):
                page_num = page_index + 1
                page = doc[page_index]
                text = page.get_text("text")

                # If page has virtually no extractable text, evaluate OCR
                if len(text.strip()) < 30:
                    has_scanned_pages = True
                    if ocr_info["available"]:
                        try:
                            # If Tesseract is present, extract page pixmap and run OCR
                            import pytesseract
                            from PIL import Image
                            import io
                            pix = page.get_pixmap()
                            img = Image.open(io.BytesIO(pix.tobytes()))
                            ocr_text = pytesseract.image_to_string(img)
                            if len(ocr_text.strip()) > 20:
                                pages_data.append(ExtractedPageData(page_num, ocr_text, is_ocr=True))
                                continue
                        except Exception as ocr_err:
                            logger.warning(f"OCR execution failed on page {page_num}: {ocr_err}")

                    # Fallback when OCR is unavailable or yielded no text
                    unreadable_msg = (
                        f"[Page {page_num}: Scanned or image-only page detected. "
                        f"Tesseract OCR is {'unavailable on host' if not ocr_info['available'] else 'inconclusive'}. "
                        "Please supply electronic text in the Text tab if critical details are missing.]"
                    )
                    pages_data.append(ExtractedPageData(page_num, unreadable_msg, is_ocr=False, is_scanned_unreadable=True))
                else:
                    pages_data.append(ExtractedPageData(page_num, text, is_ocr=False))

            doc.close()
        except Exception as e:
            logger.error(f"Failed to process PDF {filename}: {str(e)}")
            raise ValueError(f"Could not read PDF document: {str(e)}")

        return pages_data, doc_hash, has_scanned_pages

    @classmethod
    def extract_from_raw_text(cls, text: str, source_type: str = "text") -> Tuple[List[ExtractedPageData], str]:
        """Processes raw text or pasted email content, partitioning into logical pages if large."""
        content_bytes = text.encode("utf-8")
        doc_hash = cls.calculate_checksum(content_bytes)

        # Split roughly every ~3000 chars or paragraph breaks to simulate pages
        paragraphs = text.split("\n\n")
        pages: List[ExtractedPageData] = []
        current_page_text = []
        current_char_count = 0
        page_num = 1

        for para in paragraphs:
            para = para.strip()
            if not para:
                continue
            if current_char_count + len(para) > 3500 and current_page_text:
                pages.append(ExtractedPageData(page_num, "\n\n".join(current_page_text)))
                page_num += 1
                current_page_text = [para]
                current_char_count = len(para)
            else:
                current_page_text.append(para)
                current_char_count += len(para)

        if current_page_text:
            pages.append(ExtractedPageData(page_num, "\n\n".join(current_page_text)))

        if not pages:
            pages.append(ExtractedPageData(1, text))

        return pages, doc_hash

    @classmethod
    def create_hierarchical_chunks(
        cls, 
        pages: List[ExtractedPageData],
        target_tokens: int = settings.CHUNK_TARGET_TOKENS,
        overlap_tokens: int = settings.CHUNK_OVERLAP_TOKENS
    ) -> List[DocumentChunk]:
        """
        Stage 2: Intelligent Chunking.
        Approx 1 token ~= 4 characters.
        Preserves page boundaries and precise page numbers.
        """
        target_chars = target_tokens * 4
        overlap_chars = overlap_tokens * 4
        chunks: List[DocumentChunk] = []

        current_chunk_text = ""
        current_chunk_pages = set()
        chunk_counter = 1

        for page in pages:
            # Prefix text with page indicator
            page_header = f"--- [DOCUMENT PAGE {page.page_number}] ---\n"
            page_content = page_header + page.text

            if len(current_chunk_text) + len(page_content) <= target_chars:
                current_chunk_text += ("\n\n" if current_chunk_text else "") + page_content
                current_chunk_pages.add(page.page_number)
            else:
                if current_chunk_text:
                    chunks.append(DocumentChunk(
                        chunk_id=f"chunk_{chunk_counter}",
                        text=current_chunk_text,
                        page_numbers=sorted(list(current_chunk_pages)),
                        token_estimate=len(current_chunk_text) // 4
                    ))
                    chunk_counter += 1

                # If an individual page is larger than target_chars, split within the page
                if len(page_content) > target_chars:
                    start = 0
                    while start < len(page_content):
                        end = start + target_chars
                        sub_text = page_content[start:end]
                        chunks.append(DocumentChunk(
                            chunk_id=f"chunk_{chunk_counter}",
                            text=sub_text,
                            page_numbers=[page.page_number],
                            token_estimate=len(sub_text) // 4
                        ))
                        chunk_counter += 1
                        start += (target_chars - overlap_chars)
                    current_chunk_text = ""
                    current_chunk_pages = set()
                else:
                    current_chunk_text = page_content
                    current_chunk_pages = {page.page_number}

        if current_chunk_text:
            chunks.append(DocumentChunk(
                chunk_id=f"chunk_{chunk_counter}",
                text=current_chunk_text,
                page_numbers=sorted(list(current_chunk_pages)),
                token_estimate=len(current_chunk_text) // 4
            ))

        return chunks
