"""Scene-first visual understanding and activity reliability gating (non-ML OpenCV + ONNX).

Assesses raw camera frames *before* presenting whole-frame MobileNetV3-Small activity predictions:
1. Frame usability & lighting/sharpness quality (dark/covered, glare, blur, shake, flat/occluded, dim).
2. Scene occupancy, cluster count, coarse framing scale, and geometry posture hints using pure OpenCV
   motion analysis (MOG2) and optional user-calibrated empty-room background comparison.
3. Conservative activity decision gate displaying "Uncertain — needs more evidence" or "Frame too poor
   to classify" whenever frame quality, occupancy evidence, or ONNX margin/entropy is insufficient.

Strict engineering honesty:
- Uses zero additional AI/ML/YOLO/face models.
- Never portrays MOG2 motion or background-diff clusters as AI person detections or exact headcounts.
"""

from __future__ import annotations

import math
from typing import Iterable

import cv2
import numpy as np


DEFAULT_COUNT_CAVEAT = (
    "Scene-level ONNX regression cannot detect individual people (baseline small-scene MAE 1.39-1.93; "
    "overall MAE 3.97) and cannot output 0 without an Empty-room reference or detector."
)


def prepare_analysis_gray(rgb_frame: np.ndarray, width: int = 320, blur: bool = True) -> np.ndarray:
    """Resize RGB frame once to lightweight analysis resolution and convert to uint8 gray."""
    h, w = rgb_frame.shape[:2]
    proc_w = width if w > width else w
    proc_h = max(1, int(round(h * proc_w / float(max(1, w)))))
    small = cv2.resize(rgb_frame, (proc_w, proc_h), interpolation=cv2.INTER_AREA)
    gray = cv2.cvtColor(small, cv2.COLOR_RGB2GRAY)
    return cv2.GaussianBlur(gray, (5, 5), 0) if blur else gray


def assess_frame_quality(rgb_frame: np.ndarray, gray_small: np.ndarray | None = None, prev_gray_small: np.ndarray | None = None) -> dict:
    """Stage 1: Evaluate frame lighting, contrast, sharpness, clipping, and camera shake."""
    if not isinstance(rgb_frame, np.ndarray) or rgb_frame.ndim != 3 or rgb_frame.shape[2] < 3:
        return {
            "frame_usable": False,
            "quality_status": "unusable_invalid_frame",
            "quality_reason": "Malformed or empty camera frame.",
            "frame_luma_mean": 0.0,
            "frame_luma_std": 0.0,
            "laplacian_var": 0.0,
            "edge_density": 0.0,
            "dark_clip_pct": 1.0,
            "bright_clip_pct": 0.0,
            "frame_delta_mad": 0.0,
            "lighting_status": "unknown",
        }

    gray_sharp = prepare_analysis_gray(rgb_frame, blur=False)
    gray = gray_small if gray_small is not None else cv2.GaussianBlur(gray_sharp, (5, 5), 0)
    mean_luma = float(np.mean(gray_sharp))
    luma_std = float(np.std(gray_sharp))
    dark_clip = float(np.mean(gray_sharp < 15))
    bright_clip = float(np.mean(gray_sharp > 245))
    lap_var = float(cv2.Laplacian(gray_sharp, cv2.CV_64F).var())
    edges = cv2.Canny(gray_sharp, 50, 150)
    edge_density = float(np.mean(edges > 0))
    frame_delta = (
        float(np.mean(cv2.absdiff(gray, prev_gray_small)))
        if (prev_gray_small is not None and prev_gray_small.shape == gray.shape)
        else 0.0
    )

    if mean_luma < 14.0 or dark_clip > 0.90:
        usable = False
        q_status = "unusable_dark_covered"
        l_status = "very_dark_or_covered"
        q_reason = f"Frame too dark or lens covered (mean luma={mean_luma:.1f}, dark pixels={dark_clip*100:.0f}%)."
    elif mean_luma > 235.0 or (bright_clip > 0.55 and luma_std < 30.0):
        usable = False
        q_status = "unusable_overexposed"
        l_status = "overexposed_glare"
        q_reason = f"Severe overexposure / bright glare (mean luma={mean_luma:.1f}, clipped white={bright_clip*100:.0f}%)."
    elif luma_std < 8.0:
        usable = False
        q_status = "unusable_flat_occluded"
        l_status = "low_contrast_flat"
        q_reason = f"Flat/featureless or blocked frame (luma std={luma_std:.1f}, edge density={edge_density*100:.2f}%)."
    elif frame_delta > 32.0:
        usable = False
        q_status = "unusable_motion_shake"
        l_status = "normal" if mean_luma >= 45.0 else "low_light"
        q_reason = f"Excessive camera pan/shake (inter-frame delta={frame_delta:.1f}); hold camera steady."
    elif lap_var < 15.0 and edge_density < 0.010:
        usable = False
        q_status = "unusable_blurry"
        l_status = "normal" if mean_luma >= 45.0 else "low_light"
        q_reason = f"Frame too blurry/defocused to interpret (sharpness={lap_var:.1f})."
    elif mean_luma < 45.0:
        usable = True
        q_status = "degraded_low_light"
        l_status = "low_light"
        q_reason = f"Low light conditions (mean luma={mean_luma:.1f}); visual details may be degraded."
    else:
        usable = True
        q_status = "usable"
        l_status = "normal"
        q_reason = "Frame exposure, contrast, and focus are usable."

    return {
        "frame_usable": usable,
        "quality_status": q_status,
        "quality_reason": q_reason,
        "frame_luma_mean": round(mean_luma, 1),
        "frame_luma_std": round(luma_std, 1),
        "laplacian_var": round(lap_var, 1),
        "edge_density": round(edge_density, 4),
        "dark_clip_pct": round(dark_clip, 3),
        "bright_clip_pct": round(bright_clip, 3),
        "frame_delta_mad": round(frame_delta, 2),
        "lighting_status": l_status,
    }


