import hashlib
import hmac
import json
from urllib.parse import urlencode

import pytest

from utils.telegram_auth import (
    INIT_DATA_MAX_AGE_SECONDS,
    SESSION_COOKIE,
    SESSION_TTL_SECONDS,
    TelegramAuth,
)

TEST_BOT_TOKEN = "123456:TEST_TOKEN"
TEST_USER_ID = 111
NOW = 1_800_000_000


def sign_init_data(bot_token, fields):
    """Собирает initData с подписью, как это делает Telegram."""
    check_string = "\n".join(f"{key}={value}" for key, value in sorted(fields.items()))
    secret = hmac.new(b"WebAppData", bot_token.encode(), hashlib.sha256).digest()
    signature = hmac.new(secret, check_string.encode(), hashlib.sha256).hexdigest()
    return urlencode({**fields, "hash": signature})


def make_init_data(user_id=TEST_USER_ID, auth_date=NOW, bot_token=TEST_BOT_TOKEN):
    fields = {
        "auth_date": str(auth_date),
        "query_id": "AAH",
        "user": json.dumps({"id": user_id, "first_name": "Тест"}, ensure_ascii=False),
    }
    return sign_init_data(bot_token, fields)


def make_auth(allowed=frozenset({TEST_USER_ID}), token=TEST_BOT_TOKEN, now=NOW):
    return TelegramAuth(bot_token=token, allowed_ids=allowed, clock=lambda: now)


def test_valid_init_data_returns_user_id():
    assert make_auth().user_id_from_init_data(make_init_data()) == TEST_USER_ID


def test_init_data_with_wrong_signature_is_rejected():
    tampered = make_init_data().replace("query_id=AAH", "query_id=BBB")

    with pytest.raises(ValueError):
        make_auth().user_id_from_init_data(tampered)


def test_init_data_signed_with_other_token_is_rejected():
    forged = make_init_data(bot_token="999:OTHER")

    with pytest.raises(ValueError):
        make_auth().user_id_from_init_data(forged)


def test_init_data_for_user_outside_allowlist_is_rejected():
    with pytest.raises(ValueError):
        make_auth().user_id_from_init_data(make_init_data(user_id=42))


def test_expired_init_data_is_rejected():
    stale = make_init_data(auth_date=NOW - INIT_DATA_MAX_AGE_SECONDS - 1)

    with pytest.raises(ValueError):
        make_auth().user_id_from_init_data(stale)


def test_empty_bot_token_rejects_everything():
    auth = make_auth(token="")

    with pytest.raises(ValueError):
        auth.user_id_from_init_data(make_init_data(bot_token=""))
    assert auth.user_id_from_session(auth.issue_session(TEST_USER_ID)) is None


def test_session_roundtrip_returns_user_id():
    auth = make_auth()

    assert auth.user_id_from_session(auth.issue_session(TEST_USER_ID)) == TEST_USER_ID


def test_session_without_token_is_none():
    assert make_auth().user_id_from_session(None) is None


def test_tampered_session_is_rejected():
    auth = make_auth()
    token = auth.issue_session(TEST_USER_ID)
    user_id, expires_at, signature = token.split(".")

    assert auth.user_id_from_session(f"{user_id}.{int(expires_at) + 1}.{signature}") is None


def test_expired_session_is_rejected():
    issued = make_auth(now=NOW).issue_session(TEST_USER_ID)
    later = make_auth(now=NOW + SESSION_TTL_SECONDS + 1)

    assert later.user_id_from_session(issued) is None


def test_session_is_rejected_after_user_is_removed_from_allowlist():
    token = make_auth().issue_session(TEST_USER_ID)
    without_user = make_auth(allowed=frozenset({42}))

    assert without_user.user_id_from_session(token) is None


def test_gate_shows_access_denied_page_for_anonymous_visitor(anonymous_client):
    response = anonymous_client.get("/")

    assert response.status_code == 403
    assert "Доступ закрыт" in response.text
    assert "/static/javascript/telegram_auth.js" in response.text


@pytest.mark.parametrize("path", ["/doctors/", "/purchase/"])
def test_gate_blocks_other_pages_without_session(anonymous_client, path):
    assert anonymous_client.get(path).status_code == 403


def test_gate_blocks_write_requests_without_session(anonymous_client):
    response = anonymous_client.post(
        "/purchase/update-charge", data={"item_id": 1, "charge_level": 0}
    )

    assert response.status_code == 403


def test_health_stays_open_without_session(anonymous_client):
    assert anonymous_client.get("/health").status_code == 200


def test_login_with_valid_init_data_sets_session_cookie(anonymous_client, telegram_auth):
    response = anonymous_client.post(
        "/auth/telegram", data={"init_data": make_init_data()}
    )

    assert response.status_code == 204
    assert SESSION_COOKIE in response.headers["set-cookie"]
    token = response.cookies.get(SESSION_COOKIE)
    assert telegram_auth.user_id_from_session(token) == TEST_USER_ID


def test_login_with_invalid_init_data_is_forbidden(anonymous_client):
    response = anonymous_client.post(
        "/auth/telegram", data={"init_data": make_init_data(user_id=42)}
    )

    assert response.status_code == 403
    assert SESSION_COOKIE not in response.headers.get("set-cookie", "")
