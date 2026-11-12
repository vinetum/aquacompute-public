"""Small validated runtime configuration; no external services or secrets."""

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Literal


@dataclass(frozen=True)
class Settings:
    app_env: Literal["development", "production"] = "development"
    log_level: str = "info"
    static_dir: Path | None = None

    def __post_init__(self) -> None:
        if self.app_env not in {"development", "production"}:
            raise ValueError("APP_ENV must be development or production")
        if self.log_level not in {"critical", "error", "warning", "info", "debug"}:
            raise ValueError("LOG_LEVEL must be critical, error, warning, info or debug")

    @classmethod
    def from_env(cls) -> "Settings":
        static_dir = os.getenv("STATIC_DIR")
        return cls(
            app_env=os.getenv("APP_ENV", "development"),
            log_level=os.getenv("LOG_LEVEL", "info"),
            static_dir=Path(static_dir).resolve() if static_dir else None,
        )

    def frontend_directory(self) -> Path:
        if self.static_dir is not None:
            return self.static_dir.resolve()
        packaged = Path(__file__).resolve().parent / "static"
        if self.app_env == "production" or (packaged / "index.html").is_file():
            return packaged
        return Path(__file__).resolve().parents[2] / "frontend" / "dist"
