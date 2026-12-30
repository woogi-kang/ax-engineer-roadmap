from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env")

    dsn: str
    secret_key: str = Field(min_length=32)
    allow_origin: str = "http://localhost:5173"
    fee_url: str = "http://127.0.0.1:9000"
    redis_url: str = "redis://localhost:6379/0"
    mail_url: str = "http://127.0.0.1:9100"
    photo_url: str = "http://127.0.0.1:8001"


settings = Settings()
