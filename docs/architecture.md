# Архитектура

## Обзор

Монолит на FastAPI с серверным рендерингом Jinja2. HTTP-страницы и Telegram-бот
работают в одном процессе: бот запускается отдельным daemon-потоком на startup.
База — PostgreSQL через SQLAlchemy (синхронный psycopg2).

```
Браузер ──> uvicorn/FastAPI ──> route ──> декоратор контекста ──> Jinja2 ──> HTML
                                   └────> SQLAlchemy ──> PostgreSQL

Telegram ──> telebot polling (поток) ──> helpers (погода/курсы) ──> ответ
```

## Модули

| Путь | Ответственность |
|---|---|
| `main.py` | FastAPI, монтирование `/static`, маршруты главной и погоды, поток бота, uvicorn |
| `config.py` | `Settings` из `.env`, `Postgres.DATABASE_URL`, `City` (RU/EN), `Translations` |
| `routers/doctors.py` | Маршруты `/doctors`; `create_all` при импорте |
| `db/postgres.py` | `engine`, `SessionLocal`, `Base`, `get_postgres()` |
| `db/models/` | SQLAlchemy-модели |
| `db/schemas/` | Pydantic-схемы |
| `db/cruds/` | Запросы к БД |
| `helpers/weather.py` | `Weather` — 7 точек прогноза OpenWeatherMap |
| `helpers/news.py` | `News` — курсы USD/EUR через exchangerate-api |
| `helpers/scheduler.py` | Пустой задел под планировщик |
| `telegram_bot/telegram_bot.py` | `TelegramBot`: /start, погода, курсы, /stop |
| `utils/decorators.py` | `render_main_template`, `render_doctors` — общий контекст + Jinja2 |
| `templates/` | Jinja2-страницы |
| `static/` | CSS, JS, favicon |

## Маршруты

| Метод | Путь | Назначение |
|---|---|---|
| GET | `/` | Главная: курсы + прогноз для `DEFAULT_CITY` |
| GET | `/weather?city=<RU name>` | Главная с прогнозом для города, ставит cookie |
| GET | `/doctors/` | Список докторов |
| POST | `/doctors/add-doctor` | Форма: `full_name`, `specialization`, `price`, `address` |
| POST | `/doctors/delete-doctor` | Форма: `doctor_id` |

## Поток запроса к странице

1. Маршрут в `main.py` или `routers/*.py` принимает `Request`.
2. Обёртка из `utils/decorators.py`:
   - `render_main_template` — курсы валют, дата, `city_choices`, `selected_city`;
   - `render_doctors` — читает докторов через CRUD и добавляет `doctors`.
3. Функция маршрута возвращает **dict** с данными контекста.
4. Декоратор рендерит Jinja2-шаблон и возвращает `TemplateResponse`.

Требования декораторов: `request` обязателен в аргументах, возвращаемое значение —
dict. Каталог шаблонов относительный (`templates`), поэтому запуск только из корня
проекта.

## Startup / shutdown

- `@app.on_event("startup")` — старт потока `TelegramBot.run_bot()`.
- `@app.on_event("shutdown")` — `stop_bot()`.
- Импорт `routers.doctors` в `main.py` выполняет `create_all`; при старте таблица
  `doctors` уже существует.
- `on_event` устарел; при расширении стоит перейти на `lifespan`.

## Внешние интеграции

| Сервис | Модуль | Настройки | Особенности |
|---|---|---|---|
| OpenWeatherMap | `helpers/weather.py` | `API_KEY`, `FORECAST_URL` | `cnt=7`, `lru_cache(maxsize=10)`, русские дни/описания |
| exchangerate-api | `helpers/news.py` | `USD_TOKEN` | при пустом токене данные не приходят |
| Telegram Bot API | `telegram_bot/` | `BOT_TOKEN` | `telebot` (pyTelegramBotAPI) |

## Точки расширения

- Новый раздел сайта: `routers/<feature>.py` + шаблон + `app.include_router`.
- Новая сущность БД: `db/models`, `db/schemas`, `db/cruds` + миграция (см. `database.md`).
- Новый внешний сервис: `helpers/<name>.py`, настройки — в `Settings` через `.env`.
- Новая команда бота: `register_handlers()` в `telegram_bot.py` (не создавать второй `TeleBot`).
