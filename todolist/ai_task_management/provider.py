import os
from dataclasses import dataclass
from typing import Any

import requests


GROQ_CHAT_COMPLETIONS_URL = "https://api.groq.com/openai/v1/chat/completions"
DEFAULT_GROQ_MODEL = "llama-3.3-70b-versatile"


@dataclass(frozen=True)
class AIResponse:
    text: str


class GroqModel:
    def __init__(self, model_name: str | None = None) -> None:
        self.model_name = (
            model_name or os.environ.get("GROQ_MODEL", DEFAULT_GROQ_MODEL)
        ).strip() or DEFAULT_GROQ_MODEL

    def generate_content(
        self,
        prompt: str,
        generation_config: dict[str, Any] | None = None,
    ) -> AIResponse:
        api_key = os.environ.get("GROQ_API_KEY", "").strip()
        if not api_key:
            raise RuntimeError("GROQ_API_KEY is not configured")
        if not isinstance(prompt, str) or not prompt.strip():
            raise ValueError("AI prompt must be a non-empty string")

        payload: dict[str, Any] = {
            "model": self.model_name,
            "messages": [{"role": "user", "content": prompt}],
        }
        if generation_config:
            if "temperature" in generation_config:
                payload["temperature"] = generation_config["temperature"]
            max_tokens = generation_config.get(
                "max_output_tokens", generation_config.get("max_tokens")
            )
            if max_tokens is not None:
                payload["max_tokens"] = max_tokens

        response = requests.post(
            GROQ_CHAT_COMPLETIONS_URL,
            headers={"Authorization": f"Bearer {api_key}"},
            json=payload,
            timeout=60,
        )
        response.raise_for_status()

        try:
            content = response.json()["choices"][0]["message"]["content"]
        except (IndexError, KeyError, TypeError, ValueError) as exc:
            raise RuntimeError("Groq returned an invalid chat completion") from exc

        if not isinstance(content, str) or not content.strip():
            raise RuntimeError("Groq returned an empty chat completion")

        return AIResponse(text=content)
