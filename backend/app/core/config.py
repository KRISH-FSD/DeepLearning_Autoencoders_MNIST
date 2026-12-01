"""Environment-driven application configuration."""

from functools import lru_cache
from pathlib import Path

from pydantic import Field, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parents[2]
PROJECT_ROOT = BACKEND_DIR.parent


class Settings(BaseSettings):
    """Centralized application settings loaded from environment or root .env."""

    model_config = SettingsConfigDict(
        env_file=str(PROJECT_ROOT / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=True,
    )

    APP_NAME: str = "Reconstruct AI"
    APP_ENV: str = "development"
    APP_VERSION: str = "1.0.0"
    API_V1_PREFIX: str = "/api/v1"
    LOG_LEVEL: str = "INFO"

    MODEL_PATH: str = "../models/Auto_digit_encoder.h5"
    SAMPLES_DIR: str = "../data/samples"
    BENCHMARKS_DIR: str = "../data/benchmarks"

    MAX_UPLOAD_BYTES: int = Field(default=5 * 1024 * 1024, ge=1024)
    MAX_IMAGE_DIMENSION: int = Field(default=4096, ge=28)
    ALLOWED_IMAGE_FORMATS: str | tuple[str, ...] = ("PNG", "JPEG")

    RATE_LIMIT_PER_MINUTE: int = Field(default=60, ge=1)
    MAX_CONCURRENT_INFERENCE: int = Field(default=4, ge=1)
    INFERENCE_TIMEOUT_SECONDS: float = Field(default=10.0, gt=0.0)

    CORS_ORIGINS: str | list[str] = Field(
        default_factory=lambda: ["http://localhost:5173", "http://127.0.0.1:5173"]
    )

    @field_validator("CORS_ORIGINS", mode="before")
    @classmethod
    def _parse_cors_origins(cls, value: object) -> list[str]:
        if isinstance(value, str):
            return [origin.strip() for origin in value.split(",") if origin.strip()]
        if isinstance(value, list):
            return [str(origin).strip() for origin in value if str(origin).strip()]
        return ["http://localhost:5173"]

    @field_validator("ALLOWED_IMAGE_FORMATS", mode="before")
    @classmethod
    def _parse_allowed_formats(cls, value: object) -> tuple[str, ...]:
        if isinstance(value, str):
            return tuple(fmt.strip().upper() for fmt in value.split(",") if fmt.strip())
        if isinstance(value, (list, tuple)):
            return tuple(str(fmt).strip().upper() for fmt in value if str(fmt).strip())
        return ("PNG", "JPEG")

    @model_validator(mode="after")
    def _validate_production_cors(self) -> "Settings":
        if self.APP_ENV.lower() == "production" and "*" in self.CORS_ORIGINS:
            raise ValueError("Wildcard '*' CORS origin is forbidden when APP_ENV=production.")
        return self

    def resolve_path(self, raw_path: str) -> Path:
        """Resolve paths relative to backend directory or project root."""
        candidate = Path(raw_path)
        if candidate.is_absolute():
            return candidate
        backend_relative = (BACKEND_DIR / candidate).resolve()
        if backend_relative.exists():
            return backend_relative
        return (PROJECT_ROOT / candidate).resolve()


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return cached singleton Settings instance."""
    return Settings()
