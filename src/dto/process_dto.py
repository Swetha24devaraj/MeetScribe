"""Pydantic response models for audio processing."""

from pydantic import BaseModel


class ProcessResponse(BaseModel):
    """Response model for the /process endpoint."""

    filename: str
    transcript: str
    summary: str


class HealthResponse(BaseModel):
    """Response model for the /health endpoint."""

    status: str
    whisper_model_loaded: bool
    device: str
