# Разработка и проверка

## Окружение

- Windows 10/11, PowerShell.
- Python 3.14 в venv `.venv` (см. `requirements.txt`; пины подняты под cp314).
- `.env` в корне: `BOT_TOKEN`, `API_KEY`, `DEFAULT_CITY`, `USD_TOKEN`,
  `POSTGRES_USER`, `POSTGRES_PASS`, `DB_HOST`, `DB_NAME`. В git не попадает.
- PostgreSQL 17 установлен локально, служба `postgresql-x64-17` (порт 5432).

## Запуск

```powershell
cd D:\Artyom\coding\python-assistant
.\.venv\Scripts\Activate.ps1
.\.venv\Scripts\python.exe main.py
```

- uvicorn с `reload=True`, слушает `0.0.0.0:8000`.
- Telegram-бот стартует в daemon-потоке вместе с приложением.
- Запускать **из корня проекта**: пути к шаблонам в `utils/decorators.py` относительные.

## Проверки

```powershell
# страницы
(Invoke-WebRequest http://localhost:8000/ -UseBasicParsing).StatusCode
(Invoke-WebRequest http://localhost:8000/doctors/ -UseBasicParsing).StatusCode

# БД из приложения
.\.venv\Scripts\python.exe -c "from db.postgres import engine; print(engine.connect().exec_driver_sql('select 1').scalar())"
```

UI-изменения дополнительно проверять в браузере: консоль без ошибок,
ширины ~800px и ~1440px, модалки, формы.

## Git

- **Коммиты делает только автор.** Агент ничего не коммитит.
- В `.gitignore`: `.venv/`, `.env`, `TODO`, `HANDOFF.md`, `__pycache__`, `.idea`,
  файлы AI-инструментов.
- `TODO` и `HANDOFF.md` — личные локальные файлы, не трогать и не коммитить.

## Внешние сервисы

| Сервис | Переменная | Поведение без ключа |
|---|---|---|
| OpenWeatherMap | `API_KEY` | прогноз не загрузится |
| exchangerate-api | `USD_TOKEN` | «Нет данных» на странице, ошибка в боте |
| Telegram | `BOT_TOKEN` | бот не стартует |

## Известные проблемы и долги

- `USD_TOKEN` пуст → курсы не показываются (обрабатывается через `try/except`).
- `@app.on_event("startup"/"shutdown")` устарел — перейти на `lifespan`.
- `crud_doctors.get_doctors()` печатает каждый словарь доктора в stdout (отладка).
- `telegram==0.0.1` в `requirements.txt` — лишний рядом с `pyTelegramBotAPI`; используется `telebot`.
- `Dockerfile` на Python 3.11, локальный venv — 3.14.
- `create_all` на импорте роутера — заменить миграциями при росте схемы.
- HTTP-запросы в `helpers/` без явных timeout — добавить при доработке.

## Docker

- `docker-compose/deploy.yml`: app + `postgres:14`, init через `postgres/init.sql`.
- Для PG15+ прав из `init.sql` недостаточно (см. `database.md`).
- Docker локально не установлен; основной сценарий — venv + локальный PostgreSQL.
