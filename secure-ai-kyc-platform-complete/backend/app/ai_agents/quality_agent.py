"""
Quality Agent
-------------
Evaluates document image quality for KYC verification.

Checks:
- Blur
- Brightness
- Contrast
- Resolution

Returns a normalized quality score (0.0 – 1.0)
"""

import cv2
import numpy as np
import logging
from typing import List
from PIL import Image
import pdf2image
import os

# -------------------------------------------------
# Logging
# -------------------------------------------------
logger = logging.getLogger("QUALITY_AGENT")
logger.setLevel(logging.INFO)

# -------------------------------------------------
# Threshold Configuration (tunable)
# -------------------------------------------------
MIN_BLUR_THRESHOLD = 100.0      # Variance of Laplacian
MIN_BRIGHTNESS = 50             # Pixel mean
MAX_BRIGHTNESS = 220
MIN_CONTRAST = 30               # Pixel std deviation
MIN_WIDTH = 600                 # Minimum resolution
MIN_HEIGHT = 400

# -------------------------------------------------
# Helpers
# -------------------------------------------------
def _load_images(file_path: str) -> List[np.ndarray]:
    """
    Loads images from image or PDF
    """
    images = []

    if file_path.lower().endswith(".pdf"):
        pages = pdf2image.convert_from_path(file_path, dpi=300)
        for page in pages:
            images.append(cv2.cvtColor(np.array(page), cv2.COLOR_RGB2BGR))
    else:
        img = cv2.imread(file_path)
        if img is None:
            raise ValueError("Unable to read image")
        images.append(img)

    return images

def _blur_score(gray_img: np.ndarray) -> float:
    return cv2.Laplacian(gray_img, cv2.CV_64F).var()

def _brightness(gray_img: np.ndarray) -> float:
    return float(np.mean(gray_img))

def _contrast(gray_img: np.ndarray) -> float:
    return float(np.std(gray_img))

# -------------------------------------------------
# Public API
# -------------------------------------------------
def assess_quality(file_path: str) -> float:
    """
    Returns quality score between 0.0 and 1.0
    """

    if not os.path.exists(file_path):
        raise FileNotFoundError("Document not found")

    images = _load_images(file_path)
    scores = []

    for img in images:
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

        blur = _blur_score(gray)
        brightness = _brightness(gray)
        contrast = _contrast(gray)
        height, width = gray.shape

        logger.info(
            f"Quality metrics — blur={blur:.1f}, "
            f"brightness={brightness:.1f}, "
            f"contrast={contrast:.1f}, "
            f"resolution={width}x{height}"
        )

        # ---------------------------
        # Scoring (weighted)
        # ---------------------------
        blur_score = min(blur / MIN_BLUR_THRESHOLD, 1.0)
        brightness_score = 1.0 if MIN_BRIGHTNESS <= brightness <= MAX_BRIGHTNESS else 0.4
        contrast_score = min(contrast / MIN_CONTRAST, 1.0)
        resolution_score = 1.0 if width >= MIN_WIDTH and height >= MIN_HEIGHT else 0.5

        image_score = (
            0.35 * blur_score +
            0.25 * brightness_score +
            0.25 * contrast_score +
            0.15 * resolution_score
        )

        scores.append(round(image_score, 3))

    final_score = round(sum(scores) / len(scores), 3)

    logger.info(f"Final document quality score: {final_score}")

    return final_score
