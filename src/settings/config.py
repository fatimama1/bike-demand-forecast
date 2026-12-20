
from pathlib import Path
from typing import Self

from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parents[2]

class Settings(BaseSettings):
    DATABASE_URL: str

    DATA_DIR: Path = Path("data")
    RAW_DATA_DIR: Path | None = None
    MODELS_DIR: Path = Path("models")
    LOG_LEVEL: str = "INFO"

    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @model_validator(mode="after")
    def resolve_paths(self) -> Self:
        for field in ("DATA_DIR", "RAW_DATA_DIR", "MODELS_DIR"):
            path = getattr(self, field)

            if path is None:
                continue

            if not path.is_absolute():
                path = PROJECT_ROOT / path

            setattr(self, field, path.resolve())

        if self.RAW_DATA_DIR is None:
            self.RAW_DATA_DIR = self.DATA_DIR / "raw"

        return self

settings = Settings()  # pyright: ignore[reportCallIssue]
