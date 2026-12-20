"""Общие фикстуры: настройки, API-клиент и тестовые данные."""
from typing import Iterator

import allure
import pytest

from api.client import YougileClient, obtain_api_key
from api.data_helpers import Entity, unique
from config.config import Settings, settings as project_settings


@pytest.fixture(scope="session")
def settings() -> Settings:
    """Настройки из .env."""
    return project_settings


@pytest.fixture(scope="session")
def api_key(settings: Settings) -> str:
    """Ключ API: берём API_KEY из .env, иначе создаём новый через /auth/keys.

    Ключ создаётся один раз на всю сессию (лимит — 30 ключей на аккаунт).
    """
    if settings.api_key:
        return settings.api_key
    if not settings.has_credentials:
        pytest.skip("Не заданы API_KEY или LOGIN/PASSWORD в .env")
    with allure.step("Получить ключ API через POST /auth/keys"):
        return obtain_api_key(settings.api_url, settings.login, settings.password,
                              settings.company_id, settings.timeout)


@pytest.fixture(scope="session")
def api(settings: Settings, api_key: str) -> YougileClient:
    """Авторизованный API-клиент."""
    return YougileClient(settings.api_url, api_key, settings.timeout)


@pytest.fixture(scope="session")
def anon_api(settings: Settings) -> YougileClient:
    """API-клиент без токена (для негативных проверок)."""
    return YougileClient(settings.api_url, timeout_ms=settings.timeout)


@pytest.fixture(scope="session")
def me_id(api: YougileClient) -> str:
    """id владельца ключа API (GET /users/me)."""
    response = api.get_me()
    assert response.status_code == 200, response.text
    return str(response.json()["id"])


@pytest.fixture
def project(api: YougileClient, me_id: str) -> Iterator[Entity]:
    """Проект, созданный через API; удаляется после теста.

    Владелец ключа добавляется в проект с ролью admin, чтобы проект был виден в UI.
    """
    title = unique("Автотест проект")
    with allure.step(f"Подготовка: создать проект «{title}» через API"):
        response = api.create_project(title, users={me_id: "admin"})
        assert response.status_code == 201, response.text
    data: Entity = {"id": response.json()["id"], "title": title}
    yield data
    with allure.step("Очистка: удалить проект через API"):
        api.delete_project(data["id"])


@pytest.fixture
def board(api: YougileClient, project: Entity) -> Entity:
    """Доска в проекте (удаляется вместе с проектом)."""
    title = unique("Доска")
    with allure.step(f"Подготовка: создать доску «{title}» через API"):
        response = api.create_board(title, project["id"])
        assert response.status_code == 201, response.text
    return {"id": response.json()["id"], "title": title, "project_id": project["id"]}


@pytest.fixture
def column(api: YougileClient, board: Entity) -> Entity:
    """Колонка на доске (удаляется вместе с проектом)."""
    title = unique("Колонка")
    with allure.step(f"Подготовка: создать колонку «{title}» через API"):
        response = api.create_column(title, board["id"])
        assert response.status_code == 201, response.text
    return {"id": response.json()["id"], "title": title, "board_id": board["id"]}


@pytest.fixture
def second_column(api: YougileClient, board: Entity, column: Entity) -> Entity:
    """Вторая колонка на той же доске (для перемещения задач)."""
    title = unique("В работе")
    with allure.step(f"Подготовка: создать колонку «{title}» через API"):
        response = api.create_column(title, board["id"])
        assert response.status_code == 201, response.text
    return {"id": response.json()["id"], "title": title, "board_id": board["id"]}


@pytest.fixture
def task(api: YougileClient, column: Entity) -> Entity:
    """Задача в колонке (удаляется вместе с проектом)."""
    title = unique("Задача")
    with allure.step(f"Подготовка: создать задачу «{title}» через API"):
        response = api.create_task(title, column["id"])
        assert response.status_code == 201, response.text
    return {"id": response.json()["id"], "title": title, "column_id": column["id"]}
