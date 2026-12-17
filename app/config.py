from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    db_name: str
    db_user: str
    db_password: str
    db_host: str
    db_port: int
    redis_host: str = "redis"
    redis_port: int = 6379
    token_ttl_seconds: int = Field(default=86400, gt=0)

    model_config = SettingsConfigDict(env_file=".env", extra="allow")


settings = Settings()


def database_url():
    return f"postgresql+psycopg://{settings.db_user}:{settings.db_password}@{settings.db_host}:{settings.db_port}/{settings.db_name}"
