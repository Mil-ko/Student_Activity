"""Traditional non-ML OpenCV foreground/motion region estimation & overlay.

Because the project's existing MobileNetV3-Small ONNX model performs global
whole-frame classification and scalar count estimation (with GlobalAveragePool
collapsing spatial dimensions before the linear heads) and no additional AI/ML
model may be introduced, this module uses classical pixel-level MOG2 background
subtraction + morphological filtering + IoU-EMA temporal smoothing.

Strict honesty & scope notes:
- Estimates approximate *moving foreground regions* only; completely stationary
  seated students fade into or remain invisible against the background model.
- Non-human moving objects (chairs, shadows exceeding threshold, doors, camera
  shake) can also trigger foreground blobs.
- Never used to feed or alter ONNX activity classification; visualization runs
  exclusively downstream on preview copies.
"""

from __future__ import annotations

import time
from typing import Iterable

import cv2
import numpy as np


def _box_iou(a: tuple[int, int, int, int], b: tuple[int, int, int, int]) -> float:
    ax1, ay1, aw, ah = a
    bx1, by1, bw, bh = b
    ax2, ay2 = ax1 + aw, ay1 + ah
    bx2, by2 = bx1 + bw, by1 + bh
    ix1, iy1 = max(ax1, bx1), max(ay1, by1)
    ix2, iy2 = min(ax2, bx2), min(ay2, by2)
    if ix2 <= ix1 or iy2 <= iy1:
        return 0.0
    inter = (ix2 - ix1) * (iy2 - iy1)
    union = aw * ah + bw * bh - inter
    return inter / union if union > 0 else 0.0


def _merge_nearby_boxes(boxes: list[tuple[int, int, int, int]], pad_x: int = 8, pad_y: int = 18) -> list[tuple[int, int, int, int]]:
    """Merge fragmented vertical head/torso sub-contours belonging to one subject."""
    if len(boxes) <= 1:
        return boxes
    merged = list(boxes)
    changed = True
    while changed:
        changed = False
        out: list[tuple[int, int, int, int]] = []
        used = [False] * len(merged)
        for i, (ax, ay, aw, ah) in enumerate(merged):
            if used[i]:
                continue
            x1, y1, x2, y2 = ax, ay, ax + aw, ay + ah
            for j in range(i + 1, len(merged)):
                if used[j]:
                    continue
                bx, by, bw, bh = merged[j]
                bx1, by1, bx2, by2 = bx, by, bx + bw, by + bh
                # Merge vertically aligned fragments or overlapping rectangles
                if not (x2 + pad_x < bx1 or bx2 + pad_x < x1 or y2 + pad_y < by1 or by2 + pad_y < y1):
                    # Avoid chaining two wide separated people laterally unless boxes strongly overlap
                    horiz_overlap = min(x2, bx2) - max(x1, bx1)
                    if horiz_overlap > 0.25 * min(aw, bw):
                        x1, y1 = min(x1, bx1), min(y1, by1)
                        x2, y2 = max(x2, bx2), max(y2, by2)
                        used[j] = True
                        changed = True
            out.append((x1, y1, x2 - x1, y2 - y1))
        merged = out
    return merged


