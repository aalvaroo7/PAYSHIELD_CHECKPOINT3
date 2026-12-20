from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.audit import router as audit_router
from app.api.auth import router as auth_router
from app.api.dashboard import router as dashboard_router
from app.api.organization import router as organization_router
from app.api.payment_requests import router as payment_requests_router
from app.api.suppliers import router as suppliers_router
from app.api.users import router as users_router
from app.core.config import FRONTEND_ORIGIN
from app.core.errors import register_error_handlers

app = FastAPI(title="PayShield API", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[FRONTEND_ORIGIN],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
register_error_handlers(app)
app.include_router(auth_router, prefix="/api/v1")
app.include_router(suppliers_router, prefix="/api/v1")
app.include_router(payment_requests_router, prefix="/api/v1")
app.include_router(dashboard_router, prefix="/api/v1")
app.include_router(audit_router, prefix="/api/v1")
app.include_router(organization_router, prefix="/api/v1")
app.include_router(users_router, prefix="/api/v1")


@app.get("/health", tags=["system"])
def health() -> dict[str, str]:
    return {"status": "ok"}

