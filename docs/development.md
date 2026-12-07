# Разработка и проверка

## Окружение

- Windows 10/11, PowerShell.
- Python 3.14 в venv `.venv` (см. `requirements.txt`; пины подняты под cp314).
- `.env` в корне: `BOT_TOKEN`, `API_KEY`,
  `POSTGRES_USER`, `POSTGRES_PASS`, `DB_HOST`, `DB_NAME`. В git не попадает.
- PostgreSQL 17 установлен локально, служба `postgresql-x64-17` (порт 5432).

## Запуск

```powershell
cd D:\Artyom\coding\python-assistant
.\.venv\Scripts\Activate.ps1
.\.venv\Scripts\python.exe main.py
```

- uvicorn с `reload=True`, слушает `0.0.0.0:8010` (порт 8000 занимает OpenCode-проверка локальных LLM).
- Telegram-бот стартует в daemon-потоке вместе с приложением.
- Запускать **из корня проекта**: `.env` читается из текущей папки.

## Проверки

```powershell
# страницы
(Invoke-WebRequest http://localhost:8010/ -UseBasicParsing).StatusCode
(Invoke-WebRequest http://localhost:8010/doctors/ -UseBasicParsing).StatusCode

# БД из приложения
.\.venv\Scripts\python.exe -c "from db.postgres import engine; print(engine.connect().exec_driver_sql('select 1').scalar())"
```

UI-изменения дополнительно проверять в браузере: консоль без ошибок,
ширины ~800px и ~1440px, модалки, формы.

## Тесты

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest
```

- `pytest` + `TestClient`, тесты в `tests/`.
- БД — SQLite в памяти; приложение собирается через `create_app(db_engine=...)`.
- Внешние API и Telegram заменяются фейками через `create_app(weather_factory=...,
  news_factory=..., bot=...)`; сеть и рабочая PostgreSQL не нужны.
- CI — `.github/workflows/tests.yml`, Python 3.14.
- `requirements.txt` — прод-зависимости (полный freeze); `requirements-dev.txt` —
  `-r requirements.txt` + pytest/httpx2.

## Git

- **Коммиты делает только автор.** Агент ничего не коммитит.
- В `.gitignore`: `.venv/`, `.env`, `TODO`, `HANDOFF.md`, `__pycache__`, `.idea`,
  файлы AI-инструментов.
- `TODO` и `HANDOFF.md` — личные локальные файлы, не трогать и не коммитить.

## Внешние сервисы

| Сервис | Переменная | Поведение без ключа |
|---|---|---|
| OpenWeatherMap | `API_KEY` | прогноз не загрузится |
| ЦБ РФ | `CBR_RATES_URL` (ключ не нужен) | «Нет данных» на странице, ошибка в боте |
| Telegram | `BOT_TOKEN` | бот не стартует |

## Известные проблемы и долги

- Сайт ЦБ недоступен → курсы не показываются (обрабатывается через `try/except`).
- `crud_doctors.get_doctors()` печатает каждый словарь доктора в stdout (отладка).
- `create_all` вызывается в `lifespan` при старте — заменить миграциями при росте схемы.
- HTTP-запросы в `helpers/` без явных timeout — добавить при доработке.
- Зависимости зафиксированы полным `pip freeze`: FastAPI 0.165 (Starlette 1.10),
  SQLAlchemy 2.1, Python 3.14. В URL PostgreSQL драйвер указан явно
  (`postgresql+psycopg2`), иначе SQLAlchemy 2.1 использует `psycopg` v3.

## Docker

- `docker-compose/deploy.yml`: app + `postgres:14`, init через `postgres/init.sql`.
- Для PG15+ прав из `init.sql` недостаточно (см. `database.md`).
- Docker локально не установлен; основной сценарий — venv + локальный PostgreSQL.
