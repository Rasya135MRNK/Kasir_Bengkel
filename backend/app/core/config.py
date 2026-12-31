from pathlib import Path

from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

DEFAULT_SECRET_KEY = "change-this-to-a-long-random-secret"


BASE_DIR = Path(__file__).resolve().parents[2]
DEFAULT_FRONTEND_DIR = BASE_DIR.parent / "frontend"
DEFAULT_SQLITE_PATH = BASE_DIR / "kasirbengkel.db"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(BASE_DIR / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "Bengkel UTC API"
    debug: bool = True
    host: str = "127.0.0.1"
    port: int = 8000

    secret_key: str = DEFAULT_SECRET_KEY
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60 * 24
    cors_origins: str = ""

    database_url: str = "mysql+pymysql://kasir:kasir123@localhost:3306/kasirbengkel"
    allow_sqlite_fallback: bool = True
    sqlite_fallback_path: str = str(DEFAULT_SQLITE_PATH)

    admin_default_username: str = "admin"
    admin_default_password: str = "admin123"
    admin_default_name: str = "Administrator"

    frontend_dir: str = str(DEFAULT_FRONTEND_DIR)

    @model_validator(mode="after")
    def validate_production_settings(self) -> "Settings":
        if not self.debug and self.secret_key == DEFAULT_SECRET_KEY:
            raise ValueError("SECRET_KEY harus diganti dengan nilai acak saat DEBUG=false")
        return self

    # Runtime-only: set by db/session during startup
    active_database: str = "unknown"

    @property
    def sqlite_url(self) -> str:
        path = Path(self.sqlite_fallback_path)
        if not path.is_absolute():
            path = (BASE_DIR / path).resolve()
        return f"sqlite:///{path.as_posix()}"


settings = Settings()
