"""Страница «Проекты компании»."""
import allure
from playwright.sync_api import Locator, expect

from pages.base_page import BasePage
from pages.locators import MainLocators, ProjectsLocators


class ProjectsPage(BasePage):
    """Создание и переименование проектов."""

    def project_card(self, title: str) -> Locator:
        """Карточка проекта на странице проектов по названию."""
        return self.page.locator(ProjectsLocators.PROJECT_CARD).filter(has_text=title)

    def sidebar_project(self, title: str) -> Locator:
        """Проект в левой панели по названию."""
        return self.page.locator(MainLocators.PROJECT_ITEM).filter(has_text=title)

    def open_projects(self) -> None:
        """Открывает «Моя компания» с панелью «Проекты компании»."""
        with allure.step("Открыть «Проекты компании»"):
            self.open("/team/")
            self.expect_logged_in()
            self.page.locator(ProjectsLocators.MY_COMPANY_ITEM).click()
            expect(self.page.locator(ProjectsLocators.PANEL)).to_be_visible()

    def create_project(self, title: str) -> None:
        """Создаёт проект через кнопку «Добавить проект»."""
        with allure.step(f"Создать проект «{title}»"):
            self.page.get_by_text(ProjectsLocators.ADD_PROJECT_TEXT, exact=True).first.click()
            self.page.get_by_text(ProjectsLocators.PROJECT_TYPE_TASKS_TEXT, exact=True).click()
            title_input = self.page.get_by_placeholder(ProjectsLocators.NEW_PROJECT_TITLE_PLACEHOLDER)
            expect(title_input).to_be_visible()
            title_input.fill(title)
            with self.wait_for_save():
                self.page.get_by_text(ProjectsLocators.NEW_PROJECT_SUBMIT_TEXT, exact=True).click()

    def rename_project(self, old_title: str, new_title: str) -> None:
        """Переименовывает проект через меню карточки."""
        with allure.step(f"Переименовать проект «{old_title}» в «{new_title}»"):
            card = self.project_card(old_title)
            card.hover()
            card.locator(ProjectsLocators.PROJECT_CARD_MENU).click()
            self.page.get_by_text(ProjectsLocators.RENAME_MENU_TEXT, exact=True).click()
            popup = self.page.locator(ProjectsLocators.RENAME_POPUP)
            expect(popup).to_be_visible()
            field = popup.locator("input")
            field.fill(new_title)
            with self.wait_for_save():
                popup.get_by_text(ProjectsLocators.SAVE_TEXT, exact=True).click()

    def expect_project_visible(self, title: str) -> None:
        """Проверяет, что проект отображается в левой панели."""
        with allure.step(f"Проверить, что проект «{title}» отображается"):
            expect(self.sidebar_project(title).first).to_be_visible()
