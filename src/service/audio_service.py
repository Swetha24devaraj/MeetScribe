"""Audio service orchestrating the full audio → transcribe → summarize workflow."""

import os

from src.app_logging.logger import get_logger
from src.client.summarization_client import SummarizationClient
from src.client.transcription_client import TranscriptionClient
from src.service.exceptions import (
    AudioProcessingError,
    TranscriptionError,
    ValidationError,
)
from src.utils.audio_processor import preprocess_audio, validate_audio_file

logger = get_logger("service")

# Singleton transcription client (model stays loaded in memory)
_transcription_client = TranscriptionClient()


def get_transcription_client() -> TranscriptionClient:
    """Return the singleton TranscriptionClient instance."""
    return _transcription_client


class AudioService:
    """Service orchestrating: validate → preprocess → transcribe → summarize."""

    def __init__(self):
        self.transcription_client = get_transcription_client()
        self.summarization_client = SummarizationClient()

    async def process_audio(self, file_content: bytes, filename: str) -> dict:
        """Process an audio file end-to-end.

        Args:
            file_content: Raw bytes of the uploaded audio file.
            filename: Original filename of the upload.

        Returns:
            Dict with filename, transcript, and summary.
        """
        # Step 1: Validate
        logger.info(f"Step 1: Validating audio file '{filename}' ({len(file_content)} bytes)")
        try:
            validate_audio_file(filename, len(file_content))
        except ValueError as e:
            raise ValidationError(str(e))
        logger.info("Step 1: Validation passed ✓")

        # Step 2: Preprocess audio (convert to 16kHz mono WAV)
        logger.info("Step 2: Preprocessing audio...")
        try:
            processed_path = preprocess_audio(file_content, filename)
        except Exception as e:
            raise AudioProcessingError(f"Audio preprocessing failed: {e}")
        logger.info("Step 2: Audio preprocessed ✓")

        try:
            # Step 3: Transcribe with Whisper
            logger.info("Step 3: Transcribing with Whisper...")
            try:
                transcript = self.transcription_client.transcribe(processed_path)
            except Exception as e:
                raise TranscriptionError(f"Transcription failed: {e}")
            logger.info(f"Step 3: Transcription complete ✓ ({len(transcript.split())} words)")

            # Step 4: Summarize with Groq (LLaMA 3)
            logger.info("Step 4: Summarizing with Groq...")
            summary = await self.summarization_client.summarize(transcript)
            logger.info(f"Step 4: Summarization complete ✓ ({len(summary.split())} words)")

            return {
                "filename": filename,
                "transcript": transcript,
                "summary": summary,
            }

        finally:
            # Clean up temp file
            if os.path.exists(processed_path):
                os.unlink(processed_path)
