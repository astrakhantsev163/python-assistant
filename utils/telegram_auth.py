import hashlib
import hmac
import json
import time
from collections.abc import Callable
from urllib.parse import parse_qsl

SESSION_COOKIE = "tg_session"
SESSION_TTL_SECONDS = 12 * 60 * 60
INIT_DATA_MAX_AGE_SECONDS = 24 * 60 * 60


class TelegramAuth:
    """Проверяет initData Telegram Mini App и выдаёт подписанные сессии для разрешённых user id."""

    def __init__(
        self,
        bot_token: str,
        allowed_ids: frozenset[int],
        clock: Callable[[], float] = time.time,
    ):
        self._bot_token = bot_token.encode()
        self._allowed_ids = allowed_ids
        self._clock = clock

    def user_id_from_init_data(self, init_data: str) -> int:
        """Принимает строку initData; возвращает user id или ValueError при неверной подписи, сроке или доступе."""
        if not self._bot_token:
            raise ValueError("Токен бота не задан")
        fields = dict(parse_qsl(init_data, keep_blank_values=True))
        received_hash = fields.pop("hash", "")
        data_check_string = "\n".join(f"{key}={value}" for key, value in sorted(fields.items()))
        secret = hmac.new(b"WebAppData", self._bot_token, hashlib.sha256).digest()
        expected_hash = hmac.new(secret, data_check_string.encode(), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(expected_hash, received_hash):
            raise ValueError("Подпись initData неверна")
        if self._clock() - int(fields.get("auth_date", 0)) > INIT_DATA_MAX_AGE_SECONDS:
            raise ValueError("initData устарела")
        user_id = json.loads(fields.get("user", "{}")).get("id")
        if user_id not in self._allowed_ids:
            raise ValueError("Пользователю нет доступа")
        return user_id

    def issue_session(self, user_id: int) -> str:
        """Возвращает подписанный токен сессии для user id."""
        payload = f"{user_id}.{int(self._clock()) + SESSION_TTL_SECONDS}"
        return f"{payload}.{self._sign(payload)}"

    def user_id_from_session(self, token: str | None) -> int | None:
        """Возвращает user id из токена сессии или None, если токен подделан, истёк или доступ отозван."""
        if not token or not self._bot_token:
            return None
        try:
            user_id, expires_at, signature = token.split(".")
        except ValueError:
            return None
        payload = f"{user_id}.{expires_at}"
        if not hmac.compare_digest(self._sign(payload), signature):
            return None
        if int(expires_at) < self._clock():
            return None
        if not user_id.isdigit() or int(user_id) not in self._allowed_ids:
            return None
        return int(user_id)

    def _sign(self, payload: str) -> str:
        """Подписывает строку ключом из токена бота с отдельным префиксом для сессий."""
        return hmac.new(self._bot_token + b"|session", payload.encode(), hashlib.sha256).hexdigest()
