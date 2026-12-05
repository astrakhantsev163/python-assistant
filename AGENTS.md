# python-assistant — карта и правила

Сервис «Личный ассистент»: FastAPI + Jinja2 (SSR) + Telegram-бот, PostgreSQL.
UI — тёмный glassmorphism. Этот файл — короткий индекс; детали — в `docs/`.

## Быстрый старт

```powershell
cd D:\Artyom\coding\python-assistant
.\.venv\Scripts\python.exe main.py      # http://localhost:8000/
```

- Запускать из корня: пути к шаблонам относительные.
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

Остальные модули: `main.py` (приложение и маршруты главной), `config.py`
(настройки, `City`, переводы), `utils/decorators.py` (контекст и рендер),
`docker-compose/`, `Dockerfile`. Подробная карта — в `docs/architecture.md`.

## Главные правила

- **Коммиты делает только автор.** Агент не коммитит.
- `TODO` и `HANDOFF.md` — личные локальные файлы: не трогать, не коммитить.
- UI — только по `docs/ui-style.md`: токены, готовые компоненты, ванильный CSS/JS.
- Модалки — на уровне `<body>`, не внутри карточек с `transform`/`backdrop-filter`.
- Новые страницы — копия каркаса из `templates/index.html`, CSS в том же порядке.
- Пути к статике — абсолютные (`/static/...`), `<html lang="ru">`.
- Перед изменением — план по этапам; после — краткий отчёт.
