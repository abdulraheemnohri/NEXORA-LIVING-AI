from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "NEXORA LIVING AI"
    database_path: str = "data/living_ai.sqlite3"
    native_backend_library: str = ""
    native_model_path: str = ""
    ai_provider: str = "none"
    openai_api_key: str = ""
    openai_model: str = "gpt-6.2-astra"
    anthropic_api_key: str = ""
    anthropic_model: str = "claude-sonnet-5-5"
    gemini_api_key: str = ""
    gemini_model: str = "gemini-2.5-flash"
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
