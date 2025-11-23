"""
Settings Router

API endpoints for managing application settings.
Allows users to configure LLM providers, API keys, and other settings via the dashboard.
"""

import os
from pathlib import Path
from typing import Dict, Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

router = APIRouter(
    prefix="/settings",
    tags=["Settings"],
)


class LLMSettings(BaseModel):
    """LLM configuration settings."""
    provider: str = Field(..., description="LLM provider (lm_studio, ollama, mistral, anthropic, google)")
    planner_model: str = Field(..., description="Model for planner agent")
    executor_model: str = Field(..., description="Model for executor agents")
    embedding_model: str = Field(..., description="Model for embeddings")
    lm_studio_url: Optional[str] = Field(None,description="LM Studio API URL")
    ollama_url: Optional[str] = Field(None, description="Ollama API URL")
    mistral_api_base_url: Optional[str] = Field(None, description="Mistral API base URL")


class APIKeys(BaseModel):
    """API key configuration."""
    anthropic_api_key: Optional[str] = Field(None, description="Anthropic API key")
    google_api_key: Optional[str] = Field(None, description="Google API key")
    mistral_api_key: Optional[str] = Field(None, description="Mistral API key")
    openai_api_key: Optional[str] = Field(None, description="OpenAI API key")


class CLIToolsSettings(BaseModel):
    """CLI tools configuration."""
    enable_codex_cli: bool = False
    enable_claude_code: bool = False
    enable_gemini_cli: bool = False


class AdvancedSettings(BaseModel):
    """Advanced configuration settings."""
    llm_timeout: float = Field(300.0, description="LLM timeout in seconds")
    cli_tool_timeout: int = Field(300, description="CLI tool timeout in seconds")
    default_working_directory: Optional[str] = Field(None, description="Default working directory for new plans")


class Settings(BaseModel):
    """Complete settings model."""
    llm: LLMSettings
    api_keys: APIKeys
    cli_tools: CLIToolsSettings
    advanced: AdvancedSettings


class SettingsResponse(BaseModel):
    """Settings response with masked sensitive data."""
    llm: LLMSettings
    api_keys: Dict[str, str]  # Masked keys
    cli_tools: CLIToolsSettings
    advanced: AdvancedSettings


def get_env_file_path() -> Path:
    """Get the path to the .env file."""
    return Path(".env").resolve()


def mask_api_key(key: Optional[str]) -> str:
    """Mask API key, showing only last 4 characters."""
    if not key or len(key) < 8:
        return "Not set"
    return f"***{key[-4:]}"


def read_env_file() -> Dict[str, str]:
    """Read .env file and return as dictionary."""
    env_path = get_env_file_path()
    if not env_path.exists():
        return {}
    
    env_vars = {}
    with open(env_path, 'r') as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                key, value = line.split('=', 1)
                env_vars[key.strip()] = value.strip()
    
    return env_vars


def write_env_file(env_vars: Dict[str, str]):
    """Write dictionary to .env file."""
    env_path = get_env_file_path()
    
    with open(env_path, 'w') as f:
        for key, value in env_vars.items():
            f.write(f"{key}={value}\n")


@router.get("/", response_model=SettingsResponse)
async def get_settings():
    """
    Get current settings from .env file.
    API keys are masked for security.
    """
    env_vars = read_env_file()
    
    # Parse LLM settings
    llm = LLMSettings(
        provider=env_vars.get("LLM_PROVIDER", "lm_studio"),
        planner_model=env_vars.get("PLANNER_MODEL", "mistralai/devstral-small-2507"),
        executor_model=env_vars.get("EXECUTOR_MODEL", "mistralai/devstral-small-2507"),
        embedding_model=env_vars.get("EMBEDDING_MODEL", "text-embedding-nomic-embed-text-v1.5"),
        lm_studio_url=env_vars.get("LM_STUDIO_URL", "http://localhost:1234/v1"),
        ollama_url=env_vars.get("OLLAMA_URL", "http://localhost:11434/v1"),
        mistral_api_base_url=env_vars.get("MISTRAL_API_BASE_URL", "https://api.mistral.ai/v1"),
    )
    
    # Mask API keys
    api_keys_masked = {
        "anthropic_api_key": mask_api_key(env_vars.get("ANTHROPIC_API_KEY")),
        "google_api_key": mask_api_key(env_vars.get("GOOGLE_API_KEY")),
        "mistral_api_key": mask_api_key(env_vars.get("MISTRAL_API_KEY")),
        "openai_api_key": mask_api_key(env_vars.get("OPENAI_API_KEY")),
    }
    
    # Parse CLI tools
    cli_tools = CLIToolsSettings(
        enable_codex_cli=env_vars.get("ENABLE_CODEX_CLI", "").lower() == "true",
        enable_claude_code=env_vars.get("ENABLE_CLAUDE_CODE", "").lower() == "true",
        enable_gemini_cli=env_vars.get("ENABLE_GEMINI_CLI", "").lower() == "true",
    )
    
    # Parse advanced settings
    advanced = AdvancedSettings(
        llm_timeout=float(env_vars.get("LLM_TIMEOUT", "300.0")),
        cli_tool_timeout=int(env_vars.get("CLI_TOOL_TIMEOUT", "300")),
        default_working_directory=env_vars.get("DEFAULT_WORKING_DIRECTORY"),
    )
    
    return SettingsResponse(
        llm=llm,
        api_keys=api_keys_masked,
        cli_tools=cli_tools,
        advanced=advanced
    )


