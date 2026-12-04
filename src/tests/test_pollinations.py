"""Unit tests for Pollinations AI provider integration."""

from unittest.mock import MagicMock
import pytest
import requests

from src.providers.pollinations import (
    PollinationsProvider,
    CooldownError,
    AIProviderConnectionError,
    AIProviderTimeoutError,
    AIProviderRateLimitError,
    AIProviderEmptyResponseError,
    AIProviderError,
)


@pytest.fixture
def mock_session():
    """Create a mocked requests session."""
    session = MagicMock(spec=requests.Session)
    return session


@pytest.fixture
def provider(mock_session):
    """Create a PollinationsProvider with mocked session."""
    return PollinationsProvider(session=mock_session, cooldown_seconds=45.0)


def test_api_request_construction_and_url_encoding(provider, mock_session):
    """Test that API endpoint and URL encoding are constructed properly."""
    mock_response = MagicMock()
    mock_response.ok = True
    mock_response.status_code = 200
    mock_response.text = "Mocked answer"
    mock_session.get.return_value = mock_response

    prompt = "What is 2 + 2 & why?"
    result = provider.query(prompt)

    assert result == "Mocked answer"
    mock_session.get.assert_called_once()
    args, kwargs = mock_session.get.call_args
    expected_url = "https://text.pollinations.ai/What%20is%202%20%2B%202%20%26%20why%3F"
    assert args[0] == expected_url
    assert kwargs["params"] == {"model": "openai"}
    assert "User-Agent" in kwargs["headers"]
    assert kwargs["timeout"] == 60.0


def test_successful_response_retrieval(provider, mock_session):
    """Test standard successful response retrieval."""
    mock_response = MagicMock()
    mock_response.ok = True
    mock_response.status_code = 200
    mock_response.text = "Python is a versatile programming language."
    mock_session.get.return_value = mock_response

    response = provider.query("What is Python?")
    assert response == "Python is a versatile programming language."


def test_empty_api_response(provider, mock_session):
    """Test error handling when API returns an empty response body."""
    mock_response = MagicMock()
    mock_response.ok = True
    mock_response.status_code = 200
    mock_response.text = "   "
    mock_session.get.return_value = mock_response

    with pytest.raises(AIProviderEmptyResponseError):
        provider.query("Hello")


def test_connection_error_handling(provider, mock_session):
    """Test handling of network connection failure."""
    mock_session.get.side_effect = requests.exceptions.ConnectionError("Connection refused")

    with pytest.raises(AIProviderConnectionError):
        provider.query("Hello")


def test_timeout_handling(provider, mock_session):
    """Test handling of request timeout."""
    mock_session.get.side_effect = requests.exceptions.Timeout("Request timed out")

    with pytest.raises(AIProviderTimeoutError):
        provider.query("Hello")


def test_http_429_rate_limit(provider, mock_session):
    """Test HTTP 429 rate limit response with Retry-After header."""
    mock_response = MagicMock()
    mock_response.status_code = 429
    mock_response.ok = False
    mock_response.headers = {"Retry-After": "30"}
    mock_session.get.return_value = mock_response

    with pytest.raises(AIProviderRateLimitError) as exc_info:
        provider.query("Hello")

    assert exc_info.value.retry_after == 30.0
    assert provider.get_remaining_cooldown() > 0


def test_budget_exhaustion_message_triggers_rate_limit(provider, mock_session):
    """Test that upstream budget exhaustion message is caught as rate limit."""
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.ok = True
    mock_response.text = "The API key used for this request has reached its budget."
    mock_session.get.return_value = mock_response

    with pytest.raises(AIProviderRateLimitError):
        provider.query("Hello")


def test_http_500_error_handling(provider, mock_session):
    """Test handling of 500 server error."""
    mock_response = MagicMock()
    mock_response.status_code = 500
    mock_response.ok = False
    mock_session.get.return_value = mock_response

    with pytest.raises(AIProviderError):
        provider.query("Hello")


def test_cooldown_logic(provider, mock_session, monkeypatch):
    """Test local 45-second cooldown enforcement."""
    mock_response = MagicMock()
    mock_response.ok = True
    mock_response.status_code = 200
    mock_response.text = "First response"
    mock_session.get.return_value = mock_response

    current_time = 1000.0

    def mock_time():
        return current_time

    monkeypatch.setattr("time.time", mock_time)

    # First request should succeed
    res1 = provider.query("First query")
    assert res1 == "First response"

    # Advance time by 10 seconds (cooldown should still have 35s remaining)
    current_time = 1010.0
    remaining = provider.get_remaining_cooldown()
    assert remaining == pytest.approx(35.0)

    # Second request immediately should raise CooldownError
    with pytest.raises(CooldownError) as exc_info:
        provider.query("Second query")
    assert exc_info.value.remaining_seconds == pytest.approx(35.0)

    # Advance time past 45 seconds (46 seconds elapsed)
    current_time = 1046.0
    assert provider.get_remaining_cooldown() == 0.0

    mock_response.text = "Second response"
    res2 = provider.query("Second query")
    assert res2 == "Second response"


def test_failed_request_does_not_trigger_cooldown(provider, mock_session):
    """Test that failed requests do not lock the user into a cooldown."""
    mock_session.get.side_effect = requests.exceptions.ConnectionError()

    with pytest.raises(AIProviderConnectionError):
        provider.query("Hello")

    assert provider.get_remaining_cooldown() == 0.0
