"""Client for speech-to-text transcription using OpenAI Whisper."""

import whisper
import torch

from src.app_logging.logger import get_logger
from src.utils.config import get_settings

logger = get_logger("client.transcription")


class TranscriptionClient:
    """Client for transcribing audio using the Whisper model."""

    def __init__(self):
        self.model = None
        self.settings = get_settings()

    def load_model(self) -> None:
        """Load the Whisper model into memory.

        Uses GPU if available, otherwise falls back to CPU.
        """
        device = "cuda" if torch.cuda.is_available() else "cpu"
        model_size = self.settings.whisper_model_size
        logger.info(f"Loading Whisper '{model_size}' model on {device}...")
        self.model = whisper.load_model(model_size, device=device)
        logger.info(f"Whisper model loaded successfully on {device}")

    def is_loaded(self) -> bool:
        """Check if the Whisper model is loaded."""
        return self.model is not None

    def transcribe(self, audio_path: str) -> str:
        """Transcribe an audio file to text.

        Args:
            audio_path: Path to the preprocessed 16kHz mono WAV file.

        Returns:
            Full transcript text.

        Raises:
            TranscriptionError: If transcription fails.
        """
        if not self.is_loaded():
            self.load_model()

        logger.info(f"Transcribing audio: {audio_path}")
        result = self.model.transcribe(audio_path)
        transcript = result["text"].strip()
        logger.info(
            f"Transcription complete: {len(transcript)} chars, "
            f"~{len(transcript.split())} words"
        )
        return transcript
