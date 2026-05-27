"""Structured JSON logging configuration for the application."""

import json
import logging
import sys
import traceback
from datetime import datetime, timezone


class JSONFormatter(logging.Formatter):
    """Custom formatter that outputs log records as JSON with structured fields."""

    def format(self, record: logging.LogRecord) -> str:
        """Format a log record as a JSON string."""
        log_entry: dict[str, str | int | None] = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "layer": getattr(record, "layer", record.name),
            "message": record.getMessage(),
            "filename": record.filename,
            "line_number": record.lineno,
        }

        if record.exc_info and record.exc_info[1] is not None:
            exc_type, exc_value, exc_tb = record.exc_info
            log_entry["error_type"] = type(exc_value).__name__
            log_entry["error_message"] = str(exc_value)
            log_entry["stacktrace"] = "".join(
                traceback.format_exception(exc_type, exc_value, exc_tb)
            )

        return json.dumps(log_entry)


def get_logger(layer_name: str) -> logging.Logger:
    """Create and return a logger configured with JSON formatting."""
    logger = logging.getLogger(f"meetscribe.{layer_name}")

    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(JSONFormatter())
        logger.addHandler(handler)
        logger.setLevel(logging.DEBUG)
        logger.propagate = False

    return logger


def configure_third_party_loggers() -> None:
    """Set third-party library loggers to WARNING level to reduce noise."""
    noisy_loggers = [
        "httpx",
        "uvicorn",
        "uvicorn.access",
        "uvicorn.error",
    ]
    for logger_name in noisy_loggers:
        logging.getLogger(logger_name).setLevel(logging.WARNING)
