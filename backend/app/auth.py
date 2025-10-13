from __future__ import annotations

import time
from datetime import datetime, timezone
from typing import Any

import httpx
import jwt
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from .config import Settings, get_settings
from .database import get_db
from .models import User


class VerifyIn(BaseModel):
    id_token: str


router = APIRouter(tags=["auth"])


@router.post("/auth/line/verify")
async def verify_token(
    payload: VerifyIn,
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> dict[str, Any]:
    """Verify a LIFF id_token and upsert the user in the local database."""

    if not settings.line_login_channel_id:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="LINE login is not configured")

    async with httpx.AsyncClient(timeout=10) as client:
        resp = await client.post(
            "https://api.line.me/oauth2/v2.1/verify",
            data={"id_token": payload.id_token, "client_id": settings.line_login_channel_id},
            headers={"Content-Type": "application/x-www-form-urlencoded"},
        )

    if resp.status_code != 200:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid id_token")

    data = resp.json()
    user_id: str = data["sub"]
    display_name: str | None = data.get("name")
    picture_url: str | None = data.get("picture")
    email: str | None = data.get("email")

    user = db.get(User, user_id)
    now = datetime.now(timezone.utc)
    if user is None:
        user = User(id=user_id)
        db.add(user)

    user.display_name = display_name or user.display_name
    user.picture_url = picture_url or user.picture_url
    user.email = email or user.email
    user.updated_at = now

    db.commit()
    db.refresh(user)

    subscribed = bool(user.subscription_expires_at and user.subscription_expires_at > now)

    jwt_payload = {"uid": user_id, "exp": int(time.time()) + 60 * 60 * 24 * 7}
    try:
        app_jwt = jwt.encode(jwt_payload, settings.app_jwt_secret, algorithm="HS256")
    except Exception as exc:  # pragma: no cover - defensive encoding
        raise HTTPException(status_code=500, detail="JWT generation failed") from exc

    return {
        "user_id": user_id,
        "display_name": user.display_name,
        "picture_url": user.picture_url,
        "subscribed": subscribed,
        "jwt": app_jwt,
    }

