from pathlib import Path
from typing import Optional
import os

from pydantic_settings import BaseSettings, SettingsConfigDict

# Project root directory (where code is installed)
ROOT_DIR = Path(__file__).parent.parent.parent

# Storage directory - defaults to CWD, can be overridden via env var
# This allows each project to have isolated storage
STORAGE_DIR = Path(os.getenv('MAOSM_STORAGE_DIR', './storage')).resolve()

class Settings(BaseSettings):
    """
    Configuration for the MAOSM orchestrator.
    Reads settings from environment variables or a .env file.
    
    Storage is CWD-based by default for project isolation.
    Override with MAOSM_STORAGE_DIR environment variable for global installation.
    """
    model_config = SettingsConfigDict(env_file=ROOT_DIR / '.env', env_file_encoding='utf-8', extra='ignore')

    # --- Storage Paths ---
    # All storage paths now use STORAGE_DIR (CWD-based by default)
    DB_PATH: Path = STORAGE_DIR / "maosm.db"
    QDRANT_PATH: Path = STORAGE_DIR / "qdrant"
    MODELS_PATH: Path = STORAGE_DIR / "models"
    LOGS_PATH: Path = STORAGE_DIR / "logs"
    ARTIFACTS_PATH: Path = STORAGE_DIR / "artifacts"
    SCRATCH_PATH: Path = STORAGE_DIR / "scratch"

    # --- LLM Provider Configuration ---
    LLM_PROVIDER: str = "lm_studio"  # Options: lm_studio, ollama, anthropic, google

    # Provider URLs
    LM_STUDIO_URL: str = "http://localhost:1234/v1"
    OLLAMA_URL: str = "http://localhost:11434/v1"
    MISTRAL_API_BASE_URL: str = "https://api.mistral.ai/v1"

    # API Keys (for external providers) - Optional
    ANTHROPIC_API_KEY: Optional[str] = None
    GOOGLE_API_KEY: Optional[str] = None
    MISTRAL_API_KEY: Optional[str] = None
    OPENAI_API_KEY: Optional[str] = None  # For Codex CLI

    # Model Selection
    PLANNER_MODEL: str = "mistralai/devstral-small-2507"
    EXECUTOR_MODEL: str = "mistralai/devstral-small-2507"
    EMBEDDING_MODEL: str = "text-embedding-nomic-embed-text-v1.5"
    LLM_TIMEOUT: float = 300.0

    # --- CLI Coding Assistants (Optional) ---
    # Enable CLI-based coding assistants as executor tools
    ENABLE_CODEX_CLI: bool = False
    ENABLE_CLAUDE_CODE: bool = False
    ENABLE_GEMINI_CLI: bool = False
    CLI_TOOL_TIMEOUT: int = 300  # Timeout for CLI tool execution in seconds (5 minutes)

    # Legacy (for backwards compatibility)
    LM_STUDIO_API_URL: str = "http://localhost:1234/v1"

    # --- Uvicorn Server ---
    SERVER_HOST: str = "127.0.0.1"
    SERVER_PORT: int = 8000
    SERVER_RELOAD: bool = True

    def __init__(self, **values):
        super().__init__(**values)
        # Ensure parent directories exist
        self.DB_PATH.parent.mkdir(parents=True, exist_ok=True)
        self.QDRANT_PATH.mkdir(parents=True, exist_ok=True)
        self.MODELS_PATH.mkdir(parents=True, exist_ok=True)
        self.LOGS_PATH.mkdir(parents=True, exist_ok=True)
        self.ARTIFACTS_PATH.mkdir(parents=True, exist_ok=True)
        self.SCRATCH_PATH.mkdir(parents=True, exist_ok=True)


settings = Settings()

if __name__ == "__main__":
    # For debugging and verification
    from rich import print
    print(settings)
