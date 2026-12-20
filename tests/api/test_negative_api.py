"""Негативные API-тесты."""
from typing import Any, Dict

import allure
import pytest

from api.client import YougileClient
from config.config import Settings

NOT_EXISTING_ID = "00000000-0000-0000-0000-000000000000"


@allure.epic("API")
@allure.feature("Негативные проверки")
@pytest.mark.api
class TestNegativeApi:

    @allure.title("API-07 Запрос с невалидным токеном → 401")
    @pytest.mark.parametrize("token", ["invalid_token_123", "Bearer", "0" * 64], ids=["random", "word", "zeros"])
    def test_invalid_token(self, settings: Settings, token: str) -> None:
        client = YougileClient(settings.api_url, token, settings.timeout)
        response = client.list_projects()
        assert response.status_code == 401, response.text
        assert response.json()["error"] == "Unauthorized"

    @allure.title("Запрос без токена → 401")
    def test_without_token(self, anon_api: YougileClient) -> None:
        response = anon_api.list_projects()
        assert response.status_code == 401, response.text

    @allure.title("API-08 Создание проекта без обязательного title → 400")
    @pytest.mark.parametrize("extra", [{}, {"users": {}}], ids=["empty_body", "only_users"])
    def test_create_project_without_title(self, api: YougileClient, extra: Dict[str, Any]) -> None:
        response = api.create_project(None, **extra)
        assert response.status_code == 400, response.text
        body = response.json()
        assert body["error"] == "Bad Request"
        assert "title should not be empty" in body["message"]

    @allure.title("API-09 Получение несуществующей задачи → 404")
    def test_get_not_existing_task(self, api: YougileClient) -> None:
        response = api.get_task(NOT_EXISTING_ID)
        assert response.status_code == 404, response.text
        assert response.json()["error"] == "Not Found"
