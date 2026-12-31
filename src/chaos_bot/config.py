from functools import lru_cache

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # VK
    vk_token: SecretStr = Field(validation_alias="VK_TOKEN")
    vk_group_id: int = Field(validation_alias="VK_GROUP_ID")
    
    # Gemini
    gemini_api_key: SecretStr = Field(validation_alias="GEMINI_API_KEY")
    
    # Groq
    groq_api_key: SecretStr = Field(validation_alias="GROQ_API_KEY")

    # PostgreSQL
    db_host: str = Field(default="localhost", validation_alias="DB_HOST")
    db_port: int = Field(default=5432, validation_alias="DB_PORT")
    db_name: str = Field(validation_alias="DB_NAME")
    db_user: str = Field(validation_alias="DB_USER")
    db_password: SecretStr = Field(validation_alias="DB_PASSWORD")

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()  # type: ignore[call-arg]