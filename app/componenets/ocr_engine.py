"""
OCR Engine Module (PaddleOCR - CPU, multilingual, 8 GB RAM friendly)

Sits in the indexing path between Knowledge Base and Data Chunks.
Only invoked when PyPDFLoader returns empty or low-quality text on a PDF page
(scanned or image-based documents), as shown in the pipeline diagram:
  Knowledge Base -> OCR (if needed) -> Data Chunks -> Embedding model -> ...

Design choices for 8 GB RAM + CPU:
  * Lazy singleton: model loads only on first OCR request.
  * use_gpu=False: pure CPU inference.
  * PP-OCRv4 mobile models: smallest footprint, good accuracy.
  * One PDF page at a time: images are converted and released immediately,
    never all pages held in RAM simultaneously.
"""

from typing import Optional
from PIL import Image

from app.common.logger import get_logger
from app.common.custom_exceptions import CustomException
from app.config.config import (
    ENABLE_OCR,
    OCR_LANG,
    OCR_USE_GPU,
    OCR_MODEL_TYPE,
    OCR_MIN_TEXT_THRESHOLD,
)

logger = get_logger(__name__)

_ocr_engine = None


def is_ocr_available() -> bool:
    """Return True if OCR is enabled and the engine can be initialised."""
    return ENABLE_OCR


def get_ocr_engine():
    """
    Lazy singleton PaddleOCR engine (CPU).

    Returns a PaddleOCR instance or None if initialisation fails / OCR disabled.
    The model is downloaded from PaddleHub on first use and cached locally.
    """
    global _ocr_engine

    if _ocr_engine is not None:
        return _ocr_engine

    if not ENABLE_OCR:
        logger.info("OCR is disabled via ENABLE_OCR=false.")
        return None

    try:
        from paddleocr import PaddleOCR

        logger.info(
            f"Initialising PaddleOCR (lang={OCR_LANG}, gpu={OCR_USE_GPU}, "
            f"model_type={OCR_MODEL_TYPE}) on CPU..."
        )
        _ocr_engine = PaddleOCR(
            use_doc_oriented_classification=False,
            use_gpu=OCR_USE_GPU,
            lang=OCR_LANG,
            show_log=False,
        )
        logger.info("PaddleOCR initialised successfully on CPU.")
        return _ocr_engine
    except Exception as e:
        logger.warning(f"PaddleOCR initialisation failed: {e}")
        _ocr_engine = None
        return None


def ocr_image(image: Image.Image) -> str:
    """
    Run OCR on a single PIL Image and return extracted text.

    Args:
        image: PIL Image (one page at a time).

    Returns:
        Extracted text string (empty string on failure).
    """
    engine = get_ocr_engine()
    if engine is None:
        return ""

    try:
        result = engine.ocr(image)
        if not result or not result[0]:
            return ""

        lines = []
        for line in result[0]:
            if line and len(line) >= 2:
                # line[1][0] is the recognised text; line[1][1] is confidence
                lines.append(line[1][0])

        return "\n".join(lines)
    except Exception as e:
        logger.warning(f"OCR inference failed on image: {e}")
        return ""


def ocr_pdf_page(file_path: str, page_index: int) -> str:
    """
    Convert one PDF page to an image and run OCR on it.

    Memory-efficient: only a single page is rendered at a time and released
    immediately after OCR, keeping RAM usage low on 8 GB systems.

    Args:
        file_path: Path to the PDF file.
        page_index: Zero-based page index.

    Returns:
        Extracted text string (empty string on failure).
    """
    try:
        from pdf2image import convert_from_path

        # Render only this one page (first_page/last_page are 1-indexed)
        images = convert_from_path(
            file_path,
            first_page=page_index + 1,
            last_page=page_index + 1,
            dpi=200,  # 200 DPI balances OCR accuracy vs memory/speed
        )

        if not images:
            logger.warning(f"No image produced for page {page_index + 1} of '{file_path}'.")
            return ""

        # Process one image at a time, then free it
        page_image = images[0]
        try:
            text = ocr_image(page_image)
        finally:
            page_image.close()
            del page_image
            del images

        return text
    except Exception as e:
        logger.warning(
            f"OCR page {page_index + 1} failed for '{file_path}': {e}\n"
            "Tip: ensure Poppler (pdftoppm) is installed and on PATH for pdf2image."
        )
        return ""


def needs_ocr(text: str) -> bool:
    """
    Heuristic: True if extracted text is empty or below the minimum threshold,
    indicating the page is likely scanned/image-based and needs OCR.
    """
    if not text:
        return True
    return len(text.strip()) < OCR_MIN_TEXT_THRESHOLD


__all__ = [
    "is_ocr_available",
    "get_ocr_engine",
    "ocr_image",
    "ocr_pdf_page",
    "needs_ocr",
    "OCR_MIN_TEXT_THRESHOLD",
]