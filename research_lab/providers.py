"""Optional synthesis providers; deterministic local operation is the default."""

import os
from typing import Protocol


class TextProvider(Protocol):
    provider_name: str

    def generate(self, prompt: str) -> str:
        """Generate text from a bounded, evidence-grounded prompt."""


class LocalTextProvider:
    """No-network provider used for reproducible and cost-free operation."""

    provider_name = "local"

    def generate(self, prompt: str) -> str:
        return ""


class OpenAITextProvider:
    """Optional OpenAI or OpenAI-compatible chat completion provider."""

    provider_name = "openai"

    def __init__(self) -> None:
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise RuntimeError("OPENAI_API_KEY is required when AI_PROVIDER=openai.")
        try:
            from openai import OpenAI
        except ImportError as exc:
            raise RuntimeError(
                "Install the optional model dependency with: pip install -e '.[llm]'"
            ) from exc
        base_url = os.getenv("OPENAI_BASE_URL") or None
        self.client = OpenAI(api_key=api_key, base_url=base_url)
        self.model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

    def generate(self, prompt: str) -> str:
        response = self.client.chat.completions.create(
            model=self.model,
            temperature=0.1,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a cautious research synthesis assistant. Use only the supplied "
                        "source excerpts. Do not invent sources, facts, statistics or citations. "
                        "Attach a supplied [S#] marker to every source-dependent statement. "
                        "Distinguish evidence from interpretation and state uncertainty."
                    ),
                },
                {"role": "user", "content": prompt},
            ],
        )
        return response.choices[0].message.content or ""


def get_text_provider() -> TextProvider:
    """Construct the configured provider, defaulting to the local provider."""
    provider = os.getenv("AI_PROVIDER", "local").strip().lower()
    if provider == "openai":
        return OpenAITextProvider()
    if provider != "local":
        raise ValueError("AI_PROVIDER must be either 'local' or 'openai'.")
    return LocalTextProvider()
