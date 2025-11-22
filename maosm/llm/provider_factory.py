"""
Factory for creating LLM providers.
"""
from maosm.llm.base_provider import LLMProvider
from maosm.llm.google_provider import GoogleProvider
from maosm.llm.openai_compatible_provider import OpenAICompatibleProvider


def create_provider(provider_type: str, **config) -> LLMProvider:
    """
    Create an LLM provider based on the type.
    
    Args:
        provider_type: Type of provider ("lm_studio", "ollama", "mistral", "anthropic", "google")
        **config: Provider-specific configuration
        
    Returns:
        LLMProvider instance
        
    Raises:
        ValueError: If provider_type is unknown
    """
    if provider_type == "lm_studio":
        base_url = config.get("base_url", "http://localhost:1234/v1")
        default_model = config.get("default_model")
        timeout = config.get("timeout", 120.0)
        return OpenAICompatibleProvider(base_url=base_url, default_model=default_model, api_key="not-needed", timeout=timeout)

    elif provider_type == "ollama":
        base_url = config.get("base_url", "http://localhost:11434/v1")
        default_model = config.get("default_model")
        timeout = config.get("timeout", 120.0)
        return OpenAICompatibleProvider(base_url=base_url, default_model=default_model, api_key="not-needed", timeout=timeout)

    elif provider_type == "mistral":
        base_url = config.get("base_url")
        api_key = config.get("api_key")
        default_model = config.get("default_model")
        return OpenAICompatibleProvider(base_url=base_url, api_key=api_key, default_model=default_model)

    elif provider_type == "anthropic":
        # Future: Implement AnthropicProvider
        raise NotImplementedError("Anthropic provider not yet implemented. Coming soon!")

    elif provider_type == "google":
        api_key = config.get("api_key")
        default_model = config.get("default_model")
        return GoogleProvider(api_key=api_key, default_model=default_model)

    else:
        raise ValueError(
            f"Unknown provider type: {provider_type}. "
            f"Supported: lm_studio, ollama, mistral, google, anthropic (soon)"
        )
