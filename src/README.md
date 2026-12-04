# Miomichat — Lightweight CLI AI Chatbot

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python: 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)](https://www.python.org/)
[![Platform: Windows](https://img.shields.io/badge/platform-Windows%2010%20%7C%2011-lightgrey.svg)](https://www.microsoft.com/)

**Miomichat** is a lightweight, non-persistent command-line interface (CLI) chatbot application designed to run natively in Windows Command Prompt (`CMD`) and PowerShell. It connects to the publicly accessible Pollinations AI text generation service, requiring zero configuration, API keys, subscriptions, or account registrations.

Every AI response is formatted and presented as **exactly one continuous line of text** in your terminal, providing clean, readable, and predictable terminal output.

---

## Table of Contents

- [Features](#features)
- [Architecture Overview](#architecture-overview)
- [Technology Stack](#technology-stack)
- [Project Structure](#project-structure)
- [Prerequisites](#prerequisites)
- [Python Installation Instructions](#python-installation-instructions)
- [How to Run the Python Application](#how-to-run-the-python-application)
- [How to Compile the Standalone Executable](#how-to-compile-the-standalone-executable)
- [How to Execute the Standalone EXE](#how-to-execute-the-standalone-exe)
- [API Endpoint & Integration Details](#api-endpoint--integration-details)
- [Rate Limit Safeguard & Cooldown Explanation](#rate-limit-safeguard--cooldown-explanation)
- [Testing & Quality Assurance](#testing--quality-assurance)
- [Known Limitations](#known-limitations)
- [Troubleshooting](#troubleshooting)
- [Future Development Roadmap](#future-development-roadmap)
- [License](#license)

---

## Features

- **Standalone Windows Executable**: Bundled with PyInstaller as `dist/miomichat.exe`. Runs directly without requiring Python or external dependencies to be installed on the host machine.
- **Zero Configuration**: No API keys, sign-ups, or environment variables needed.
- **Strict One-Line Responses**: Collapses multiline outputs, line breaks, carriage returns, tabs, and non-printable control characters into a single space-separated line, while preserving readable punctuation and Unicode characters (including emojis).
- **Non-Persistent Architecture**: Stateless by design. Each request is evaluated independently with no chat history, disk persistence, or context overhead.
- **Local Cooldown Safeguard**: Implements an automatic 45-second request cooldown mechanism to protect public API resources and avoid HTTP 429 rate limits.
- **Friendly CLI Error Handling**: Catches network timeouts, connection drops, and HTTP status codes, presenting clear human-readable notices rather than raw Python stack traces.
- **Extensible Architecture**: Modular provider design with an abstract base class (`BaseProvider`), making it straightforward to add other AI engines in future iterations.

---

## Architecture Overview

```
+-------------------------------------------------------------+
|                      User Terminal                          |
|             (Windows CMD / PowerShell / Console)            |
+------------------------------+------------------------------+
                               | User Input / CLI Prompts
                               v
+-------------------------------------------------------------+
|                       src/main.py                           |
|        - CLI Startup Greeting & Provider Selection          |
|        - Continuous Interactive Chat Loop                   |
|        - Graceful Exit Handler (/exit, Ctrl+C)              |
+------------------------------+------------------------------+
                               | Cleaned Text Prompt
                               v
+-------------------------------------------------------------+
|                      src/chatbot.py                         |
|        - Coordinator & Error Boundary                       |
|        - Maps Exceptions to Friendly User Messages          |
+---------------+-----------------------------+---------------+
                | Query String                | Raw Response Text
                v                             v
+------------------------------+  +---------------------------+
| src/providers/pollinations.py|  | src/utils/formatter.py   |
| - URL Encoding               |  | - Strips \r and \n        |
| - 45s Cooldown Safeguard     |  | - Strips Control Chars    |
| - HTTP Requests (Timeout/Err)|  | - Collapses Whitespace    |
| - Retry-After Parsing        |  | - Exactly ONE Line Output |
+---------------+--------------+  +---------------------------+
                | HTTP GET
                v
+-------------------------------------------------------------+
|              Public Pollinations AI Service                 |
|               https://text.pollinations.ai/                 |
+-------------------------------------------------------------+
```

---

## Technology Stack

| Component | Technology | Description |
|---|---|---|
| Programming Language | Python 3.11+ | Modern, typed Python runtime |
| Application Type | Command Line Interface | Interactive terminal application |
| AI Backend | Pollinations AI | Public text generation API |
| HTTP Client | Python `requests` | Robust synchronous HTTP client |
| Compiler | PyInstaller | Compiles Python script into single `.exe` |
| Target OS | Windows 10 / Windows 11 | Windows Console / PowerShell |
| Version Control | Git | Clean git commit history & tagging |

---

## Project Structure

```
miomni-project/
|-- src/
|   |-- __init__.py               # Package metadata
|   |-- main.py                  # CLI startup, menu, and interactive chat loop
|   |-- chatbot.py               # Chat coordinator and exception boundary
|   |-- providers/
|   |   |-- __init__.py           # Provider exports
|   |   |-- pollinations.py       # Pollinations AI HTTP client & cooldown logic
|   |-- utils/
|       |-- __init__.py           # Utility exports
|       |-- formatter.py          # Strict single-line text sanitizer
|
|-- tests/
|   |-- test_chatbot.py          # Unit tests for CLI interaction & error handling
|   |-- test_formatter.py        # Unit tests for whitespace, unicode & control char handling
|   |-- test_pollinations.py     # Unit tests for request building, errors & cooldown
|
|-- dist/
|   |-- miomichat.exe            # Standalone compiled Windows executable
|
|-- requirements.txt             # Python runtime and development dependencies
|-- miomichat.spec               # PyInstaller standalone build specification
|-- build.bat                    # Windows batch script to install deps and compile EXE
|-- run.bat                      # Windows batch script to launch EXE or source
|-- .gitignore                   # Excludes build caches and temporary files
|-- LICENSE                      # MIT Open Source License
|-- README.md                    # Project documentation
```

---

## Prerequisites

To run the standalone executable:
- Windows 10 or Windows 11 (64-bit AMD64 architecture).
- An active internet connection.
- No Python installation is required.

To develop or build from source:
- Python 3.11 or newer.
- `pip` package manager.
- Git.

---

## Python Installation Instructions

If you wish to run from source code or recompile the binary:

1. Download the Python installer for Windows from [python.org](https://www.python.org/downloads/).
2. Run the installer and check the box **"Add Python to PATH"**.
3. Verify your installation in Command Prompt:
   ```cmd
   python --version
   pip --version
   ```

---

## How to Run the Python Application

1. Open Windows Command Prompt (`CMD`) or PowerShell.
2. Clone or navigate to the repository directory:
   ```cmd
   cd path\to\miomni-project
   ```
3. Install required dependencies:
   ```cmd
   pip install -r requirements.txt
   ```
4. Run the chatbot:
   ```cmd
   python src/main.py
   ```
   Or use the convenience batch script:
   ```cmd
   run.bat
   ```

---

## How to Compile the Standalone Executable

You can compile `miomichat.exe` using the automated build script:

```cmd
build.bat
```

The script will:
1. Verify Python is installed and accessible.
2. Install dependencies from `requirements.txt`.
3. Install PyInstaller if not present.
4. Execute:
   ```cmd
   pyinstaller --onefile --console --name miomichat src/main.py
   ```
5. Verify the generated executable at `dist\miomichat.exe`.

---

## How to Execute the Standalone EXE

Run the executable directly from Command Prompt:

```cmd
dist\miomichat.exe
```

### Example CMD Session

```
--------------------------------------------------
Hi, I'm Miomichat, please choose any ai model provider and chat with me!

Available AI Providers:
[1] Pollinations AI (Public API - Demo)

[0] Exit

Choose your AI provider: 1

Miomichat connected to Pollinations AI.
Type your message and press ENTER to chat.
Type /exit to quit.

You are now chatting with Miomichat!

You: Hello

Miomichat: Hey there! How can I assist you today?

You: What is Python?

Miomichat: Python is an interpreted, high-level, general-purpose programming language known for readability.

You: /exit

Miomichat: Thank you for chatting with me. Goodbye!
```

---

## API Endpoint & Integration Details

- **Base Endpoint**: `https://text.pollinations.ai/`
- **Method**: HTTP `GET`
- **Query Format**: `https://text.pollinations.ai/{encoded_prompt}`
- **Encoding**: Standard RFC 3986 percent-encoding via Python's `urllib.parse.quote(prompt, safe="")`.
- **Headers**: Includes custom `User-Agent: Miomichat/1.0` and `Accept: text/plain, */*`.
- **Response Format**: Raw plain text.

---

## Rate Limit Safeguard & Cooldown Explanation

Because Pollinations AI is a shared public resource without authentication:
- **POC Safeguard**: A local cooldown timer of **45 seconds** is enforced between successful user requests.
- If a user sends another prompt before 45 seconds have passed, Miomichat blocks the request and calculates the remaining wait time:
  ```
  Miomichat: Please wait 32 seconds before sending your next message.
  ```
- **API `Retry-After` Header**: If the upstream service returns HTTP `429 Too Many Requests` with a `Retry-After` header, Miomichat respects that header and sets the cooldown accordingly.
- **Failed Requests**: Network timeouts and connection drops do not activate or extend the cooldown.
- *Note: This cooldown is an application safeguard for this Proof of Concept; upstream limits may vary based on server capacity.*

---

## Testing & Quality Assurance

Automated unit tests use mocked HTTP interactions to avoid consuming public API quota during test runs.

Run the test suite with `pytest`:

```bash
pytest -v
```

### Test Coverage Summary:
- **CLI Startup & Provider Selection**: Verifies options `[1]`, `[0]`, and invalid inputs.
- **Request Construction & URL Encoding**: Validates special characters, punctuation, and Unicode encoding.
- **Single-Line Formatter**: Tests stripping of newlines (`\n`, `\r`), collapsing whitespace, removing control characters, and preserving punctuation/emojis.
- **Error Handling**: Validates mock responses for HTTP 429, timeouts, network disconnections, server 500s, and empty responses.
- **Cooldown Logic**: Simulates timestamps to ensure cooldowns are enforced for 45s and released accurately.
- **Graceful Termination**: Verifies exit on `/exit`, `EOFError`, and `KeyboardInterrupt`.

---

## Known Limitations

- **Stateless**: Miomichat does not maintain multi-turn chat history. Each question is treated as an independent prompt.
- **Public API Dependency**: Response latency depends on public Pollinations AI server availability.
- **Single Provider (POC)**: While the architecture supports multiple providers, only Pollinations AI is implemented in this version.

---

## Troubleshooting

| Problem | Cause | Resolution |
|---|---|---|
| `Unable to connect to the AI service` | Network or DNS issue | Check your internet connectivity or firewall rules blocking outbound HTTPS. |
| `The AI service took too long to respond` | Upstream latency or outage | The service timed out (>60s). Wait a few moments and retry. |
| `Please wait X seconds before sending your next message` | Local cooldown safeguard active | Wait for the remaining seconds indicated before submitting another prompt. |
| `API rate limit reached` | Upstream service rate limit | Upstream provider has throttled requests. Wait 60 seconds before trying again. |

---

## Future Development Roadmap

- [ ] Add optional local conversation history with `/clear` command.
- [ ] Add pluggable providers (e.g. OpenAI, Anthropic, Ollama, Groq).
- [ ] Add streaming response output toggle.
- [ ] Add configurable cooldown timer via command-line arguments.

---

## License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.