def _extract_foreground_clusters(fg_mask: np.ndarray, orig_w: int, orig_h: int) -> list[dict]:
    """Extract clean connected foreground clusters from binary small-scale mask."""
    mh, mw = fg_mask.shape[:2]
    sx = orig_w / float(max(1, mw))
    sy = orig_h / float(max(1, mh))
    k_open = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    k_close = cv2.getStructuringElement(cv2.MORPH_RECT, (9, 15))
    cleaned = cv2.morphologyEx(fg_mask, cv2.MORPH_OPEN, k_open, iterations=1)
    cleaned = cv2.morphologyEx(cleaned, cv2.MORPH_CLOSE, k_close, iterations=2)

    contours, _ = cv2.findContours(cleaned, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    min_area = max(140.0, 0.015 * mw * mh)
    clusters: list[dict] = []
    for cnt in contours:
        area = float(cv2.contourArea(cnt))
        if area < min_area:
            continue
        bx, by, bw, bh = cv2.boundingRect(cnt)
        if bw < 12 or bh < 16:
            continue
        ox = max(0, int(round(bx * sx)))
        oy = max(0, int(round(by * sy)))
        ow = min(orig_w - ox, int(round(bw * sx)))
        oh = min(orig_h - oy, int(round(bh * sy)))
        clusters.append({
            "x": ox,
            "y": oy,
            "w": ow,
            "h": oh,
            "area_pct": round(100.0 * (ow * oh) / float(max(1, orig_w * orig_h)), 1),
        })
    clusters.sort(key=lambda c: c["x"])
    return clusters


def compare_to_empty_baseline(gray_small: np.ndarray, baseline_gray_small: np.ndarray, orig_w: int, orig_h: int) -> dict:
    """Compare live frame against verified empty-room snapshot using global luminance compensation."""
    if baseline_gray_small.shape != gray_small.shape:
        base = cv2.resize(baseline_gray_small, (gray_small.shape[1], gray_small.shape[0]), interpolation=cv2.INTER_AREA)
    else:
        base = baseline_gray_small

    # Compensate mild ambient lighting drift (-25..+25) before pixel differencing.
    mean_shift = float(np.mean(gray_small) - np.mean(base))
    mean_shift = max(-25.0, min(25.0, mean_shift))
    shifted_base = np.clip(base.astype(np.float32) + mean_shift, 0.0, 255.0).astype(np.uint8)
    abs_diff = cv2.absdiff(gray_small, shifted_base)
    _, mask = cv2.threshold(abs_diff, 26, 255, cv2.THRESH_BINARY)

    changed_ratio = float(np.count_nonzero(mask) / float(max(1, mask.size)))
    if changed_ratio > 0.78:
        # Whole-frame extreme shift usually means camera moved/rotated off baseline.
        return {
            "baseline_valid": False,
            "changed_ratio": round(changed_ratio, 3),
            "clusters": [],
            "reason": "Camera view shifted dramatically relative to empty baseline; re-capture baseline.",
        }
    clusters = _extract_foreground_clusters(mask, orig_w, orig_h)
    return {
        "baseline_valid": True,
        "changed_ratio": round(changed_ratio, 3),
        "clusters": clusters,
        "reason": "Empty baseline match" if not clusters else f"{len(clusters)} persistent foreground region(s) vs baseline",
    }


def _infer_geometry_hints(regions: list[dict], orig_w: int, orig_h: int) -> dict:
    """Derive honest coarse scale & posture geometry cues from observed foreground boxes."""
    if not regions:
        return {
            "framing_scale": "unknown",
            "posture_cue": "unknown",
        }
    frame_area = float(max(1, orig_w * orig_h))
    max_area_pct = max((r["w"] * r["h"]) / frame_area for r in regions)
    max_h_ratio = max(r["h"] / float(max(1, orig_h)) for r in regions)

    if max_area_pct >= 0.14 or max_h_ratio >= 0.55:
        scale = "close_up"
    elif max_area_pct >= 0.04 or max_h_ratio >= 0.25:
        scale = "mid_range"
    else:
        scale = "distant_or_small"

    # Posture hint: require tall narrow standing geometry (>=1.85 h/w) vs upper-body seated bottom-anchored silhouette.
    tall_standing = 0
    compact_seated = 0
    for r in regions:
        aspect = r["h"] / float(max(1, r["w"]))
        bottom_norm = (r["y"] + r["h"]) / float(max(1, orig_h))
        h_frac = r["h"] / float(max(1, orig_h))
        if aspect >= 1.85 and h_frac >= 0.45 and r["y"] >= 0.05 * orig_h:
            tall_standing += 1
        elif 0.65 <= aspect <= 1.65 and bottom_norm >= 0.68 and r["w"] >= 0.14 * orig_w:
            compact_seated += 1

    if tall_standing > 0 and compact_seated == 0:
        posture = "possible_standing_geometry"
    elif compact_seated > 0 and tall_standing == 0:
        posture = "possible_seated_or_upper_body"
    else:
        posture = "ambiguous"

    return {
        "framing_scale": scale,
        "posture_cue": posture,
    }


def analyze_scene_understanding(
    quality: dict,
    motion_regions: Iterable[dict],
    last_motion_age_s: float | None,
    orig_w: int,
    orig_h: int,
    baseline_result: dict | None = None,
) -> dict:
    """Stage 2: Determine occupancy, approximate subject count confidence, scale, and posture cues."""
    regions = list(motion_regions or [])
    if not quality.get("frame_usable", False):
        return {
            "scene_occupancy": "unusable_frame",
            "occupancy_confidence": "high",
            "visible_estimate_label": "Unknown (frame too poor to classify)",
            "estimated_occupancy_count": None,
            "framing_scale": "unknown",
            "posture_cue": "unknown",
            "scene_summary": quality["quality_reason"],
            "occupancy_verified_for_activity": False,
            "empty_baseline_active": bool(baseline_result is not None),
        }

    # Priority A: Empty-room reference comparison when calibrated & aligned.
    if baseline_result is not None and baseline_result.get("baseline_valid"):
        b_clusters = baseline_result["clusters"]
        if len(b_clusters) == 0 and len(regions) == 0:
            return {
                "scene_occupancy": "empty_confirmed_baseline",
                "occupancy_confidence": "high",
                "visible_estimate_label": "0 (verified empty against empty-room baseline)",
                "estimated_occupancy_count": 0,
                "framing_scale": "room_empty",
                "posture_cue": "none",
                "scene_summary": "Scene matches verified empty-room reference (0 students visible).",
                "occupancy_verified_for_activity": True,
                "empty_baseline_active": True,
            }
        # Baseline differs or active motion seen -> use baseline foreground clusters first (works even for stationary seated people!).
        active_blobs = b_clusters if b_clusters else regions
        n_blobs = len(active_blobs)
        occ_type = "occupied_single_subject" if n_blobs == 1 else "occupied_multiple_subjects"
        geom = _infer_geometry_hints(active_blobs, orig_w, orig_h)
        vis_txt = (
            "~1 visible subject (persistent empty-baseline foreground region; verify visually)"
            if n_blobs == 1
            else f"~{n_blobs} visible foreground regions (separated baseline/motion clusters; approximate)"
        )
        return {
            "scene_occupancy": occ_type,
            "occupancy_confidence": "moderate",
            "visible_estimate_label": vis_txt,
            "estimated_occupancy_count": n_blobs,
            "framing_scale": geom["framing_scale"],
            "posture_cue": geom["posture_cue"],
            "scene_summary": (
                f"Occupied vs empty baseline: {n_blobs} foreground region(s), scale={geom['framing_scale']}, "
                f"geometry={geom['posture_cue']}."
            ),
            "occupancy_verified_for_activity": True,
            "empty_baseline_active": True,
        }

    # Priority B: Live OpenCV motion without empty-room baseline.
    if len(regions) > 0:
        n_mot = len(regions)
        geom = _infer_geometry_hints(regions, orig_w, orig_h)
        occ_type = "occupied_motion_single" if n_mot == 1 else "occupied_motion_multiple"
        vis_txt = (
            "~1 active moving region (non-AI motion cluster; stationary subjects not tracked)"
            if n_mot == 1
            else f"~{n_mot} active moving regions (non-AI motion clusters; stationary subjects not tracked)"
        )
        return {
            "scene_occupancy": occ_type,
            "occupancy_confidence": "moderate",
            "visible_estimate_label": vis_txt,
            "estimated_occupancy_count": n_mot,
            "framing_scale": geom["framing_scale"],
            "posture_cue": geom["posture_cue"],
            "scene_summary": (
                f"Active foreground motion detected ({n_mot} region(s)); scale={geom['framing_scale']}, "
                f"geometry={geom['posture_cue']}. Caution: background movement can also trigger regions."
            ),
            "occupancy_verified_for_activity": True,
            "empty_baseline_active": False,
        }

    if last_motion_age_s is not None and last_motion_age_s <= 6.0:
        return {
            "scene_occupancy": "recently_active_now_still",
            "occupancy_confidence": "low",
            "visible_estimate_label": "Uncertain (motion seen recently; subject currently stationary)",
            "estimated_occupancy_count": None,
            "framing_scale": "unknown",
            "posture_cue": "ambiguous",
            "scene_summary": (
                f"Motion occurred {last_motion_age_s:.1f}s ago; subject may now be sitting still (or left frame)."
            ),
            "occupancy_verified_for_activity": True,
            "empty_baseline_active": False,
        }

    # Priority C: Static frame with zero motion & zero empty-room baseline (e.g., empty ceiling/wall OR still person).
    edge_d = float(quality.get("edge_density", 0.0))
    lap_v = float(quality.get("laplacian_var", 0.0))
    low_detail = edge_d < 0.032 or lap_v < 85.0
    if baseline_result is not None and not baseline_result.get("baseline_valid"):
        summary = baseline_result["reason"]
    elif low_detail:
        summary = (
            f"Static low-detail scene (edge density={edge_d*100:.2f}%, zero motion, no Empty Baseline): "
            "likely an empty wall, ceiling, or bare surface. Cannot verify any student."
        )
    else:
        summary = (
            "Static scene with zero motion and no Empty Baseline: cannot distinguish an empty room "
            "from a completely stationary seated student without an AI person detector."
        )

    return {
        "scene_occupancy": "unverified_static_low_detail" if low_detail else "unverified_static_scene",
        "occupancy_confidence": "none",
        "visible_estimate_label": "Uncertain — cannot confirm empty vs still student without Empty Baseline or person detector",
        "estimated_occupancy_count": None,
        "framing_scale": "unknown",
        "posture_cue": "unknown",
        "scene_summary": summary,
        "occupancy_verified_for_activity": False,
        "empty_baseline_active": False,
    }


def compute_reliability_metadata(
    probs: dict[str, float] | None,
    ranked: list[dict] | None = None,
    lighting_stats: dict | None = None,
    motion_info: dict | None = None,
    scene: dict | None = None,
    smoothed_probs: dict[str, float] | None = None,
    smoothing_window: int = 0,
) -> dict:
    """Stage 3: Gate ONNX activity classification strictly behind usability, occupancy, and certainty checks."""
    quality = lighting_stats or {}
    l_status = str(quality.get("lighting_status") or "unknown")
    q_status = str(quality.get("quality_status") or ("normal" if l_status == "normal" else l_status))
    frame_usable = bool(quality.get("frame_usable", l_status not in ("very_dark_or_covered", "low_contrast_flat", "overexposed_glare")))

    target_probs = smoothed_probs if (isinstance(smoothed_probs, dict) and smoothed_probs) else probs
    sorted_items: list[tuple[str, float]] = []
    if isinstance(target_probs, dict) and target_probs:
        sorted_items = sorted(((str(k), float(v)) for k, v in target_probs.items()), key=lambda kv: kv[1], reverse=True)
    elif isinstance(ranked, list) and ranked:
        sorted_items = [
            (str(r.get("class", "")), float(r.get("probability", 0.0)))
            for r in ranked
            if isinstance(r, dict)
        ]
        sorted_items.sort(key=lambda kv: kv[1], reverse=True)

    raw_top_cls = sorted_items[0][0] if sorted_items else None
    top1_p = sorted_items[0][1] if sorted_items else 0.0
    top2_p = sorted_items[1][1] if len(sorted_items) > 1 else 0.0
    margin = round(max(0.0, top1_p - top2_p), 4)

    if len(sorted_items) > 1:
        vals = np.array([max(1e-12, float(v)) for _, v in sorted_items], dtype=np.float64)
        s = float(vals.sum())
        if s > 0:
            vals /= s
        norm_entropy = float(-np.sum(vals * np.log(vals)) / math.log(len(vals)))
    else:
        norm_entropy = 0.0
    norm_entropy = round(max(0.0, min(1.0, norm_entropy)), 4)

    reasons: list[str] = []
    if not frame_usable:
        reasons.append(q_status)
    elif q_status == "degraded_low_light" or l_status == "low_light":
        reasons.append("low_light_frame")

    occ_status = (scene or {}).get("scene_occupancy")
    occ_verified = (scene or {}).get("occupancy_verified_for_activity", True)

    if scene is not None and not occ_verified:
        reasons.append(occ_status or "unverified_occupancy")

    if sorted_items:
        if top1_p < 0.45:
            reasons.append("low_top1_confidence(<0.45)")
        if margin < 0.12:
            reasons.append("narrow_top1_top2_margin(<0.12)")
        if norm_entropy > 0.85:
            reasons.append("high_class_entropy(>0.85)")

    is_low_conf = bool(sorted_items) and (top1_p < 0.45 or margin < 0.12 or norm_entropy > 0.85)
    is_dim = (q_status == "degraded_low_light" or l_status == "low_light")

    # Stage-ordered gating decision (NEVER show raw ONNX prediction as confident when pre-gates fail!)
    if not frame_usable:
        uncertainty_status = "unusable_frame"
        activity_display = "Uncertain — frame too poor to classify"
        activity_gate_passed = False
        scene_advisory = q_status
        caveat = quality.get("quality_reason") or "Camera frame quality is too poor to classify reliably."
    elif occ_status == "empty_confirmed_baseline":
        uncertainty_status = "empty_scene"
        activity_display = "Empty"
        activity_gate_passed = True
        scene_advisory = "empty_confirmed_baseline"
        caveat = (
            "Scene matches verified empty-room baseline (0 visible students). "
            "Closed-set MobileNetV3 outputs are suppressed because the model has no trained Empty class."
        )
    elif scene is not None and not occ_verified:
        uncertainty_status = "uncertain"
        activity_display = "Uncertain — needs more evidence"
        activity_gate_passed = False
        scene_advisory = occ_status or "unverified_static_scene"
        caveat = scene.get("scene_summary") or "Occupancy could not be verified before classification."
    elif not sorted_items or is_dim or is_low_conf or (0 < smoothing_window < 3):
        uncertainty_status = "uncertain"
        activity_display = "Uncertain — needs more evidence"
        activity_gate_passed = False
        scene_advisory = "low_evidence_or_domain_uncertainty"
        caveat = (
            "Visual evidence or classifier margin is insufficient for a reliable prediction on live webcam framing; "
            "verify visually rather than trusting raw scores."
        )
    else:
        uncertainty_status = "confident"
        activity_display = str(raw_top_cls)
        activity_gate_passed = True
        scene_advisory = occ_status or "active_or_nominal"
        caveat = (
            "Whole-image classification passed usability, occupancy, and certainty checks; "
            "cannot separate distinct activities if multiple students behave differently."
        )

    return {
        "uncertainty_status": uncertainty_status,
        "uncertainty_reasons": reasons,
        "activity_display": activity_display,
        "activity_gate_passed": activity_gate_passed,
        "normalized_entropy": norm_entropy,
        "prob_margin": margin,
        "scene_advisory": scene_advisory,
        "frame_usable": frame_usable,
        "quality_status": q_status,
        "quality_reason": quality.get("quality_reason", ""),
        "frame_luma_mean": quality.get("frame_luma_mean"),
        "frame_luma_std": quality.get("frame_luma_std"),
        "laplacian_var": quality.get("laplacian_var"),
        "edge_density": quality.get("edge_density"),
        "lighting_status": l_status,
        "count_reliability_note": DEFAULT_COUNT_CAVEAT,
        "model_caveat": caveat,
    }
