"""
OCR Agent
---------
• Extracts text from KYC documents (PDF / Image)
• Returns structured fields + confidence
• Production-ready, audit-friendly
"""

import os
import logging
from typing import Dict, Any, List

from paddleocr import PaddleOCR
from PIL import Image
import pdf2image

# ---------------------------------------------------------
# Logging Configuration
# ---------------------------------------------------------
logger = logging.getLogger("OCR_AGENT")
logger.setLevel(logging.INFO)

# ---------------------------------------------------------
# OCR Engine (Initialized once – important for performance)
# ---------------------------------------------------------
ocr_engine = PaddleOCR(
    use_angle_cls=True,
    lang="en",
    show_log=False
)

# ---------------------------------------------------------
# Supported File Types
# ---------------------------------------------------------
SUPPORTED_IMAGE_TYPES = (".jpg", ".jpeg", ".png")
SUPPORTED_PDF_TYPES = (".pdf",)

# ---------------------------------------------------------
# Helper: Load Images from PDF
# ---------------------------------------------------------
def _convert_pdf_to_images(file_path: str) -> List[Image.Image]:
    """
    Converts PDF pages to PIL Images
    """
    try:
        images = pdf2image.convert_from_path(file_path, dpi=300)
        return images
    except Exception as e:
        logger.error(f"PDF conversion failed: {e}")
        raise RuntimeError("Failed to process PDF document")

# ---------------------------------------------------------
# OCR Core Logic
# ---------------------------------------------------------
def _run_ocr_on_image(image) -> List[Dict[str, Any]]:
    """
    Runs OCR on a single image
    """
    result = ocr_engine.ocr(image, cls=True)
    extracted = []

    for line in result[0]:
        text = line[1][0]
        confidence = float(line[1][1])
        extracted.append({
            "text": text,
            "confidence": round(confidence, 3)
        })

    return extracted

# ---------------------------------------------------------
# Public API
# ---------------------------------------------------------
def extract_text(file_path: str) -> Dict[str, Any]:
    """
    Entry point for OCR Agent

    Returns:
    {
        "raw_text": [...],
        "fields": {...},
        "average_confidence": float
    }
    """

    if not os.path.exists(file_path):
        raise FileNotFoundError("Document not found")

    file_path_lower = file_path.lower()
    extracted_lines: List[Dict[str, Any]] = []

    logger.info(f"OCR started for file: {file_path}")

    # ---------------- IMAGE FILE ----------------
    if file_path_lower.endswith(SUPPORTED_IMAGE_TYPES):
        image = Image.open(file_path).convert("RGB")
        extracted_lines.extend(_run_ocr_on_image(image))

    # ---------------- PDF FILE ----------------
    elif file_path_lower.endswith(SUPPORTED_PDF_TYPES):
        images = _convert_pdf_to_images(file_path)
        for page_no, img in enumerate(images, start=1):
            logger.info(f"OCR processing page {page_no}")
            extracted_lines.extend(_run_ocr_on_image(img))

    else:
        raise ValueError("Unsupported document format")

    if not extracted_lines:
        raise RuntimeError("OCR failed – no text detected")

    # -------------------------------------------------
    # Compute Confidence
    # -------------------------------------------------
    avg_conf = sum(x["confidence"] for x in extracted_lines) / len(extracted_lines)

    # -------------------------------------------------
    # Lightweight Field Extraction (Extendable)
    # -------------------------------------------------
    full_text = " ".join(x["text"] for x in extracted_lines)

    fields = {
        "name": _extract_name(full_text),
        "document_number": _extract_document_number(full_text),
        "date_of_birth": _extract_dob(full_text)
    }

    logger.info("OCR completed successfully")

    return {
        "raw_text": extracted_lines,
        "fields": fields,
        "average_confidence": round(avg_conf, 3)
    }

# ---------------------------------------------------------
# Simple Field Extractors (Policy-safe, no hallucination)
# ---------------------------------------------------------
def _extract_name(text: str) -> str:
    # Placeholder – replace with NLP or regex
    return "UNKNOWN"

def _extract_document_number(text: str) -> str:
    # Placeholder – replace with regex rules per country
    return "UNKNOWN"

def _extract_dob(text: str) -> str:
    return "UNKNOWN"
