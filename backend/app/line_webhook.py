from __future__ import annotations

import base64
import hashlib
import hmac
import json
import logging

from fastapi import APIRouter, Depends, Header, Request
from fastapi.responses import JSONResponse

from .config import Settings, get_settings


logger = logging.getLogger(__name__)

router = APIRouter(prefix="/line", tags=["line"])


@router.post("/webhook")
async def handle_webhook(
    request: Request,
    x_line_signature: str | None = Header(default=None, alias="X-Line-Signature"),
    settings: Settings = Depends(get_settings),
):
    body = await request.body()
    if not settings.line_channel_secret:
        logger.warning("LINE webhook received but channel secret is not configured")
        return JSONResponse(
            status_code=200,
            content={"success": False, "reason": "line channel secret not configured"},
        )

    mac = hmac.new(settings.line_channel_secret.encode(), body, hashlib.sha256).digest()
    expected_signature = base64.b64encode(mac).decode()
    if not x_line_signature or not hmac.compare_digest(expected_signature, x_line_signature):
        logger.warning("LINE webhook received with invalid signature")
        return JSONResponse(
            status_code=200,
            content={"success": False, "reason": "invalid signature"},
        )

    try:
        payload = json.loads(body.decode("utf-8"))
    except json.JSONDecodeError:
        logger.warning("LINE webhook received with invalid JSON payload")
        return JSONResponse(
            status_code=200,
            content={"success": False, "reason": "invalid payload"},
        )

    logger.info("LINE webhook received: %s", json.dumps(payload))

    return JSONResponse(status_code=200, content={"success": True})

