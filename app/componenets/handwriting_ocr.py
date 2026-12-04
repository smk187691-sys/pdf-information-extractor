"""
Handwriting OCR Module (TrOCR - English only, CPU)

Optional fallback for pages where PaddleOCR returns empty or poor results
and the text is suspected to be handwritten.

IMPORTANT LIMITATIONS:
  * TrOCR is English-centric. It does NOT support Hindi, Odia, or other
    Indic/CJK handwriting.
  * TrOCR works best on single-line or cropped text images. Full-page
    handwritten OCR requires line-segmentation first (not implemented here).
  * For Hindi/Odia handwritten documents, no reliable free CPU model exists;
    a cloud OCR API (Google Vision AI, Azure Document Intelligence, AWS Textract)
    would be required.

Pipeline position:
  Knowledge Base -> PaddleOCR (printed) -> TrOCR (handwriting fallback) -> Data Chunks
"""

from typing import Optional
from PIL import Image

from app.common.logger import get_logger
from app.config.config import (
    ENABLE_HANDWRITING_OCR,
    HANDWRITING_MODEL,
    HANDWRITING_DEVICE,
)

logger = get_logger(__name__)

_processor = None
_model = None


def is_handwriting_ocr_available() -> bool:
    """Return True if handwriting OCR is enabled via config."""
    return ENABLE_HANDWRITING_OCR


def _load_handwriting_model():
    """
    Lazy singleton loader for TrOCR handwriting model.
    Returns (processor, model) or (None, None) if disabled/failed.
    """
    global _processor, _model

    if _model is not None:
        return _processor, _model

    if not ENABLE_HANDWRITING_OCR:
        logger.info("Handwriting OCR (TrOCR) is disabled via ENABLE_HANDWRITING_OCR=false.")
        return None, None

    try:
        from transformers import TrOCRProcessor, VisionEncoderDecoderModel

        logger.info(
            f"Loading TrOCR handwriting model: {HANDWRITING_MODEL} on {HANDWRITING_DEVICE}..."
        )
        _processor = TrOCRProcessor.from_pretrained(HANDWRITING_MODEL)
        _model = VisionEncoderDecoderModel.from_pretrained(HANDWRITING_MODEL)
        _model.to(HANDWRITING_DEVICE)
        logger.info("TrOCR handwriting model loaded successfully.")
        return _processor, _model
    except Exception as e:
        logger.warning(f"TrOCR handwriting model failed to load: {e}")
        _processor = None
        _model = None
        return None, None


def ocr_handwriting_image(image: Image.Image) -> str:
    """
    Run TrOCR handwriting recognition on a single PIL Image.

    Args:
        image: PIL Image containing handwritten text (single line or cropped region).

    Returns:
        Recognized text string (empty string on failure or if disabled).
    """
    processor, model = _load_handwriting_model()
    if processor is None or model is None:
        return ""

    try:
        import torch

        pixel_values = processor(images=image, return_tensors="pt").pixel_values.to(
            HANDWRITING_DEVICE
        )
        generated_ids = model.generate(pixel_values)
        text = processor.batch_decode(generated_ids, skip_special_tokens=True)[0]
        return text.strip()
    except Exception as e:
        logger.warning(f"TrOCR inference failed: {e}")
        return ""


__all__ = [
    "is_handwriting_ocr_available",
    "ocr_handwriting_image",
]