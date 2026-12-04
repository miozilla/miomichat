"""Core Chatbot coordinator for Miomichat."""

import math
from typing import Optional

from src.providers.pollinations import (
    BaseProvider,
    PollinationsProvider,
    CooldownError,
    AIProviderConnectionError,
    AIProviderTimeoutError,
    AIProviderRateLimitError,
    AIProviderEmptyResponseError,
    AIProviderError,
)
from src.utils.formatter import format_single_line


class Chatbot:
    """Coordinates interaction between user input, AI providers, and output formatting."""

    def __init__(self, provider: Optional[BaseProvider] = None) -> None:
        """Initialize Chatbot with an AI provider.

        Args:
            provider: AI provider instance. Defaults to PollinationsProvider.
        """
        self.provider = provider if provider is not None else PollinationsProvider()

    def process_message(self, user_input: str) -> str:
        """Process a user message and return a sanitized single-line response or error.

        Args:
            user_input: Raw text input from user.

        Returns:
            Clean, single-line chatbot response string.
        """
        prompt = user_input.strip() if user_input else ""
        if not prompt:
            return ""

        try:
            raw_response = self.provider.query(prompt)
            formatted = format_single_line(raw_response)
            if not formatted:
                return "The AI service returned an empty response."
            return formatted
        except CooldownError as exc:
            remaining = int(math.ceil(exc.remaining_seconds))
            return f"Please wait {remaining} seconds before sending your next message."
        except AIProviderConnectionError:
            return "Unable to connect to the AI service. Please check your internet connection."
        except AIProviderTimeoutError:
            return "The AI service took too long to respond. Please try again later."
        except AIProviderRateLimitError:
            return "API rate limit reached. Please wait before trying again."
        except AIProviderEmptyResponseError:
            return "The AI service returned an empty response."
        except (AIProviderError, Exception):
            return "Something went wrong while processing your request."
