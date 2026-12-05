# db — модели, схемы, CRUD

Слои разделены:

| Папка | Содержимое |
|---|---|
| `db/models/` | SQLAlchemy-модели на общем `Base` из `db/postgres.py` |
| `db/schemas/` | Pydantic-схемы входа/выхода |
| `db/cruds/` | функции запросов (`create_*`, `get_*`, `update_*`, `delete_*`) |

## Правила

- `Base`, `engine`, `SessionLocal`, `create_session_factory` — только в `db/postgres.py`.
- Сессия — одна на запрос через `Depends(get_db)` из `dependencies.py`; в CRUD её передают параметром.
- Модели не импортируют роутеры/шаблоны; CRUD не знает про HTTP.
- Имена таблиц — во множественном числе (`doctors`), PK — `id` с autoincrement.
- Запросы — через ORM или параметризованный SQL, без конкатенации строк.
- Новые поля/таблицы — миграцией (см. `docs/database.md`), без `create_all` в роутерах.

## Добавление сущности

1. Модель — `db/models/models_<name>.py`.
2. Схемы — `db/schemas/schema_<name>.py`.
3. CRUD — `db/cruds/crud_<name>.py`.
4. Миграция/создание таблицы и подключение в роутере.

Подробности и права PostgreSQL 15+ — `docs/database.md`.
