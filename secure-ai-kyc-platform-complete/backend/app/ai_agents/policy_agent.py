"""
Policy Agent
------------
Evaluates KYC documents against business and regulatory rules.

Key principles:
- Deterministic rules (no LLM decisions)
- Explainable outputs
- Audit-friendly reasoning
"""

from typing import Dict, List
from datetime import datetime

# ------------------------------------------------------------------
# Configuration (Move to DB / YAML in production)
# ------------------------------------------------------------------
REQUIRED_FIELDS_BY_DOCUMENT = {
    "PASSPORT": ["name", "document_number", "date_of_birth"],
    "AADHAAR": ["name", "document_number"],
    "PAN": ["name", "document_number"],
    "DRIVING_LICENSE": ["name", "document_number"]
}

QUALITY_MIN_SCORE = 0.75
FRAUD_MAX_SCORE = 0.60

# ------------------------------------------------------------------
# Policy Evaluation Entry Point
# ------------------------------------------------------------------
def evaluate_policy(
    document_type: str,
    ocr_fields: Dict[str, str],
    quality_score: float,
    fraud_score: float
) -> Dict[str, any]:
    """
    Evaluates KYC policy rules and returns decision with explanation

    Returns:
    {
        decision: VERIFIED | REUPLOAD_REQUIRED | MANUAL_REVIEW
        reasons: []
        evaluated_at: timestamp
    }
    """

    reasons: List[str] = []

    doc_type = document_type.upper()

    # --------------------------------------------------------------
    # Rule 1: Supported Document Type
    # --------------------------------------------------------------
    if doc_type not in REQUIRED_FIELDS_BY_DOCUMENT:
        return _decision(
            "REUPLOAD_REQUIRED",
            [f"Unsupported document type: {document_type}"]
        )

    # --------------------------------------------------------------
    # Rule 2: Mandatory Fields Present
    # --------------------------------------------------------------
    missing_fields = [
        field
        for field in REQUIRED_FIELDS_BY_DOCUMENT[doc_type]
        if not ocr_fields.get(field)
    ]

    if missing_fields:
        reasons.append(
            f"Missing mandatory fields: {', '.join(missing_fields)}"
        )

    # --------------------------------------------------------------
    # Rule 3: Document Quality
    # --------------------------------------------------------------
    if quality_score < QUALITY_MIN_SCORE:
        reasons.append(
            f"Document quality below threshold ({quality_score:.2f})"
        )

    # --------------------------------------------------------------
    # Rule 4: Fraud Risk
    # --------------------------------------------------------------
    if fraud_score > FRAUD_MAX_SCORE:
        reasons.append(
            f"Fraud risk too high ({fraud_score:.2f})"
        )

    # --------------------------------------------------------------
    # Final Decision Logic
    # --------------------------------------------------------------
    if reasons:
        if fraud_score > FRAUD_MAX_SCORE:
            decision = "MANUAL_REVIEW"
        else:
            decision = "REUPLOAD_REQUIRED"
    else:
        decision = "VERIFIED"

    return _decision(decision, reasons)

# ------------------------------------------------------------------
# Helper: Standard Decision Object
# ------------------------------------------------------------------
def _decision(decision: str, reasons: List[str]) -> Dict[str, any]:
    return {
        "decision": decision,
        "reasons": reasons,
        "evaluated_at": datetime.utcnow().isoformat(),
        "policy_version": "1.0.0"
    }
