"""Unit tests for response formatter."""

from src.utils.formatter import format_single_line


def test_format_single_line_basic() -> None:
    """Test single line output with simple string."""
    raw = "Hello World"
    result = format_single_line(raw)
    assert result == "Hello World"


def test_format_single_line_multiline_newlines() -> None:
    """Test that newlines are converted to spaces and collapsed."""
    raw = "Hello!\nHow are you?\nI am doing great!"
    result = format_single_line(raw)
    assert result == "Hello! How are you? I am doing great!"
    assert "\n" not in result
    assert "\r" not in result


def test_format_single_line_carriage_returns() -> None:
    """Test carriage returns and windows newlines."""
    raw = "Line 1\r\nLine 2\r\nLine 3"
    result = format_single_line(raw)
    assert result == "Line 1 Line 2 Line 3"


def test_format_single_line_multiple_whitespaces_and_tabs() -> None:
    """Test collapsing of multiple spaces and tabs."""
    raw = "This   is    a   \t\t test   message.   "
    result = format_single_line(raw)
    assert result == "This is a test message."


def test_format_single_line_control_characters() -> None:
    """Test removal of unwanted control characters."""
    raw = "Hello\x00\x07World\x1b[31m!"
    result = format_single_line(raw)
    assert "\x00" not in result
    assert "\x07" not in result
    assert "\x1b" not in result
    assert result == "HelloWorld[31m!"


def test_format_single_line_unicode_and_punctuation() -> None:
    """Test that Unicode characters, emojis, and punctuation are preserved."""
    raw = "¡Hola! ¿Cómo estás? 🚀 Special symbols: &%$#@*~. 祝你好运！"
    result = format_single_line(raw)
    assert result == "¡Hola! ¿Cómo estás? 🚀 Special symbols: &%$#@*~. 祝你好运！"


def test_format_single_line_leading_trailing_spaces() -> None:
    """Test leading and trailing whitespace stripping."""
    raw = "   \n  Padded text with spaces  \t  \n"
    result = format_single_line(raw)
    assert result == "Padded text with spaces"


def test_format_single_line_empty_and_none() -> None:
    """Test handling of None and empty strings."""
    assert format_single_line(None) == ""
    assert format_single_line("") == ""
    assert format_single_line("    \n\t   ") == ""
