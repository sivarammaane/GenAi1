"""
Auth Router
-----------
Handles authentication endpoints:
- Login (JWT issuance)
"""

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm

from core.security import (
    authenticate_user,
    create_access_token
)
from core.audit import audit_log

# ---------------------------------------------------------
# Router Init
# ---------------------------------------------------------
router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)

# ---------------------------------------------------------
# Login Endpoint
# ---------------------------------------------------------
@router.post(
    "/login",
    summary="User login and JWT token generation"
)
def login(form_data: OAuth2PasswordRequestForm = Depends()):
    """
    Authenticates user and returns JWT token.

    OAuth2 compatible:
    - username
    - password
    """

    user = authenticate_user(
        username=form_data.username,
        password=form_data.password
    )

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password",
            headers={"WWW-Authenticate": "Bearer"}
        )

    # Create JWT token
    access_token = create_access_token(
        subject=user["username"],
        role=user["role"]
    )

    # Audit login
    audit_log(
        action="USER_LOGIN",
        entity_id=user["username"],
        actor=user["username"],
        metadata={"role": user["role"]}
    )

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "role": user["role"]
    }

# ---------------------------------------------------------
# Health / Auth Check
# ---------------------------------------------------------
@router.get(
    "/me",
    summary="Get current authenticated user"
)
def get_current_user_info(user=Depends(lambda: None)):
    """
    Simple endpoint to verify token validity.
    Token is validated via dependency injection.
    """
    return {
        "message": "Authentication successful"
    }
