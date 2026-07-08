from __future__ import annotations

from dataclasses import dataclass

from openai import OpenAI

from .settings import LlmSettings


@dataclass(frozen=True)
class LlmClient:
    settings: LlmSettings

    def _client(self) -> OpenAI:
        kwargs = {}
        if self.settings.base_url.strip():
            kwargs["base_url"] = self.settings.base_url.strip()
        return OpenAI(api_key=self.settings.api_key, **kwargs)

    def test(self) -> str:
        """
        Lightweight sanity check call.
        """
        c = self._client()
        resp = c.chat.completions.create(
            model=self.settings.model,
            messages=[{"role": "user", "content": "Say 'OK'."}],
            max_tokens=10,
        )
        return resp.choices[0].message.content or ""

