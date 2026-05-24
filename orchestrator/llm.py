import os
import httpx
import json
from typing import Optional
from .models import AgentConfig


class LLMGateway:
    """OpenAI-compatible LLM gateway supporting MiMo, Claude, DeepSeek."""

    PROVIDERS = {
        "mimo": {
            "base_url": "https://api.xiaomimimo.com/v1",
            "env_key": "MIMO_API_KEY",
        },
        "deepseek": {
            "base_url": "https://api.deepseek.com/v1",
            "env_key": "DEEPSEEK_API_KEY",
        },
    }

    def __init__(self, provider: str = "mimo"):
        cfg = self.PROVIDERS.get(provider, self.PROVIDERS["mimo"])
        self.base_url = cfg["base_url"]
        self.api_key = os.getenv(cfg["env_key"], "demo-key")
        self.client = httpx.AsyncClient(timeout=120.0)

    async def complete(
        self,
        prompt: str,
        system: str = "",
        config: Optional[AgentConfig] = None,
    ) -> tuple[str, int]:
        """Send completion request, return (response_text, tokens_used)."""
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})

        payload = {
            "model": config.model if config else "mimo-v2.5-pro",
            "messages": messages,
            "temperature": config.temperature if config else 0.3,
            "max_tokens": config.max_tokens if config else 4096,
        }

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        resp = await self.client.post(
            f"{self.base_url}/chat/completions",
            json=payload,
            headers=headers,
        )
        resp.raise_for_status()
        data = resp.json()

        text = data["choices"][0]["message"]["content"]
        tokens = data.get("usage", {}).get("total_tokens", 0)
        return text, tokens

    async def close(self):
        await self.client.aclose()
