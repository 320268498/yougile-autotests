"""Настройки тестов: читаются из переменных окружения и файла .env."""
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv

ROOT_DIR: Path = Path(__file__).resolve().parent.parent
load_dotenv(ROOT_DIR / ".env")


def _get_bool(name: str, default: bool) -> bool:
    """Читает булево значение из переменной окружения."""
    value = os.getenv(name)
    if value is None or value.strip() == "":
        return default
    return value.strip().lower() in ("1", "true", "yes", "on")


def _get_optional(name: str) -> Optional[str]:
    """Возвращает значение переменной или None, если она пустая."""
    value = os.getenv(name, "").strip()
    return value or None


@dataclass(frozen=True)
class Settings:
    """Типизированные настройки проекта."""

    base_url: str
    api_url: str
    login: str
    password: str
    company_id: Optional[str]
    api_key: Optional[str]
    headless: bool
    timeout: int

    @property
    def has_credentials(self) -> bool:
        """Заданы ли логин и пароль."""
        return bool(self.login and self.password)


def load_settings() -> Settings:
    """Собирает настройки из окружения."""
    return Settings(
        base_url=os.getenv("BASE_URL", "https://ru.yougile.com").rstrip("/"),
        api_url=os.getenv("API_URL", "https://ru.yougile.com/api-v2").rstrip("/"),
        login=os.getenv("LOGIN", ""),
        password=os.getenv("PASSWORD", ""),
        company_id=_get_optional("COMPANY_ID"),
        api_key=_get_optional("API_KEY"),
        headless=_get_bool("HEADLESS", True),
        timeout=int(os.getenv("TIMEOUT", "30000")),
    )


settings: Settings = load_settings()
