# python-assistant — карта и правила

Сервис «Личный ассистент»: FastAPI + Jinja2 (SSR) + Telegram-бот, PostgreSQL.
UI — тёмный glassmorphism. Этот файл — короткий индекс; детали — в `docs/`.

## Быстрый старт

```powershell
cd D:\Artyom\coding\python-assistant
.\.venv\Scripts\python.exe main.py      # http://localhost:8000/
```

- Запускать из корня: `.env` читается из текущей папки.
- PostgreSQL 17: служба `postgresql-x64-17`, БД `personal_assistant`.
- Логины/пароли — только в `.env` (в git не попадают).

## Документация

| Документ | О чём |
|---|---|
| [docs/architecture.md](docs/architecture.md) | модули, поток запроса, маршруты, точки расширения |
| [docs/ui-style.md](docs/ui-style.md) | дизайн-система: токены, компоненты, правила, чек-лист страницы |
| [docs/database.md](docs/database.md) | схема, SQLAlchemy-слои, права PG15+, миграции |
| [docs/development.md](docs/development.md) | окружение, команды, проверки, git, известные проблемы |

## Папки и локальные правила

У каждой ключевой папки есть свой `AGENTS.md` — OpenCode подгружает его
автоматически при работе с файлами этой папки.

| Папка | Локальный контекст | Ответственность |
|---|---|---|
| `routers/` | [AGENTS.md](routers/AGENTS.md) | HTTP-маршруты по фичам |
| `db/` | [AGENTS.md](db/AGENTS.md) | модели, схемы, CRUD |
| `templates/` | [AGENTS.md](templates/AGENTS.md) | Jinja2-страницы |
| `static/` | [AGENTS.md](static/AGENTS.md) | стили и JS |
| `helpers/` | [AGENTS.md](helpers/AGENTS.md) | внешние API (погода, курсы) |
| `telegram_bot/` | [AGENTS.md](telegram_bot/AGENTS.md) | Telegram-бот |

Остальные модули: `main.py` (фабрика приложения и маршруты главной), `dependencies.py`
(FastAPI-зависимости), `config.py` (настройки, `City`, переводы),
`utils/decorators.py` (рендер), `docker-compose/`, `Dockerfile`.
Подробная карта — в `docs/architecture.md`.

## Принципы кода

- **SOLID.** Один модуль/класс — одна ответственность; зависимости приходят через
  параметры и `Depends`, а не создаются скрыто внутри функции. Расширяем поведение
  новыми зависимостями/функциями, а не правками во всех вызовах.
- **Тестируемость.** Composition root — `create_app()` в `main.py`; БД, бот и внешние
  сервисы внедряются через `app.state`/`dependencies.py`. `Weather`/`News` принимают
  `http_client`, `TelegramBot` — `bot`, `news`, `weather_factory`. Новые зависимости
  добавлять параметром с дефолтом, чтобы их можно было заменить фейком в тестах.
- **Сначала просто.** Начинать с самого простого решения без лишних слоёв. Если
  требование нельзя решить просто и однозначно — остановиться, объяснить варианты
  и спросить пользователя, а не достраивать абстракции самостоятельно.

## Тесты

Тесты — `pytest` + `TestClient` в `tests/`; тестовая БД — SQLite в памяти.
Приложение собирается через `create_app(...)` с фейками (`bot`, `db_engine`,
`weather_factory`, `news_factory`), внешние API и Telegram не вызываются.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest
```

Правила:

- Новая функция/фикс поведения — новый или обновлённый тест в `tests/`.
- Тесты не ходят в сеть, не используют рабочую PostgreSQL и не запускают Telegram-бота.
- Зависимости подменяются параметрами `create_app()`/конструкторов, а не
  monkeypatch-ем глобальных вызовов. Общие фейки и фикстуры — в `tests/conftest.py`.
- `requirements.txt` — прод-зависимости (полный freeze); `requirements-dev.txt` —
  `-r requirements.txt` + pytest/httpx2. Dev-пакеты в `requirements.txt` не добавлять.
- CI — `.github/workflows/tests.yml` (push в `master` и pull request).

## Главные правила

- **Коммиты делает только автор.** Агент не коммитит.
- `TODO` и `HANDOFF.md` — личные локальные файлы: не трогать, не коммитить.
- UI — только по `docs/ui-style.md`: токены, готовые компоненты, ванильный CSS/JS.
- Модалки — на уровне `<body>`, не внутри карточек с `transform`/`backdrop-filter`.
- Новые страницы — копия каркаса из `templates/index.html`, CSS в том же порядке.
- Пути к статике — абсолютные (`/static/...`), `<html lang="ru">`.
- Перед изменением — план по этапам; после — краткий отчёт.
