from fastapi import APIRouter, Depends, Form, HTTPException
from fastapi.responses import Response

from dependencies import get_telegram_auth
from utils.telegram_auth import SESSION_COOKIE, SESSION_TTL_SECONDS, TelegramAuth

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/telegram")
async def login_telegram(
    init_data: str = Form(...),
    auth: TelegramAuth = Depends(get_telegram_auth),
):
    """Проверяет initData из Telegram и ставит cookie сессии; иначе 403."""
    try:
        user_id = auth.user_id_from_init_data(init_data)
    except ValueError as error:
        raise HTTPException(status_code=403, detail="Доступ запрещён") from error
    response = Response(status_code=204)
    response.set_cookie(
        key=SESSION_COOKIE,
        value=auth.issue_session(user_id),
        max_age=SESSION_TTL_SECONDS,
        httponly=True,
        secure=True,
        samesite="lax",
    )
    return response
