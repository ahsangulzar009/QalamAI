
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import SecretStr
from functools import lru_cache
from typing import Literal
from pydantic import model_validator


class Settings(BaseSettings):
  model_config = SettingsConfigDict(
    env_file=".env",
    env_file_encoding="utf-8",
    extra="ignore",
)
  mode: Literal["development", "production"]
  app_name: str
  port: int
  debug: bool
  database_url: SecretStr
  groq_api_key: SecretStr
  google_api_key: SecretStr
  tavily_api_key: SecretStr
  jwt_secret: SecretStr

  @model_validator(mode="after")
  def disable_debug_in_production(self):
    if self.mode == "production":
      self.debug = False
    return self

@lru_cache
def get_settings():
    return Settings()
