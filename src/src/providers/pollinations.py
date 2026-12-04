"""Pollinations AI provider implementation for Miomichat."""

import math
import time
from abc import ABC, abstractmethod
from typing import Optional
from urllib.parse import quote

import requests


class MiomichatError(Exception):
    """Base exception for all Miomichat errors."""


class CooldownError(MiomichatError):
    """Raised when a request is attempted before the cooldown period has elapsed."""

    def __init__(self, remaining_seconds: float, message: Optional[str] = None) -> None:
        self.remaining_seconds = max(0.0, remaining_seconds)
        ceil_secs = int(math.ceil(self.remaining_seconds))
        default_message = f"Please wait {ceil_secs} seconds before sending your next message."
        super().__init__(message or default_message)


class AIProviderError(MiomichatError):
    """Generic AI provider error."""


class AIProviderConnectionError(AIProviderError):
    """Raised when network connection to AI provider fails."""


class AIProviderTimeoutError(AIProviderError):
    """Raised when request to AI provider times out."""


class AIProviderRateLimitError(AIProviderError):
    """Raised when AI provider returns HTTP 429 rate limit or budget exhaustion."""

    def __init__(self, message: Optional[str] = None, retry_after: Optional[float] = None) -> None:
        self.retry_after = retry_after
        super().__init__(message or "API rate limit reached. Please wait before trying again.")


class AIProviderEmptyResponseError(AIProviderError):
    """Raised when AI provider returns an empty response body."""


class BaseProvider(ABC):
    """Abstract base class for AI providers."""

    @property
    @abstractmethod
    def name(self) -> str:
        """Display name of the provider."""

    @abstractmethod
    def query(self, prompt: str) -> str:
        """Send prompt to the AI provider and return the response text."""

    @abstractmethod
    def get_remaining_cooldown(self) -> float:
        """Return the number of seconds remaining until the next request is allowed."""


class PollinationsProvider(BaseProvider):
    """Pollinations AI public text API provider.

    Connects to https://text.pollinations.ai/ without requiring authentication.
    Enforces a local request cooldown safeguard (default 45s) for the POC.
    """

    DEFAULT_BASE_URL = "https://text.pollinations.ai/"
    DEFAULT_COOLDOWN_SECONDS = 45.0
    DEFAULT_TIMEOUT_SECONDS = 60.0
    DEFAULT_MODEL = "openai"

    def __init__(
        self,
        base_url: str = DEFAULT_BASE_URL,
        model: Optional[str] = DEFAULT_MODEL,
        cooldown_seconds: float = DEFAULT_COOLDOWN_SECONDS,
        timeout: float = DEFAULT_TIMEOUT_SECONDS,
        session: Optional[requests.Session] = None,
    ) -> None:
        """Initialize the Pollinations provider.

        Args:
            base_url: API base URL.
            model: Model name for anonymous tier (defaults to "openai").
            cooldown_seconds: Minimum seconds required between consecutive requests.
            timeout: HTTP request timeout in seconds.
            session: Optional requests.Session instance for dependency injection.
        """
        self.base_url = base_url.rstrip("/") + "/"
        self.model = model
        self.cooldown_seconds = float(cooldown_seconds)
        self.timeout = float(timeout)
        self.session = session or requests.Session()

        self._last_successful_request_time: Optional[float] = None
        self._retry_after_until: Optional[float] = None

    @property
    def name(self) -> str:
        """Provider display name."""
        return "Pollinations AI (Public API - Demo)"

    def get_remaining_cooldown(self) -> float:
        """Calculate seconds remaining before a new request is permitted.

        Returns:
            Remaining cooldown time in seconds (0.0 if cooldown has elapsed).
        """
        now = time.time()
        remaining = 0.0

        if self._last_successful_request_time is not None:
            elapsed = now - self._last_successful_request_time
            if elapsed < self.cooldown_seconds:
                remaining = max(remaining, self.cooldown_seconds - elapsed)

        if self._retry_after_until is not None and now < self._retry_after_until:
            remaining = max(remaining, self._retry_after_until - now)

        return remaining

    def reset_cooldown(self) -> None:
        """Reset internal cooldown timestamps (primarily for testing)."""
        self._last_successful_request_time = None
        self._retry_after_until = None

    def query(self, prompt: str) -> str:
        """Send prompt to Pollinations AI API and return raw response text.

        Args:
            prompt: Text prompt from user.

        Returns:
            Raw response text from API.

        Raises:
            CooldownError: If called before cooldown has elapsed.
            AIProviderEmptyResponseError: If response is empty.
            AIProviderConnectionError: If network connection fails.
            AIProviderTimeoutError: If request times out.
            AIProviderRateLimitError: If HTTP 429 or quota limit is encountered.
            AIProviderError: If another HTTP or API error occurs.
        """
        remaining = self.get_remaining_cooldown()
        if remaining > 0:
            raise CooldownError(remaining_seconds=remaining)

        # URL-encode user prompt
        encoded_prompt = quote(prompt, safe="")
        request_url = f"{self.base_url}{encoded_prompt}"

        headers = {
            "User-Agent": "Miomichat/1.0 (CLI AI Chatbot POC; Windows CMD)",
            "Accept": "text/plain, */*",
        }

        params = {}
        if self.model:
            params["model"] = self.model

        try:
            response = self.session.get(
                request_url,
                params=params if params else None,
                headers=headers,
                timeout=self.timeout,
            )
        except requests.exceptions.Timeout as exc:
            raise AIProviderTimeoutError(
                "The AI service took too long to respond. Please try again later."
            ) from exc
        except requests.exceptions.ConnectionError as exc:
            raise AIProviderConnectionError(
                "Unable to connect to the AI service. Please check your internet connection."
            ) from exc
        except requests.exceptions.RequestException as exc:
            raise AIProviderError(
                "Something went wrong while processing your request."
            ) from exc

        # Handle HTTP status codes
        if response.status_code == 429:
            retry_after_header = response.headers.get("Retry-After")
            retry_seconds = None
            if retry_after_header:
                try:
                    retry_seconds = float(retry_after_header)
                    self._retry_after_until = time.time() + retry_seconds
                except ValueError:
                    pass
            raise AIProviderRateLimitError(
                "API rate limit reached. Please wait before trying again.",
                retry_after=retry_seconds,
            )

        if not response.ok:
            raise AIProviderError(
                "Something went wrong while processing your request."
            )

        response_text = response.text
        if not response_text or not response_text.strip():
            raise AIProviderEmptyResponseError(
                "The AI service returned an empty response."
            )

        # Handle upstream budget exhaustion messages gracefully as rate limit
        if "reached its budget" in response_text.lower():
            raise AIProviderRateLimitError(
                "API rate limit reached. Please wait before trying again."
            )

        # Mark last successful request time for cooldown
        self._last_successful_request_time = time.time()
        return response_text
