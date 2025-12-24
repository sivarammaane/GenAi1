"""
Security Module
---------------
Authentication & Authorization utilities for the KYC platform.

Features:
- JWT-based authentication
- Password hashing (bcrypt)
- Role-based access control (RBAC)
- Secure dependency injection for FastAPI
"""

from datetime import datetime, timedelta
from typing import Dict, Optional

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import jwt, JWTError
from passlib.context import CryptContext
import os

# -------------------------------------------------------------------
# Configuration (move to env / vault in production)
# -------------------------------------------------------------------
JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "CHANGE_ME_SUPER_SECRET")
JWT_ALGORITHM = "HS256"
JWT_EXPIRY_MINUTES = 60

# -------------------------------------------------------------------
# OAuth2 Scheme
# -------------------------------------------------------------------
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

# -------------------------------------------------------------------
# Password Hashing
# -------------------------------------------------------------------
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# -------------------------------------------------------------------
# Demo User Store (replace with DB)
# -------------------------------------------------------------------
USERS_DB = {
    "customer1": {
        "username": "customer1",
        "hashed_password": pwd_context.hash("password123"),
        "role": "CUSTOMER",
        "is_active": True
    },
    "compliance1": {
        "username": "compliance1",
        "hashed_password": pwd_context.hash("password123"),
        "role": "COMPLIANCE",
        "is_active": True
    }
}

# -------------------------------------------------------------------
# Password Utilities
# -------------------------------------------------------------------
def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def hash_password(password: str) -> str:
    return pwd_context.hash(password)

# -------------------------------------------------------------------
# JWT Utilities
# -------------------------------------------------------------------
def create_access_token(
    subject: str,
    role: str,
    expires_delta: Optional[timedelta] = None
) -> str:
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=JWT_EXPIRY_MINUTES))

    payload = {
        "sub": subject,
        "role": role,
        "exp": expire
    }

    return jwt.encode(payload, JWT_SECRET_KEY, algorithm=JWT_ALGORITHM)

# -------------------------------------------------------------------
# Authentication
# -------------------------------------------------------------------
def authenticate_user(username: str, password: str) -> Optional[Dict]:
    user = USERS_DB.get(username)
    if not user:
        return None
    if not verify_password(password, user["hashed_password"]):
        return None
    if not user["is_active"]:
        return None
    return user

# -------------------------------------------------------------------
# Dependency: Get Current User
# -------------------------------------------------------------------
def get_current_user(token: str = Depends(oauth2_scheme)) -> Dict:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired authentication token",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = jwt.decode(token, JWT_SECRET_KEY, algorithms=[JWT_ALGORITHM])
        username: str = payload.get("sub")
        role: str = payload.get("role")

        if username is None or role is None:
            raise credentials_exception

    except JWTError:
        raise credentials_exception

    user = USERS_DB.get(username)
    if not user:
        raise credentials_exception

    return {
        "username": user["username"],
        "role": user["role"]
    }

# -------------------------------------------------------------------
# Authorization (RBAC)
# -------------------------------------------------------------------
def require_role(required_roles: list):
    """
    Dependency to enforce role-based access.
    Usage:
        Depends(require_role(["COMPLIANCE"]))
    """
    def role_checker(user: Dict = Depends(get_current_user)):
        if user["role"] not in required_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions"
            )
        return user

    return role_checker
