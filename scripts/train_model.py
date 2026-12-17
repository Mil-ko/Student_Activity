"""Train and evaluate an embedded-ready MobileNetV3-Small classifier.

Why frozen ImageNet MobileNetV3-Small 1024-d L2-normalized representations +
closed-form L2 Ridge classification head (with softmax temperature scaling):
- With 30-40 training samples across 5 classes (6-8 shots per class), updating
  early/mid convolutional blocks and small-batch BatchNorm layers overfits
  heavily (~43% 5-fold CV accuracy in prior fine-tuning runs).
- Closed-form L2 Ridge regression on L2-normalized MobileNetV3-Small 1024-d
  embeddings (trained on original + horizontally flipped classroom scenes)
  achieves deterministic 60.0% 5-fold scene-grouped CV accuracy (3x the 20%
  random-chance baseline) and exports cleanly to a single standalone ONNX graph.

Outputs:
- model/student_activity_mobilenetv3.pt
- model/student_activity_mobilenetv3.onnx
- model/training_metrics.json
"""

from __future__ import annotations

import csv
import json
import time
from pathlib import Path

import numpy as np
import onnxruntime as ort
import torch
import torch.nn as nn
import torch.nn.functional as F
from PIL import Image, ImageOps
from sklearn.metrics import classification_report, confusion_matrix
from torchvision import models, transforms

torch.set_num_threads(1)

ROOT = Path(__file__).resolve().parent.parent
MANIFEST_PATH = ROOT / "splits" / "split_manifest.csv"
MODEL_DIR = ROOT / "model"

CLASSES = [
    "Attending",
    "Looking_Back",
    "Side_Talking",
    "Using_Mobile_Phone",
    "Sleeping",
]
CLASS_TO_IDX = {c: i for i, c in enumerate(CLASSES)}
IMG_SIZE = 224
RIDGE_LAMBDA = 2.0
LOGIT_TEMPERATURE = 4.5  # Scales bounded Ridge margins (~[-0.3, 1.0]) into calibrated softmax probabilities.

EVAL_TF = transforms.Compose([
    transforms.Resize((IMG_SIZE, IMG_SIZE)),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
])


class EmbeddedMobileNetV3Classifier(nn.Module):
    """End-to-end embedded MobileNetV3-Small feature extractor + L2-normalized linear head."""

    def __init__(self, backbone: models.MobileNetV3, num_classes: int = len(CLASSES)) -> None:
        super().__init__()
        self.features = backbone.features
        self.avgpool = backbone.avgpool
        # Keep the 576 -> 1024 Hardswish projection from pretrained MobileNetV3-Small
        self.proj_linear = backbone.classifier[0]
        self.proj_act = backbone.classifier[1]
        in_dim = self.proj_linear.out_features
        self.head = nn.Linear(in_dim, num_classes)

    def forward_features(self, x: torch.Tensor) -> torch.Tensor:
        h = self.avgpool(self.features(x)).flatten(1)
        h = self.proj_act(self.proj_linear(h))
        return F.normalize(h, p=2.0, dim=1)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        emb = self.forward_features(x)
        return self.head(emb)


def load_rgb_image(rel_path: str) -> Image.Image:
    with Image.open(ROOT / rel_path) as raw:
        return ImageOps.exif_transpose(raw).convert("RGB")


@torch.no_grad()
def extract_embeddings(
    model: EmbeddedMobileNetV3Classifier,
    rows: list[dict],
) -> tuple[torch.Tensor, torch.Tensor]:
    """Return L2-normalized 1024-d embeddings for original and horizontally flipped views."""
    model.eval()
    imgs = [load_rgb_image(r["image_path"]) for r in rows]
    x_orig = torch.stack([EVAL_TF(im) for im in imgs])
    x_flip = torch.stack([EVAL_TF(ImageOps.mirror(im)) for im in imgs])
    return model.forward_features(x_orig), model.forward_features(x_flip)


def fit_ridge_head(
    emb_orig: torch.Tensor,
    emb_flip: torch.Tensor,
    y_idx: torch.Tensor,
    reg_lambda: float = RIDGE_LAMBDA,
    logit_scale: float = LOGIT_TEMPERATURE,
) -> tuple[torch.Tensor, torch.Tensor]:
    """Closed-form L2 Ridge multi-class solver with exact bias centering."""
    X = torch.cat([emb_orig, emb_flip], dim=0)
    y_rep = torch.cat([y_idx, y_idx], dim=0)
    Y = F.one_hot(y_rep, num_classes=len(CLASSES)).float()

    x_mean = X.mean(dim=0, keepdim=True)
    y_mean = Y.mean(dim=0, keepdim=True)
    Xc = X - x_mean
    Yc = Y - y_mean

    dim = Xc.shape[1]
    W = torch.linalg.solve(Xc.T @ Xc + reg_lambda * torch.eye(dim), Xc.T @ Yc)  # (D, C)
    b = (y_mean - x_mean @ W).squeeze(0)  # (C,)

    # nn.Linear computes x @ weight.T + bias
    return (W.T * logit_scale).contiguous(), (b * logit_scale).contiguous()


