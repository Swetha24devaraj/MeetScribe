"""Global exception handlers for the FastAPI application."""

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from src.app_logging.logger import get_logger
from src.service.exceptions import (
    AudioProcessingError,
    MeetScribeError,
    StorageError,
    SummarizationError,
    SummarizationTimeoutError,
    TranscriptionError,
    ValidationError,
)

logger = get_logger("controller")

EXCEPTION_STATUS_MAP: dict[type, int] = {
    ValidationError: 422,
    AudioProcessingError: 400,
    TranscriptionError: 500,
    SummarizationTimeoutError: 504,
    SummarizationError: 503,
    StorageError: 500,
}


def register_exception_handlers(app: FastAPI) -> None:
    """Register global exception handlers on the FastAPI app."""

    @app.exception_handler(MeetScribeError)
    async def domain_exception_handler(
        request: Request, exc: MeetScribeError
    ) -> JSONResponse:
        status_code = EXCEPTION_STATUS_MAP.get(type(exc), 500)
        detail = str(exc) if status_code != 500 else "Internal server error"
        logger.error(f"Domain exception: {type(exc).__name__}: {exc}", exc_info=True)
        return JSONResponse(status_code=status_code, content={"detail": detail})

    @app.exception_handler(Exception)
    async def generic_exception_handler(
        request: Request, exc: Exception
    ) -> JSONResponse:
        logger.error(f"Unhandled exception: {exc}", exc_info=True)
        return JSONResponse(
            status_code=500, content={"detail": "Internal server error"}
        )
