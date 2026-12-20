"""API-тесты проектов."""
import allure
import pytest

from api.client import YougileClient
from api.data_helpers import Entity, unique


@allure.epic("API")
@allure.feature("Проекты")
@pytest.mark.api
class TestProjectsApi:

    @allure.title("API-02 Создание проекта")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_create_project(self, api: YougileClient) -> None:
        title = unique("API проект")
        response = api.create_project(title)
        assert response.status_code == 201, response.text
        project_id = response.json()["id"]
        try:
            with allure.step("Проверить, что проект доступен по id"):
                created = api.get_project(project_id)
                assert created.status_code == 200
                assert created.json()["title"] == title
        finally:
            api.delete_project(project_id)

    @allure.title("API-03 Получение проекта по id")
    def test_get_project(self, api: YougileClient, project: Entity) -> None:
        response = api.get_project(project["id"])
        assert response.status_code == 200, response.text
        body = response.json()
        assert body["id"] == project["id"]
        assert body["title"] == project["title"]
        assert "timestamp" in body

    @allure.title("API-04 Изменение названия проекта")
    def test_update_project(self, api: YougileClient, project: Entity) -> None:
        new_title = unique("Переименован")
        with allure.step(f"Шаг 1. PUT /projects/{{id}}: title = «{new_title}» → 200, вернулся id"):
            response = api.update_project(project["id"], title=new_title)
            assert response.status_code == 200, response.text
            assert response.json()["id"] == project["id"]
        with allure.step("Шаг 2. GET /projects/{id} → 200, title изменился"):
            check = api.get_project(project["id"])
            assert check.status_code == 200, check.text
            body = check.json()
            assert body["id"] == project["id"]
            assert body["title"] == new_title
            assert body.get("deleted") is not True

    @allure.title("Список проектов содержит paging и content")
    def test_list_projects(self, api: YougileClient, project: Entity) -> None:
        response = api.list_projects(title=project["title"])
        assert response.status_code == 200, response.text
        body = response.json()
        assert {"paging", "content"} <= body.keys()
        assert project["id"] in [item["id"] for item in body["content"]]

    @allure.title("Удаление проекта (deleted: true)")
    def test_delete_project(self, api: YougileClient) -> None:
        project_id = api.create_project(unique("Удаляемый")).json()["id"]
        response = api.delete_project(project_id)
        assert response.status_code == 200, response.text
        with allure.step("Проверить, что проект помечен удалённым (GET по id → 200, deleted: true)"):
            after = api.get_project(project_id)
            assert after.status_code == 200, after.text
            assert after.json().get("deleted") is True
        with allure.step("Проверить, что удалённого проекта нет в списке"):
            listed = api.list_projects(title=after.json()["title"]).json()["content"]
            assert project_id not in [item["id"] for item in listed]
