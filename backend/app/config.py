from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "NEXORA LIVING AI"
    database_path: str = "data/living_ai.sqlite3"
    native_backend_library: str = ""
    native_model_path: str = ""
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
