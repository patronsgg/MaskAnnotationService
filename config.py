import os
from pathlib import Path

from pydantic import SecretStr, BaseModel, Field
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).parent


class JWT(BaseModel):
    private_key: Path = BASE_DIR / "certs" / "jwt-private.pem"
    public_key: Path = BASE_DIR / "certs" / "jwt-public.pem"
    algorithm: str = "RS256"


class Settings(BaseSettings):
    database_user: str = Field(...)
    database_pass: SecretStr = Field(...)
    database_host: str = Field(...)
    database_port: int = Field(...)
    database_name: str = Field(...)
    local_path: Path = BASE_DIR

    auth_jwt: JWT = JWT()

    model_config = SettingsConfigDict(env_file=os.path.join(BASE_DIR, '.env'), env_file_encoding='utf-8')

    @property
    def DATABASE_URL(self) -> str:
        return (f"postgresql+asyncpg://{self.database_user}:{self.database_pass}@"
                f"{self.database_host}:{self.database_port}/{self.database_name}")


config = Settings()     # type: ignore[call-arg]