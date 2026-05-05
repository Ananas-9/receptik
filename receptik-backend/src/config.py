import os
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


def is_docker():
    return os.path.exists("/.dockerenv") or Path("/proc/self/cgroup").search("docker")


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env" if not is_docker() else None,
        env_file_encoding="utf-8",
        extra="ignore",
    )
    JWT_SECRET_KEY: str
    JWT_PUBLIC_KEY: str
    JWT_ALGORITHM: str
    POSTGRES_HOST: str
    POSTGRES_PORT: str
    POSTGRES_USER: str
    POSTGRES_PASSWORD: str
    POSTGRES_DB: str
    ES_HOST: str
    ES_PORT: str
    ES_USER: str = "elastic"
    ES_PASSWORD: str
    ES_VERIFY_CERTS: bool = False
    MEDIA_FOLDER: str
    BACKEND_URL: str


settings = Settings()
