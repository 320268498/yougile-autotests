"""Клиент YouGile REST API v2 (https://ru.yougile.com/api-v2)."""
import re
from typing import Any, Dict, Optional

import allure
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

Json = Dict[str, Any]

_EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
_PASSWORD = re.compile(r"""(['"]password['"]\s*:\s*['"])[^'"]*""")


def mask_secrets(text: str) -> str:
    """Скрывает e-mail и пароль в тексте, который попадает в отчёт Allure."""
    return _PASSWORD.sub(r"\1***", _EMAIL.sub("***@***", text))


class YougileClient:
    """Обёртка над requests.Session с методами для проектов, досок, колонок и задач.

    Методы возвращают requests.Response, чтобы в тестах можно было проверять
    и статус-код, и тело ответа (в том числе для негативных проверок).
    Удаление объектов в YouGile делается через PUT с полем ``deleted: true``.
    """

    def __init__(self, api_url: str, token: Optional[str] = None, timeout_ms: int = 15000) -> None:
        self.api_url = api_url.rstrip("/")
        self.timeout = timeout_ms / 1000
        self.session = requests.Session()
        self.session.headers.update({"Content-Type": "application/json"})
        # Лимит API — 50 запросов в минуту на компанию. При ответе 429 запрос
        # повторяется с экспоненциальной задержкой (с учётом заголовка Retry-After).
        retry = Retry(total=3, status_forcelist=[429], backoff_factor=5,
                      allowed_methods=None, raise_on_status=False, respect_retry_after_header=True)
        self.session.mount("https://", HTTPAdapter(max_retries=retry))
        if token:
            self.set_token(token)

    def set_token(self, token: str) -> None:
        """Устанавливает заголовок Authorization: Bearer <ключ>."""
        self.session.headers["Authorization"] = f"Bearer {token}"

    def request(self, method: str, path: str, json: Optional[Json] = None,
                params: Optional[Json] = None) -> requests.Response:
        """Выполняет запрос и прикладывает его к шагу Allure."""
        url = f"{self.api_url}{path}"
        with allure.step(f"{method} {path}"):
            response = self.session.request(method, url, json=json, params=params, timeout=self.timeout)
            allure.attach(
                mask_secrets(f"{method} {url}\nТело: {json}\n\nСтатус: {response.status_code}\nОтвет: {response.text}"),
                name="HTTP",
                attachment_type=allure.attachment_type.TEXT,
            )
        return response

    # --- Авторизация ---
    def get_companies(self, login: str, password: str) -> requests.Response:
        """POST /auth/companies — список компаний пользователя."""
        return self.request("POST", "/auth/companies", json={"login": login, "password": password})

    def create_key(self, login: str, password: str, company_id: str) -> requests.Response:
        """POST /auth/keys — создать ключ API (не более 30 ключей на аккаунт)."""
        return self.request("POST", "/auth/keys",
                            json={"login": login, "password": password, "companyId": company_id})

    # --- Пользователи ---
    def get_me(self) -> requests.Response:
        """GET /users/me — владелец ключа API."""
        return self.request("GET", "/users/me")

    # --- Проекты ---
    def create_project(self, title: Optional[str], **fields: Any) -> requests.Response:
        """POST /projects. Если title=None, поле не передаётся (для негативной проверки)."""
        body: Json = dict(fields)
        if title is not None:
            body["title"] = title
        return self.request("POST", "/projects", json=body)

    def get_project(self, project_id: str) -> requests.Response:
        """GET /projects/{id}."""
        return self.request("GET", f"/projects/{project_id}")

    def list_projects(self, **params: Any) -> requests.Response:
        """GET /projects — ответ {paging, content}."""
        return self.request("GET", "/projects", params=params)

    def update_project(self, project_id: str, **fields: Any) -> requests.Response:
        """PUT /projects/{id}."""
        return self.request("PUT", f"/projects/{project_id}", json=fields)

    def delete_project(self, project_id: str) -> requests.Response:
        """Удаление проекта: PUT /projects/{id} с deleted=true."""
        return self.update_project(project_id, deleted=True)

    # --- Доски ---
    def create_board(self, title: str, project_id: str) -> requests.Response:
        """POST /boards."""
        return self.request("POST", "/boards", json={"title": title, "projectId": project_id})

    def get_board(self, board_id: str) -> requests.Response:
        """GET /boards/{id}."""
        return self.request("GET", f"/boards/{board_id}")

    def list_boards(self, project_id: str) -> requests.Response:
        """GET /boards?projectId=..."""
        return self.request("GET", "/boards", params={"projectId": project_id})

    def update_board(self, board_id: str, **fields: Any) -> requests.Response:
        """PUT /boards/{id}."""
        return self.request("PUT", f"/boards/{board_id}", json=fields)

    # --- Колонки ---
    def create_column(self, title: str, board_id: str) -> requests.Response:
        """POST /columns."""
        return self.request("POST", "/columns", json={"title": title, "boardId": board_id})

    def get_column(self, column_id: str) -> requests.Response:
        """GET /columns/{id}."""
        return self.request("GET", f"/columns/{column_id}")

    def list_columns(self, board_id: str) -> requests.Response:
        """GET /columns?boardId=..."""
        return self.request("GET", "/columns", params={"boardId": board_id})

    def update_column(self, column_id: str, **fields: Any) -> requests.Response:
        """PUT /columns/{id}."""
        return self.request("PUT", f"/columns/{column_id}", json=fields)

    # --- Задачи ---
    def create_task(self, title: str, column_id: Optional[str] = None, **fields: Any) -> requests.Response:
        """POST /tasks."""
        body: Json = {"title": title, **fields}
        if column_id:
            body["columnId"] = column_id
        return self.request("POST", "/tasks", json=body)

    def get_task(self, task_id: str) -> requests.Response:
        """GET /tasks/{id}."""
        return self.request("GET", f"/tasks/{task_id}")

    def list_tasks(self, column_id: str) -> requests.Response:
        """GET /tasks?columnId=..."""
        return self.request("GET", "/tasks", params={"columnId": column_id})

    def update_task(self, task_id: str, **fields: Any) -> requests.Response:
        """PUT /tasks/{id}."""
        return self.request("PUT", f"/tasks/{task_id}", json=fields)

    def delete_task(self, task_id: str) -> requests.Response:
        """Удаление задачи: PUT /tasks/{id} с deleted=true."""
        return self.update_task(task_id, deleted=True)

    # --- Вспомогательное ---
    def find_project_id_by_title(self, title: str) -> Optional[str]:
        """Ищет id проекта по точному названию (для очистки после UI-тестов)."""
        response = self.list_projects(title=title)
        if response.status_code != 200:
            return None
        for project in response.json().get("content", []):
            if project.get("title") == title and not project.get("deleted"):
                return str(project["id"])
        return None


def obtain_api_key(api_url: str, login: str, password: str, company_id: Optional[str] = None,
                   timeout_ms: int = 15000) -> str:
    """Получает новый ключ API: при необходимости узнаёт id первой компании."""
    client = YougileClient(api_url, timeout_ms=timeout_ms)
    if not company_id:
        companies = client.get_companies(login, password)
        companies.raise_for_status()
        company_id = str(companies.json()["content"][0]["id"])
    response = client.create_key(login, password, company_id)
    response.raise_for_status()
    return str(response.json()["key"])
