"""Доска проекта."""
import allure
from playwright.sync_api import Locator, expect

from pages.base_page import BasePage
from pages.locators import BoardLocators


class BoardPage(BasePage):
    """Доски, колонки и карточки задач."""

    @property
    def board_view(self) -> Locator:
        return self.page.locator(BoardLocators.BOARD_VIEW)

    def column(self, column_id: str) -> Locator:
        """Колонка по id из API."""
        return self.page.locator(BoardLocators.COLUMN_BY_ID.format(column_id=column_id))

    def column_by_title(self, title: str) -> Locator:
        """Колонка по названию."""
        return self.page.locator(BoardLocators.COLUMN).filter(has_text=title)

    def task_card(self, task_id: str) -> Locator:
        """Карточка задачи по id из API."""
        return self.page.locator(BoardLocators.TASK_CARD_BY_ID.format(task_id=task_id))

    def task_card_by_title(self, title: str) -> Locator:
        """Карточка задачи по названию."""
        return self.page.locator(BoardLocators.TASK_CARD).filter(has_text=title)

    def expect_board_opened(self) -> None:
        """Ждёт, пока доска отрисуется."""
        expect(self.board_view).to_be_visible()

    def create_board(self, title: str) -> None:
        """Создаёт новую доску через «+» у вкладок досок."""
        with allure.step(f"Создать доску «{title}»"):
            self.page.locator(BoardLocators.ADD_BOARD_BUTTON).click()
            self.page.get_by_text(BoardLocators.BOARD_TYPE_TASKS_TEXT, exact=True).click()
            field = self.page.get_by_placeholder(BoardLocators.NEW_BOARD_TITLE_PLACEHOLDER)
            expect(field).to_be_visible()
            field.fill(title)
            with self.wait_for_save():
                field.press("Enter")

    def expect_board_tab(self, title: str) -> None:
        """Проверяет, что вкладка доски с названием отображается."""
        with allure.step(f"Проверить вкладку доски «{title}»"):
            tab = self.page.locator(BoardLocators.BOARD_TAB).and_(self.page.get_by_title(title, exact=True))
            expect(tab).to_be_visible()

    def add_task(self, column_id: str, title: str) -> None:
        """Добавляет задачу в колонку."""
        with allure.step(f"Добавить задачу «{title}» в колонку"):
            column = self.column(column_id)
            expect(column).to_be_visible()
            column.get_by_text(BoardLocators.ADD_TASK_TEXT, exact=True).click()
            field = self.page.locator(BoardLocators.NEW_TASK_INPUT)
            expect(field).to_be_visible()
            field.fill(title)
            with self.wait_for_save():
                field.press("Enter")

    def expect_task_in_column(self, column_id: str, title: str) -> None:
        """Проверяет, что карточка задачи с названием есть в колонке."""
        with allure.step(f"Проверить, что задача «{title}» в колонке"):
            card = self.column(column_id).locator(BoardLocators.TASK_CARD).filter(has_text=title)
            expect(card).to_be_visible()

    def complete_task(self, task_id: str) -> None:
        """Отмечает задачу выполненной через меню карточки."""
        with allure.step("Отметить задачу выполненной"):
            card = self.task_card(task_id)
            expect(card).to_be_visible()
            card.hover()
            card.locator(BoardLocators.TASK_CARD_MENU).click()
            with self.wait_for_save():
                self.page.get_by_text(BoardLocators.MENU_COMPLETE_TEXT, exact=True).click()

    def move_task(self, task_id: str, target_column_id: str) -> None:
        """Перетаскивает карточку задачи в другую колонку."""
        with allure.step("Перетащить задачу в другую колонку"):
            card = self.task_card(task_id)
            target = self.column(target_column_id)
            expect(card).to_be_visible()
            expect(target).to_be_visible()
            with self.wait_for_save():
                card.drag_to(target)

    def open_task(self, task_id: str) -> None:
        """Открывает задачу в правой панели кликом по карточке.

        Клик по самому названию включает его редактирование, поэтому кликаем
        по нижней части карточки (под названием).
        """
        with allure.step("Открыть задачу"):
            card = self.task_card(task_id)
            expect(card).to_be_visible()
            box = card.bounding_box()
            assert box is not None, "Карточка задачи не отрисована"
            card.click(position={"x": 40, "y": box["height"] - 10})
