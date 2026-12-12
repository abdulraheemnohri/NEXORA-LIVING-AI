from pydantic_settings import BaseSettings, SettingsConfigDict
class Settings(BaseSettings):
    app_name: str = "NEXORA LIVING AI"
    database_path: str = "../data/living_ai.sqlite3"
    llm_base_url: str = ""
    llm_model: str = ""
    llm_timeout: float = 90
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
settings = Settings()
