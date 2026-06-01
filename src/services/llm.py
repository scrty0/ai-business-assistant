from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
import httpx
from src.core.config import settings

class BaseLLM(ABC):
    @abstractmethod
    async def generate(self, prompt: str, system_prompt: str = "") -> str:
        pass

class OpenRouterLLM(BaseLLM):
    def __init__(self, api_key: str, model: str):
        self.api_key = api_key
        self.model = model
        self.url = "https://openrouter.ai/api/v1/chat/completions"

    async def generate(self, prompt: str, system_prompt: str = "") -> str:
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        data = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt}
            ]
        }
        async with httpx.AsyncClient() as client:
            response = await client.post(self.url, headers=headers, json=data)
            response.raise_for_status()
            result = response.json()
            return result["choices"][0]["message"]["content"]

class MockLLM(BaseLLM):
    async def generate(self, prompt: str, system_prompt: str = "") -> str:
        return f"[MOCK ANSWER] This is a simulated response to your query: {prompt[:50]}..."

def get_llm() -> BaseLLM:
    if settings.USE_MOCK_LLM:
        return MockLLM()
    return OpenRouterLLM(settings.OPENROUTER_API_KEY, settings.LLM_MODEL)
