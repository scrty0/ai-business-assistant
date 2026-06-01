from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Literal

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # Bot
    BOT_TOKEN: str
    BOT_MODE: Literal["polling", "webhook"] = "polling"
    ADMIN_IDS: list[int] = []

    # Database
    DATABASE_URL: str = "postgresql+asyncpg://user:password@localhost:5432/db"

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"

    # Qdrant
    QDRANT_HOST: str = "localhost"
    QDRANT_PORT: int = 6333
    QDRANT_COLLECTION: str = "kb"

    # LLM
    OPENROUTER_API_KEY: str = ""
    LLM_MODEL: str = "openai/gpt-3.5-turbo"
    USE_MOCK_LLM: bool = False

    # Embeddings
    EMBEDDING_MODEL: str = "sentence-transformers/all-MiniLM-L6-v2"
    
    # Integrations
    GOOGLE_SHEETS_CREDENTIALS_PATH: str = "config/service_account.json"
    AMO_CRM_WEBHOOK_URL: str = ""
    
    # Payments
    PAYMENT_PROVIDER_TOKEN: str = ""

settings = Settings()