@router.put("/")
async def update_settings(settings: Settings):
    """
    Update settings and write to .env file.
    Note: Server restart required for changes to take effect.
    """
    try:
        # Read current .env file
        env_vars = read_env_file()
        
        # Update LLM settings
        env_vars["LLM_PROVIDER"] = settings.llm.provider
        env_vars["PLANNER_MODEL"] = settings.llm.planner_model
        env_vars["EXECUTOR_MODEL"] = settings.llm.executor_model
        env_vars["EMBEDDING_MODEL"] = settings.llm.embedding_model
        
        if settings.llm.lm_studio_url:
            env_vars["LM_STUDIO_URL"] = settings.llm.lm_studio_url
        if settings.llm.ollama_url:
            env_vars["OLLAMA_URL"] = settings.llm.ollama_url
        if settings.llm.mistral_api_base_url:
            env_vars["MISTRAL_API_BASE_URL"] = settings.llm.mistral_api_base_url
        
        # Update API keys (only if provided and not masked)
        if settings.api_keys.anthropic_api_key and not settings.api_keys.anthropic_api_key.startswith("***"):
            env_vars["ANTHROPIC_API_KEY"] = settings.api_keys.anthropic_api_key
        if settings.api_keys.google_api_key and not settings.api_keys.google_api_key.startswith("***"):
            env_vars["GOOGLE_API_KEY"] = settings.api_keys.google_api_key
        if settings.api_keys.mistral_api_key and not settings.api_keys.mistral_api_key.startswith("***"):
            env_vars["MISTRAL_API_KEY"] = settings.api_keys.mistral_api_key
        if settings.api_keys.openai_api_key and not settings.api_keys.openai_api_key.startswith("***"):
            env_vars["OPENAI_API_KEY"] = settings.api_keys.openai_api_key
        
        # Update CLI tools
        env_vars["ENABLE_CODEX_CLI"] = str(settings.cli_tools.enable_codex_cli)
        env_vars["ENABLE_CLAUDE_CODE"] = str(settings.cli_tools.enable_claude_code)
        env_vars["ENABLE_GEMINI_CLI"] = str(settings.cli_tools.enable_gemini_cli)
        
        # Update advanced settings
        env_vars["LLM_TIMEOUT"] = str(settings.advanced.llm_timeout)
        env_vars["CLI_TOOL_TIMEOUT"] = str(settings.advanced.cli_tool_timeout)
        if settings.advanced.default_working_directory:
            env_vars["DEFAULT_WORKING_DIRECTORY"] = settings.advanced.default_working_directory
        
        # Write back to .env file
        write_env_file(env_vars)
        
        return {
            "message": "Settings updated successfully",
            "restart_required": True,
            "note": "Please restart the server for changes to take effect"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to update settings: {str(e)}")


@router.post("/test-connection")
async def test_connection(provider: str):
    """
    Test connection to LLM provider.
    Returns connection status and any error messages.
    """
    from maosm.orchestrator.config import settings
    
    try:
        if provider == "lm_studio":
            import httpx
            async with httpx.AsyncClient() as client:
                response = await client.get(f"{settings.LM_STUDIO_URL}/models", timeout=5.0)
                response.raise_for_status()
                return {
                    "status": "success",
                    "message": "Connected to LM Studio",
                    "models": response.json().get("data", [])
                }
        
        elif provider == "ollama":
            import httpx
            async with httpx.AsyncClient() as client:
                response = await client.get(f"{settings.OLLAMA_URL}/api/tags", timeout=5.0)
                response.raise_for_status()
                return {
                    "status": "success",
                    "message": "Connected to Ollama",
                    "models": response.json().get("models", [])
                }
        
        elif provider == "anthropic":
            if not settings.ANTHROPIC_API_KEY:
                return {"status": "error", "message": "Anthropic API key not set"}
            # TODO: Test Anthropic connection
            return {"status": "success", "message": "Anthropic configured (test not implemented)"}
        
        elif provider == "google":
            if not settings.GOOGLE_API_KEY:
                return {"status": "error", "message": "Google API key not set"}
            # TODO: Test Google connection
            return {"status": "success", "message": "Google configured (test not implemented)"}
        
        elif provider == "mistral":
            if not settings.MISTRAL_API_KEY:
                return {"status": "error", "message": "Mistral API key not set"}
            # TODO: Test Mistral connection
            return {"status": "success", "message": "Mistral configured (test not implemented)"}
        
        else:
            raise HTTPException(status_code=400, detail=f"Unknown provider: {provider}")
            
    except httpx.HTTPError as e:
        return {
            "status": "error",
            "message": f"Connection failed: {str(e)}"
        }
    except Exception as e:
        return {
            "status": "error",
            "message": f"Unexpected error: {str(e)}"
        }


@router.post("/restart-server")
async def restart_server():
    """
    Trigger server restart.
    Note: This requires the launcher to handle the restart.
    """
    # TODO: Implement server restart mechanism
    # This would typically involve signaling the launcher process
    return {
        "message": "Server restart triggered",
        "note": "Please manually restart the server using the launcher"
    }
