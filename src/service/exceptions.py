"""Custom domain exceptions for the MeetScribe application."""


class MeetScribeError(Exception):
    """Base exception for the MeetScribe application."""
    pass


class ValidationError(MeetScribeError):
    """Raised when file validation fails (format, size, duration)."""
    pass


class AudioProcessingError(MeetScribeError):
    """Raised when audio preprocessing or conversion fails."""
    pass


class TranscriptionError(MeetScribeError):
    """Raised when Whisper transcription fails."""
    pass


class SummarizationError(MeetScribeError):
    """Raised when Groq summarization API fails."""
    pass


class SummarizationTimeoutError(MeetScribeError):
    """Raised when Groq summarization request exceeds timeout."""
    pass


class StorageError(MeetScribeError):
    """Raised when database persistence fails."""
    pass
