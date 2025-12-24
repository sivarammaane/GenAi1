"""
KYC Router
----------
Exposes secure APIs for:
- KYC document upload
- KYC status tracking
"""

from fastapi import (
    APIRouter,
    UploadFile,
    File,
    Depends,
    HTTPException,
    status
)
from typing import Dict
import uuid
import os
from datetime import datetime

from core.security import get_current_user
from core.audit import audit_log
from ai_agents.orchestrator import run_kyc_verification

# ------------------------------------------------------------------
# Router Init
# ------------------------------------------------------------------
router = APIRouter(
    prefix="/kyc",
    tags=["KYC"]
)

# ------------------------------------------------------------------
# Config
# ------------------------------------------------------------------
UPLOAD_DIR = "secure_uploads"
ALLOWED_TYPES = {
    "image/jpeg",
    "image/png",
    "application/pdf"
}
MAX_FILE_SIZE_MB = 5

os.makedirs(UPLOAD_DIR, exist_ok=True)

# ------------------------------------------------------------------
# In-memory store (replace with DB)
# ------------------------------------------------------------------
KYC_STORE: Dict[str, Dict] = {}

# ------------------------------------------------------------------
# Helpers
# ------------------------------------------------------------------
def _validate_file(file: UploadFile):
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unsupported file type"
        )

# ------------------------------------------------------------------
# Upload KYC Document
# ------------------------------------------------------------------
@router.post(
    "/upload",
    status_code=status.HTTP_201_CREATED,
    summary="Upload KYC document"
)
async def upload_kyc_document(
    document_type: str,
    file: UploadFile = File(...),
    user: Dict = Depends(get_current_user)
):
    """
    Uploads a KYC document and triggers AI verification
    """

    _validate_file(file)

    kyc_id = str(uuid.uuid4())
    filename = f"{kyc_id}_{file.filename}"
    file_path = os.path.join(UPLOAD_DIR, filename)

    # Save file securely
    with open(file_path, "wb") as f:
        content = await file.read()
        f.write(content)

    audit_log(
        action="KYC_DOCUMENT_UPLOADED",
        entity_id=kyc_id,
        actor=user["username"]
    )

    # Run AI verification
    decision_payload = run_kyc_verification(
        file_path=file_path,
        customer_id=user["username"],
        document_type=document_type
    )

    # Persist KYC case
    KYC_STORE[kyc_id] = {
        "kyc_id": kyc_id,
        "customer_id": user["username"],
        "document_type": document_type,
        "file_name": file.filename,
        "decision": decision_payload,
        "created_at": datetime.utcnow().isoformat()
    }

    audit_log(
        action="KYC_VERIFICATION_COMPLETED",
        entity_id=kyc_id,
        actor="AI_ENGINE"
    )

    return {
        "kyc_id": kyc_id,
        "status": decision_payload.get("decision"),
        "details": decision_payload
    }

# ------------------------------------------------------------------
# Get KYC Status
# ------------------------------------------------------------------
@router.get(
    "/status/{kyc_id}",
    summary="Get KYC status"
)
def get_kyc_status(
    kyc_id: str,
    user: Dict = Depends(get_current_user)
):
    """
    Returns KYC status for a given case
    """

    record = KYC_STORE.get(kyc_id)

    if not record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="KYC case not found"
        )

    if record["customer_id"] != user["username"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )

    return record

# ------------------------------------------------------------------
# List KYC Cases (Customer Dashboard)
# ------------------------------------------------------------------
@router.get(
    "/my-cases",
    summary="List my KYC cases"
)
def list_my_kyc_cases(
    user: Dict = Depends(get_current_user)
):
    """
    Lists all KYC cases for logged-in user
    """

    return [
        case for case in KYC_STORE.values()
        if case["customer_id"] == user["username"]
    ]
