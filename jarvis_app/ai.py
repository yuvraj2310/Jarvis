from __future__ import annotations

import json
import os
import urllib.request


class AIResponder:
    def __init__(self) -> None:
        self.api_key = os.getenv("OPENAI_API_KEY", "").strip()
        self.model = os.getenv("OPENAI_MODEL", "gpt-4.1-mini").strip()
        self.base_url = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1/responses").strip()

    @property
    def enabled(self) -> bool:
        return bool(self.api_key)

    def answer(self, prompt: str, context: dict[str, str] | None = None) -> str:
        prompt = prompt.strip()
        if not prompt:
            return "Please tell me what you want to ask."
        if self.enabled:
            remote = self._remote_answer(prompt, context or {})
            if remote:
                return remote
        return self._local_fallback(prompt, context or {})

    def _remote_answer(self, prompt: str, context: dict[str, str]) -> str | None:
        system_bits = [
            "You are Jarvis, a concise desktop assistant.",
            "Answer clearly and briefly.",
        ]
        if context.get("user_name"):
            system_bits.append(f"The user's name is {context['user_name']}.")
        body = {
            "model": self.model,
            "input": [
                {"role": "system", "content": [{"type": "input_text", "text": " ".join(system_bits)}]},
                {"role": "user", "content": [{"type": "input_text", "text": prompt}]},
            ],
        }
        request = urllib.request.Request(
            self.base_url,
            data=json.dumps(body).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=20) as response:
                payload = json.loads(response.read().decode("utf-8"))
        except Exception:
            return None

        output = payload.get("output", [])
        parts: list[str] = []
        for item in output:
            for content in item.get("content", []):
                text = content.get("text")
                if text:
                    parts.append(text)
        if parts:
            return "\n".join(parts).strip()
        return payload.get("output_text")

    def _local_fallback(self, prompt: str, context: dict[str, str]) -> str:
        lower = prompt.lower()
        if lower.startswith("summarize "):
            text = prompt[10:].strip()
            if not text:
                return "Please give me some text to summarize."
            sentences = [part.strip() for part in text.replace("!", ".").replace("?", ".").split(".") if part.strip()]
            if len(sentences) <= 2:
                return text
            return f"Summary: {sentences[0]}. {sentences[1]}."
        if "who am i" in lower and context.get("user_name"):
            return f"You told me your name is {context['user_name']}."
        if "favorite browser" in lower and context.get("favorite_browser"):
            return f"Your favorite browser is {context['favorite_browser']}."
        return (
            "I can help with search, notes, reminders, app control, and quick desktop actions. "
            "If you add an OpenAI API key in OPENAI_API_KEY, I can also answer broader AI questions."
        )
