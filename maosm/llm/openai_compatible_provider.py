"""
OpenAI-compatible LLM provider.
Works with LM Studio, Ollama, and any OpenAI-compatible API.
"""
from typing import Any, Dict, List, Optional

import httpx

from maosm.llm.base_provider import LLMProvider


class OpenAICompatibleProvider(LLMProvider):
    """
    Provider for OpenAI-compatible APIs (LM Studio, Ollama, etc.)
    """

    def __init__(self, base_url: str, api_key: Optional[str] = None, default_model: str = None, timeout: float = 120.0):
        """
        Initialize the provider.
        
        Args:
            base_url: Base URL of the API (e.g., "http://localhost:1234/v1")
            api_key: Optional API key (not needed for local LM Studio/Ollama)
            default_model: Default model to use if not specified
        """
        self.base_url = base_url.rstrip('/')
        self.api_key = api_key
        self.default_model = default_model
        self.timeout = timeout

    async def chat_completion(
        self,
        messages: List[Dict[str, str]],
        model: str = None,
        temperature: float = 0.7,
        max_tokens: int = 2000,
        response_format: Optional[Dict[str, str]] = None,
        tools: Optional[List[Dict]] = None
    ) -> Dict[str, Any]:
        """
        Generate a chat completion using OpenAI-compatible API.
        """
        # Use default model if not specified
        model = model or self.default_model
        if not model:
            raise ValueError("Model must be specified or default_model must be set")

        # Build request payload
        payload = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }

        if response_format:
            payload["response_format"] = response_format

        if tools:
            payload["tools"] = tools

        # Build headers
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"

        # Make request
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/chat/completions",
                json=payload,
                headers=headers,
                timeout=self.timeout
            )
            response.raise_for_status()
            return response.json()

    def supports_tools(self) -> bool:
        """
        OpenAI-compatible APIs generally support tool calling.
        """
        return True
