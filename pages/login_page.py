"""Страница входа."""
import allure
from playwright.sync_api import Locator, expect

from pages.base_page import BasePage
from pages.locators import LoginLocators


class LoginPage(BasePage):
    """Вход по e-mail и паролю."""

    @property
    def email_input(self) -> Locator:
        return self.page.get_by_placeholder(LoginLocators.EMAIL_PLACEHOLDER)

    @property
    def password_input(self) -> Locator:
        return self.page.get_by_placeholder(LoginLocators.PASSWORD_PLACEHOLDER)

    @property
    def submit_button(self) -> Locator:
        return self.page.locator(LoginLocators.FORM).get_by_text(LoginLocators.SUBMIT_TEXT, exact=True)

    @property
    def error_message(self) -> Locator:
        return self.page.locator(LoginLocators.ERROR)

    def open_login(self) -> None:
        """Открывает страницу входа и ждёт форму."""
        self.open(LoginLocators.PATH)
        expect(self.email_input).to_be_visible()

    def login(self, email: str, password: str) -> None:
        """Заполняет форму и нажимает «Войти»."""
        with allure.step("Войти под тестовым пользователем (e-mail и пароль из .env)"):
            self.email_input.fill(email)
            self.password_input.fill(password)
            self.submit_button.click()
