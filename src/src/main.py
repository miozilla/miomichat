"""Miomichat CLI entry point."""

import sys
from typing import Callable, Optional

from src.chatbot import Chatbot
from src.providers.pollinations import PollinationsProvider

GREETING_BANNER = """--------------------------------------------------
Hi, I'm Miomichat, please choose any ai model provider and chat with me!

Available AI Providers:
[1] Pollinations AI (Public API - Demo)

[0] Exit

Choose your AI provider:
--------------------------------------------------"""

CONNECTED_MESSAGE = """Miomichat connected to Pollinations AI.
Type your message and press ENTER to chat.
Type /exit to quit.

You are now chatting with Miomichat!"""

GOODBYE_MESSAGE = "Miomichat: Thank you for chatting with me. Goodbye!"


def select_provider(
    input_func: Callable[[str], str] = input,
    print_func: Callable[..., None] = print,
) -> Optional[Chatbot]:
    """Display provider menu and return configured Chatbot or None on exit.

    Args:
        input_func: Input source function (defaults to built-in input).
        print_func: Output destination function (defaults to built-in print).

    Returns:
        Configured Chatbot instance, or None if user chose to exit.
    """
    print_func(GREETING_BANNER)

    while True:
        try:
            choice = input_func("Choose your AI provider: ").strip()
        except (KeyboardInterrupt, EOFError):
            print_func("\n" + GOODBYE_MESSAGE)
            return None

        if choice == "1":
            print_func("\n" + CONNECTED_MESSAGE + "\n")
            provider = PollinationsProvider()
            return Chatbot(provider=provider)
        elif choice == "0":
            print_func("\n" + GOODBYE_MESSAGE)
            return None
        else:
            print_func("Invalid choice. Please enter [1] for Pollinations AI or [0] to exit.")


def chat_loop(
    chatbot: Chatbot,
    input_func: Callable[[str], str] = input,
    print_func: Callable[..., None] = print,
) -> None:
    """Run interactive continuous chat loop.

    Args:
        chatbot: Configured Chatbot instance.
        input_func: Input source function.
        print_func: Output destination function.
    """
    while True:
        try:
            user_input = input_func("You: ")
        except (KeyboardInterrupt, EOFError):
            print_func("\n" + GOODBYE_MESSAGE)
            break

        cleaned_input = user_input.strip()
        if not cleaned_input:
            continue

        if cleaned_input.lower() == "/exit":
            print_func(f"\n{GOODBYE_MESSAGE}")
            break

        response = chatbot.process_message(cleaned_input)
        print_func(f"\nMiomichat: {response}\n")


def main() -> int:
    """Application main entry point."""
    chatbot = select_provider()
    if chatbot is None:
        return 0

    chat_loop(chatbot)
    return 0


if __name__ == "__main__":
    sys.exit(main())
