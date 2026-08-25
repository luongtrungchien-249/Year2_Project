import os
from typing import Optional
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

class AppSettings(BaseSettings):
    """
    Core Configuration: Strongly typed settings powered by Pydantic v2.
    Reads environment variables and .env files automatically.
    """
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

    # Server Environment
    ENVIRONMENT: str = Field(default="development", description="Current runtime environment")
    DEBUG: bool = Field(default=True, description="Debug mode")
    HOST: str = Field(default="0.0.0.0", description="FastAPI host")
    PORT: int = Field(default=8080, description="FastAPI port")

    # LLM Service Defaults
    LLM_PROVIDER: str = Field(default="openai", description="Default provider (openai, ollama, mock)")
    OPENAI_API_KEY: str = Field(default="", description="OpenAI API Key")
    OPENAI_BASE_URL: Optional[str] = Field(default=None, description="Custom LLM Base URL (e.g. Ollama/vLLM)")
    DEFAULT_MODEL: str = Field(default="gpt-4o-mini", description="Default LLM model name")
    DEFAULT_TEMPERATURE: float = Field(default=0.7, ge=0.0, le=2.0)
    DEFAULT_MAX_TOKENS: int = Field(default=2000, ge=100, le=32000)

    # Sandbox Security Settings
    SANDBOX_ROOT_DIR: str = Field(default="./storage/sandbox", description="Absolute or relative path to isolated sandbox")
    MAX_FILE_SIZE_BYTES: int = Field(default=5 * 1024 * 1024, description="Maximum allowed file size in bytes (5MB)")
    ALLOWED_EXTENSIONS: list[str] = Field(
        default=[".txt", ".md", ".json", ".csv", ".py", ".html", ".css", ".js", ".log"],
        description="Allowed file extensions in sandbox"
    )

    # Observability
    TELEMETRY_ENABLED: bool = Field(default=True)
    LANGFUSE_PUBLIC_KEY: Optional[str] = None
    LANGFUSE_SECRET_KEY: Optional[str] = None
    LANGFUSE_HOST: Optional[str] = "https://cloud.langfuse.com"

settings = AppSettings()
