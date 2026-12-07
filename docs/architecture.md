# Архитектура

## Обзор

Монолит на FastAPI с серверным рендерингом Jinja2. HTTP-страницы и Telegram-бот
работают в одном процессе: бот запускается отдельным daemon-потоком в `lifespan`.
База — PostgreSQL через SQLAlchemy (синхронный psycopg2).

```
Браузер ──> uvicorn/FastAPI ──> route/Depends ──> декоратор рендера ──> Jinja2 ──> HTML
                                   └────> SQLAlchemy ──> PostgreSQL

Telegram ──> telebot polling (поток) ──> helpers (погода/курсы) ──> ответ
```

## Модули

| Путь | Ответственность |
|---|---|
| `main.py` | `create_app()`, `lifespan` (БД и бот), монтирование `/static`, маршруты главной и погоды, uvicorn |
| `dependencies.py` | FastAPI-зависимости: `get_db`, `get_news`, `get_weather_factory` |
| `config.py` | `Settings` из `.env`, `build_database_url()`, `City` (RU/EN), `Translations` |
| `routers/doctors.py` | Маршруты `/doctors` |
| `db/postgres.py` | `engine`, `SessionLocal`, `Base`, `create_session_factory()` |
| `db/models/` | SQLAlchemy-модели |
| `db/schemas/` | Pydantic-схемы |
| `db/cruds/` | Запросы к БД |
| `helpers/weather.py` | `Weather` — текущая погода и прогноз на 7 точек OpenWeatherMap |
| `helpers/news.py` | `News` — курсы валют к рублю по XML ЦБ РФ |
| `helpers/scheduler.py` | Пустой задел под планировщик |
| `telegram_bot/telegram_bot.py` | `TelegramBot`: /start, погода, курсы, /stop |
| `utils/decorators.py` | `render_main_template`, `render_doctors` — общий контекст + Jinja2 |
| `utils/header_data.py` | `build_header_data` — данные шапки и попапа: погода, прогноз, курсы, города |
| `utils/ttl_cache.py` | `TTLCache` — кэш шапки на 5 минут; ошибки не кэшируются |
| `templates/` | Jinja2-страницы |
| `static/` | CSS, JS, favicon |
| `tests/` | pytest: конфиг, CRUD, helpers, страницы, lifespan |

## Маршруты

| Метод | Путь | Назначение |
|---|---|---|
| GET | `/` | Главная: позиции закупки на исходе; погода, прогноз и курсы — в шапке и попапе |
| GET | `/health` | Проверка доступности: `{"status": "ok"}` |
| GET | `/doctors/` | Список докторов |
| POST | `/doctors/add-doctor` | Форма: `full_name`, `specialization`, `price`, `address` |
| POST | `/doctors/update-doctor` | Форма: `doctor_id`, `full_name`, `specialization`, `price`, `address` |
| POST | `/doctors/delete-doctor` | Форма: `doctor_id` |
| GET | `/purchase/` | Таблица закупок: название, уровень «зарядки» 0–5, дата последней закупки |
| POST | `/purchase/add-item` | Форма: `name`, `last_purchase_date`; ответ 303 на `/purchase/` |
| POST | `/purchase/update-item` | Форма: `item_id`, `name`, `last_purchase_date`; 303 |
| POST | `/purchase/update-charge` | Форма: `item_id`, `charge_level` (0–5); 303 |
| POST | `/purchase/delete-item` | Форма: `item_id`; 303 |

## Поток запроса к странице

1. Маршрут в `main.py` или `routers/*.py` принимает `Request`.
2. Зависимости приходят через `Depends`:
   - `get_db` — сессия SQLAlchemy на запрос;
   - `get_news` — сервис курсов, `get_weather_factory` — фабрика `Weather`.
3. Роут получает курсы (`get_currency_values`) и погоду, возвращает **dict**.
4. Обёртка из `utils/decorators.py` только собирает общий контекст и рендерит:
   - `render_main_template` — дата, `city_choices`, `selected_city`, cookie из `cookies`;
   - `render_doctors` — читает докторов через CRUD, используя `db` из `Depends`.
5. Декоратор возвращает `TemplateResponse`.

Требования декораторов: `request` обязателен в аргументах, возвращаемое значение —
dict; `render_doctors` дополнительно требует `db`. Каталог шаблонов задан абсолютным
путём; `.env` читается из текущей папки.

## Композиция и DI

- `create_app(bot=..., db_engine=..., weather_factory=..., news_factory=...)` —
  единая точка сборки; значения складываются в `app.state`.
- `dependencies.py` читает зависимости из `request.app.state`, поэтому в тестах
  достаточно передать фейки в `create_app()`, без monkeypatch глобалов.
- `main.app = create_app()` — приложение для uvicorn; в тестах создаётся свой экземпляр.
- `Weather`/`News` принимают `http_client`; `TelegramBot` — `bot`, `news`,
  `weather_factory`. Без `BOT_TOKEN` Telegram-бот отключается, приложение работает.

## Startup / shutdown

- `lifespan` в `main.py` — `create_all` для таблиц, старт потока
  `TelegramBot.run_bot()` и `stop_bot()` при завершении.
- Движок и бот берутся из `app.state`; в тестах подставляются свои.
- Таблица `doctors` создаётся при старте приложения.
- `lifespan` пришёл на замену устаревшим `on_event`/`on_startup` из Starlette 1.x.

## Внешние интеграции

| Сервис | Модуль | Настройки | Особенности |
|---|---|---|---|
| OpenWeatherMap | `helpers/weather.py` | `API_KEY`, `FORECAST_URL`, `CURRENT_URL` | текущая погода + `cnt=7`, таймаут 10 с, русские дни/описания |
| ЦБ РФ | `helpers/news.py` | `CBR_RATES_URL` | XML `XML_daily.asp`, без ключа; курс = `Value / Nominal`, обновляется раз в день |
| Telegram Bot API | `telegram_bot/` | `BOT_TOKEN` | `telebot` (pyTelegramBotAPI) |

## Точки расширения

- Новый раздел сайта: `routers/<feature>.py` + шаблон + `app.include_router`.
- Новая сущность БД: `db/models`, `db/schemas`, `db/cruds` + миграция (см. `database.md`).
- Новый внешний сервис: `helpers/<name>.py`, `http_client` параметром, настройки — в `Settings`.
- Новая команда бота: `register_handlers()` в `telegram_bot.py` (не создавать второй `TeleBot`).
- Новая зависимость: параметр `create_app()` + `app.state` + функция в `dependencies.py`.
