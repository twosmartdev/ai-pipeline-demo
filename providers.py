"""Stub providers implementing tiny interfaces. Swap for real API clients."""
from __future__ import annotations

import hashlib
import time

class ProviderError(RuntimeError):
    pass

class LLMProvider:
    def __init__(self, name: str = "stub-llm"):
        self.name = name

    def script(self, brief: str) -> dict:
        # Real impl: call OpenAI/Anthropic with a strict JSON schema.
        return {
            "title": f"Demo: {brief[:40]}",
            "scenes": [
                {"text": "Hook: one clear promise in the first line.",
                 "image_prompt": f"cinematic product shot, {brief[:40]}, soft light"},
                {"text": "Body: the key benefit, concrete and visual.",
                 "image_prompt": f"close-up detail shot, {brief[:40]}, shallow depth of field"},
                {"text": "CTA: what to do next.",
                 "image_prompt": f"clean end card with room for text, {brief[:40]}"},
            ],
        }

class ImageProvider:
    def __init__(self, name: str, fail_times: int = 0):
        self.name, self.fail_times = name, fail_times
        self.calls = 0

    def generate(self, prompt: str) -> str:
        self.calls += 1
        if self.calls <= self.fail_times:
            raise ProviderError(f"{self.name}: simulated 503")
        digest = hashlib.sha1(prompt.encode()).hexdigest()[:10]
        return f"s3://demo-bucket/img/{digest}.png"

class VoiceProvider:
    def __init__(self, name: str = "stub-tts"):
        self.name = name

    def speak(self, text: str) -> str:
        digest = hashlib.sha1(text.encode()).hexdigest()[:10]
        return f"s3://demo-bucket/voice/{digest}.mp3"
