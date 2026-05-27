"""Audio controller handling HTTP requests for audio upload and processing."""

from fastapi import APIRouter, UploadFile

from src.app_logging.logger import get_logger
from src.dto.process_dto import ProcessResponse
from src.service.audio_service import AudioService

logger = get_logger("controller")

router = APIRouter(prefix="/api/v1", tags=["Audio"])


@router.post("/process", response_model=ProcessResponse)
async def process_audio(file: UploadFile) -> ProcessResponse:
    """Upload an audio file and receive transcript + summary."""
    logger.info(
        f"Received process request: filename='{file.filename}', "
        f"content_type='{file.content_type}'"
    )
    file_content = await file.read()
    logger.info(f"File read complete: size={len(file_content)} bytes")

    service = AudioService()
    result = await service.process_audio(
        file_content=file_content,
        filename=file.filename or "unknown.wav",
    )
    logger.info(f"Audio processed successfully: filename={result['filename']}")
    return ProcessResponse(**result)
