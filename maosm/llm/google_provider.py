"""
LLM Provider for Google's Gemini models.
"""
import google.generativeai as genai
from typing import Any, Dict, List, Optional

from maosm.llm.base_provider import LLMProvider


class GoogleProvider(LLMProvider):
    """
    LLMProvider implementation for Google's Gemini models via the google-generativeai library.
    """
    def __init__(self, api_key: str, default_model: Optional[str] = None):
        if not api_key:
            raise ValueError("Google API key is required.")
        genai.configure(api_key=api_key)
        self.default_model = default_model or "gemini-pro"
        print(f"Initialized GoogleProvider with model: {self.default_model}")

    async def chat_completion(
        self,
        messages: List[Dict[str, str]],
        model: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 2000, # Note: Gemini uses 'max_output_tokens'
        response_format: Optional[Dict[str, str]] = None, # Note: Gemini has specific JSON handling
        tools: Optional[List[Dict]] = None
    ) -> Dict[str, Any]:
        """
        Generate a chat completion using the Gemini API.
        """
        model_name = model or self.default_model
        model_instance = genai.GenerativeModel(model_name)

        # Gemini API has a slightly different format.
        # We'll do a basic conversion of the messages.
        # A more robust solution would handle role switching, system prompts, etc.
        contents = [
            {"role": msg["role"] if msg["role"] != "system" else "user", "parts": [msg["content"]]}
            for msg in messages
        ]

        generation_config = genai.types.GenerationConfig(
            temperature=temperature,
            max_output_tokens=max_tokens,
        )

        try:
            response = await model_instance.generate_content_async(
                contents,
                generation_config=generation_config
            )

            # Adapt the response to the standard format used by the agents.
            # This is crucial for compatibility.
            response_text = response.text
            standardized_response = {
                "choices": [
                    {
                        "message": {
                            "content": response_text
                        }
                    }
                ]
            }
            return standardized_response
        except Exception as e:
            print(f"Error calling Gemini API: {e}")
            # Return an error structure consistent with the OpenAI-compatible one
            return {
                "choices": [
                    {
                        "message": {
                            "content": f'{{"action": "error", "reason": "Gemini API call failed: {e}"}}'
                        }
                    }
                ]
            }

    def supports_tools(self) -> bool:
        """
        Gemini has tool support, but we are not implementing the adapter for it here.
        """
        return False
