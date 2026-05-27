"""Client for text summarization using Groq API (LLaMA 3)."""

import httpx

from src.app_logging.logger import get_logger
from src.utils.config import get_settings

logger = get_logger("client.summarization")

GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"


class SummarizationClient:
    """Client for generating bullet-point summaries using Groq's LLaMA 3."""

    def __init__(self):
        settings = get_settings()
        self.api_key = settings.groq_api_key
        self.model = settings.groq_model
        self.timeout = 60

    async def summarize(self, transcript: str) -> str:
        """Send transcript to Groq API and return bullet-point summary.

        Args:
            transcript: Full text transcript from Whisper.

        Returns:
            Bullet-point summary string.

        Raises:
            SummarizationError: If Groq API fails.
            SummarizationTimeoutError: If request exceeds timeout.
        """
        system_prompt = (
            "You are a meeting summarizer. Given a transcript of a meeting, "
            "produce a clear and concise bullet-point summary capturing the "
            "key discussion points, decisions made, and action items. "
            "Keep the summary under 300 words."
        )

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"Summarize this meeting transcript:\n\n{transcript}"},
        ]

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        payload = {
            "model": self.model,
            "messages": messages,
            "max_tokens": 1024,
            "temperature": 0.3,
        }

        try:
            logger.info(f"Sending summarization request to Groq: model={self.model}")
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    GROQ_API_URL, json=payload, headers=headers
                )

            if response.status_code != 200:
                from src.service.exceptions import SummarizationError

                logger.error(f"Groq API error: {response.status_code} - {response.text}")
                raise SummarizationError(
                    f"Summarization service returned status {response.status_code}"
                )

            data = response.json()
            summary = data["choices"][0]["message"]["content"].strip()
            logger.info(f"Summarization complete: {len(summary.split())} words")
            return summary

        except httpx.TimeoutException:
            from src.service.exceptions import SummarizationTimeoutError

            raise SummarizationTimeoutError("Summarization request timed out")

        except httpx.ConnectError:
            from src.service.exceptions import SummarizationError

            raise SummarizationError("Summarization service is unavailable")
