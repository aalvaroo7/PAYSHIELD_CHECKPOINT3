import logging

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import DataError
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core.config import FRONTEND_ORIGIN

logger = logging.getLogger(__name__)

HTTP_ERROR_CODES = {
    400: "BAD_REQUEST",
    401: "UNAUTHORIZED",
    403: "FORBIDDEN",
    404: "NOT_FOUND",
    405: "METHOD_NOT_ALLOWED",
    409: "CONFLICT",
}


class DomainError(Exception):
    """Expected business error; `code` is the stable identifier exposed by the API."""

    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code
        self.message = message


class NotFoundError(DomainError):
    pass


class ForbiddenError(DomainError):
    pass


class ConflictError(DomainError):
    pass


DOMAIN_ERROR_STATUS = {
    NotFoundError: status.HTTP_404_NOT_FOUND,
    ForbiddenError: status.HTTP_403_FORBIDDEN,
    ConflictError: status.HTTP_409_CONFLICT,
}


def error_response(
    status_code: int, code: str, message: str, details: dict | None = None, headers: dict | None = None
) -> JSONResponse:
    content = {"error": {"code": code, "message": message, "details": details or {}}}
    return JSONResponse(status_code=status_code, content=content, headers=headers)


def handle_domain_error(_: Request, exc: DomainError) -> JSONResponse:
    return error_response(DOMAIN_ERROR_STATUS.get(type(exc), 400), exc.code, exc.message)


def handle_http_error(_: Request, exc: StarletteHTTPException) -> JSONResponse:
    code = HTTP_ERROR_CODES.get(exc.status_code, "HTTP_ERROR")
    return error_response(exc.status_code, code, str(exc.detail), headers=exc.headers)


def handle_validation_error(_: Request, exc: RequestValidationError) -> JSONResponse:
    # The rejected input is deliberately left out: it may contain a password or a full IBAN.
    fields: dict[str, str] = {}
    for error in exc.errors():
        field = ".".join(str(part) for part in error["loc"][1:]) or "body"
        fields[field] = error["msg"].removeprefix("Value error, ")
    return error_response(422, "VALIDATION_ERROR", "Revisa los datos introducidos.", {"fields": fields})


def handle_data_error(_: Request, __: DataError) -> JSONResponse:
    """Values that PostgreSQL cannot store, such as null characters or numbers out of range."""
    return error_response(422, "VALIDATION_ERROR", "Revisa los datos introducidos: hay un valor no admitido.")


def handle_unexpected_error(request: Request, exc: Exception) -> JSONResponse:
    logger.error("Unexpected error: %s %s (%s)", request.method, request.url.path, type(exc).__name__)
    return error_response(500, "INTERNAL_ERROR", "Se ha producido un error inesperado.")


async def reject_foreign_origins(request: Request, call_next):
    """Browsers send the session cookie by themselves, so changes are only accepted from our own pages."""
    origin = request.headers.get("origin")
    own_origins = {FRONTEND_ORIGIN, f"{request.url.scheme}://{request.headers.get('host')}"}
    if request.method not in {"GET", "HEAD", "OPTIONS"} and origin is not None and origin not in own_origins:
        return error_response(403, "FOREIGN_ORIGIN", "Origen no permitido.")
    return await call_next(request)


def register_error_handlers(app: FastAPI) -> None:
    app.middleware("http")(reject_foreign_origins)
    app.add_exception_handler(DomainError, handle_domain_error)
    app.add_exception_handler(StarletteHTTPException, handle_http_error)
    app.add_exception_handler(RequestValidationError, handle_validation_error)
    app.add_exception_handler(DataError, handle_data_error)
    app.add_exception_handler(Exception, handle_unexpected_error)
