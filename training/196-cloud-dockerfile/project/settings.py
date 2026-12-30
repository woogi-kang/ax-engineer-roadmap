from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env")

    dsn: str
    secret_key: str = Field(min_length=32)
    allow_origin: str = "http://localhost:5173"


settings = Settings()
