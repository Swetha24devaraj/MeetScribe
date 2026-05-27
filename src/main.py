"""FastAPI application initialization and configuration."""

from contextlib import asynccontextmanager

import torch
from fastapi import FastAPI

from src.app_logging.logger import configure_third_party_loggers, get_logger
from src.controller.audio_controller import router as audio_router
from src.controller.exception_handlers import register_exception_handlers
from src.controller.middleware import RequestLoggingMiddleware
from src.dto.process_dto import HealthResponse
from src.service.audio_service import get_transcription_client
from src.utils.config import get_settings

logger = get_logger("main")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan: startup and shutdown events."""
    configure_third_party_loggers()
    logger.info("MeetScribe starting up...")

    # Pre-load Whisper model
    client = get_transcription_client()
    client.load_model()
    logger.info("Whisper model loaded ✓")

    yield
    logger.info("MeetScribe shutting down")


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    app = FastAPI(
        title="MeetScribe API",
        description="Real-Time Meeting Transcription & Summarization API",
        version="1.0.0",
        lifespan=lifespan,
    )

    # Register middleware
    app.add_middleware(RequestLoggingMiddleware)

    # Register routes
    app.include_router(audio_router)

    # Register exception handlers
    register_exception_handlers(app)

    # Health endpoint
    @app.get("/api/v1/health", response_model=HealthResponse)
    async def health():
        client = get_transcription_client()
        device = "cuda" if torch.cuda.is_available() else "cpu"
        return HealthResponse(
            status="healthy",
            whisper_model_loaded=client.is_loaded(),
            device=device,
        )

    return app


app = create_app()
