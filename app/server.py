"""FastAPI inference & verification UI server for Student Activity Recognition."""

from __future__ import annotations

import csv
import io
import json
import time
from pathlib import Path

import numpy as np
import onnxruntime as ort
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse, HTMLResponse
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
MODEL_PATH = ROOT / "model" / "student_activity_mobilenetv3.onnx"
METRICS_PATH = ROOT / "model" / "training_metrics.json"
MANIFEST_PATH = ROOT / "splits" / "split_manifest.csv"
STATIC_HTML = Path(__file__).resolve().parent / "static" / "index.html"

CLASSES = [
    "Attending",
    "Looking_Back",
    "Side_Talking",
    "Using_Mobile_Phone",
    "Sleeping",
]
IMG_SIZE = 224
MEAN = np.array([0.485, 0.456, 0.406], dtype=np.float32).reshape(1, 3, 1, 1)
STD = np.array([0.229, 0.224, 0.225], dtype=np.float32).reshape(1, 3, 1, 1)

app = FastAPI(title="Student Activity Monitoring UI", version="1.0.0")
_session: ort.InferenceSession | None = None


def get_session() -> ort.InferenceSession:
    global _session
    if _session is None:
        if not MODEL_PATH.is_file():
            raise RuntimeError(f"Trained ONNX model not found at {MODEL_PATH}")
        _session = ort.InferenceSession(str(MODEL_PATH), providers=["CPUExecutionProvider"])
    return _session


def preprocess_pil(img: Image.Image) -> tuple[np.ndarray, tuple[int, int]]:
    img = ImageOps.exif_transpose(img)
    orig_size = img.size
    rgb = img.convert("RGB").resize((IMG_SIZE, IMG_SIZE), Image.Resampling.BILINEAR)
    arr = np.asarray(rgb, dtype=np.float32) / 255.0
    arr = np.transpose(arr, (2, 0, 1))[None, ...]
    arr = (arr - MEAN) / STD
    return arr, orig_size


def infer_image(img: Image.Image) -> dict:
    sess = get_session()
    tensor, orig_size = preprocess_pil(img)
    t0 = time.perf_counter()
    ort_outs = sess.run(None, {"input": tensor})
    latency_ms = (time.perf_counter() - t0) * 1000.0
    logits = ort_outs[0][0]
    est_vis = None
    est_tgt = None
    if len(ort_outs) > 1:
        cnt_raw = np.expm1(ort_outs[1][0])
        est_vis = max(1, int(round(float(cnt_raw[0]))))
        est_tgt = max(1, min(est_vis, int(round(float(cnt_raw[1])))))

    exp = np.exp(logits - np.max(logits))
    probs = exp / np.sum(exp)
    pred_idx = int(np.argmax(probs))

    ranked = sorted(
        [{"class": CLASSES[i], "probability": round(float(probs[i]), 4)} for i in range(len(CLASSES))],
        key=lambda x: x["probability"],
        reverse=True,
    )
    return {
        "predicted_class": CLASSES[pred_idx],
        "confidence": round(float(probs[pred_idx]), 4),
        "probabilities": {c: round(float(probs[i]), 4) for i, c in enumerate(CLASSES)},
        "ranked": ranked,
        "estimated_visible_students": est_vis,
        "estimated_target_students": est_tgt,
        "inference_ms": round(latency_ms, 2),
        "original_dimensions": f"{orig_size[0]}x{orig_size[1]}",
        "preprocessed_input": f"1x3x{IMG_SIZE}x{IMG_SIZE}",
        "disclaimer": (
            "Describes visible classroom behavior in this single image only; "
            "does not measure mental attention or comprehension. Teacher review required."
        ),
    }


@app.get("/", response_class=HTMLResponse)
def index() -> HTMLResponse:
    return HTMLResponse(STATIC_HTML.read_text(encoding="utf-8"))


@app.get("/api/info")
def get_info() -> dict:
    metrics = json.loads(METRICS_PATH.read_text(encoding="utf-8")) if METRICS_PATH.is_file() else {}
    with open(MANIFEST_PATH, newline="", encoding="utf-8") as f:
        samples = list(csv.DictReader(f))
    return {
        "classes": CLASSES,
        "metrics": metrics,
        "samples": samples,
    }


@app.post("/api/predict")
async def predict_single(file: UploadFile = File(...)) -> dict:
    raw = await file.read()
    try:
        img = Image.open(io.BytesIO(raw))
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Invalid image file: {exc}") from exc
    res = infer_image(img)
    res["filename"] = file.filename or "uploaded_image"
    return res


@app.post("/api/predict-batch")
async def predict_batch(files: list[UploadFile] = File(...)) -> dict:
    items = []
    counts = {c: 0 for c in CLASSES}
    for f in files:
        raw = await f.read()
        try:
            img = Image.open(io.BytesIO(raw))
            res = infer_image(img)
            res["filename"] = f.filename or "uploaded_image"
            counts[res["predicted_class"]] += 1
            items.append(res)
        except Exception as exc:
            items.append({"filename": f.filename, "error": str(exc)})
    return {"total": len(items), "class_summary": counts, "results": items}


@app.get("/api/sample/{image_id}")
def predict_sample(image_id: str) -> dict:
    with open(MANIFEST_PATH, newline="", encoding="utf-8") as f:
        rows = {r["image_id"]: r for r in csv.DictReader(f)}
    if image_id not in rows:
        raise HTTPException(status_code=404, detail="Sample not found")
    row = rows[image_id]
    img_path = ROOT / row["image_path"]
    with Image.open(img_path) as img:
        res = infer_image(img)
    res["image_id"] = image_id
    res["filename"] = row["image_filename"]
    res["true_class"] = row["activity_class"]
    res["split"] = row["split"]
    res["source_type"] = row["source_type"]
    res["true_visible_students"] = int(row["number_of_visible_students"]) if row.get("number_of_visible_students") else None
    res["true_target_students"] = int(row["number_of_students_showing_target_activity"]) if row.get("number_of_students_showing_target_activity") else None
    res["correct"] = res["predicted_class"] == row["activity_class"]
    res["image_url"] = f"/corpus-image/{row['activity_class']}/{row['image_filename']}"
    return res


@app.get("/corpus-image/{activity_class}/{filename}")
def serve_corpus_image(activity_class: str, filename: str) -> FileResponse:
    if activity_class not in CLASSES:
        raise HTTPException(status_code=404, detail="Invalid class")
    target = (ROOT / "Student_Activity_Corpus" / activity_class / filename).resolve()
    corpus_root = (ROOT / "Student_Activity_Corpus" / activity_class).resolve()
    if corpus_root not in target.parents or not target.is_file():
        raise HTTPException(status_code=404, detail="Image not found")
    return FileResponse(target)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
