import io
import os
from functools import lru_cache

from fastapi import FastAPI, File, HTTPException, UploadFile
from PIL import Image, ImageOps, UnidentifiedImageError
from transformers import pipeline

MODEL_ID = os.getenv("MODEL_ID", "neghani/plantvillage-mobilenetv2")
MODEL_REVISION = os.getenv("MODEL_REVISION", "v1.0")
MAX_IMAGE_BYTES = 8 * 1024 * 1024
ALLOWED_TYPES = {"image/jpeg", "image/png", "image/webp"}

app = FastAPI(title="Plant Disease AI API", version="1.0.0")


@lru_cache(maxsize=1)
def get_classifier():
    return pipeline("image-classification", model=MODEL_ID, revision=MODEL_REVISION, device=-1)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/api/v1/diagnose")
async def diagnose(image: UploadFile = File(...)):
    if image.content_type not in ALLOWED_TYPES:
        raise HTTPException(status_code=415, detail="Upload a JPEG, PNG, or WebP image.")
    raw = await image.read(MAX_IMAGE_BYTES + 1)
    if not raw or len(raw) > MAX_IMAGE_BYTES:
        raise HTTPException(status_code=413, detail="Image must be between 1 byte and 8 MB.")
    try:
        pil_image = Image.open(io.BytesIO(raw))
        pil_image = ImageOps.exif_transpose(pil_image).convert("RGB")
    except (UnidentifiedImageError, OSError, ValueError):
        raise HTTPException(status_code=400, detail="The uploaded file is not a valid image.")
    try:
        predictions = get_classifier()(pil_image, top_k=3)
    except Exception:
        raise HTTPException(status_code=503, detail="The diagnosis model is temporarily unavailable.")
    return {
        "predictions": [
            {"label": item["label"], "score": float(item["score"])}
            for item in predictions
        ],
        "model_version": f"{MODEL_ID}@{MODEL_REVISION}",
        "disclaimer": "Automated image classification only; not a confirmed diagnosis."
    }
