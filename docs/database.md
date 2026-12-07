# База данных

## Подключение

URL собирается в `config.py`:

```
postgresql+psycopg2://{POSTGRES_USER}:{POSTGRES_PASS}@{DB_HOST}:5432/{DB_NAME}
```

Переменные в `.env` (в git не попадают): `POSTGRES_USER`, `POSTGRES_PASS`,
`DB_HOST`, `DB_NAME`.

- `db/postgres.py`: `engine`, `SessionLocal`, `Base`, `create_session_factory()`,
  `build_database_url()` (URL формируется в `config.py`).
- FastAPI-зависимость `get_db()` — в `dependencies.py`: сессия из `app.state`.
- Подключение ленивое: приложение стартует без БД, но запросы к данным упадут.

## Схема

Таблица `doctors` (модель `db/models/models_doctors.py`):

| Колонка | Тип | Ограничения |
|---|---|---|
| `id` | integer | PK, autoincrement |
| `full_name` | varchar | NOT NULL |
| `specialization` | varchar | NOT NULL |
| `price` | varchar | NOT NULL |
| `address` | varchar | NOT NULL |

Таблица `purchase_items` (модель `db/models/models_purchases.py`, страница «Закупка»):

| Колонка | Тип | Ограничения |
|---|---|---|
| `id` | integer | PK, autoincrement |
| `name` | varchar | NOT NULL |
| `charge_level` | integer | NOT NULL, default 5; значения 0–5 (уровень «зарядки») |
| `last_purchase_date` | date | NOT NULL |

Слои:

- `db/models/` — SQLAlchemy-модели на общем `Base` из `db/postgres.py`;
- `db/schemas/` — Pydantic-схемы (`DoctorCreate` и т.п.);
- `db/cruds/` — функции запросов (`create_doctor`, `get_doctors`, ...).

## Создание таблиц

`main.py` в `lifespan` вызывает `create_all` для моделей `doctors` и `purchase_items`
(`Base` общий, модели импортируются в `main.py`) — таблицы создаются при старте приложения.

Это временное решение. При расширении схемы:

- не добавлять новые `create_all` в каждый роутер;
- перейти на миграции (Alembic) вместо `create_all`;
- существующие данные не терять: миграции должны быть идемпотентными.

## PostgreSQL 15+ и права

В PG15+ у схемы `public` отозван `CREATE` у PUBLIC. Поэтому локальная роль `admin`
сделана **владельцем** БД `personal_assistant`, иначе `create_all` упадёт с
`permission denied for schema public`.

`docker-compose/postgres/init.sql` рассчитан на PG14 и выдаёт только права на БД —
для PG15+ этого недостаточно. При обновлении compose добавить:

```sql
ALTER DATABASE personal_assistant OWNER TO admin;
-- или
GRANT ALL ON SCHEMA public TO admin;
```

## Локальная БД (Windows)

- Служба: `postgresql-x64-17`, порт 5432.
- БД: `personal_assistant`, владелец `admin`.
- Суперпользователь и пароли — только локально (см. `.env`), в репозиторий не писать.

Проверки:

```powershell
# из приложения
.\.venv\Scripts\python.exe -c "from db.postgres import engine; print(engine.connect().exec_driver_sql('select 1').scalar())"

# psql (PATH)
$env:Path = 'C:\Program Files\PostgreSQL\17\bin;' + $env:Path
$env:PGPASSWORD = '<пароль>'
psql -U admin -h localhost -d personal_assistant -c '\d doctors'
```

## Правила

- Только SQLAlchemy ORM/параметризованные запросы; без конкатенации SQL.
- Бизнес-логику и HTTP/шаблоны в `db/` не класть.
- Сессию брать через `Depends(get_db)`, закрытие — в зависимости.
- Секреты — только в `.env`; в коде и документации — без паролей.
