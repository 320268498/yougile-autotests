"""ВСЕ локаторы UI в одном месте.

Локаторы сверены с живым интерфейсом https://ru.yougile.com/team/ (DevTools, декабрь 2026).
Если интерфейс изменится — правьте только этот файл, Page Object'ы трогать не нужно.

Приоритет локаторов: data-testid → текст/placeholder → CSS-класс.
"""


class SyncLocators:
    """Признаки сохранения на сервере: изменения уходят через WebSocket (DevTools → Network → WS)."""

    SOCKET_URL_PART = "/data/ws"  # wss://yougile.com:8443/data/ws-native
    COMMIT_RESPONSE_PREFIX = '["commit-response"'  # ответ сервера на commit-request
    COMMIT_OK = '"result":"ok"'


class LoginLocators:
    """Страница входа https://ru.yougile.com/team/."""

    PATH = "/team/"  # адрес страницы входа
    FORM = "form.login-form"
    EMAIL_PLACEHOLDER = "example@mail.ru"  # placeholder поля E-mail
    PASSWORD_PLACEHOLDER = "Введите пароль"  # placeholder поля «Пароль»
    EMAIL_INPUT = 'input[type="email"], input[name="email"], input[name="login"]'  # запасной локатор
    PASSWORD_INPUT = 'input[type="password"]'  # запасной локатор
    SUBMIT_TEXT = "Войти"  # текст кнопки входа
    ERROR = ".login-error"  # блок ошибки «Неверный e-mail или пароль» (в тестах не используется, не сверялся)


class MainLocators:
    """Общие элементы приложения после входа."""

    LEFT_SIDEBAR = '[data-testid="left-sidebar"]'  # признак успешного входа
    PROJECTS_LIST = '[data-testid="projects-list"]'  # список проектов в левой панели
    # Пункт проекта в левой панели; data-itemid = id проекта из API
    PROJECT_ITEM_BY_ID = '[data-testid="project-item"][data-itemid="{project_id}"]'
    PROJECT_ITEM = '[data-testid="project-item"]'


class ProjectsLocators:
    """Страница «Проекты компании» и создание/переименование проекта."""

    PAGE_TITLE_TEXT = "Проекты компании"  # заголовок панели
    PANEL = '[data-testid="panel-company-projects"]'  # панель «Проекты компании»
    # Пункт «Моя компания» в левом меню: открывает страницу с панелью «Проекты компании»
    MY_COMPANY_ITEM = '[data-testid="my-company-item"]'
    ADD_PROJECT_TEXT = "Добавить проект"  # кнопка-ссылка над списком
    PROJECT_TYPE_TASKS_TEXT = "Проект с задачами"  # пункт меню выбора типа проекта
    ADD_PROJECT_CARD = '[data-testid="add-project-card"]'  # карточка «+»
    NEW_PROJECT_TITLE_PLACEHOLDER = "Введите название проекта…"  # символ «…» — один знак
    NEW_PROJECT_SUBMIT_TEXT = "Добавить проект с задачами"  # кнопка сохранения в окне
    PROJECT_CARD = '[data-testid="project-card"]'
    PROJECT_TITLE = '[data-testid="project-title"]'
    PROJECT_CARD_MENU = '[data-testid="project-card-menu-button"]'  # кнопка «⋯»
    RENAME_MENU_TEXT = "Переименовать"  # пункт меню
    RENAME_POPUP = '[data-testid="edit-title-project-popup"]'  # окно переименования
    SAVE_TEXT = "Сохранить"  # кнопка в окне переименования


class BoardLocators:
    """Доска проекта: вкладки досок, колонки, карточки задач."""

    BOARD_VIEW = '[data-testid="board-view"]'
    ADD_BOARD_BUTTON = '[data-testid="add-new-board"]'  # «+» рядом с вкладками досок
    BOARD_TYPE_TASKS_TEXT = "Доска с задачами"  # пункт меню выбора типа доски
    NEW_BOARD_TITLE_PLACEHOLDER = "Название доски…"  # textarea на новой вкладке
    BOARD_TAB = '[data-testid="board-tab"]'  # вкладка доски, атрибут title = название
    COLUMN = '[data-testid="board-column"]'
    COLUMN_BY_ID = '[data-testid="board-column"][data-column-id="{column_id}"]'
    ADD_COLUMN_TEXT = "Создать колонку"
    ADD_TASK_TEXT = "Добавить задачу"  # кнопка внизу колонки
    NEW_TASK_INPUT = '[data-testid="board-task-input-name"]'  # поле названия задачи
    TASK_CARD = '[data-testid="board-task-card"]'
    TASK_CARD_BY_ID = '[data-testid="board-task-card"][data-task-id="{task_id}"]'
    TASK_CARD_TITLE = '[data-testid="board-task-title"]'
    TASK_CARD_MENU = '[data-testid="board-task-menu"]'  # «⋯» на карточке
    MENU_COMPLETE_TEXT = "Отметить выполненной"  # пункт меню карточки
    MENU_UNCOMPLETE_TEXT = "Выполнена"  # тот же пункт у выполненной задачи


class TaskPanelLocators:
    """Окно (панель) открытой задачи."""

    # Задача открывается в правой панели при клике по карточке (клик по названию — правка названия)
    PANEL_HEADER = '[data-testid="right-pane-header"]'  # шапка панели: название задачи и вкладки
    DESCRIPTION_TAB = '[data-testid="board-tab"][data-tab-id="description"]'  # вкладка «Описание»
    EDIT_DESCRIPTION_TEXT = "Редактировать описание"
    SAVE_TEXT = "Сохранить"
    DESCRIPTION_EDITOR = ".ck-editor__editable"  # редактор CKEditor (после сохранения — только чтение)
