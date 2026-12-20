"""Базовый Page Object."""
from contextlib import contextmanager
from typing import Iterator, Optional, Union

import allure
from playwright.sync_api import Locator, Page, WebSocket, expect

from config.config import settings
from pages.locators import MainLocators, SyncLocators


class BasePage:
    """Общие методы для всех страниц."""

    def __init__(self, page: Page) -> None:
        self.page = page
        self.base_url = settings.base_url
        self._sync_socket: Optional[WebSocket] = None
        page.on("websocket", self._remember_sync_socket)

    def _remember_sync_socket(self, socket: WebSocket) -> None:
        """Запоминает WebSocket, через который YouGile сохраняет изменения на сервере."""
        if SyncLocators.SOCKET_URL_PART in socket.url:
            self._sync_socket = socket

    @staticmethod
    def _is_save_confirmed(payload: Union[str, bytes]) -> bool:
        """Кадр от сервера «изменения сохранены»: ["commit-response", {"result": "ok", ...}]."""
        return (isinstance(payload, str) and payload.startswith(SyncLocators.COMMIT_RESPONSE_PREFIX)
                and SyncLocators.COMMIT_OK in payload)

    @contextmanager
    def wait_for_save(self) -> Iterator[None]:
        """Ждёт, пока сервер подтвердит сохранение действия, выполненного внутри блока.

        Веб-приложение YouGile сначала показывает изменение локально, а на сервер
        отправляет его через WebSocket. Без этого ожидания обновление страницы или
        проверка через API могут произойти раньше, чем данные сохранятся.
        """
        socket = self._sync_socket
        assert socket is not None, "Не найдено WebSocket-соединение синхронизации YouGile"
        with socket.expect_event("framereceived", predicate=self._is_save_confirmed):
            yield

    def open(self, path: str = "/team/") -> None:
        """Открывает страницу по относительному пути."""
        with allure.step(f"Открыть {self.base_url}{path}"):
            self.page.goto(f"{self.base_url}{path}")

    def project_in_sidebar(self, project_id: str) -> Locator:
        """Пункт проекта в левой панели по его id."""
        return self.page.locator(MainLocators.PROJECT_ITEM_BY_ID.format(project_id=project_id))

    def open_project(self, project_id: str) -> None:
        """Открывает проект кликом в левой панели."""
        with allure.step(f"Открыть проект {project_id} в левой панели"):
            item = self.project_in_sidebar(project_id)
            expect(item).to_be_visible()
            item.click()

    def expect_logged_in(self) -> None:
        """Проверяет, что пользователь вошёл (видна левая панель)."""
        with allure.step("Проверить, что пользователь авторизован"):
            expect(self.page.locator(MainLocators.LEFT_SIDEBAR)).to_be_visible()

    def screenshot(self, name: str) -> None:
        """Прикладывает скриншот к отчёту Allure."""
        allure.attach(self.page.screenshot(full_page=True), name=name,
                      attachment_type=allure.attachment_type.PNG)
