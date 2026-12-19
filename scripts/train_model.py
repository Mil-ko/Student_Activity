"""Train, calibrate, and evaluate the multi-task embedded MobileNetV3-Small model.

Preserves original Student_Activity_Corpus/student_activity_dataset.csv (read-only;
owner-edited student counts untouched) and splits/split_manifest.csv.

Capabilities added in Phase 3:
- Weighted Ridge solver + 4-view (orig, mirror, 82% center crop, brightness/contrast)
  count-head training with small-scene weighting (vis <= 3).
- Safe integration of owner-verified webcam samples from Real_World_Corpus/ with
  session-grouped train/val/test assignment to prevent temporal burst leakage.
- Automatic `Empty` class support once >= 5 verified Empty frames exist.
- Held-out ECE, Brier score, count MAE, count RMSE, and small-scene breakdowns.
- Strict readiness gate for `--promote` so biased or under-sampled checkpoints never
  overwrite the verified production model/student_activity_mobilenetv3.onnx.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import time
from collections import defaultdict
from pathlib import Path

import numpy as np
import onnxruntime as ort
import torch
import torch.nn as nn
import torch.nn.functional as F
from PIL import Image, ImageEnhance, ImageOps
from sklearn.metrics import classification_report, confusion_matrix
from torchvision import models, transforms

torch.set_num_threads(1)

ROOT = Path(__file__).resolve().parent.parent
DATASET_CSV = ROOT / "Student_Activity_Corpus" / "student_activity_dataset.csv"
MANIFEST_PATH = ROOT / "splits" / "split_manifest.csv"
BBOX_CSV = ROOT / "annotations" / "student_annotations.csv"
MODEL_DIR = ROOT / "model"
DEFAULT_COLLECTED_DIR = ROOT / "Real_World_Corpus"

BASE_CLASSES = [
    "Attending",
    "Looking_Back",
    "Side_Talking",
    "Using_Mobile_Phone",
    "Sleeping",
]
MIN_EMPTY_FOR_CLASS = 5
MIN_REAL_PER_CLASS_PROMOTE = 5
MIN_SOLO_ATTENDING_PROMOTE = 3
MIN_SESSIONS_PER_CLASS_PROMOTE = 2

IMG_SIZE = 224
RIDGE_LAMBDA = 2.0
CELL_RIDGE_LAMBDA = 4.0
CELL_FUSION_WEIGHT = 0.12
COUNT_VIS_LAMBDA = 0.35
COUNT_TGT_LAMBDA = 0.35
LOGIT_TEMPERATURE = 5.5  # Calibrates bounded Ridge class margins into softmax probabilities.

EVAL_TF = transforms.Compose([
    transforms.Resize((IMG_SIZE, IMG_SIZE)),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
])


class EmbeddedMobileNetV3Classifier(nn.Module):
    """End-to-end MobileNetV3-Small multi-layer classifier + bbox-cell CAM + log1p count regressor."""

    MULTI_DIM = 1024 + 40 + 48 + 96 + 576 + 576 + 96  # 2456

    def __init__(
        self,
        backbone: models.MobileNetV3,
        num_classes: int = len(BASE_CLASSES),
        cell_weight: float = CELL_FUSION_WEIGHT,
    ) -> None:
        super().__init__()
        self.features = backbone.features
        self.avgpool = backbone.avgpool
        self.proj_linear = backbone.classifier[0]
        self.proj_act = backbone.classifier[1]
        self.cell_weight = float(cell_weight)
        self.head = nn.Linear(self.MULTI_DIM, num_classes)
        self.cell_head = nn.Linear(576, num_classes)
        self.count_head = nn.Linear(self.MULTI_DIM, 2)  # [log1p(visible_students), log1p(target_students)]

    def forward_features_and_cells(self, x: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
        """Return (2456-d multi-layer L2-normalized scene embedding, [B, 49, 576] normalized cells)."""
        f6 = f8 = f11 = f12 = None
        h = x
        for idx, layer in enumerate(self.features):
            h = layer(h)
            if idx == 6:
                f6 = h
            elif idx == 8:
                f8 = h
            elif idx == 11:
                f11 = h
            elif idx == 12:
                f12 = h
        assert f6 is not None and f8 is not None and f11 is not None and f12 is not None

        g12 = self.avgpool(f12).flatten(1)
        e_proj = F.normalize(self.proj_act(self.proj_linear(g12)), p=2.0, dim=1)
        e_f6 = F.normalize(f6.mean(dim=(2, 3)), p=2.0, dim=1)
        e_f8 = F.normalize(f8.mean(dim=(2, 3)), p=2.0, dim=1)
        e_f11 = F.normalize(f11.mean(dim=(2, 3)), p=2.0, dim=1)
        e_f11_max = F.normalize(f11.amax(dim=(2, 3)), p=2.0, dim=1)
        e_f12_max = F.normalize(f12.amax(dim=(2, 3)), p=2.0, dim=1)

        f12_flat = f12.flatten(2)
        f12_var = ((f12_flat - f12_flat.mean(dim=2, keepdim=True)) ** 2).mean(dim=2)
        e_f12_std = F.normalize(torch.sqrt(f12_var + 1e-8), p=2.0, dim=1)

        mv_rich = F.normalize(
            torch.cat(
                [e_proj, 0.35 * e_f6, 0.50 * e_f8, 0.50 * e_f11, 0.50 * e_f12_max, 0.30 * e_f12_std, 0.30 * e_f11_max],
                dim=1,
            ),
            p=2.0,
            dim=1,
        )
        cells576 = F.normalize(f12_flat.transpose(1, 2), p=2.0, dim=2)
        return mv_rich, cells576

    def forward_features(self, x: torch.Tensor) -> torch.Tensor:
        mv_rich, _ = self.forward_features_and_cells(x)
        return mv_rich

    def forward(self, x: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
        mv_rich, cells576 = self.forward_features_and_cells(x)
        scene_logits = self.head(mv_rich)
        if self.cell_weight > 0.0:
            cell_logits = self.cell_head(cells576)
            c_max = cell_logits.amax(dim=1, keepdim=True)
            cell_lse = c_max.squeeze(1) + torch.log(torch.exp(cell_logits - c_max).mean(dim=1))
            logits = (1.0 - self.cell_weight) * scene_logits + self.cell_weight * cell_lse
        else:
            logits = scene_logits
        return logits, self.count_head(mv_rich)


def load_bbox_annotations(csv_path: Path = BBOX_CSV) -> dict[str, list[tuple[int, int, int, int]]]:
    """Load per-target-student bounding boxes (xywh pixels) from annotations/student_annotations.csv."""
    boxes_by_id: dict[str, list[tuple[int, int, int, int]]] = defaultdict(list)
    if not csv_path.is_file():
        return boxes_by_id
    with open(csv_path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r.get("bbox_annotation_status") != "annotated_target_students":
                continue
            try:
                bx, by = int(r["bbox_x"]), int(r["bbox_y"])
                bw, bh = int(r["bbox_width"]), int(r["bbox_height"])
            except (KeyError, ValueError):
                continue
            if bw > 0 and bh > 0:
                boxes_by_id[r["image_id"]].append((bx, by, bw, bh))
    return boxes_by_id


def _build_bbox_mask_7x7(boxes_xyxy_norm: list[tuple[float, float, float, float]]) -> torch.Tensor:
    sub = 28
    hi = torch.zeros((sub, sub), dtype=torch.float32)
    for x1, y1, x2, y2 in boxes_xyxy_norm:
        ix1 = max(0, min(sub - 1, int(math.floor(x1 * sub))))
        iy1 = max(0, min(sub - 1, int(math.floor(y1 * sub))))
        ix2 = max(ix1 + 1, min(sub, int(math.ceil(x2 * sub))))
        iy2 = max(iy1 + 1, min(sub, int(math.ceil(y2 * sub))))
        hi[iy1:iy2, ix1:ix2] = 1.0
    return F.avg_pool2d(hi.unsqueeze(0).unsqueeze(0), kernel_size=4, stride=4).squeeze(0).reshape(49).clamp(0.0, 1.0)


def _make_solo_crop_window(bx: int, by: int, bw: int, bh: int, img_w: int, img_h: int, scale: float = 1.25) -> tuple[int, int, int, int]:
    cx, cy = bx + bw / 2.0, by + bh / 2.0
    side = max(max(bw, bh) * scale, 96.0)
    x1, y1 = int(round(cx - side / 2.0)), int(round(cy - side / 2.0))
    x2, y2 = int(round(cx + side / 2.0)), int(round(cy + side / 2.0))
    if x1 < 0:
        x2 = min(img_w, x2 - x1)
        x1 = 0
    if y1 < 0:
        y2 = min(img_h, y2 - y1)
        y1 = 0
    if x2 > img_w:
        x1 = max(0, x1 - (x2 - img_w))
        x2 = img_w
    if y2 > img_h:
        y1 = max(0, y1 - (y2 - img_h))
        y2 = img_h
    return max(0, x1), max(0, y1), min(img_w, x2), min(img_h, y2)


def load_rgb_image(row: dict) -> Image.Image:
    p = Path(row["_abs_path"]) if row.get("_abs_path") else (ROOT / row["image_path"])
    with Image.open(p) as raw:
        return ImageOps.exif_transpose(raw).convert("RGB")


def _center_crop_82(im: Image.Image) -> Image.Image:
    w, h = im.size
    dx, dy = int(w * 0.09), int(h * 0.09)
    if w - 2 * dx >= 32 and h - 2 * dy >= 32:
        return im.crop((dx, dy, w - dx, h - dy))
    return im


def _color_jitter_det(im: Image.Image) -> Image.Image:
    im_b = ImageEnhance.Brightness(im).enhance(1.10)
    return ImageEnhance.Contrast(im_b).enhance(1.08)


@torch.no_grad()
def extract_embeddings_4view(
    model: EmbeddedMobileNetV3Classifier,
    rows: list[dict],
    bboxes_by_id: dict[str, list[tuple[int, int, int, int]]] | None = None,
) -> dict:
    """Extract 4-view multi-layer features, 7x7 cells, bbox masks, and solo tight bbox crops."""
    model.eval()
    imgs = [load_rgb_image(r) for r in rows]
    x_orig = torch.stack([EVAL_TF(im) for im in imgs])
    x_flip = torch.stack([EVAL_TF(ImageOps.mirror(im)) for im in imgs])
    x_zoom = torch.stack([EVAL_TF(_center_crop_82(im)) for im in imgs])
    x_color = torch.stack([EVAL_TF(_color_jitter_det(im)) for im in imgs])

    mv_o, cells_o = model.forward_features_and_cells(x_orig)
    mv_f, cells_f = model.forward_features_and_cells(x_flip)
    mv_z, _ = model.forward_features_and_cells(x_zoom)
    mv_c, _ = model.forward_features_and_cells(x_color)

    masks_orig: list[torch.Tensor] = []
    masks_flip: list[torch.Tensor] = []
    solo_tensors: list[torch.Tensor] = []
    solo_row_indices: list[int] = []

    for r_idx, (r, im) in enumerate(zip(rows, imgs)):
        w, h = im.size
        boxes = (bboxes_by_id or {}).get(r["image_id"], [])
        norm_full = [(bx / w, by / h, (bx + bw) / w, (by + bh) / h) for bx, by, bw, bh in boxes]
        norm_flip = [(1.0 - x2, y1, 1.0 - x1, y2) for x1, y1, x2, y2 in norm_full]
        masks_orig.append(_build_bbox_mask_7x7(norm_full))
        masks_flip.append(_build_bbox_mask_7x7(norm_flip))

        vis = float(r["number_of_visible_students"])
        cls = r["activity_class"]
        if boxes and vis <= 8.0 and cls != "Side_Talking":
            for bx, by, bw, bh in boxes[:3]:
                cw_b = _make_solo_crop_window(bx, by, bw, bh, w, h, 1.25)
                if (cw_b[2] - cw_b[0]) > 0.90 * w and (cw_b[3] - cw_b[1]) > 0.90 * h:
                    continue
                cim = im.crop(cw_b)
                solo_tensors.append(EVAL_TF(cim))
                solo_row_indices.append(r_idx)
                solo_tensors.append(EVAL_TF(ImageOps.mirror(cim)))
                solo_row_indices.append(r_idx)

    solo_mv = model.forward_features(torch.stack(solo_tensors)) if solo_tensors else torch.zeros((0, model.MULTI_DIM))
    return {
        "views": (mv_o, mv_f, mv_z, mv_c),
        "cells": (cells_o, cells_f),
        "masks": (torch.stack(masks_orig), torch.stack(masks_flip)),
        "solo_mv": solo_mv,
        "solo_row_indices": solo_row_indices,
    }


def _solve_weighted_ridge(
    X: torch.Tensor,
    Y: torch.Tensor,
    reg_lambda: float,
    sample_weights: torch.Tensor | None = None,
) -> tuple[torch.Tensor, torch.Tensor]:
    if sample_weights is None:
        w_col = torch.ones((X.shape[0], 1), dtype=X.dtype)
    else:
        w = sample_weights.to(dtype=X.dtype).clamp(min=1e-6)
        w = w / w.mean()  # Preserve regularizer scale relative to sample count.
        w_col = w.unsqueeze(1)

    w_sum = w_col.sum()
    x_mean = (X * w_col).sum(dim=0, keepdim=True) / w_sum
    y_mean = (Y * w_col).sum(dim=0, keepdim=True) / w_sum
    Xc = X - x_mean
    Yc = Y - y_mean
    dim = Xc.shape[1]
    Xcw = Xc * w_col
    W = torch.linalg.solve(Xcw.T @ Xc + reg_lambda * torch.eye(dim), Xcw.T @ Yc)
    b = (y_mean - x_mean @ W).squeeze(0)
    return W, b


def fit_ridge_head(
    emb_views: list[torch.Tensor],
    y_idx: torch.Tensor,
    num_classes: int,
    sample_weights: torch.Tensor | None = None,
    reg_lambda: float = RIDGE_LAMBDA,
    logit_scale: float = LOGIT_TEMPERATURE,
) -> tuple[torch.Tensor, torch.Tensor]:
    X = torch.cat(emb_views, dim=0)
    y_rep = torch.cat([y_idx] * len(emb_views), dim=0)
    Y = F.one_hot(y_rep, num_classes=num_classes).float()
    w_rep = torch.cat([sample_weights] * len(emb_views), dim=0) if sample_weights is not None else None
    W, b = _solve_weighted_ridge(X, Y, reg_lambda, sample_weights=w_rep)
    return (W.T * logit_scale).contiguous(), (b * logit_scale).contiguous()


def fit_cell_ridge_head(
    cells_views: list[torch.Tensor],
    masks_views: list[torch.Tensor],
    y_idx: torch.Tensor,
    num_classes: int,
    reg_lambda: float = CELL_RIDGE_LAMBDA,
    logit_scale: float = LOGIT_TEMPERATURE,
) -> tuple[torch.Tensor, torch.Tensor]:
    """Train 576-d spatial 7x7 cell classifier strictly on cells overlapping annotated target bboxes."""
    xs_list, ys_list, ws_list = [], [], []
    for cells_v, masks_v in zip(cells_views, masks_views):
        for i in range(cells_v.shape[0]):
            m = masks_v[i]
            sel = m >= 0.35
            if torch.any(sel):
                xs_list.append(cells_v[i][sel])
                n_sel = int(sel.sum().item())
                ys_list.append(torch.full((n_sel,), int(y_idx[i].item()), dtype=torch.long))
                ws_list.append(m[sel])
    if not xs_list:
        return torch.zeros((num_classes, 576)), torch.zeros(num_classes)
    X = torch.cat(xs_list, dim=0)
    y_cat = torch.cat(ys_list, dim=0)
    w_cat = torch.cat(ws_list, dim=0)
    # Balance cell weights per class so multi-student Attending scenes do not dominate.
    for ci in range(num_classes):
        mc = y_cat == ci
        if torch.any(mc):
            w_cat[mc] = w_cat[mc] / w_cat[mc].sum()
    Y = F.one_hot(y_cat, num_classes=num_classes).float()
    W, b = _solve_weighted_ridge(X, Y, reg_lambda, sample_weights=w_cat)
    return (W.T * logit_scale).contiguous(), (b * logit_scale).contiguous()


def fit_count_ridge_head(
    emb_views_count: list[torch.Tensor],
    vis_counts: torch.Tensor,
    tgt_counts: torch.Tensor,
    solo_embs: torch.Tensor | None = None,
    solo_weight: float = 1.5,
    reg_vis: float = COUNT_VIS_LAMBDA,
    reg_tgt: float = COUNT_TGT_LAMBDA,
    small_scene_weight: float = 4.0,
) -> tuple[torch.Tensor, torch.Tensor]:
    X = torch.cat(emb_views_count, dim=0)
    vis_rep = torch.cat([vis_counts] * len(emb_views_count), dim=0)
    tgt_rep = torch.cat([tgt_counts] * len(emb_views_count), dim=0)
    w = torch.where(vis_rep <= 3.0, small_scene_weight, torch.where(vis_rep <= 8.0, 1.5, 1.0))

    if solo_embs is not None and solo_embs.shape[0] > 0:
        n_solo = solo_embs.shape[0]
        X = torch.cat([X, solo_embs], dim=0)
        ones = torch.ones(n_solo, dtype=vis_rep.dtype)
        vis_rep = torch.cat([vis_rep, ones], dim=0)
        tgt_rep = torch.cat([tgt_rep, ones], dim=0)
        w = torch.cat([w, torch.full((n_solo,), solo_weight, dtype=w.dtype)], dim=0)

    y_vis = torch.log1p(vis_rep).unsqueeze(1)
    y_tgt = torch.log1p(tgt_rep).unsqueeze(1)
    Wv, bv = _solve_weighted_ridge(X, y_vis, reg_vis, sample_weights=w)
    Wt, bt = _solve_weighted_ridge(X, y_tgt, reg_tgt, sample_weights=w)
    weight = torch.cat([Wv.T, Wt.T], dim=0).contiguous()  # (2, D)
    bias = torch.cat([bv, bt], dim=0).contiguous()        # (2,)
    return weight, bias


def compute_classification_sample_weights(
    rows: list[dict],
    y_idx: torch.Tensor,
    num_classes: int,
    balance_classes: bool = False,
    real_domain_weight: float = 1.0,
) -> torch.Tensor:
    w = torch.ones(len(rows), dtype=torch.float32)
    if balance_classes and len(rows) > 0:
        counts = torch.bincount(y_idx, minlength=num_classes).float().clamp(min=1.0)
        inv = counts.sum() / (num_classes * counts)
        w = w * inv[y_idx]
    if abs(real_domain_weight - 1.0) > 1e-6:
        for i, r in enumerate(rows):
            if r.get("_domain") == "real" or r.get("source_type", "").startswith("Real"):
                w[i] *= float(real_domain_weight)
    return w


def predict_from_embeddings(
    emb: torch.Tensor,
    rows: list[dict],
    classes: list[str],
    weight: torch.Tensor,
    bias: torch.Tensor,
    c_weight: torch.Tensor,
    c_bias: torch.Tensor,
    cells: torch.Tensor | None = None,
    cell_weight_mat: torch.Tensor | None = None,
    cell_bias: torch.Tensor | None = None,
    cell_alpha: float = 0.0,
    allow_zero_count: bool = False,
) -> list[dict]:
    logits = F.linear(emb, weight, bias)
    if cell_alpha > 0.0 and cells is not None and cell_weight_mat is not None and cell_bias is not None:
        c_log = F.linear(cells, cell_weight_mat, cell_bias)
        c_max = c_log.amax(dim=1, keepdim=True)
        c_lse = c_max.squeeze(1) + torch.log(torch.exp(c_log - c_max).mean(dim=1))
        logits = (1.0 - cell_alpha) * logits + cell_alpha * c_lse
    probs = torch.softmax(logits, dim=1).numpy()
    log_counts = F.linear(emb, c_weight, c_bias)
    min_c = 0.0 if allow_zero_count else 1.0
    est_counts = torch.expm1(log_counts).clamp(min=min_c).numpy()

    preds = []
    for idx, r in enumerate(rows):
        p_vec = probs[idx]
        order = np.argsort(-p_vec)
        pred_i = int(order[0])
        second_p = float(p_vec[order[1]]) if len(order) > 1 else 0.0
        vals = np.clip(p_vec, 1e-12, 1.0)
        norm_h = float(-np.sum(vals * np.log(vals)) / math.log(len(classes))) if len(classes) > 1 else 0.0
        true_vis = int(r["number_of_visible_students"])
        true_tgt = int(r["number_of_students_showing_target_activity"])
        preds.append({
            "image_id": r["image_id"],
            "origin": r.get("_origin", "original"),
            "true_class": r["activity_class"],
            "pred_class": classes[pred_i],
            "confidence": round(float(p_vec[pred_i]), 4),
            "margin": round(float(p_vec[pred_i] - second_p), 4),
            "normalized_entropy": round(norm_h, 4),
            "probabilities": {c: round(float(p_vec[ci]), 4) for ci, c in enumerate(classes)},
            "true_visible_students": true_vis,
            "true_target_students": true_tgt,
            "est_visible_students": round(float(est_counts[idx][0]), 2),
            "est_target_students": round(float(est_counts[idx][1]), 2),
        })
    return preds


def compute_calibration_metrics(preds: list[dict], classes: list[str], n_bins: int = 10) -> dict:
    if not preds:
        return {"ece": 0.0, "brier": 0.0, "mean_entropy": 0.0, "gate_confident_n": 0, "gate_confident_acc": None}
    c2i = {c: i for i, c in enumerate(classes)}
    confs = np.array([p["confidence"] for p in preds], dtype=float)
    correct = np.array([1.0 if p["true_class"] == p["pred_class"] else 0.0 for p in preds], dtype=float)
    margins = np.array([p["margin"] for p in preds], dtype=float)
    entropies = np.array([p["normalized_entropy"] for p in preds], dtype=float)

    bins = np.linspace(0.0, 1.0, n_bins + 1)
    ece = 0.0
    for i in range(n_bins):
        mask = (confs >= bins[i]) & (confs <= bins[i + 1] if i == n_bins - 1 else confs < bins[i + 1])
        if np.any(mask):
            ece += (float(np.sum(mask)) / len(preds)) * abs(float(np.mean(correct[mask])) - float(np.mean(confs[mask])))

    brier_terms = []
    for p in preds:
        y_vec = np.zeros(len(classes), dtype=float)
        y_vec[c2i[p["true_class"]]] = 1.0
        q_vec = np.array([p["probabilities"][c] for c in classes], dtype=float)
        brier_terms.append(float(np.sum((q_vec - y_vec) ** 2)))

    gate_mask = (confs >= 0.40) & (margins >= 0.10) & (entropies <= 0.88)
    gate_n = int(np.sum(gate_mask))
    unc_n = len(preds) - gate_n
    return {
        "ece": round(float(ece), 4),
        "brier": round(float(np.mean(brier_terms)), 4),
        "mean_entropy": round(float(np.mean(entropies)), 4),
        "gate_confident_n": gate_n,
        "gate_confident_acc": round(float(np.mean(correct[gate_mask])), 4) if gate_n > 0 else None,
        "gate_uncertain_n": unc_n,
        "gate_uncertain_acc": round(float(np.mean(correct[~gate_mask])), 4) if unc_n > 0 else None,
    }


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
    if not preds:
        return {
            "visible_mae": 0.0,
            "visible_rmse": 0.0,
            "visible_pearson_r": 0.0,
            "target_mae": 0.0,
            "target_rmse": 0.0,
            "target_pearson_r": 0.0,
            "small_scene_vis_le_3_n": 0,
            "small_scene_vis_le_3_mae": None,
            "small_scene_vis_le_3_rmse": None,
        }
    v_true = np.array([p["true_visible_students"] for p in preds], dtype=float)
    v_est = np.array([p["est_visible_students"] for p in preds], dtype=float)
    t_true = np.array([p["true_target_students"] for p in preds], dtype=float)
    t_est = np.array([p["est_target_students"] for p in preds], dtype=float)
    v_r = float(np.corrcoef(v_est, v_true)[0, 1]) if np.std(v_est) > 0 and np.std(v_true) > 0 else 0.0
    t_r = float(np.corrcoef(t_est, t_true)[0, 1]) if np.std(t_est) > 0 and np.std(t_true) > 0 else 0.0

    sm_mask = v_true <= 3.0
    sm_n = int(np.sum(sm_mask))
    sm_mae = round(float(np.mean(np.abs(v_est[sm_mask] - v_true[sm_mask]))), 2) if sm_n > 0 else None
    sm_rmse = round(float(np.sqrt(np.mean((v_est[sm_mask] - v_true[sm_mask]) ** 2))), 2) if sm_n > 0 else None
    return {
        "visible_mae": round(float(np.mean(np.abs(v_est - v_true))), 2),
        "visible_rmse": round(float(np.sqrt(np.mean((v_est - v_true) ** 2))), 2),
        "visible_pearson_r": round(v_r, 3),
        "target_mae": round(float(np.mean(np.abs(t_est - t_true))), 2),
        "target_rmse": round(float(np.sqrt(np.mean((t_est - t_true) ** 2))), 2),
        "target_pearson_r": round(t_r, 3),
        "small_scene_vis_le_3_n": sm_n,
        "small_scene_vis_le_3_mae": sm_mae,
        "small_scene_vis_le_3_rmse": sm_rmse,
    }


def load_collected_rows(collected_dir: Path) -> tuple[list[dict], bool, int]:
    """Load verified complete webcam samples from Real_World_Corpus with (session_id, activity_class) grouping."""
    csv_path = collected_dir / "real_world_dataset.csv"
    if not csv_path.is_file():
        return [], False, 0

    with open(csv_path, newline="", encoding="utf-8") as f:
        approved_rows = [r for r in csv.DictReader(f) if r.get("review_status") == "approved"]

    verified_rows: list[dict] = []
    for r in approved_rows:
        cls = r.get("activity_class", "")
        fname = r.get("image_filename", "")
        iid = r.get("image_id", "")
        if not cls or not fname or not iid:
            continue
        img_abs = (collected_dir / cls / fname).resolve()
        lbl_abs = (collected_dir / "labels" / cls / f"{iid}.txt").resolve()
        if not img_abs.is_file() or not lbl_abs.is_file():
            print(
                f"[WARN] Skipping orphaned collected record '{iid}' ({cls}): "
                f"missing {'image' if not img_abs.is_file() else 'annotation'} on disk.",
                flush=True,
            )
            continue
        item = dict(r)
        item["_abs_path"] = str(img_abs)
        item["_origin"] = "collected_real_world"
        item["_domain"] = "real"
        verified_rows.append(item)

    empty_count = sum(1 for r in verified_rows if r.get("activity_class") == "Empty")
    include_empty = empty_count >= MIN_EMPTY_FOR_CLASS
    if 0 < empty_count < MIN_EMPTY_FOR_CLASS:
        print(
            f"[INFO] Found {empty_count}/{MIN_EMPTY_FOR_CLASS} verified Empty frames in {collected_dir.name}; "
            "skipping Empty class until threshold is met.",
            flush=True,
        )

    valid_classes = set(BASE_CLASSES + (["Empty"] if include_empty else []))
    kept: list[dict] = []
    # Strictly group by (session_id, activity_class) so same-session burst frames never leak across splits.
    groups_by_cls: dict[str, list[tuple[str, list[dict]]]] = defaultdict(list)
    by_group: dict[tuple[str, str], list[dict]] = defaultdict(list)

    for item in verified_rows:
        cls = item.get("activity_class", "")
        if cls not in valid_classes:
            continue
        sess = (item.get("session_id") or item.get("image_id") or "default").strip()
        by_group[(cls, f"{sess}::{cls}")].append(item)

    for (cls, gkey), gitems in sorted(by_group.items()):
        groups_by_cls[cls].append((gkey, gitems))

    # Deterministically assign whole (session_id, activity_class) groups into train/val/test & 5 CV folds.
    for cls, glist in sorted(groups_by_cls.items()):
        glist.sort(key=lambda kv: hashlib.md5(kv[0].encode("utf-8")).hexdigest())
        n_g = len(glist)
        for idx, (_gkey, gitems) in enumerate(glist):
            if n_g == 1:
                sp = "train"
            elif n_g == 2:
                sp = "train" if idx == 0 else "test"
            elif n_g == 3:
                sp = ("train", "val", "test")[idx]
            elif n_g == 4:
                sp = ("train", "train", "val", "test")[idx]
            else:
                slot = idx % 5
                sp = "test" if slot == 4 else ("val" if slot == 3 else "train")
            fold = idx % 5
            for item in gitems:
                item["split"] = sp
                item["cv_val_fold"] = str(fold)
                kept.append(item)

    return kept, include_empty, empty_count


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description="Train/evaluate Student Activity ONNX classifier & count regressor.")
    ap.add_argument("--include-collected", action="store_true", help="Include verified Real_World_Corpus captures.")
    ap.add_argument("--collected-dir", type=Path, default=DEFAULT_COLLECTED_DIR, help="Path to Real_World_Corpus.")
    ap.add_argument("--out-dir", type=Path, default=ROOT / "model_candidates" / "latest", help="Output directory for candidate artifacts.")
    ap.add_argument("--promote", action="store_true", help="Promote trained model to production model/ ONLY if quality gate passes.")
    ap.add_argument("--balance-classes", action="store_true", help="Apply inverse-frequency class weights to classification head.")
    ap.add_argument("--real-weight", type=float, default=1.0, help="Extra weight on real-world photos during classification fit.")
    ap.add_argument("--count-4view", action="store_true", default=True, help="Train count head on 4 views (orig, mirror, crop, jitter).")
    ap.add_argument("--no-count-4view", dest="count_4view", action="store_false", help="Revert count head to 2 views only.")
    ap.add_argument("--small-scene-weight", type=float, default=4.0, help="Count head weight multiplier for vis <= 3 scenes.")
    ap.add_argument("--classify-4view", action="store_true", help="Use 4 views (default 2 views) for classification head.")
    ap.add_argument("--use-annotations", action="store_true", default=True, help="Use bounding-box annotations for spatial cell CAM and solo count calibration.")
    ap.add_argument("--no-annotations", dest="use_annotations", action="store_false", help="Disable bounding-box spatial cell CAM and solo crop calibration.")
    ap.add_argument("--promote-annotated", action="store_true", help="Allow promoting annotation-improved corpus model when CV and held-out checks pass.")
    return ap.parse_args()


def main() -> None:
    args = parse_args()
    out_dir = Path(args.out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    # Read-only verification against authoritative owner-edited student_activity_dataset.csv
    ds_sha256 = hashlib.sha256(DATASET_CSV.read_bytes()).hexdigest()
    with open(DATASET_CSV, newline="", encoding="utf-8") as f:
        ds_by_id = {r["image_id"]: r for r in csv.DictReader(f)}
    with open(MANIFEST_PATH, newline="", encoding="utf-8") as f:
        orig_rows = list(csv.DictReader(f))

    assert len(ds_by_id) == 50 and len(orig_rows) == 50
    for r in orig_rows:
        ds_r = ds_by_id[r["image_id"]]
        assert int(r["number_of_visible_students"]) == int(ds_r["number_of_visible_students"])
        assert int(r["number_of_students_showing_target_activity"]) == int(
            ds_r["number_of_students_showing_target_activity"]
        )
        r["_origin"] = "original"
        r["_domain"] = "real" if ds_r.get("source_type", "").startswith("Real") else "ai"

    collected_rows: list[dict] = []
    include_empty = False
    empty_count = 0
    if args.include_collected:
        collected_rows, include_empty, empty_count = load_collected_rows(args.collected_dir)
        print(f"Loaded {len(collected_rows)} approved real-world captures from {args.collected_dir}", flush=True)

    active_classes = BASE_CLASSES + (["Empty"] if include_empty else [])
    c2i = {c: i for i, c in enumerate(active_classes)}
    rows = orig_rows + collected_rows

    bboxes_by_id = load_bbox_annotations() if args.use_annotations else {}
    cell_alpha = CELL_FUSION_WEIGHT if args.use_annotations and bboxes_by_id else 0.0

    weights = models.MobileNet_V3_Small_Weights.DEFAULT
    backbone = models.mobilenet_v3_small(weights=weights)
    model = EmbeddedMobileNetV3Classifier(backbone, num_classes=len(active_classes), cell_weight=cell_alpha)
    model.eval()
    for p in model.parameters():
        p.requires_grad = False

    print(
        f"Extracting L2-normalized {model.MULTI_DIM}-d multi-layer embeddings for {len(rows)} images "
        f"({len(active_classes)} classes, bbox_annotations={len(bboxes_by_id)} images)...",
        flush=True,
    )
    t_ext = time.perf_counter()
    ext = extract_embeddings_4view(model, rows, bboxes_by_id=bboxes_by_id)
    emb_orig, emb_flip, emb_zoom, emb_color = ext["views"]
    cells_orig, cells_flip = ext["cells"]
    masks_orig, masks_flip = ext["masks"]
    solo_mv = ext["solo_mv"]
    solo_row_indices = ext["solo_row_indices"]

    cls_views_all = [emb_orig, emb_flip, emb_zoom, emb_color] if args.classify_4view else [emb_orig, emb_flip]
    cnt_views_all = [emb_orig, emb_flip, emb_zoom, emb_color] if args.count_4view else [emb_orig, emb_flip]
    cell_views_all = [cells_orig, cells_flip]
    mask_views_all = [masks_orig, masks_flip]

    y_all = torch.tensor([c2i[r["activity_class"]] for r in rows], dtype=torch.long)
    vis_all = torch.tensor([float(r["number_of_visible_students"]) for r in rows], dtype=torch.float32)
    tgt_all = torch.tensor([float(r["number_of_students_showing_target_activity"]) for r in rows], dtype=torch.float32)
    print(f"Extracted {len(rows)}x4 views + {solo_mv.shape[0]} solo bbox crops in {time.perf_counter() - t_ext:.2f}s", flush=True)

    # 1. Grouped Stratified 5-Fold Cross-Validation
    print("\n=== Running Grouped Stratified 5-Fold Cross-Validation ===", flush=True)
    oof_preds: list[dict] = []
    fold_summaries: list[dict] = []
    folds = np.array([int(r["cv_val_fold"]) for r in rows])

    for fold in range(5):
        tr_mask = folds != fold
        va_mask = folds == fold
        tr_rows = [r for i, r in enumerate(rows) if tr_mask[i]]
        va_rows = [r for i, r in enumerate(rows) if va_mask[i]]
        if not va_rows:
            continue
        sw_tr = compute_classification_sample_weights(
            tr_rows, y_all[tr_mask], len(active_classes),
            balance_classes=args.balance_classes, real_domain_weight=args.real_weight,
        )
        w_f, b_f = fit_ridge_head(
            [v[tr_mask] for v in cls_views_all], y_all[tr_mask], len(active_classes), sample_weights=sw_tr
        )
        cw_cell_f, cb_cell_f = fit_cell_ridge_head(
            [v[tr_mask] for v in cell_views_all], [m[tr_mask] for m in mask_views_all], y_all[tr_mask], len(active_classes)
        )
        solo_mask_f = [si for si, r_i in enumerate(solo_row_indices) if tr_mask[r_i]]
        solo_f = solo_mv[solo_mask_f] if solo_mask_f else None
        cw_f, cb_f = fit_count_ridge_head(
            [v[tr_mask] for v in cnt_views_all],
            vis_all[tr_mask],
            tgt_all[tr_mask],
            solo_embs=solo_f,
            small_scene_weight=args.small_scene_weight,
        )
        preds = predict_from_embeddings(
            emb_orig[va_mask], va_rows, active_classes, w_f, b_f, cw_f, cb_f,
            cells=cells_orig[va_mask], cell_weight_mat=cw_cell_f, cell_bias=cb_cell_f, cell_alpha=cell_alpha,
            allow_zero_count=include_empty,
        )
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
    cv_cm = confusion_matrix(y_true_cv, y_pred_cv, labels=active_classes).tolist()
    cv_report = classification_report(y_true_cv, y_pred_cv, labels=active_classes, output_dict=True, zero_division=0)
    cv_counts_eval = count_metrics(oof_preds)
    cv_calib = compute_calibration_metrics(oof_preds, active_classes)
    density_breakdown = compute_density_breakdown(oof_preds)
    print(f"Grouped 5-Fold OOF Accuracy: {cv_acc:.4f} ({cv_correct}/{len(oof_preds)}), ECE={cv_calib['ece']}", flush=True)
    print(
        f"5-Fold Count Est: Visible MAE={cv_counts_eval['visible_mae']} (RMSE={cv_counts_eval['visible_rmse']}, r={cv_counts_eval['visible_pearson_r']}), "
        f"small<=3 MAE={cv_counts_eval['small_scene_vis_le_3_mae']}",
        flush=True,
    )

    # 2. Static Train/Val/Test Split
    print("\n=== Training Candidate Model on Split (zero group leakage) ===", flush=True)
    tr_mask = np.array([r["split"] == "train" for r in rows])
    va_mask = np.array([r["split"] == "val" for r in rows])
    te_mask = np.array([r["split"] == "test" for r in rows])
    tr_rows = [r for i, r in enumerate(rows) if tr_mask[i]]
    va_rows = [r for i, r in enumerate(rows) if va_mask[i]]
    te_rows = [r for i, r in enumerate(rows) if te_mask[i]]

    sw_split = compute_classification_sample_weights(
        tr_rows, y_all[tr_mask], len(active_classes),
        balance_classes=args.balance_classes, real_domain_weight=args.real_weight,
    )
    w_s, b_s = fit_ridge_head(
        [v[tr_mask] for v in cls_views_all], y_all[tr_mask], len(active_classes), sample_weights=sw_split
    )
    cw_cell_s, cb_cell_s = fit_cell_ridge_head(
        [v[tr_mask] for v in cell_views_all], [m[tr_mask] for m in mask_views_all], y_all[tr_mask], len(active_classes)
    )
    solo_mask_s = [si for si, r_i in enumerate(solo_row_indices) if tr_mask[r_i]]
    solo_s = solo_mv[solo_mask_s] if solo_mask_s else None
    cw_s, cb_s = fit_count_ridge_head(
        [v[tr_mask] for v in cnt_views_all],
        vis_all[tr_mask],
        tgt_all[tr_mask],
        solo_embs=solo_s,
        small_scene_weight=args.small_scene_weight,
    )
    with torch.no_grad():
        model.head.weight.copy_(w_s)
        model.head.bias.copy_(b_s)
        model.cell_head.weight.copy_(cw_cell_s)
        model.cell_head.bias.copy_(cb_cell_s)
        model.count_head.weight.copy_(cw_s)
        model.count_head.bias.copy_(cb_s)

    val_preds = predict_from_embeddings(
        emb_orig[va_mask], va_rows, active_classes, w_s, b_s, cw_s, cb_s,
        cells=cells_orig[va_mask], cell_weight_mat=cw_cell_s, cell_bias=cb_cell_s, cell_alpha=cell_alpha,
        allow_zero_count=include_empty,
    )
    test_preds = predict_from_embeddings(
        emb_orig[te_mask], te_rows, active_classes, w_s, b_s, cw_s, cb_s,
        cells=cells_orig[te_mask], cell_weight_mat=cw_cell_s, cell_bias=cb_cell_s, cell_alpha=cell_alpha,
        allow_zero_count=include_empty,
    )

    val_correct = sum(1 for p in val_preds if p["true_class"] == p["pred_class"])
    test_correct = sum(1 for p in test_preds if p["true_class"] == p["pred_class"])
    val_acc = val_correct / len(val_preds) if val_preds else 0.0
    test_acc = test_correct / len(test_preds) if test_preds else 0.0
    test_cm = confusion_matrix(
        [p["true_class"] for p in test_preds],
        [p["pred_class"] for p in test_preds],
        labels=active_classes,
    ).tolist()
    test_report = classification_report(
        [p["true_class"] for p in test_preds],
        [p["pred_class"] for p in test_preds],
        labels=active_classes,
        output_dict=True,
        zero_division=0,
    )
    val_counts_eval = count_metrics(val_preds)
    test_counts_eval = count_metrics(test_preds)
    test_calib = compute_calibration_metrics(test_preds, active_classes)
    orig_test_preds = [p for p in test_preds if p["origin"] == "original"]
    orig_test_acc = sum(1 for p in orig_test_preds if p["true_class"] == p["pred_class"]) / max(1, len(orig_test_preds))

    print(f"Split Val Accuracy:  {val_acc:.4f} ({val_correct}/{len(val_preds)})", flush=True)
    print(f"Split Test Accuracy: {test_acc:.4f} ({test_correct}/{len(test_preds)}), ECE={test_calib['ece']}, Vis MAE={test_counts_eval['visible_mae']} (RMSE={test_counts_eval['visible_rmse']})", flush=True)

    # 3. Export PyTorch + standalone dual-output ONNX into out_dir
    pt_path = out_dir / "student_activity_mobilenetv3.pt"
    onnx_path = out_dir / "student_activity_mobilenetv3.onnx"
    total_params = sum(p.numel() for p in model.parameters())
    head_params = (
        sum(p.numel() for p in model.head.parameters())
        + sum(p.numel() for p in model.cell_head.parameters())
        + sum(p.numel() for p in model.count_head.parameters())
    )

    torch.save({
        "model_state_dict": model.state_dict(),
        "classes": active_classes,
        "img_size": IMG_SIZE,
        "backbone": "mobilenet_v3_small_multilayer_2456d_bbox_cell_ridge_multitask",
        "ridge_lambda": RIDGE_LAMBDA,
        "cell_ridge_lambda": CELL_RIDGE_LAMBDA,
        "cell_fusion_weight": cell_alpha,
        "count_vis_lambda": COUNT_VIS_LAMBDA,
        "count_tgt_lambda": COUNT_TGT_LAMBDA,
        "logit_temperature": LOGIT_TEMPERATURE,
        "small_scene_weight": args.small_scene_weight,
        "count_4view": bool(args.count_4view),
        "use_annotations": bool(args.use_annotations),
        "include_collected": bool(args.include_collected),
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

    # Verify exact ONNX parity against PyTorch across all rows
    max_logit_diff = 0.0
    max_count_diff = 0.0
    onnx_test_correct = 0
    for r in rows:
        x_in = EVAL_TF(load_rgb_image(r)).unsqueeze(0)
        with torch.no_grad():
            pt_logits, pt_cnt = model(x_in)
            pt_logits = pt_logits.numpy()[0]
            pt_cnt = pt_cnt.numpy()[0]
        ort_outs = sess.run(None, {"input": x_in.numpy()})
        ort_logits, ort_cnt = ort_outs[0][0], ort_outs[1][0]
        max_logit_diff = max(max_logit_diff, float(np.max(np.abs(pt_logits - ort_logits))))
        max_count_diff = max(max_count_diff, float(np.max(np.abs(pt_cnt - ort_cnt))))
        if r["split"] == "test" and active_classes[int(np.argmax(ort_logits))] == r["activity_class"]:
            onnx_test_correct += 1
    assert onnx_test_correct == test_correct, "ONNX/PyTorch parity mismatch on test set"
    assert max_logit_diff < 1e-4 and max_count_diff < 1e-4

    owner_summary = {
        "total_images": len(rows),
        "original_images": len(orig_rows),
        "collected_real_images": len(collected_rows),
        "empty_images_found": empty_count,
        "empty_class_enabled": include_empty,
        "total_visible_students": int(vis_all.sum().item()),
        "total_target_students": int(tgt_all.sum().item()),
        "visible_min": int(vis_all.min().item()),
        "visible_max": int(vis_all.max().item()),
        "visible_mean": round(float(vis_all.mean().item()), 2),
        "target_mean": round(float(tgt_all.mean().item()), 2),
        "per_class": {
            cls: {
                "count": sum(1 for r in rows if r["activity_class"] == cls),
                "visible_sum": int(sum(int(r["number_of_visible_students"]) for r in rows if r["activity_class"] == cls)),
                "target_sum": int(sum(int(r["number_of_students_showing_target_activity"]) for r in rows if r["activity_class"] == cls)),
            }
            for cls in active_classes
        },
    }

    # Check promotion readiness gate
    solo_att_collected = sum(
        1 for r in collected_rows if r["activity_class"] == "Attending" and int(r["number_of_visible_students"]) == 1
    )
    all_six_classes = BASE_CLASSES + ["Empty"]
    per_cls_collected = {
        c: sum(1 for r in collected_rows if r["activity_class"] == c) for c in BASE_CLASSES
    }
    per_cls_collected["Empty"] = empty_count
    sessions_per_cls = {
        c: len({(r.get("session_id") or r["image_id"]) for r in collected_rows if r["activity_class"] == c})
        for c in all_six_classes
    }
    promote_reasons: list[str] = []
    if args.promote_annotated and not args.include_collected:
        if not args.use_annotations or not bboxes_by_id:
            promote_reasons.append("requires bounding-box annotations (--use-annotations)")
        if cv_acc <= 0.60:
            promote_reasons.append(f"5-fold CV accuracy {cv_acc:.3f} <= 0.600 baseline")
        if (cv_counts_eval["small_scene_vis_le_3_mae"] or 99.0) > 1.5:
            promote_reasons.append(f"CV small-scene MAE {cv_counts_eval['small_scene_vis_le_3_mae']} > 1.50 gate")
        if test_acc < 0.50:
            promote_reasons.append(f"Held-out test accuracy {test_acc:.3f} < 0.500 baseline")
    else:
        if not args.include_collected:
            promote_reasons.append("requires --include-collected with real-world samples (or --promote-annotated)")
        for c in all_six_classes:
            req_n = MIN_EMPTY_FOR_CLASS if c == "Empty" else MIN_REAL_PER_CLASS_PROMOTE
            n_c = per_cls_collected[c]
            if n_c < req_n:
                promote_reasons.append(f"{c} has {n_c}/{req_n} collected real samples")
            n_sess = sessions_per_cls[c]
            if n_sess < MIN_SESSIONS_PER_CLASS_PROMOTE:
                promote_reasons.append(f"{c} has {n_sess}/{MIN_SESSIONS_PER_CLASS_PROMOTE}+ independent collection sessions")
        if solo_att_collected < MIN_SOLO_ATTENDING_PROMOTE:
            promote_reasons.append(f"Solo Attending (vis=1) has {solo_att_collected}/{MIN_SOLO_ATTENDING_PROMOTE} real samples")
        if test_acc < 0.65:
            promote_reasons.append(f"Test accuracy {test_acc:.3f} < 0.650 gate")
        if (test_counts_eval["small_scene_vis_le_3_mae"] or 99.0) > 3.0:
            promote_reasons.append(f"Small-scene MAE {test_counts_eval['small_scene_vis_le_3_mae']} > 3.00 gate")

    metrics = {
        "backbone": (
            f"MobileNetV3-Small (ImageNet pretrained, multi-layer {model.MULTI_DIM}-d L2-norm + "
            "bbox-supervised 7x7 spatial cell CAM + solo-calibrated log1p count heads)"
        ),
        "input_resolution": f"{IMG_SIZE}x{IMG_SIZE}",
        "dataset_csv_sha256": ds_sha256,
        "classes": active_classes,
        "hyperparameters": {
            "ridge_lambda": RIDGE_LAMBDA,
            "cell_ridge_lambda": CELL_RIDGE_LAMBDA,
            "cell_fusion_weight": cell_alpha,
            "count_vis_lambda": COUNT_VIS_LAMBDA,
            "count_tgt_lambda": COUNT_TGT_LAMBDA,
            "logit_temperature": LOGIT_TEMPERATURE,
            "small_scene_weight": args.small_scene_weight,
            "balance_classes": bool(args.balance_classes),
            "real_domain_weight": args.real_weight,
            "use_annotations": bool(args.use_annotations),
            "annotated_bbox_images": len(bboxes_by_id),
            "solo_bbox_crops_extracted": int(solo_mv.shape[0]),
            "classify_augmentation": "4-view" if args.classify_4view else "original + horizontal_flip",
            "count_augmentation": "4-view(orig,flip,zoom82,jitter)" if args.count_4view else "original + horizontal_flip",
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
        "promotion_gate": {
            "passed": len(promote_reasons) == 0,
            "block_reasons": promote_reasons,
        },
        "grouped_5fold_cv": {
            "oof_accuracy": round(cv_acc, 4),
            "oof_correct": cv_correct,
            "oof_total": len(oof_preds),
            "folds": fold_summaries,
            "confusion_matrix": cv_cm,
            "classification_report": cv_report,
            "calibration": cv_calib,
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
            "original_heldout_test_accuracy": round(orig_test_acc, 4),
            "test_classification_report": test_report,
            "test_calibration": test_calib,
            "val_count_estimation": val_counts_eval,
            "test_count_estimation": test_counts_eval,
            "test_confusion_matrix": test_cm,
            "val_predictions": val_preds,
            "test_predictions": test_preds,
        },
    }
    (out_dir / "training_metrics.json").write_text(
        json.dumps(metrics, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(
        f"\nSaved candidate ONNX to {onnx_path} ({onnx_size_mb:.2f} MB), "
        f"max parity diff={max_logit_diff:.2e}, mean CPU latency={mean_ms:.2f} ms",
        flush=True,
    )

    if args.promote or args.promote_annotated:
        if promote_reasons:
            print(
                "[PROMOTE BLOCKED] Readiness gate refused overwriting production model/:\n  - "
                + "\n  - ".join(promote_reasons),
                flush=True,
            )
        else:
            MODEL_DIR.mkdir(parents=True, exist_ok=True)
            for fname in ("student_activity_mobilenetv3.pt", "student_activity_mobilenetv3.onnx", "training_metrics.json"):
                src = out_dir / fname
                dst = MODEL_DIR / fname
                if src.resolve() != dst.resolve():
                    dst.write_bytes(src.read_bytes())
            print(f"[PROMOTED] Verified model copied to {MODEL_DIR}", flush=True)


if __name__ == "__main__":
    main()
