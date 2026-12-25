"""Фикстуры UI-тестов (pytest-playwright)."""
from pathlib import Path
from typing import Any, Dict, Generator, Iterator

import allure
import pytest
from playwright.sync_api import Browser, Page, expect

from config.config import Settings
from pages.board_page import BoardPage
from pages.login_page import LoginPage
from pages.projects_page import ProjectsPage
from pages.task_panel import TaskPanel


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item: pytest.Item, call: pytest.CallInfo) -> Generator[None, Any, None]:
    """Сохраняет результат шага теста, чтобы приложить скриншот при падении."""
    outcome = yield
    report = outcome.get_result()
    setattr(item, f"rep_{report.when}", report)


@pytest.fixture(scope="session")
def browser_type_launch_args(browser_type_launch_args: Dict[str, Any], settings: Settings) -> Dict[str, Any]:
    """Режим headless из .env (флаг --headed по-прежнему работает)."""
    headless = settings.headless and browser_type_launch_args.get("headless", True)
    return {**browser_type_launch_args, "headless": headless}


@pytest.fixture(scope="session")
def auth_state(browser: Browser, settings: Settings, tmp_path_factory: pytest.TempPathFactory) -> str:
    """Один вход через UI на всю сессию; состояние (cookies + localStorage) сохраняется в файл."""
    if not settings.has_credentials:
        pytest.skip("Не заданы LOGIN/PASSWORD в .env")
    expect.set_options(timeout=settings.timeout)
    context = browser.new_context(locale="ru-RU")
    page = context.new_page()
    page.set_default_timeout(settings.timeout)
    login_page = LoginPage(page)
    login_page.open_login()
    login_page.login(settings.login, settings.password)
    login_page.expect_logged_in()
    state_path: Path = tmp_path_factory.mktemp("auth") / "state.json"
    context.storage_state(path=str(state_path))
    context.close()
    return str(state_path)


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args: Dict[str, Any], auth_state: str) -> Dict[str, Any]:
    """Каждый тест получает новый контекст браузера, уже авторизованный."""
    return {
        **browser_context_args,
        "storage_state": auth_state,
        "locale": "ru-RU",
        "viewport": {"width": 1600, "height": 900},
    }


@pytest.fixture
def ui_page(page: Page, settings: Settings, request: pytest.FixtureRequest) -> Iterator[Page]:
    """Страница с таймаутами из .env; при падении теста — скриншот в Allure."""
    page.set_default_timeout(settings.timeout)
    expect.set_options(timeout=settings.timeout)
    yield page
    report = getattr(request.node, "rep_call", None)
    if report is not None and report.failed:
        allure.attach(page.screenshot(full_page=True), name="Скриншот при падении",
                      attachment_type=allure.attachment_type.PNG)


@pytest.fixture
def projects_page(ui_page: Page) -> ProjectsPage:
    return ProjectsPage(ui_page)


@pytest.fixture
def board_page(ui_page: Page) -> BoardPage:
    return BoardPage(ui_page)


@pytest.fixture
def task_panel(ui_page: Page) -> TaskPanel:
    return TaskPanel(ui_page)
