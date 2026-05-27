"""Audio preprocessing utilities using ffmpeg and librosa."""

import os
import subprocess
import tempfile

import librosa
import soundfile as sf

from src.app_logging.logger import get_logger
from src.utils.config import get_settings

logger = get_logger("utils.audio")

SUPPORTED_FORMATS = {".wav", ".mp3", ".m4a", ".flac", ".ogg"}


def validate_audio_file(filename: str, file_size: int) -> None:
    """Validate audio file format and size.

    Args:
        filename: Original filename of the upload.
        file_size: Size of the file in bytes.

    Raises:
        ValueError: If file format is unsupported or file is too large.
    """
    ext = os.path.splitext(filename)[1].lower()
    if ext not in SUPPORTED_FORMATS:
        raise ValueError(
            f"Unsupported audio format '{ext}'. "
            f"Supported: {', '.join(SUPPORTED_FORMATS)}"
        )

    max_size_mb = 100
    if file_size > max_size_mb * 1024 * 1024:
        raise ValueError(f"File too large. Maximum size: {max_size_mb}MB")


def convert_to_wav_16k(input_path: str, output_path: str) -> None:
    """Convert any audio file to 16kHz mono WAV using ffmpeg.

    Args:
        input_path: Path to the input audio file.
        output_path: Path for the output WAV file.

    Raises:
        RuntimeError: If ffmpeg conversion fails.
    """
    cmd = [
        "ffmpeg", "-y", "-i", input_path,
        "-ar", "16000", "-ac", "1", "-f", "wav", output_path
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        logger.error(f"ffmpeg error: {result.stderr}")
        raise RuntimeError(f"Audio conversion failed: {result.stderr}")


def preprocess_audio(file_content: bytes, filename: str) -> str:
    """Preprocess audio file: save to temp, convert to 16kHz mono WAV.

    Args:
        file_content: Raw bytes of the uploaded audio file.
        filename: Original filename for format detection.

    Returns:
        Path to the preprocessed WAV file (caller must clean up).
    """
    ext = os.path.splitext(filename)[1].lower()

    # Save uploaded content to temp file
    input_tmp = tempfile.NamedTemporaryFile(suffix=ext, delete=False)
    input_tmp.write(file_content)
    input_tmp.close()

    # Convert to 16kHz mono WAV
    output_path = input_tmp.name.replace(ext, "_processed.wav")
    try:
        convert_to_wav_16k(input_tmp.name, output_path)
        logger.info(f"Audio preprocessed: {filename} -> 16kHz mono WAV")
    finally:
        os.unlink(input_tmp.name)

    return output_path
