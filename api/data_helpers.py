"""Вспомогательные функции для тестовых данных."""
import time
import uuid
from typing import Any, Callable, Dict, TypeVar

Entity = Dict[str, Any]
T = TypeVar("T")


def unique(prefix: str) -> str:
    """Уникальное имя для тестовых данных, чтобы тесты не мешали друг другу."""
    return f"{prefix} {uuid.uuid4().hex[:8]}"


def wait_for_value(read: Callable[[], T], expected: T, timeout_s: float = 10.0, interval_s: float = 0.5) -> T:
    """Опрашивает read(), пока результат не станет равен expected (или не выйдет timeout_s).

    Изменения из UI уходят на сервер через WebSocket, а REST API может отдать их
    с небольшой задержкой — поэтому после UI-действия значение через API читаем с повтором.
    Возвращает последнее прочитанное значение: проверку делает сам тест.
    """
    deadline = time.monotonic() + timeout_s
    value = read()
    while value != expected and time.monotonic() < deadline:
        time.sleep(interval_s)
        value = read()
    return value
