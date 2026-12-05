# routers — HTTP-маршруты

Один файл на фичу: `routers/<feature>.py`.

## Правила

- Роутер: `APIRouter(prefix="/<feature>", tags=["<feature>"])`, подключается в `main.py` через `app.include_router`.
- Зависимость БД — `db: Session = Depends(get_db)` из `dependencies.py`; другие зависимости тоже через `Depends`.
- Внешние сервисы (погода, курсы) получать через `Depends`, а не создавать внутри роутера/декоратора.
- Декораторы рендера не ходят в БД/API: получают `db` из kwargs и готовые данные из dict роутера.
- Функции страниц возвращают **dict** для декораторов из `utils/decorators.py`
  (`render_main_template` / `render_doctors`); `request` обязателен в аргументах.
- POST-формы: поля описывать явно (`Form(...)`), валидировать через Pydantic-схемы из `db/schemas/`.
- **Не добавлять `create_all` на импорте роутера.** Сейчас `create_all` вызывается
  один раз в `lifespan` в `main.py`; новые таблицы — через миграции (см. `docs/database.md`).
- Бизнес-логику и SQL держать в `db/`/`helpers/`, в роутере — только принятие запроса и контекст.

## Ссылки

- Общая архитектура и маршруты: `docs/architecture.md`
- Работа с БД: `docs/database.md`
- Шаблоны и UI: `templates/AGENTS.md`, `docs/ui-style.md`
