import os

import httpx


OLLAMA_BASE_URL = os.getenv(
    "OLLAMA_BASE_URL",
    "http://localhost:11434"
)

OLLAMA_MODEL = os.getenv(
    "OLLAMA_MODEL",
    "qwen2.5:1.5b"
)

OLLAMA_TIMEOUT = 120.0


class OllamaError(Exception):
    """Base exception for Ollama client errors."""


class OllamaConnectionError(OllamaError):
    """Raised when Ollama cannot be reached."""


class OllamaResponseError(OllamaError):
    """Raised when Ollama returns an invalid response."""


def generate_response(
    prompt: str,
    system_prompt: str = "You are an expert banking software testing assistant."
) -> str:
    """
    Send a prompt to the local Ollama model and return its response.
    """

    if not prompt or not prompt.strip():
        raise ValueError("Prompt cannot be empty")

    payload = {
        "model": OLLAMA_MODEL,
        "messages": [
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        "stream": False
    }

    try:
        response = httpx.post(
            f"{OLLAMA_BASE_URL}/api/chat",
            json=payload,
            timeout=OLLAMA_TIMEOUT
        )

        response.raise_for_status()

    except httpx.RequestError as exc:
        raise OllamaConnectionError(
            f"Unable to connect to Ollama: {exc}"
        ) from exc

    except httpx.HTTPStatusError as exc:
        raise OllamaResponseError(
            f"Ollama returned HTTP {exc.response.status_code}"
        ) from exc

    try:
        result = response.json()
        content = result["message"]["content"]

    except (ValueError, KeyError, TypeError) as exc:
        raise OllamaResponseError(
            "Invalid response received from Ollama"
        ) from exc

    if not isinstance(content, str) or not content.strip():
        raise OllamaResponseError(
            "Ollama returned empty content"
        )

    return content.strip()