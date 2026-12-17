"""Train and evaluate a multi-task embedded MobileNetV3-Small classroom model.

Reads Student_Activity_Corpus/student_activity_dataset.csv (read-only; preserves
all owner-corrected student counts) and splits/split_manifest.csv.

Outputs predicted class logits (5 classes) and auxiliary log1p crowd/target
count estimates from shared frozen ImageNet 1024-d L2-normalized features via
closed-form L2 Ridge regression (zero test leakage across 44 scene groups).

Outputs:
- model/student_activity_mobilenetv3.pt
- model/student_activity_mobilenetv3.onnx
- model/training_metrics.json
"""

from __future__ import annotations

import csv
import hashlib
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
DATASET_CSV = ROOT / "Student_Activity_Corpus" / "student_activity_dataset.csv"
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
COUNT_VIS_LAMBDA = 1.0
COUNT_TGT_LAMBDA = 2.0
LOGIT_TEMPERATURE = 4.5  # Calibrates bounded Ridge class margins into softmax probabilities.

EVAL_TF = transforms.Compose([
    transforms.Resize((IMG_SIZE, IMG_SIZE)),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
])


class EmbeddedMobileNetV3Classifier(nn.Module):
    """End-to-end MobileNetV3-Small classifier + auxiliary log1p student-count regressor."""

    def __init__(self, backbone: models.MobileNetV3, num_classes: int = len(CLASSES)) -> None:
        super().__init__()
        self.features = backbone.features
        self.avgpool = backbone.avgpool
        self.proj_linear = backbone.classifier[0]
        self.proj_act = backbone.classifier[1]
        in_dim = self.proj_linear.out_features
        self.head = nn.Linear(in_dim, num_classes)
        self.count_head = nn.Linear(in_dim, 2)  # [log1p(visible_students), log1p(target_students)]

    def forward_features(self, x: torch.Tensor) -> torch.Tensor:
        h = self.avgpool(self.features(x)).flatten(1)
        h = self.proj_act(self.proj_linear(h))
        return F.normalize(h, p=2.0, dim=1)

    def forward(self, x: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
        emb = self.forward_features(x)
        return self.head(emb), self.count_head(emb)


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


def _solve_ridge(X: torch.Tensor, Y: torch.Tensor, reg_lambda: float) -> tuple[torch.Tensor, torch.Tensor]:
    x_mean = X.mean(dim=0, keepdim=True)
    y_mean = Y.mean(dim=0, keepdim=True)
    Xc = X - x_mean
    Yc = Y - y_mean
    dim = Xc.shape[1]
    W = torch.linalg.solve(Xc.T @ Xc + reg_lambda * torch.eye(dim), Xc.T @ Yc)
    b = (y_mean - x_mean @ W).squeeze(0)
    return W, b


def fit_ridge_head(
    emb_orig: torch.Tensor,
    emb_flip: torch.Tensor,
    y_idx: torch.Tensor,
    reg_lambda: float = RIDGE_LAMBDA,
    logit_scale: float = LOGIT_TEMPERATURE,
) -> tuple[torch.Tensor, torch.Tensor]:
    X = torch.cat([emb_orig, emb_flip], dim=0)
    y_rep = torch.cat([y_idx, y_idx], dim=0)
    Y = F.one_hot(y_rep, num_classes=len(CLASSES)).float()
    W, b = _solve_ridge(X, Y, reg_lambda)
    return (W.T * logit_scale).contiguous(), (b * logit_scale).contiguous()


def fit_count_ridge_head(
    emb_orig: torch.Tensor,
    emb_flip: torch.Tensor,
    vis_counts: torch.Tensor,
    tgt_counts: torch.Tensor,
) -> tuple[torch.Tensor, torch.Tensor]:
    X = torch.cat([emb_orig, emb_flip], dim=0)
    y_vis = torch.log1p(torch.cat([vis_counts, vis_counts], dim=0)).unsqueeze(1)
    y_tgt = torch.log1p(torch.cat([tgt_counts, tgt_counts], dim=0)).unsqueeze(1)
    Wv, bv = _solve_ridge(X, y_vis, COUNT_VIS_LAMBDA)
    Wt, bt = _solve_ridge(X, y_tgt, COUNT_TGT_LAMBDA)
    weight = torch.cat([Wv.T, Wt.T], dim=0).contiguous()  # (2, D)
    bias = torch.cat([bv, bt], dim=0).contiguous()        # (2,)
    return weight, bias


def predict_from_embeddings(
    emb: torch.Tensor,
    rows: list[dict],
    weight: torch.Tensor,
    bias: torch.Tensor,
    c_weight: torch.Tensor,
    c_bias: torch.Tensor,
) -> list[dict]:
    logits = F.linear(emb, weight, bias)
    probs = torch.softmax(logits, dim=1).numpy()
    log_counts = F.linear(emb, c_weight, c_bias)
    est_counts = torch.expm1(log_counts).clamp(min=1.0).numpy()

    preds = []
    for idx, r in enumerate(rows):
        pred_i = int(np.argmax(probs[idx]))
        true_vis = int(r["number_of_visible_students"])
        true_tgt = int(r["number_of_students_showing_target_activity"])
        preds.append({
            "image_id": r["image_id"],
            "true_class": r["activity_class"],
            "pred_class": CLASSES[pred_i],
            "confidence": round(float(probs[idx][pred_i]), 4),
            "probabilities": {c: round(float(probs[idx][ci]), 4) for ci, c in enumerate(CLASSES)},
            "true_visible_students": true_vis,
            "true_target_students": true_tgt,
            "est_visible_students": round(float(est_counts[idx][0]), 2),
            "est_target_students": round(float(est_counts[idx][1]), 2),
        })
    return preds


def compute_density_breakdown(oof_preds: list[dict]) -> dict:
    buckets = {
        "small_1_to_5": [p for p in oof_preds if p["true_visible_students"] <= 5],
        "medium_6_to_15": [p for p in oof_preds if 6 <= p["true_visible_students"] <= 15],
        "large_16_plus": [p for p in oof_preds if p["true_visible_students"] >= 16],
    }
    out = {}
    for key, items in buckets.items():
        correct = sum(1 for p in items if p["true_class"] == p["pred_class"])
        out[key] = {
            "count": len(items),
            "correct": correct,
            "accuracy": round(correct / len(items), 4) if items else 0.0,
        }
    return out


def count_metrics(preds: list[dict]) -> dict:
    v_true = np.array([p["true_visible_students"] for p in preds], dtype=float)
    v_est = np.array([p["est_visible_students"] for p in preds], dtype=float)
    t_true = np.array([p["true_target_students"] for p in preds], dtype=float)
    t_est = np.array([p["est_target_students"] for p in preds], dtype=float)
    return {
        "visible_mae": round(float(np.mean(np.abs(v_est - v_true))), 2),
        "visible_pearson_r": round(float(np.corrcoef(v_est, v_true)[0, 1]), 3),
        "target_mae": round(float(np.mean(np.abs(t_est - t_true))), 2),
        "target_pearson_r": round(float(np.corrcoef(t_est, t_true)[0, 1]), 3),
    }


def main() -> None:
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    # Read-only verification against authoritative owner-edited student_activity_dataset.csv
    ds_sha256 = hashlib.sha256(DATASET_CSV.read_bytes()).hexdigest()
    with open(DATASET_CSV, newline="", encoding="utf-8") as f:
        ds_by_id = {r["image_id"]: r for r in csv.DictReader(f)}
    with open(MANIFEST_PATH, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    assert len(ds_by_id) == 50 and len(rows) == 50
    for r in rows:
        ds_r = ds_by_id[r["image_id"]]
        assert int(r["number_of_visible_students"]) == int(ds_r["number_of_visible_students"])
        assert int(r["number_of_students_showing_target_activity"]) == int(
            ds_r["number_of_students_showing_target_activity"]
        )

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
    vis_all = torch.tensor([float(r["number_of_visible_students"]) for r in rows], dtype=torch.float32)
    tgt_all = torch.tensor([float(r["number_of_students_showing_target_activity"]) for r in rows], dtype=torch.float32)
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
        cw_f, cb_f = fit_count_ridge_head(emb_orig[tr_mask], emb_flip[tr_mask], vis_all[tr_mask], tgt_all[tr_mask])
        va_rows = [r for i, r in enumerate(rows) if va_mask[i]]
        preds = predict_from_embeddings(emb_orig[va_mask], va_rows, w_f, b_f, cw_f, cb_f)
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
    cv_counts_eval = count_metrics(oof_preds)
    density_breakdown = compute_density_breakdown(oof_preds)
    print(f"Grouped 5-Fold OOF Accuracy: {cv_acc:.4f} ({cv_correct}/{len(oof_preds)})", flush=True)
    print(f"5-Fold Count Estimation: Visible MAE={cv_counts_eval['visible_mae']} (r={cv_counts_eval['visible_pearson_r']}), Target MAE={cv_counts_eval['target_mae']}", flush=True)

    # 2. Static Train/Val/Test Split (30 train / 10 val / 10 test, zero scene leakage)
    print("\n=== Training Deployment Model on Static Split (30 train / 10 val / 10 test) ===", flush=True)
    tr_mask = np.array([r["split"] == "train" for r in rows])
    va_mask = np.array([r["split"] == "val" for r in rows])
    te_mask = np.array([r["split"] == "test" for r in rows])

    w_s, b_s = fit_ridge_head(emb_orig[tr_mask], emb_flip[tr_mask], y_all[tr_mask])
    cw_s, cb_s = fit_count_ridge_head(emb_orig[tr_mask], emb_flip[tr_mask], vis_all[tr_mask], tgt_all[tr_mask])
    with torch.no_grad():
        model.head.weight.copy_(w_s)
        model.head.bias.copy_(b_s)
        model.count_head.weight.copy_(cw_s)
        model.count_head.bias.copy_(cb_s)

    va_rows = [r for i, r in enumerate(rows) if va_mask[i]]
    te_rows = [r for i, r in enumerate(rows) if te_mask[i]]
    val_preds = predict_from_embeddings(emb_orig[va_mask], va_rows, w_s, b_s, cw_s, cb_s)
    test_preds = predict_from_embeddings(emb_orig[te_mask], te_rows, w_s, b_s, cw_s, cb_s)

    val_correct = sum(1 for p in val_preds if p["true_class"] == p["pred_class"])
    test_correct = sum(1 for p in test_preds if p["true_class"] == p["pred_class"])
    val_acc = val_correct / len(val_preds)
    test_acc = test_correct / len(test_preds)
    test_cm = confusion_matrix(
        [p["true_class"] for p in test_preds],
        [p["pred_class"] for p in test_preds],
        labels=CLASSES,
    ).tolist()
    val_counts_eval = count_metrics(val_preds)
    test_counts_eval = count_metrics(test_preds)
    print(f"Static Val Accuracy:  {val_acc:.4f} ({val_correct}/{len(val_preds)})", flush=True)
    print(f"Static Test Accuracy: {test_acc:.4f} ({test_correct}/{len(test_preds)})", flush=True)

    # 3. Export PyTorch + standalone dual-output ONNX
    pt_path = MODEL_DIR / "student_activity_mobilenetv3.pt"
    onnx_path = MODEL_DIR / "student_activity_mobilenetv3.onnx"
    total_params = sum(p.numel() for p in model.parameters())
    head_params = sum(p.numel() for p in model.head.parameters()) + sum(p.numel() for p in model.count_head.parameters())

    torch.save({
        "model_state_dict": model.state_dict(),
        "classes": CLASSES,
        "img_size": IMG_SIZE,
        "backbone": "mobilenet_v3_small_1024d_l2_ridge_multitask",
        "ridge_lambda": RIDGE_LAMBDA,
        "count_vis_lambda": COUNT_VIS_LAMBDA,
        "count_tgt_lambda": COUNT_TGT_LAMBDA,
        "logit_temperature": LOGIT_TEMPERATURE,
        "dataset_csv_sha256": ds_sha256,
    }, pt_path)

    model.eval()
    dummy = torch.randn(1, 3, IMG_SIZE, IMG_SIZE)
    torch.onnx.export(
        model,
        dummy,
        str(onnx_path),
        input_names=["input"],
        output_names=["logits", "count_log1p"],
        dynamic_axes={"input": {0: "batch"}, "logits": {0: "batch"}, "count_log1p": {0: "batch"}},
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
    max_count_diff = 0.0
    onnx_test_correct = 0
    for r in rows:
        x_in = EVAL_TF(load_rgb_image(r["image_path"])).unsqueeze(0)
        with torch.no_grad():
            pt_logits, pt_cnt = model(x_in)
            pt_logits = pt_logits.numpy()[0]
            pt_cnt = pt_cnt.numpy()[0]
        ort_outs = sess.run(None, {"input": x_in.numpy()})
        ort_logits, ort_cnt = ort_outs[0][0], ort_outs[1][0]
        max_logit_diff = max(max_logit_diff, float(np.max(np.abs(pt_logits - ort_logits))))
        max_count_diff = max(max_count_diff, float(np.max(np.abs(pt_cnt - ort_cnt))))
        if r["split"] == "test" and CLASSES[int(np.argmax(ort_logits))] == r["activity_class"]:
            onnx_test_correct += 1
    assert onnx_test_correct == test_correct, "ONNX/PyTorch parity mismatch on test set"
    assert max_logit_diff < 1e-4 and max_count_diff < 1e-4

    owner_summary = {
        "total_visible_students": int(vis_all.sum().item()),
        "total_target_students": int(tgt_all.sum().item()),
        "visible_min": int(vis_all.min().item()),
        "visible_max": int(vis_all.max().item()),
        "visible_mean": round(float(vis_all.mean().item()), 2),
        "target_mean": round(float(tgt_all.mean().item()), 2),
        "per_class": {
            cls: {
                "visible_sum": int(sum(int(r["number_of_visible_students"]) for r in rows if r["activity_class"] == cls)),
                "target_sum": int(sum(int(r["number_of_students_showing_target_activity"]) for r in rows if r["activity_class"] == cls)),
            }
            for cls in CLASSES
        },
    }

    metrics = {
        "backbone": "MobileNetV3-Small (ImageNet pretrained, frozen 1024-d L2-normalized features + dual L2 Ridge heads)",
        "input_resolution": f"{IMG_SIZE}x{IMG_SIZE}",
        "dataset_csv_sha256": ds_sha256,
        "classes": CLASSES,
        "hyperparameters": {
            "ridge_lambda": RIDGE_LAMBDA,
            "count_vis_lambda": COUNT_VIS_LAMBDA,
            "count_tgt_lambda": COUNT_TGT_LAMBDA,
            "logit_temperature": LOGIT_TEMPERATURE,
            "train_augmentation": "original + horizontal_flip",
        },
        "total_parameters": total_params,
        "head_parameters": head_params,
        "pytorch_size_mb": round(pt_path.stat().st_size / (1024 * 1024), 3),
        "onnx_size_mb": round(onnx_size_mb, 3),
        "onnx_max_logit_diff": round(max_logit_diff, 7),
        "onnx_max_count_diff": round(max_count_diff, 7),
        "cpu_latency_mean_ms": round(mean_ms, 2),
        "cpu_latency_p95_ms": round(p95_ms, 2),
        "owner_verified_count_summary": owner_summary,
        "grouped_5fold_cv": {
            "oof_accuracy": round(cv_acc, 4),
            "oof_correct": cv_correct,
            "oof_total": len(oof_preds),
            "folds": fold_summaries,
            "confusion_matrix": cv_cm,
            "classification_report": cv_report,
            "density_stratified_accuracy": density_breakdown,
            "count_estimation": cv_counts_eval,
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
            "val_count_estimation": val_counts_eval,
            "test_count_estimation": test_counts_eval,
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
        f"\nExported dual-head ONNX ({onnx_size_mb:.2f} MB), max parity diff={max_logit_diff:.2e}, "
        f"mean CPU latency={mean_ms:.2f} ms (p95={p95_ms:.2f} ms)",
        flush=True,
    )


if __name__ == "__main__":
    main()
