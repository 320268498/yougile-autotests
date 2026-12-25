"""UI: авторизация (предусловие для остальных тестов)."""
import allure
import pytest
from playwright.sync_api import Browser, expect

from config.config import Settings
from pages.login_page import LoginPage


@allure.epic("UI")
@allure.feature("Авторизация")
@pytest.mark.ui
@allure.title("Вход по e-mail и паролю")
@allure.severity(allure.severity_level.BLOCKER)
def test_login_success(browser: Browser, settings: Settings) -> None:
    if not settings.has_credentials:
        pytest.skip("Не заданы LOGIN/PASSWORD в .env")
    expect.set_options(timeout=settings.timeout)
    context = browser.new_context(locale="ru-RU")
    try:
        page = context.new_page()
        page.set_default_timeout(settings.timeout)
        login_page = LoginPage(page)
        login_page.open_login()
        login_page.login(settings.login, settings.password)
        login_page.expect_logged_in()
    finally:
        context.close()
