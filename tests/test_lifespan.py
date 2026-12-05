from fastapi.testclient import TestClient
from sqlalchemy import inspect

import main


def test_lifespan_creates_tables_and_manages_bot(db_engine, fake_bot):
    app = main.create_app(bot=fake_bot, db_engine=db_engine)

    with TestClient(app):
        assert fake_bot.started.wait(timeout=2)
        assert inspect(db_engine).has_table("doctors")

    assert fake_bot.stopped.is_set()
