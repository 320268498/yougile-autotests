"""UI: доски и задачи (UI-03, UI-05, UI-06, UI-07, UI-08).

Данные (проект, доска, колонки, задачи) готовятся через API — так тесты быстрые и независимые.
Сохранение на сервере проверяется обновлением страницы и запросом к API.
"""
import allure
import pytest
from playwright.sync_api import expect

from api.client import YougileClient
from api.data_helpers import Entity, unique, wait_for_value
from pages.board_page import BoardPage
from pages.locators import BoardLocators
from pages.task_panel import TaskPanel


@allure.epic("UI")
@allure.feature("Доски")
@pytest.mark.ui
class TestBoardsUi:

    @allure.title("UI-03 Создание доски в проекте")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_create_board(self, board_page: BoardPage, api: YougileClient, board: Entity) -> None:
        title = unique("Спринт")
        board_page.open("/team/")
        board_page.open_project(board["project_id"])
        board_page.expect_board_opened()
        board_page.create_board(title)
        board_page.expect_board_tab(title)
        with allure.step("Обновить страницу и проверить, что доска сохранилась"):
            board_page.page.reload()
            board_page.expect_board_opened()
            board_page.expect_board_tab(title)
        with allure.step("Проверить через API, что доска появилась в проекте"):
            titles = [b["title"] for b in api.list_boards(board["project_id"]).json()["content"]]
            assert title in titles


@allure.epic("UI")
@allure.feature("Задачи")
@pytest.mark.ui
class TestTasksUi:

    @allure.title("UI-05 Создание задачи в колонке")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_create_task(self, board_page: BoardPage, api: YougileClient, column: Entity, board: Entity) -> None:
        title = unique("Написать тест-план")
        board_page.open("/team/")
        board_page.open_project(board["project_id"])
        board_page.add_task(column["id"], title)
        board_page.expect_task_in_column(column["id"], title)
        with allure.step("Обновить страницу и проверить, что задача сохранилась"):
            board_page.page.reload()
            board_page.expect_task_in_column(column["id"], title)
        with allure.step("Проверить задачу через API"):
            titles = [t["title"] for t in api.list_tasks(column["id"]).json()["content"]]
            assert title in titles

    @allure.title("UI-06 Редактирование описания задачи")
    def test_edit_description(self, board_page: BoardPage, task_panel: TaskPanel, api: YougileClient,
                              task: Entity, board: Entity) -> None:
        text = unique("Тест-план для YouGile")
        board_page.open("/team/")
        board_page.open_project(board["project_id"])
        board_page.open_task(task["id"])
        task_panel.expect_opened(task["title"])
        task_panel.set_description(text)
        expect(task_panel.description).to_contain_text(text)
        task_panel.close()
        with allure.step("Открыть задачу повторно и проверить описание"):
            board_page.open_task(task["id"])
            task_panel.expect_opened(task["title"])
            task_panel.open_description()
            expect(task_panel.description).to_contain_text(text)
        with allure.step("Проверить описание через API"):
            assert text in api.get_task(task["id"]).json().get("description", "")

    @allure.title("UI-07 Отметка задачи выполненной")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_complete_task(self, board_page: BoardPage, api: YougileClient, task: Entity, board: Entity) -> None:
        board_page.open("/team/")
        board_page.open_project(board["project_id"])
        board_page.complete_task(task["id"])
        with allure.step("Обновить страницу и проверить статус в меню карточки"):
            board_page.page.reload()
            card = board_page.task_card(task["id"])
            card.hover()
            card.locator(BoardLocators.TASK_CARD_MENU).click()
            expect(board_page.page.get_by_text(BoardLocators.MENU_UNCOMPLETE_TEXT, exact=True)).to_be_visible()
        with allure.step("Проверить через API, что completed = true"):
            completed = wait_for_value(lambda: api.get_task(task["id"]).json()["completed"], True)
            assert completed is True

    @allure.title("UI-08 Перемещение задачи между колонками")
    def test_move_task(self, board_page: BoardPage, api: YougileClient, task: Entity,
                       second_column: Entity, board: Entity) -> None:
        board_page.open("/team/")
        board_page.open_project(board["project_id"])
        board_page.move_task(task["id"], second_column["id"])
        board_page.expect_task_in_column(second_column["id"], task["title"])
        with allure.step("Обновить страницу и проверить новое положение задачи"):
            board_page.page.reload()
            board_page.expect_task_in_column(second_column["id"], task["title"])
        with allure.step("Проверить columnId через API"):
            column_id = wait_for_value(lambda: api.get_task(task["id"]).json()["columnId"], second_column["id"])
            assert column_id == second_column["id"]