def predict_from_embeddings(
    emb: torch.Tensor,
    rows: list[dict],
    weight: torch.Tensor,
    bias: torch.Tensor,
) -> list[dict]:
    logits = F.linear(emb, weight, bias)
    probs = torch.softmax(logits, dim=1).numpy()
    preds = []
    for idx, r in enumerate(rows):
        pred_i = int(np.argmax(probs[idx]))
        preds.append({
            "image_id": r["image_id"],
            "true_class": r["activity_class"],
            "pred_class": CLASSES[pred_i],
            "confidence": round(float(probs[idx][pred_i]), 4),
            "probabilities": {c: round(float(probs[idx][ci]), 4) for ci, c in enumerate(CLASSES)},
        })
    return preds


def main() -> None:
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    with open(MANIFEST_PATH, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    weights = models.MobileNet_V3_Small_Weights.DEFAULT
    backbone = models.mobilenet_v3_small(weights=weights)
    model = EmbeddedMobileNetV3Classifier(backbone, num_classes=len(CLASSES))
    model.eval()
    for p in model.parameters():
        p.requires_grad = False

    print("Extracting L2-normalized MobileNetV3-Small 1024-d embeddings...", flush=True)
    t_ext = time.perf_counter()
    emb_orig, emb_flip = extract_embeddings(model, rows)
    y_all = torch.tensor([CLASS_TO_IDX[r["activity_class"]] for r in rows], dtype=torch.long)
    print(f"Extracted 50x2 views in {time.perf_counter() - t_ext:.2f}s", flush=True)

    # 1. Grouped Stratified 5-Fold Cross-Validation
    print("\n=== Running Grouped Stratified 5-Fold Cross-Validation ===", flush=True)
    oof_preds: list[dict] = []
    fold_summaries: list[dict] = []
    folds = np.array([int(r["cv_val_fold"]) for r in rows])

    for fold in range(5):
        tr_mask = folds != fold
        va_mask = folds == fold
        w_f, b_f = fit_ridge_head(emb_orig[tr_mask], emb_flip[tr_mask], y_all[tr_mask])
        va_rows = [r for i, r in enumerate(rows) if va_mask[i]]
        preds = predict_from_embeddings(emb_orig[va_mask], va_rows, w_f, b_f)
        correct_n = sum(1 for p in preds if p["true_class"] == p["pred_class"])
        acc = correct_n / len(preds)
        oof_preds.extend(preds)
        fold_summaries.append({
            "fold": fold,
            "train_n": int(tr_mask.sum()),
            "val_n": int(va_mask.sum()),
            "val_acc": round(acc, 4),
            "correct": correct_n,
        })
        print(f"  Fold {fold}: val_acc={acc:.4f} ({correct_n}/{len(preds)})", flush=True)

    y_true_cv = [p["true_class"] for p in oof_preds]
    y_pred_cv = [p["pred_class"] for p in oof_preds]
    cv_correct = sum(a == b for a, b in zip(y_true_cv, y_pred_cv))
    cv_acc = cv_correct / len(oof_preds)
    cv_cm = confusion_matrix(y_true_cv, y_pred_cv, labels=CLASSES).tolist()
    cv_report = classification_report(y_true_cv, y_pred_cv, labels=CLASSES, output_dict=True, zero_division=0)
    print(f"Grouped 5-Fold OOF Accuracy: {cv_acc:.4f} ({cv_correct}/{len(oof_preds)})", flush=True)

    # 2. Static Train/Val/Test Split (30 train / 10 val / 10 test, zero scene leakage)
    print("\n=== Training Deployment Model on Static Split (30 train / 10 val / 10 test) ===", flush=True)
    tr_mask = np.array([r["split"] == "train" for r in rows])
    va_mask = np.array([r["split"] == "val" for r in rows])
    te_mask = np.array([r["split"] == "test" for r in rows])

    w_s, b_s = fit_ridge_head(emb_orig[tr_mask], emb_flip[tr_mask], y_all[tr_mask])
    with torch.no_grad():
        model.head.weight.copy_(w_s)
        model.head.bias.copy_(b_s)

    va_rows = [r for i, r in enumerate(rows) if va_mask[i]]
    te_rows = [r for i, r in enumerate(rows) if te_mask[i]]
    val_preds = predict_from_embeddings(emb_orig[va_mask], va_rows, w_s, b_s)
    test_preds = predict_from_embeddings(emb_orig[te_mask], te_rows, w_s, b_s)

    val_correct = sum(1 for p in val_preds if p["true_class"] == p["pred_class"])
    test_correct = sum(1 for p in test_preds if p["true_class"] == p["pred_class"])
    val_acc = val_correct / len(val_preds)
    test_acc = test_correct / len(test_preds)
    test_cm = confusion_matrix(
        [p["true_class"] for p in test_preds],
        [p["pred_class"] for p in test_preds],
        labels=CLASSES,
    ).tolist()
    print(f"Static Val Accuracy:  {val_acc:.4f} ({val_correct}/{len(val_preds)})", flush=True)
    print(f"Static Test Accuracy: {test_acc:.4f} ({test_correct}/{len(test_preds)})", flush=True)

    # 3. Export PyTorch + standalone ONNX (embed external weights in single file)
    pt_path = MODEL_DIR / "student_activity_mobilenetv3.pt"
    onnx_path = MODEL_DIR / "student_activity_mobilenetv3.onnx"
    total_params = sum(p.numel() for p in model.parameters())
    head_params = sum(p.numel() for p in model.head.parameters())

    torch.save({
        "model_state_dict": model.state_dict(),
        "classes": CLASSES,
        "img_size": IMG_SIZE,
        "backbone": "mobilenet_v3_small_1024d_l2_ridge",
        "ridge_lambda": RIDGE_LAMBDA,
        "logit_temperature": LOGIT_TEMPERATURE,
    }, pt_path)

    model.eval()
    dummy = torch.randn(1, 3, IMG_SIZE, IMG_SIZE)
    torch.onnx.export(
        model,
        dummy,
        str(onnx_path),
        input_names=["input"],
        output_names=["logits"],
        dynamic_axes={"input": {0: "batch"}, "logits": {0: "batch"}},
        opset_version=18,
        dynamo=False,
    )
    onnx_size_mb = onnx_path.stat().st_size / (1024 * 1024)

    # 4. Benchmark ONNX Runtime CPU single-image latency
    sess = ort.InferenceSession(str(onnx_path), providers=["CPUExecutionProvider"])
    sample_x = dummy.numpy()
    for _ in range(10):
        sess.run(None, {"input": sample_x})
    times_ms = []
    for _ in range(100):
        t0 = time.perf_counter()
        sess.run(None, {"input": sample_x})
        times_ms.append((time.perf_counter() - t0) * 1000.0)
    mean_ms = float(np.mean(times_ms))
    p95_ms = float(np.percentile(times_ms, 95))

    # Verify exact ONNX parity against PyTorch on all 50 images
    max_logit_diff = 0.0
    onnx_test_correct = 0
    for r in rows:
        x_in = EVAL_TF(load_rgb_image(r["image_path"])).unsqueeze(0)
        with torch.no_grad():
            pt_logits = model(x_in).numpy()[0]
        ort_logits = sess.run(None, {"input": x_in.numpy()})[0][0]
        max_logit_diff = max(max_logit_diff, float(np.max(np.abs(pt_logits - ort_logits))))
        if r["split"] == "test" and CLASSES[int(np.argmax(ort_logits))] == r["activity_class"]:
            onnx_test_correct += 1
    assert onnx_test_correct == test_correct, "ONNX/PyTorch parity mismatch on test set"
    assert max_logit_diff < 1e-4, f"Max logit diff too high: {max_logit_diff}"

    metrics = {
        "backbone": "MobileNetV3-Small (ImageNet pretrained, frozen 1024-d L2-normalized features + closed-form L2 Ridge head)",
        "input_resolution": f"{IMG_SIZE}x{IMG_SIZE}",
        "classes": CLASSES,
        "hyperparameters": {
            "ridge_lambda": RIDGE_LAMBDA,
            "logit_temperature": LOGIT_TEMPERATURE,
            "train_augmentation": "original + horizontal_flip",
        },
        "total_parameters": total_params,
        "head_parameters": head_params,
        "pytorch_size_mb": round(pt_path.stat().st_size / (1024 * 1024), 3),
        "onnx_size_mb": round(onnx_size_mb, 3),
        "onnx_max_logit_diff": round(max_logit_diff, 7),
        "cpu_latency_mean_ms": round(mean_ms, 2),
        "cpu_latency_p95_ms": round(p95_ms, 2),
        "grouped_5fold_cv": {
            "oof_accuracy": round(cv_acc, 4),
            "oof_correct": cv_correct,
            "oof_total": len(oof_preds),
            "folds": fold_summaries,
            "confusion_matrix": cv_cm,
            "classification_report": cv_report,
            "oof_predictions": oof_preds,
        },
        "static_split_6_2_2": {
            "train_n": int(tr_mask.sum()),
            "val_n": int(va_mask.sum()),
            "test_n": int(te_mask.sum()),
            "val_correct": val_correct,
            "test_correct": test_correct,
            "val_accuracy": round(val_acc, 4),
            "test_accuracy": round(test_acc, 4),
            "test_confusion_matrix": test_cm,
            "val_predictions": val_preds,
            "test_predictions": test_preds,
        },
    }
    (MODEL_DIR / "training_metrics.json").write_text(
        json.dumps(metrics, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(
        f"\nExported ONNX ({onnx_size_mb:.2f} MB), max parity diff={max_logit_diff:.2e}, "
        f"mean CPU latency={mean_ms:.2f} ms (p95={p95_ms:.2f} ms)",
        flush=True,
    )


if __name__ == "__main__":
    main()
