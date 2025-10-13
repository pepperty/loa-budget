from __future__ import annotations

import base64
import hashlib
import hmac
import json
import logging

from fastapi import APIRouter, Depends, Header, HTTPException, Request, status

from .config import Settings, get_settings


logger = logging.getLogger(__name__)

router = APIRouter(prefix="/line", tags=["line"])


@router.post("/webhook")
async def handle_webhook(
    request: Request,
    x_line_signature: str | None = Header(default=None, alias="X-Line-Signature"),
    settings: Settings = Depends(get_settings),
):
    if not settings.line_channel_secret:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="LINE channel secret not configured")

    body = await request.body()
    mac = hmac.new(settings.line_channel_secret.encode(), body, hashlib.sha256).digest()
    expected_signature = base64.b64encode(mac).decode()
    if not x_line_signature or not hmac.compare_digest(expected_signature, x_line_signature):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid signature")

    try:
        payload = json.loads(body.decode("utf-8"))
    except json.JSONDecodeError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid payload") from exc

    logger.info("LINE webhook received: %s", json.dumps(payload))

    return {"success": True}

