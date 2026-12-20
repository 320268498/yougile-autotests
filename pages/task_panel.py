"""Окно открытой задачи."""
import allure
from playwright.sync_api import Locator, expect

from pages.base_page import BasePage
from pages.locators import TaskPanelLocators


class TaskPanel(BasePage):
    """Правая панель открытой задачи: название, вкладка «Описание»."""

    @property
    def header(self) -> Locator:
        """Шапка панели задачи (название, номер, вкладки)."""
        return self.page.locator(TaskPanelLocators.PANEL_HEADER)

    @property
    def description(self) -> Locator:
        """Редактор описания на вкладке «Описание»."""
        return self.page.locator(TaskPanelLocators.DESCRIPTION_EDITOR).filter(visible=True)

    def expect_opened(self, title: str) -> None:
        """Проверяет, что открыта нужная задача."""
        with allure.step(f"Проверить, что открыта задача «{title}»"):
            expect(self.header).to_contain_text(title)

    def open_description(self) -> None:
        """Переключается на вкладку «Описание»."""
        with allure.step("Открыть вкладку «Описание»"):
            self.page.locator(TaskPanelLocators.DESCRIPTION_TAB).click()

    def set_description(self, text: str) -> None:
        """Вводит описание задачи и сохраняет его."""
        with allure.step(f"Ввести и сохранить описание «{text}»"):
            self.open_description()
            self.page.get_by_text(TaskPanelLocators.EDIT_DESCRIPTION_TEXT, exact=True).click()
            editor = self.description
            expect(editor).to_have_attribute("contenteditable", "true")
            editor.fill(text)
            with self.wait_for_save():
                self.page.get_by_role("button", name=TaskPanelLocators.SAVE_TEXT, exact=True).click()
            expect(editor).to_have_attribute("contenteditable", "false")

    def close(self) -> None:
        """Закрывает панель задачи клавишей Escape."""
        with allure.step("Закрыть панель задачи"):
            self.page.keyboard.press("Escape")
            expect(self.header).to_be_hidden()
