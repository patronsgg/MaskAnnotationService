import os
from pathlib import Path

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).parent

class Settings(BaseSettings):
    database_user: str
    database_pass: str
    database_host: str
    database_port: int
    database_name: str

    model_config = SettingsConfigDict(env_file=os.path.join(BASE_DIR, '.env'), env_file_encoding='utf-8')

    @property
    def DATABASE_URL(self):
        return (f"postgresql+asyncpg://{self.database_user}:{self.database_pass}@"
                f"{self.database_host}:{self.database_port}/{self.database_name}")


config = Settings()