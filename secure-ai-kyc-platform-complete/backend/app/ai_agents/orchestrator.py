"""
AI Orchestrator
---------------
Coordinates AI agents for KYC document verification.

Flow:
1. OCR Agent
2. Document Quality Agent
3. Fraud Detection Agent
4. Policy Decision Engine

All decisions are explainable and audit-safe.
"""

import logging
import uuid
from datetime import datetime
from typing import Dict, Any

from ai_agents.ocr_agent import extract_text
from ai_agents.quality_agent import assess_quality
from ai_agents.fraud_agent import assess_fraud
from ai_agents.policy_agent import evaluate_policy

# ---------------------------------------------------------
# Logging
# ---------------------------------------------------------
logger = logging.getLogger("AI_ORCHESTRATOR")
logger.setLevel(logging.INFO)

# ---------------------------------------------------------
# Thresholds (Configurable)
# ---------------------------------------------------------
QUALITY_THRESHOLD = 0.75
FRAUD_THRESHOLD = 0.60
OCR_CONFIDENCE_THRESHOLD = 0.70

# ---------------------------------------------------------
# Orchestrator Entry Point
# ---------------------------------------------------------
def run_kyc_verification(
    file_path: str,
    customer_id: str,
    document_type: str
) -> Dict[str, Any]:
    """
    Executes end-to-end KYC AI pipeline

    Returns a structured, auditable decision object
    """

    correlation_id = str(uuid.uuid4())
    start_time = datetime.utcnow()

    logger.info(
        f"[{correlation_id}] KYC verification started "
        f"(customer={customer_id}, doc={document_type})"
    )

    try:
        # -------------------------------------------------
        # 1. OCR
        # -------------------------------------------------
        ocr_result = extract_text(file_path)

        if ocr_result["average_confidence"] < OCR_CONFIDENCE_THRESHOLD:
            return _build_decision(
                correlation_id,
                customer_id,
                "REUPLOAD_REQUIRED",
                reason="Low OCR confidence",
                ocr=ocr_result
            )

        # -------------------------------------------------
        # 2. Quality Check
        # -------------------------------------------------
        quality_score = assess_quality(file_path)

        if quality_score < QUALITY_THRESHOLD:
            return _build_decision(
                correlation_id,
                customer_id,
                "REUPLOAD_REQUIRED",
                reason="Poor document quality",
                quality_score=quality_score
            )

        # -------------------------------------------------
        # 3. Fraud Detection
        # -------------------------------------------------
        fraud_score = assess_fraud(file_path, ocr_result)

        if fraud_score > FRAUD_THRESHOLD:
            return _build_decision(
                correlation_id,
                customer_id,
                "MANUAL_REVIEW",
                reason="Potential fraud detected",
                fraud_score=fraud_score
            )

        # -------------------------------------------------
        # 4. Policy Evaluation
        # -------------------------------------------------
        policy_decision = evaluate_policy(
            document_type=document_type,
            ocr_fields=ocr_result["fields"],
            quality_score=quality_score,
            fraud_score=fraud_score
        )

        # -------------------------------------------------
        # Final Decision
        # -------------------------------------------------
        end_time = datetime.utcnow()
        duration_ms = int((end_time - start_time).total_seconds() * 1000)

        logger.info(
            f"[{correlation_id}] KYC verification completed "
            f"decision={policy_decision} duration={duration_ms}ms"
        )

        return {
            "correlation_id": correlation_id,
            "customer_id": customer_id,
            "document_type": document_type,
            "decision": policy_decision,
            "ocr": ocr_result,
            "quality_score": quality_score,
            "fraud_score": fraud_score,
            "processed_at": end_time.isoformat(),
            "processing_time_ms": duration_ms
        }

    except Exception as exc:
        logger.error(
            f"[{correlation_id}] KYC verification failed: {exc}",
            exc_info=True
        )

        return _build_decision(
            correlation_id,
            customer_id,
            "FAILED",
            reason=str(exc)
        )

# ---------------------------------------------------------
# Decision Builder (Centralized)
# ---------------------------------------------------------
def _build_decision(
    correlation_id: str,
    customer_id: str,
    decision: str,
    reason: str,
    **details
) -> Dict[str, Any]:
    """
    Creates a standardized decision payload
    """

    return {
        "correlation_id": correlation_id,
        "customer_id": customer_id,
        "decision": decision,
        "reason": reason,
        "details": details,
        "timestamp": datetime.utcnow().isoformat()
    }
