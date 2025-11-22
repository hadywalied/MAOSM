"""
Base class for LLM providers.
All providers must implement this interface.
"""
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional


class LLMProvider(ABC):
    """
    Abstract base class for all LLM providers.
    Ensures consistent interface across different providers (LM Studio, Anthropic, Google, etc.)
    """

    @abstractmethod
    async def chat_completion(
        self,
        messages: List[Dict[str, str]],
        model: str,
        temperature: float = 0.7,
        max_tokens: int = 2000,
        response_format: Optional[Dict[str, str]] = None,
        tools: Optional[List[Dict]] = None
    ) -> Dict[str, Any]:
        """
        Generate a chat completion.
        
        Args:
            messages: List of message dicts with 'role' and 'content'
            model: Model identifier
            temperature: Sampling temperature (0-1)
            max_tokens: Maximum tokens to generate
            response_format: Format specification (e.g., {"type": "json_object"})
            tools: Tool definitions for function calling (provider-specific)
            
        Returns:
            Dict with response data (provider-specific format)
        """
        pass

    @abstractmethod
    def supports_tools(self) -> bool:
        """
        Whether this provider supports native tool/function calling.
        
        Returns:
            True if provider supports tools, False otherwise
        """
        pass

    def get_provider_name(self) -> str:
        """
        Get the name of this provider.
        
        Returns:
            Provider name (e.g., "lm_studio", "anthropic", "google")
        """
        return self.__class__.__name__.replace("Provider", "").lower()
