# Автотесты YouGile (UI + API)

Дипломный проект по автоматизации тестирования сервиса управления проектами
[YouGile](https://ru.yougile.com): проекты, доски, колонки и задачи через веб-интерфейс и
[REST API v2](https://ru.yougile.com/api-v2).

## Стек

- Python 3.11+
- pytest
- requests — API-тесты
- Playwright + pytest-playwright — UI-тесты (паттерн Page Object)
- Allure — отчёты
- python-dotenv — настройки через `.env`

## Структура

```
yougile-autotests/
├── api/
│   ├── client.py          # YougileClient: методы для проектов, досок, колонок, задач
│   └── data_helpers.py    # генерация уникальных имён тестовых данных
├── config/
│   └── config.py          # типизированные настройки (dataclass) из .env
├── pages/
│   ├── locators.py        # ВСЕ UI-локаторы в одном месте
│   ├── base_page.py
│   ├── login_page.py
│   ├── projects_page.py
│   ├── board_page.py
│   └── task_panel.py
├── tests/
│   ├── api/               # API-тесты (позитивные и негативные)
│   └── ui/                # UI-тесты + фикстуры авторизации
├── conftest.py            # фикстуры: ключ API, клиент, проект/доска/колонка/задача
├── pytest.ini
├── requirements.txt
└── .env.example
```

Тестовые данные создаются через API в фикстурах и удаляются после теста (`PUT … {"deleted": true}`),
поэтому тесты независимы и их можно запускать в любом порядке.

## Установка

```bash
git clone https://github.com/320268498/yougile-autotests.git
cd yougile-autotests
python -m venv .venv
# Windows:
.venv\Scripts\activate
# Linux / macOS:
source .venv/bin/activate
pip install -r requirements.txt
playwright install
```

## Настройка `.env`

Скопируйте `.env.example` в `.env` и заполните:

| Переменная | Описание |
|------------|----------|
| `BASE_URL` | адрес веб-приложения, по умолчанию `https://ru.yougile.com` |
| `API_URL` | адрес API, по умолчанию `https://ru.yougile.com/api-v2` |
| `LOGIN`, `PASSWORD` | e-mail и пароль тестового аккаунта YouGile |
| `COMPANY_ID` | id компании (необязательно, иначе берётся первая) |
| `API_KEY` | готовый ключ API (рекомендуется: на аккаунт можно создать не более 30 ключей) |
| `HEADLESS` | `true` — браузер без окна, `false` — с окном |
| `TIMEOUT` | таймаут ожиданий в мс (по умолчанию 30000; в .env.example — 30000, YouGile бывает медленным) |

Ключ API можно получить в Postman (запрос «Получить ключ API») или запросом `POST /auth/keys`.
Файл `.env` добавлен в `.gitignore`. Храните его только на своём компьютере. При загрузке через сайт GitHub выбирайте только шаблон `.env.example` без настоящих данных.

## Запуск

```bash
pytest -m api          # только API-тесты
pytest -m ui           # только UI-тесты
pytest                 # все тесты
pytest -m ui --headed  # UI-тесты с открытым окном браузера
pytest -m ui --browser firefox   # другой браузер
```

> Ограничение API: не более 50 запросов в минуту на компанию. Клиент сам повторяет запрос при ответе 429.

## Отчёт Allure

Результаты складываются в `allure-results` автоматически (см. `pytest.ini`).

```bash
allure serve allure-results
```

(нужен установленный [Allure CLI](https://allurereport.org/docs/install/)).
Без Java можно собрать отчёт через Allure 3 на Node.js:

```bash
npx allure generate allure-results -o allure-report
npx allure open allure-report
```

## UI-локаторы

Все локаторы находятся в `pages/locators.py` и сверены с живым интерфейсом.
Если интерфейс YouGile изменится, правится только этот файл.

YouGile сначала показывает изменение в браузере, а на сервер отправляет его через WebSocket.
Поэтому действия, которые что-то меняют (создать доску, переименовать проект и т.п.), обёрнуты
в `wait_for_save()` из `pages/base_page.py`: тест ждёт ответ сервера `commit-response` с `result: ok`
и только потом обновляет страницу или проверяет данные через API. Фиксированных задержек в тестах нет;
если REST API отдаёт изменение из UI с небольшим опозданием, значение опрашивается до 10 с
(`wait_for_value()` из `api/data_helpers.py`).

Автор: Laizzy