class MotionRegionTracker:
    """Lightweight non-AI OpenCV MOG2 tracker yielding stabilized original-frame boxes."""

    def __init__(
        self,
        proc_width: int = 320,
        min_luma: float = 4.0,
        warmup_frames: int = 5,
        ema_alpha: float = 0.65,
        min_hits: int = 2,
        max_missed: int = 3,
    ) -> None:
        self.proc_width = proc_width
        self.min_luma = min_luma
        self.warmup_frames = warmup_frames
        self.ema_alpha = ema_alpha
        self.min_hits = min_hits
        self.max_missed = max_missed

        self._bg = cv2.createBackgroundSubtractorMOG2(history=240, varThreshold=32, detectShadows=True)
        self._k_open = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        self._k_close = cv2.getStructuringElement(cv2.MORPH_RECT, (11, 19))
        self._frame_count = 0
        self._tracks: list[dict] = []

    def reset(self) -> None:
        """Clear learned background model & tracks cleanly on reconnect/source change."""
        self._bg = cv2.createBackgroundSubtractorMOG2(history=240, varThreshold=32, detectShadows=True)
        self._frame_count = 0
        self._tracks.clear()

    def update(self, rgb_frame: np.ndarray) -> tuple[list[dict], float]:
        """Process RGB frame and return stabilized boxes in original pixel coordinates + ms."""
        t0 = time.perf_counter()
        self._frame_count += 1
        h, w = rgb_frame.shape[:2]

        proc_w = self.proc_width if w > self.proc_width else w
        scale = w / float(proc_w)
        proc_h = max(1, int(round(h / scale)))
        small = cv2.resize(rgb_frame, (proc_w, proc_h), interpolation=cv2.INTER_AREA)

        # Reject dark / covered / black frames so CMOS noise never generates false rectangles.
        if float(small.mean()) < self.min_luma:
            self._tracks.clear()
            return [], round((time.perf_counter() - t0) * 1000.0, 2)

        gray = cv2.cvtColor(small, cv2.COLOR_RGB2GRAY)
        blur = cv2.GaussianBlur(gray, (5, 5), 0)
        fg = self._bg.apply(blur, learningRate=0.015)

        if self._frame_count <= self.warmup_frames:
            return [], round((time.perf_counter() - t0) * 1000.0, 2)

        # Keep true foreground (255); reject MOG2 gray shadows (127).
        _, mask = cv2.threshold(fg, 200, 255, cv2.THRESH_BINARY)
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, self._k_open, iterations=1)
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, self._k_close, iterations=2)

        # Guard against sudden whole-room lighting shifts / camera bumps (>60% changed pixels).
        if (np.count_nonzero(mask) / mask.size) > 0.60:
            self._tracks.clear()
            return [], round((time.perf_counter() - t0) * 1000.0, 2)

        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        min_area = max(160.0, 0.012 * proc_w * proc_h)
        raw_boxes: list[tuple[int, int, int, int]] = []
        for cnt in contours:
            if cv2.contourArea(cnt) < min_area:
                continue
            bx, by, bw, bh = cv2.boundingRect(cnt)
            if bw < 14 or bh < 20:
                continue
            ox = max(0, int(round(bx * scale)))
            oy = max(0, int(round(by * scale)))
            ow = min(w - ox, int(round(bw * scale)))
            oh = min(h - oy, int(round(bh * scale)))
            raw_boxes.append((ox, oy, ow, oh))

        merged_boxes = _merge_nearby_boxes(raw_boxes, pad_x=max(6, w // 80), pad_y=max(12, h // 24))
        stabilized = self._update_tracks(merged_boxes)
        regions = [{"x": x, "y": y, "w": bw, "h": bh} for (x, y, bw, bh) in stabilized]
        return regions, round((time.perf_counter() - t0) * 1000.0, 2)

    def _update_tracks(self, detections: list[tuple[int, int, int, int]]) -> list[tuple[int, int, int, int]]:
        used = set()
        next_tracks: list[dict] = []
        a = self.ema_alpha

        for tr in self._tracks:
            best_idx = -1
            best_iou = 0.12
            for idx, det in enumerate(detections):
                if idx in used:
                    continue
                score = _box_iou(tuple(tr["box"]), det)
                if score > best_iou:
                    best_iou = score
                    best_idx = idx
            if best_idx >= 0:
                used.add(best_idx)
                dx, dy, dw, dh = detections[best_idx]
                tx, ty, tw, th = tr["box"]
                smoothed = (
                    int(round(a * dx + (1.0 - a) * tx)),
                    int(round(a * dy + (1.0 - a) * ty)),
                    int(round(a * dw + (1.0 - a) * tw)),
                    int(round(a * dh + (1.0 - a) * th)),
                )
                next_tracks.append({"box": smoothed, "hits": tr["hits"] + 1, "missed": 0})
            elif tr["missed"] < self.max_missed:
                next_tracks.append({"box": tr["box"], "hits": tr["hits"], "missed": tr["missed"] + 1})

        for idx, det in enumerate(detections):
            if idx not in used:
                next_tracks.append({"box": det, "hits": 1, "missed": 0})

        self._tracks = next_tracks
        return [tuple(t["box"]) for t in self._tracks if t["hits"] >= self.min_hits]


def draw_motion_boxes_on_bgr(
    bgr_view: np.ndarray,
    regions: Iterable[dict],
    orig_w: int,
    orig_h: int,
) -> np.ndarray:
    """Draw green bounding rectangles accurately scaled from original frame to preview frame."""
    vh, vw = bgr_view.shape[:2]
    sx = vw / float(max(1, orig_w))
    sy = vh / float(max(1, orig_h))

    for idx, r in enumerate(regions, 1):
        x1 = max(0, int(round(r["x"] * sx)))
        y1 = max(0, int(round(r["y"] * sy)))
        x2 = min(vw - 1, int(round((r["x"] + r["w"]) * sx)))
        y2 = min(vh - 1, int(round((r["y"] + r["h"]) * sy)))
        if x2 <= x1 + 4 or y2 <= y1 + 4:
            continue
        cv2.rectangle(bgr_view, (x1, y1), (x2, y2), (0, 210, 0), 2)
        label = f"Motion #{idx}"
        ty = y1 - 6 if y1 >= 18 else min(vh - 6, y1 + 16)
        cv2.putText(bgr_view, label, (x1, ty), cv2.FONT_HERSHEY_SIMPLEX, 0.48, (0, 230, 0), 1, cv2.LINE_AA)
    return bgr_view
