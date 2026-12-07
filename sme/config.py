from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    database_url: str = "sqlite:///./sme.db"
    llm_provider: str = "disabled"
    llm_url: str = "http://localhost:11434"
    llm_model: str = "qwen2.5:7b"
    line_channel_secret: str = ""
    line_channel_access_token: str = ""
