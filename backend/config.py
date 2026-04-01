from pathlib import Path
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # External data APIs
    tomtom_api_key: str = ""
    openaq_api_key: str = ""
    openmeteo_base_url: str = "https://api.open-meteo.com/v1"

    # LLM APIs
    claude_api_key: str = ""
    gemini_api_key: str = ""
    mistral_api_key: str = ""

    # Model selection
    claude_model: str = "claude-sonnet-4-6"
    gemini_model: str = "gemini-1.5-pro"
    mistral_model: str = "mistral-large-latest"

    # ChromaDB
    chroma_persist_path: str = str(
        Path(__file__).parent / "data" / "chroma_db"
    )

    # FastAPI
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    cors_origins: str = "http://localhost:5173,http://localhost:3000"

    # WebSocket
    ws_broadcast_interval_seconds: float = 2.0

    # Logging
    log_level: str = "INFO"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

    @property
    def cors_origins_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",")]


settings = Settings()
