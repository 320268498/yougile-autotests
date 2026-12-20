"""API-тесты досок, колонок и задач."""
import allure
import pytest

from api.client import YougileClient
from api.data_helpers import Entity, unique


@allure.epic("API")
@allure.feature("Доски")
@pytest.mark.api
class TestBoardsApi:

    @allure.title("API-05 Создание доски в проекте")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_create_board(self, api: YougileClient, project: Entity) -> None:
        title = unique("API доска")
        response = api.create_board(title, project["id"])
        assert response.status_code == 201, response.text
        board = api.get_board(response.json()["id"]).json()
        assert board["title"] == title
        assert board["projectId"] == project["id"]

    @allure.title("Создание колонки на доске")
    def test_create_column(self, api: YougileClient, board: Entity) -> None:
        title = unique("API колонка")
        response = api.create_column(title, board["id"])
        assert response.status_code == 201, response.text
        column = api.get_column(response.json()["id"]).json()
        assert column["title"] == title
        assert column["boardId"] == board["id"]


@allure.epic("API")
@allure.feature("Задачи")
@pytest.mark.api
class TestTasksApi:

    @allure.title("API-06 Создание задачи в колонке")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_create_task(self, api: YougileClient, column: Entity) -> None:
        title = unique("API задача")
        description = "Создано автотестом"
        with allure.step(f"Шаг 1. POST /tasks: «{title}» → 201, есть id"):
            response = api.create_task(title, column["id"], description=description)
            assert response.status_code == 201, response.text
            task_id = response.json()["id"]
        with allure.step("Шаг 2. GET /tasks/{id} → 200, поля совпадают с переданными"):
            check = api.get_task(task_id)
            assert check.status_code == 200, check.text
            task = check.json()
            assert task["id"] == task_id
            assert task["title"] == title
            assert task["columnId"] == column["id"]
            assert task["description"] == description
            assert task["completed"] is False

    @allure.title("Отметка задачи выполненной")
    def test_complete_task(self, api: YougileClient, task: Entity) -> None:
        response = api.update_task(task["id"], completed=True)
        assert response.status_code == 200, response.text
        assert api.get_task(task["id"]).json()["completed"] is True

    @allure.title("Перемещение задачи в другую колонку")
    def test_move_task(self, api: YougileClient, task: Entity, second_column: Entity) -> None:
        response = api.update_task(task["id"], columnId=second_column["id"])
        assert response.status_code == 200, response.text
        assert api.get_task(task["id"]).json()["columnId"] == second_column["id"]
