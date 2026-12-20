"""UI: проекты (UI-01, UI-02)."""
from typing import Iterator, List

import allure
import pytest

from api.client import YougileClient
from api.data_helpers import Entity, unique
from pages.projects_page import ProjectsPage


@pytest.fixture
def cleanup_titles(api: YougileClient) -> Iterator[List[str]]:
    """Названия проектов, созданных через UI; после теста удаляются через API."""
    titles: List[str] = []
    yield titles
    for title in titles:
        project_id = api.find_project_id_by_title(title)
        if project_id:
            api.delete_project(project_id)


@allure.epic("UI")
@allure.feature("Проекты")
@pytest.mark.ui
class TestProjectsUi:

    @allure.title("UI-01 Создание проекта")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_create_project(self, projects_page: ProjectsPage, api: YougileClient,
                            cleanup_titles: List[str]) -> None:
        title = unique("UI проект")
        cleanup_titles.append(title)
        projects_page.open_projects()
        projects_page.create_project(title)
        projects_page.expect_project_visible(title)
        with allure.step("Проверить через API, что проект создан"):
            assert api.find_project_id_by_title(title) is not None

    @allure.title("UI-02 Переименование проекта")
    def test_rename_project(self, projects_page: ProjectsPage, api: YougileClient, project: Entity) -> None:
        new_title = unique("Проект QA")
        projects_page.open_projects()
        projects_page.rename_project(project["title"], new_title)
        projects_page.expect_project_visible(new_title)
        with allure.step("Обновить страницу и проверить, что название сохранилось"):
            projects_page.page.reload()
            projects_page.expect_project_visible(new_title)
        with allure.step("Проверить название через API"):
            assert api.get_project(project["id"]).json()["title"] == new_title
