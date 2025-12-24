"""
Main Application Entry Point
----------------------------
Secure AI KYC Platform

Responsibilities:
- App initialization
- Router registration
- Middleware configuration
- Startup / shutdown hooks
- Health checks
"""

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import logging
from datetime import datetime
import uuid

# Routers
from auth.router import router as auth_router
from kyc.router import router as kyc_router

# Audit
from core.audit import audit_log

# ------------------------------------------------------------------
# Logging Configuration
# ------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s"
)

logger = logging.getLogger("KYC_APP")

# ------------------------------------------------------------------
# FastAPI App Initialization
# ------------------------------------------------------------------
app = FastAPI(
    title="Secure AI KYC Platform",
    version="1.0.0",
    description="Bank-grade AI-driven KYC verification system",
    docs_url="/docs",
    redoc_url="/redoc"
)

# ------------------------------------------------------------------
# Middleware: CORS (tighten in production)
# ------------------------------------------------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 🔒 Restrict in production
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["Authorization", "Content-Type"],
)

# ------------------------------------------------------------------
# Middleware: Request Correlation ID
# ------------------------------------------------------------------
@app.middleware("http")
async def add_correlation_id(request: Request, call_next):
    correlation_id = request.headers.get("X-Correlation-ID", str(uuid.uuid4()))
    request.state.correlation_id = correlation_id

    response = await call_next(request)
    response.headers["X-Correlation-ID"] = correlation_id
    return response

# ------------------------------------------------------------------
# Middleware: Global Exception Handler
# ------------------------------------------------------------------
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    correlation_id = getattr(request.state, "correlation_id", None)

    logger.error(
        f"Unhandled exception | correlation_id={correlation_id}",
        exc_info=True
    )

    audit_log(
        action="UNHANDLED_EXCEPTION",
        entity_id="SYSTEM",
        actor="SYSTEM",
        metadata={"error": str(exc)},
        correlation_id=correlation_id
    )

    return JSONResponse(
        status_code=500,
        content={
            "message": "Internal server error",
            "correlation_id": correlation_id
        }
    )

# ------------------------------------------------------------------
# Routers
# ------------------------------------------------------------------
app.include_router(auth_router)
app.include_router(kyc_router)

# ------------------------------------------------------------------
# Health Check
# ------------------------------------------------------------------
@app.get(
    "/health",
    tags=["System"],
    summary="Liveness probe"
)
def health_check():
    return {
        "status": "UP",
        "timestamp": datetime.utcnow().isoformat()
    }

# ------------------------------------------------------------------
# Readiness Check (DB, AI agents, etc.)
# ------------------------------------------------------------------
@app.get(
    "/ready",
    tags=["System"],
    summary="Readiness probe"
)
def readiness_check():
    # Extend with DB / cache / AI health checks
    return {
        "status": "READY",
        "services": {
            "auth": "UP",
            "kyc": "UP",
            "ai_agents": "UP"
        }
    }

# ------------------------------------------------------------------
# Startup Event
# ------------------------------------------------------------------
@app.on_event("startup")
async def on_startup():
    logger.info("Secure AI KYC Platform starting up")

    audit_log(
        action="APPLICATION_START",
        entity_id="SYSTEM",
        actor="SYSTEM"
    )

# ------------------------------------------------------------------
# Shutdown Event
# ------------------------------------------------------------------
@app.on_event("shutdown")
async def on_shutdown():
    logger.info("Secure AI KYC Platform shutting down")

    audit_log(
        action="APPLICATION_SHUTDOWN",
        entity_id="SYSTEM",
        actor="SYSTEM"
    )
