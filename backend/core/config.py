from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8"
    )

    SUPABASE_URL: str
    SUPABASE_ANON_KEY: str
    SUPABASE_SERVICE_ROLE_KEY: str
    DATABASE_URL: str
    LLM_API_KEY: str
    LLM_EMBEDDING_MODEL: str = "gemini-embedding-2"
    LLM_EMBEDDING_DIMENSIONS: int = 1536
    ALLOWED_ORIGINS: str = "http://localhost:5173"


settings = Settings()
