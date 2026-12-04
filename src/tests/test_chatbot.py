"""Unit tests for Chatbot and CLI interaction."""

from unittest.mock import MagicMock
import pytest

from src.chatbot import Chatbot
from src.main import select_provider, chat_loop, main
from src.providers.pollinations import (
    BaseProvider,
    CooldownError,
    AIProviderConnectionError,
    AIProviderTimeoutError,
    AIProviderRateLimitError,
    AIProviderEmptyResponseError,
    AIProviderError,
)


class DummyProvider(BaseProvider):
    """Mock provider for unit testing Chatbot."""

    def __init__(self, response_text: str = "Hello from mock AI!") -> None:
        self.response_text = response_text
        self.last_prompt = None
        self.exception_to_raise = None
        self.remaining_cooldown = 0.0

    @property
    def name(self) -> str:
        return "Dummy Provider"

    def get_remaining_cooldown(self) -> float:
        return self.remaining_cooldown

    def query(self, prompt: str) -> str:
        self.last_prompt = prompt
        if self.exception_to_raise:
            raise self.exception_to_raise
        return self.response_text


def test_chatbot_normal_response_is_single_line():
    """Test chatbot formats multi-line provider response into a single line."""
    provider = DummyProvider("Line 1\nLine 2\r\nLine 3")
    bot = Chatbot(provider=provider)
    result = bot.process_message("Hi")
    assert result == "Line 1 Line 2 Line 3"


def test_chatbot_empty_input_returns_empty():
    """Test chatbot ignores empty or whitespace input."""
    provider = DummyProvider("Response")
    bot = Chatbot(provider=provider)
    assert bot.process_message("") == ""
    assert bot.process_message("    ") == ""
    assert provider.last_prompt is None


def test_chatbot_cooldown_error_message():
    """Test friendly message when cooldown is active."""
    provider = DummyProvider()
    provider.exception_to_raise = CooldownError(remaining_seconds=31.4)
    bot = Chatbot(provider=provider)
    result = bot.process_message("Test")
    assert result == "Please wait 32 seconds before sending your next message."


def test_chatbot_connection_error_message():
    """Test friendly message on network connection failure."""
    provider = DummyProvider()
    provider.exception_to_raise = AIProviderConnectionError()
    bot = Chatbot(provider=provider)
    result = bot.process_message("Test")
    assert result == "Unable to connect to the AI service. Please check your internet connection."


def test_chatbot_timeout_error_message():
    """Test friendly message on request timeout."""
    provider = DummyProvider()
    provider.exception_to_raise = AIProviderTimeoutError()
    bot = Chatbot(provider=provider)
    result = bot.process_message("Test")
    assert result == "The AI service took too long to respond. Please try again later."


def test_chatbot_rate_limit_error_message():
    """Test friendly message on HTTP 429 rate limit."""
    provider = DummyProvider()
    provider.exception_to_raise = AIProviderRateLimitError()
    bot = Chatbot(provider=provider)
    result = bot.process_message("Test")
    assert result == "API rate limit reached. Please wait before trying again."


def test_chatbot_empty_response_error_message():
    """Test friendly message when provider returns empty response."""
    provider = DummyProvider()
    provider.exception_to_raise = AIProviderEmptyResponseError()
    bot = Chatbot(provider=provider)
    result = bot.process_message("Test")
    assert result == "The AI service returned an empty response."


def test_chatbot_unexpected_error_message():
    """Test friendly message when provider raises general error."""
    provider = DummyProvider()
    provider.exception_to_raise = RuntimeError("Unexpected internal crash")
    bot = Chatbot(provider=provider)
    result = bot.process_message("Test")
    assert result == "Something went wrong while processing your request."


def test_select_provider_option_1():
    """Test selecting Pollinations AI returns a configured Chatbot."""
    inputs = ["1"]
    outputs = []
    bot = select_provider(
        input_func=lambda _: inputs.pop(0),
        print_func=outputs.append,
    )
    assert bot is not None
    assert any("Pollinations AI" in msg for msg in outputs)


def test_select_provider_option_0_exits():
    """Test selecting Exit [0] returns None."""
    inputs = ["0"]
    outputs = []
    bot = select_provider(
        input_func=lambda _: inputs.pop(0),
        print_func=outputs.append,
    )
    assert bot is None
    assert any("Goodbye" in msg for msg in outputs)


def test_select_provider_invalid_then_valid():
    """Test invalid input displays error and prompts again."""
    inputs = ["99", "1"]
    outputs = []
    bot = select_provider(
        input_func=lambda _: inputs.pop(0),
        print_func=outputs.append,
    )
    assert bot is not None
    assert any("Invalid choice" in msg for msg in outputs)


def test_chat_loop_interaction_and_exit():
    """Test chat loop processes input and exits on /exit."""
    provider = DummyProvider("I am Miomichat!")
    bot = Chatbot(provider=provider)
    inputs = ["Hello", "/exit"]
    outputs = []

    chat_loop(
        chatbot=bot,
        input_func=lambda _: inputs.pop(0),
        print_func=outputs.append,
    )

    combined = " ".join(outputs)
    assert "Miomichat: I am Miomichat!" in combined
    assert "Thank you for chatting with me. Goodbye!" in combined


def test_chat_loop_keyboard_interrupt():
    """Test chat loop exits cleanly on KeyboardInterrupt."""
    provider = DummyProvider("Resp")
    bot = Chatbot(provider=provider)

    def interrupting_input(_):
        raise KeyboardInterrupt()

    outputs = []
    chat_loop(
        chatbot=bot,
        input_func=interrupting_input,
        print_func=outputs.append,
    )
    assert any("Goodbye" in msg for msg in outputs)
