from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "NEXORA LIVING AI"
    database_path: str = "data/living_ai.sqlite3"
    native_backend_library: str = ""
    native_model_path: str = ""\n    ai_provider: str = "none"\n    openai_api_key: str = ""\n    openai_model: str = "gpt-6.2-astra"\n    anthropic_api_key: str = ""\n    anthropic_model: str = "claude-sonnet-5-5"\n    gemini_api_key: str = ""\n    gemini_model: str = "gemini-2.5-flash"
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
