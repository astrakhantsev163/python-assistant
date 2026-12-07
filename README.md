# Personal Assistant

Личный ассистент на Python: веб-сервис и Telegram-бот с прогнозом погоды,
курсами валют и списком избранных докторов.

Веб-интерфейс — тёмная тема в стиле glassmorphism, адаптивная вёрстка.
Бэкенд — FastAPI с серверным рендерингом Jinja2 и PostgreSQL для данных докторов.

## Возможности

- **Погода** — прогноз на 21 час (7 точек) для городов из справочника,
  выбор города на сайте и в боте, русские названия дней и явлений.
- **Курсы валют** — USD/EUR к рублю через exchangerate-api.
- **Доктора** — список избранных специалистов: добавление и удаление,
  данные хранятся в PostgreSQL.
- **Telegram-бот** — `/start`, «Показать погоду», «Получить новости», `/stop`.
- **Единый UI** — дизайн-токены, стеклянные панели, модалки, мобильное меню.

## Стек

`Python` · `FastAPI` · `Jinja2` · `SQLAlchemy` · `PostgreSQL` ·
`pyTelegramBotAPI` · `requests` · `pydantic-settings` · `uvicorn`

## Быстрый старт

Требования: Python 3.11+ (локально проверено на 3.14) и PostgreSQL 15+
(проверено на 17). Команды ниже — для Windows PowerShell.

```powershell
git clone https://github.com/astrakhantsev163/python-assistant.git
cd python-assistant
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### Настройки `.env`

Создайте `.env` в корне проекта (файл в `.gitignore`, в репозиторий не попадает):

```ini
# Telegram
BOT_TOKEN=<токен бота>
# OpenWeatherMap
API_KEY=<ключ>
DEFAULT_CITY=Санкт-Петербург
# exchangerate-api (можно оставить пустым — курсы покажут «Нет данных»)
USD_TOKEN=
# PostgreSQL
POSTGRES_USER=admin
POSTGRES_PASS=<пароль>
DB_HOST=localhost
DB_NAME=personal_assistant
```

### База данных

```powershell
psql -U postgres -c "CREATE ROLE admin LOGIN PASSWORD '<пароль>';"
psql -U postgres -c "CREATE DATABASE personal_assistant OWNER admin;"
```

Роль должна быть владельцем БД: в PostgreSQL 15+ у схемы `public` отозван
`CREATE` у PUBLIC, иначе создание таблицы `doctors` упадёт. Альтернатива —
`GRANT ALL ON SCHEMA public TO admin;` в самой БД.

Таблицы создаются автоматически при старте (`create_all` в `lifespan` в `main.py`).

### Запуск

```powershell
.\.venv\Scripts\python.exe main.py
```

- Веб: <http://localhost:8000/>
- uvicorn с autoreload, Telegram-бот стартует в фоновом потоке.
- Запускать из корня проекта: `.env` читается из текущей папки.

### Docker (опционально)

В репозитории есть `docker-compose/deploy.yml` (app + `postgres:14`).
Основной локальный сценарий — venv + установленный PostgreSQL; Docker локально
не проверялся.

### Тесты

```powershell
pip install -r requirements-dev.txt
pytest
```

Тесты используют pytest и `TestClient`, тестовую SQLite в памяти и заглушки
внешних API; рабочая PostgreSQL и Telegram-бот не нужны. CI — GitHub Actions.

## Маршруты

| Метод | Путь | Назначение |
|---|---|---|
| GET | `/` | Главная: курсы и прогноз для города по умолчанию |
| GET | `/health` | Проверка доступности приложения |
| GET | `/weather?city=<город>` | Прогноз для выбранного города |
| GET | `/doctors/` | Список докторов |
| POST | `/doctors/add-doctor` | Добавить доктора |
| POST | `/doctors/delete-doctor` | Удалить доктора |

## Telegram-бот

- `/start` — приветствие и главное меню.
- «Показать погоду» → выбор города → прогноз.
- «Получить новости» — курсы USD/EUR.
- `/stop` — завершение работы с ботом.

## Структура проекта

```
main.py              # FastAPI, lifespan (БД и бот), маршруты главной и погоды
config.py            # настройки из .env, справочник городов, переводы
routers/             # HTTP-маршруты по фичам (doctors)
db/                  # SQLAlchemy: модели, схемы, CRUD
helpers/             # погода и курсы валют
telegram_bot/        # Telegram-бот
templates/           # Jinja2-страницы
static/              # CSS и JS
tests/               # pytest: конфиг, CRUD, страницы, lifespan
docs/                # архитектура, UI-гайд, БД, разработка
```

## Документация

- [docs/architecture.md](docs/architecture.md) — модули, поток запроса, маршруты.
- [docs/ui-style.md](docs/ui-style.md) — дизайн-система и правила UI.
- [docs/database.md](docs/database.md) — схема БД и миграции.
- [docs/development.md](docs/development.md) — окружение, проверки, известные проблемы.
- [AGENTS.md](AGENTS.md) — краткая карта проекта для ИИ-агентов.

## Известные ограничения

- Пустой `USD_TOKEN` → «Нет данных» вместо курсов.
- Docker-образ не проверялся локально (Docker не установлен).
