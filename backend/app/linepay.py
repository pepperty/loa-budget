from __future__ import annotations

from datetime import datetime, timedelta, timezone

import httpx
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from .config import Settings, get_settings
from .database import get_db
from .models import User
from .schemas import LinePayConfirmRequest, LinePayConfirmResponse, LinePayReserveRequest, LinePayReserveResponse
from .security import get_current_user


router = APIRouter(prefix="/linepay", tags=["linepay"])


def _auth_headers(settings: Settings) -> dict[str, str]:
    if not settings.linepay_channel_id or not settings.linepay_channel_secret:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="LINE Pay is not configured")
    return {
        "X-LINE-ChannelId": settings.linepay_channel_id,
        "X-LINE-ChannelSecret": settings.linepay_channel_secret,
        "Content-Type": "application/json",
    }


@router.post("/reserve", response_model=LinePayReserveResponse)
async def reserve_payment(
    payload: LinePayReserveRequest,
    user: User = Depends(get_current_user),
    settings: Settings = Depends(get_settings),
):
    headers = _auth_headers(settings)
    url = f"{settings.linepay_base_url}/v3/payments/request"

    async with httpx.AsyncClient(timeout=15) as client:
        resp = await client.post(url, json=payload.model_dump(by_alias=True), headers=headers)

    data = resp.json()
    if resp.status_code != 200 or data.get("returnCode") != "0000":
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=data)

    info = data.get("info", {})
    return LinePayReserveResponse(
        transactionId=str(info.get("transactionId")),
        paymentUrl=info.get("paymentUrl", {}),
    )


@router.post("/confirm", response_model=LinePayConfirmResponse)
async def confirm_payment(
    payload: LinePayConfirmRequest,
    user: User = Depends(get_current_user),
    settings: Settings = Depends(get_settings),
    db: Session = Depends(get_db),
):
    headers = _auth_headers(settings)
    url = f"{settings.linepay_base_url}/v3/payments/{payload.transactionId}/confirm"

    body = {"amount": payload.amount, "currency": payload.currency}
    async with httpx.AsyncClient(timeout=15) as client:
        resp = await client.post(url, json=body, headers=headers)

    data = resp.json()
    if resp.status_code != 200:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=data)

    return_code = data.get("returnCode")
    if return_code == "0000":
        expiry = datetime.now(timezone.utc) + timedelta(days=settings.subscription_duration_days)
        user.subscription_expires_at = expiry
        db.add(user)
        db.commit()
        db.refresh(user)
        return LinePayConfirmResponse(
            returnCode=return_code,
            returnMessage=data.get("returnMessage", ""),
            subscription_expires_at=user.subscription_expires_at,
        )

    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=data)

