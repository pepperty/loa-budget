from fastapi import FastAPI, UploadFile, File
from typing import Optional
from PIL import Image
import io

app = FastAPI(title="LOA OCR Service")

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/ocr")
async def ocr(file: UploadFile = File(...), lang: Optional[str] = "eng"):
    # Placeholder (no real OCR yet): just returns image size
    data = await file.read()
    img = Image.open(io.BytesIO(data))
    return {"filename": file.filename, "size": img.size, "lang": lang}
