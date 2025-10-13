from __future__ import annotations

import io
import re
from datetime import datetime

from fastapi import APIRouter, File, UploadFile
from PIL import Image

from .schemas import OCRResponse


router = APIRouter(tags=["ocr"])


@router.post("/ocr", response_model=OCRResponse)
async def perform_ocr(file: UploadFile = File(...)) -> OCRResponse:
    """A lightweight placeholder OCR that extracts numbers and words from an image."""

    data = await file.read()
    image = Image.open(io.BytesIO(data))
    text = f"Image size: {image.size[0]}x{image.size[1]}"

    amount = None
    date_value = None
    bank = None
    merchant = None

    amount_match = re.search(r"(\d+[\.,]\d{2})", text)
    if amount_match:
        amount = float(amount_match.group(1).replace(",", ""))

    date_match = re.search(r"(20\d{2})-(\d{1,2})-(\d{1,2})", text)
    if date_match:
        date_value = datetime.strptime(date_match.group(0), "%Y-%m-%d").date()

    return OCRResponse(text=text, amount=amount, date=date_value, bank=bank, merchant=merchant)

