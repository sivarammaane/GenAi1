"""
KYC Service
-----------
Contains core business logic for KYC processing.
No HTTP / FastAPI logic here (pure service layer).

Responsibilities:
- Persist uploaded documents
- Trigger AI verification pipeline
- Manage KYC status lifecycle
- Emit audit events
"""

import os
import uuid
from datetime import datetime
from typing import Dict, Any

from ai_agents.orchestrator import run_kyc_verification
from core.audit import audit_log

# ------------------------------------------------------------------
# Configuration
# ------------------------------------------------------------------
UPLOAD_BASE_DIR = "secure_uploads"
os.makedirs(UPLOAD_BASE_DIR, exist_ok=True)

# ------------------------------------------------------------------
# In-Memory KYC Store (Replace with DB Repository)
# ------------------------------------------------------------------
KYC_CASE_STORE: Dict[str, Dict[str, Any]] = {}

# ------------------------------------------------------------------
# Public API
# ------------------------------------------------------------------
def process_kyc_upload(
    *,
    file_bytes: bytes,
    original_filename: str,
    content_type: str,
    customer_id: str,
    document_type: str
) -> Dict[str, Any]:
    """
    Main KYC processing entry point.

    Returns final KYC decision payload.
    """

    kyc_id = str(uuid.uuid4())
    correlation_id = str(uuid.uuid4())

    # --------------------------------------------------------------
    # Persist file securely
    # --------------------------------------------------------------
    stored_filename = f"{kyc_id}_{sanitize_filename(original_filename)}"
    file_path = os.path.join(UPLOAD_BASE_DIR, stored_filename)

    with open(file_path, "wb") as f:
        f.write(file_bytes)

    audit_log(
        action="KYC_DOCUMENT_STORED",
        entity_id=kyc_id,
        actor=customer_id,
        metadata={
            "document_type": document_type,
            "content_type": content_type
        },
        correlation_id=correlation_id
    )

    # --------------------------------------------------------------
    # Initial KYC Record
    # --------------------------------------------------------------
    KYC_CASE_STORE[kyc_id] = {
        "kyc_id": kyc_id,
        "customer_id": customer_id,
        "document_type": document_type,
        "file_path": file_path,
        "status": "IN_VERIFICATION",
        "created_at": datetime.utcnow().isoformat(),
        "updated_at": None
    }

    # --------------------------------------------------------------
    # Run AI Verification Pipeline
    # --------------------------------------------------------------
    decision_payload = run_kyc_verification(
        file_path=file_path,
        customer_id=customer_id,
        document_type=document_type
    )

    # --------------------------------------------------------------
    # Update KYC Status
    # --------------------------------------------------------------
    final_status = decision_payload.get("decision")

    KYC_CASE_STORE[kyc_id].update({
        "status": final_status,
        "decision_details": decision_payload,
        "updated_at": datetime.utcnow().isoformat()
    })

    audit_log(
        action="KYC_STATUS_UPDATED",
        entity_id=kyc_id,
        actor="AI_ENGINE",
        metadata={"final_status": final_status},
        correlation_id=correlation_id
    )

    return {
        "kyc_id": kyc_id,
        "status": final_status,
        "decision": decision_payload
    }

# ------------------------------------------------------------------
# Query APIs
# ------------------------------------------------------------------
def get_kyc_case(kyc_id: str, customer_id: str) -> Dict[str, Any]:
    """
    Fetch a single KYC case securely.
    """

    case = KYC_CASE_STORE.get(kyc_id)
    if not case:
        raise ValueError("KYC case not found")

    if case["customer_id"] != customer_id:
        raise PermissionError("Access denied")

    return case


def list_customer_kyc_cases(customer_id: str):
    """
    Returns all KYC cases for a customer.
    """

    return [
        case for case in KYC_CASE_STORE.values()
        if case["customer_id"] == customer_id
    ]

# ------------------------------------------------------------------
# Utilities
# ------------------------------------------------------------------
def sanitize_filename(filename: str) -> str:
    """
    Prevents path traversal & unsafe filenames.
    """
    return os.path.basename(filename).replace(" ", "_")
