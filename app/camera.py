"""Real-time OpenCV camera acquisition & bounded-memory inference manager.

Supports configurable Linux V4L2/USB cameras ("0", "/dev/video0", "/dev/video2")
and network streams ("http://.../video", "rtsp://..."), e.g. Android phones over
ADB USB forwarding, Wi-Fi IP Webcam / DroidCam, or v4l2loopback virtual cameras.

Architecture guarantees:
- Separate acquisition thread and inference thread so slow CPU frames never lag capture.
- Bounded 1-slot raw-frame overwrite handoff (O(1) memory, zero frame accumulation).
- Reuses caller-provided ONNX `infer_fn` (zero duplicate model loading or preprocessing).
- Graceful disconnect detection, invalid-frame isolation, and bounded reconnection.
"""

from __future__ import annotations

import os
import re
import threading
import time
from collections import deque
from pathlib import Path
from typing import Callable

import cv2
import numpy as np
from PIL import Image

try:
    from app.motion_tracker import MotionRegionTracker, draw_motion_boxes_on_bgr
    from app.scene_analyzer import (
        DEFAULT_COUNT_CAVEAT,
        analyze_scene_understanding,
        assess_frame_quality,
        compare_to_empty_baseline,
        compute_reliability_metadata,
        prepare_analysis_gray,
    )
except ImportError:
    from motion_tracker import MotionRegionTracker, draw_motion_boxes_on_bgr
    from scene_analyzer import (
        DEFAULT_COUNT_CAVEAT,
        analyze_scene_understanding,
        assess_frame_quality,
        compare_to_empty_baseline,
        compute_reliability_metadata,
        prepare_analysis_gray,
    )

# Prevent FFmpeg HTTP/RTSP streams from stalling > 3s if a phone drops off Wi-Fi/USB.
os.environ.setdefault("OPENCV_FFMPEG_CAPTURE_OPTIONS", "rw_timeout;3000000|stimeout;3000000")

_VIDEO_DEV_RE = re.compile(r"^/dev/video(\d+)$")
_STREAM_PREFIXES = ("http://", "https://", "rtsp://", "rtsps://", "udp://", "tcp://")


def parse_camera_source(raw_source: str) -> tuple[int | str, str]:
    """Parse a configurable camera specifier into an OpenCV capture target and normalized label."""
    cleaned = (raw_source or "").strip()
    if not cleaned:
        raise ValueError("Camera source must not be empty (expected index, /dev/videoN, or stream URL).")
    if cleaned.isdigit():
        idx = int(cleaned)
        return idx, str(idx)
    m = _VIDEO_DEV_RE.match(cleaned)
    if m:
        idx = int(m.group(1))
        return idx, cleaned
    if cleaned.lower().startswith(_STREAM_PREFIXES):
        return cleaned, cleaned
    p = Path(cleaned)
    if p.exists():
        return str(p), cleaned
    raise ValueError(
        f"Unsupported or missing camera source '{cleaned}'. "
        "Provide a device index ('0'), '/dev/videoN', 'http://...' or 'rtsp://...' URL."
    )


def discover_linux_cameras() -> list[dict]:
    """Discover V4L2 video nodes via sysfs without locking active camera handles."""
    sys_v4l2 = Path("/sys/class/video4linux")
    if not sys_v4l2.is_dir():
        return []
    devices = []
    for entry in sorted(sys_v4l2.iterdir(), key=lambda p: p.name):
        if not entry.name.startswith("video"):
            continue
        dev_num_str = entry.name.removeprefix("video")
        if not dev_num_str.isdigit():
            continue
        idx_file = entry / "index"
        dev_idx = idx_file.read_text(encoding="utf-8", errors="ignore").strip() if idx_file.is_file() else "0"
        # Linux UVC cameras register metadata interfaces with device index > 0 alongside capture index 0.
        if dev_idx not in ("0", ""):
            continue
        name_file = entry / "name"
        label = name_file.read_text(encoding="utf-8", errors="ignore").strip() if name_file.is_file() else entry.name
        devices.append({
            "source": dev_num_str,
            "device_path": f"/dev/{entry.name}",
            "label": f"{label} (/dev/{entry.name})",
        })
    return devices


def validate_frame_to_rgb(frame: np.ndarray | None) -> np.ndarray | None:
    """Validate an acquired OpenCV frame and return contiguous RGB uint8 array or None."""
    if frame is None or not isinstance(frame, np.ndarray) or frame.size == 0:
        return None
    if frame.ndim not in (2, 3):
        return None
    h, w = frame.shape[:2]
    if h < 16 or w < 16:
        return None
    if frame.dtype != np.uint8:
        if not np.issubdtype(frame.dtype, np.number):
            return None
        frame = np.clip(frame, 0, 255).astype(np.uint8)
    if frame.ndim == 2:
        return cv2.cvtColor(frame, cv2.COLOR_GRAY2RGB)
    channels = frame.shape[2]
    if channels == 3:
        return cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    if channels == 4:
        return cv2.cvtColor(frame, cv2.COLOR_BGRA2RGB)
    return None


def encode_preview_jpeg(
    rgb_frame: np.ndarray,
    max_width: int = 720,
    quality: int = 78,
    regions: list[dict] | None = None,
) -> bytes | None:
    """Downscale RGB frame if wide, optionally draw motion boxes on preview BGR, and JPEG encode."""
    h, w = rgb_frame.shape[:2]
    view = rgb_frame
    if w > max_width:
        scale = max_width / float(w)
        view = cv2.resize(rgb_frame, (max_width, max(1, int(round(h * scale)))), interpolation=cv2.INTER_AREA)
    bgr = cv2.cvtColor(view, cv2.COLOR_RGB2BGR)
    if regions:
        draw_motion_boxes_on_bgr(bgr, regions, orig_w=w, orig_h=h)
    ok, buf = cv2.imencode(".jpg", bgr, [int(cv2.IMWRITE_JPEG_QUALITY), int(quality)])
    return bytes(buf) if ok else None


def open_video_capture(target: int | str) -> cv2.VideoCapture:
    """Open an OpenCV VideoCapture configured for low latency and disconnect timeouts."""
    if isinstance(target, int):
        cap = cv2.VideoCapture(target, cv2.CAP_V4L2)
        if not cap.isOpened():
            cap.release()
            cap = cv2.VideoCapture(target)
    else:
        cap = cv2.VideoCapture(target, cv2.CAP_FFMPEG)
        if not cap.isOpened():
            cap.release()
            cap = cv2.VideoCapture(target)
    if cap.isOpened():
        for prop, val in (
            (cv2.CAP_PROP_BUFFERSIZE, 1),
            (cv2.CAP_PROP_OPEN_TIMEOUT_MSEC, 3000),
            (cv2.CAP_PROP_READ_TIMEOUT_MSEC, 3000),
        ):
            try:
                cap.set(prop, val)
            except Exception:
                pass
    return cap


class LiveCameraManager:
    """Manages continuous camera capture and decoupled ONNX inference with bounded state."""

    def __init__(
        self,
        infer_fn: Callable[[Image.Image], dict],
        capture_factory: Callable[[int | str], cv2.VideoCapture] = open_video_capture,
        reconnect_delay_s: float = 1.0,
        max_consecutive_failures: int = 3,
    ) -> None:
        self._infer_fn = infer_fn
        self._capture_factory = capture_factory
        self._reconnect_delay_s = reconnect_delay_s
        self._max_consecutive_failures = max_consecutive_failures

        self._lifecycle_lock = threading.Lock()
        self._stop_event = threading.Event()
        self._frame_event = threading.Event()

        # Bounded 1-slot raw-frame handoff (overwritten by acquisition thread).
        self._raw_lock = threading.Lock()
        self._raw_slot: tuple[int, float, np.ndarray] | None = None
        self._raw_seq = 0
        self._last_consumed_seq = 0

        # Shared telemetry & latest MJPEG snapshot.
        self._state_lock = threading.Lock()
        self._jpeg_cond = threading.Condition()
        self._latest_jpeg: bytes | None = None
        self._jpeg_seq = 0

        self._capture_thread: threading.Thread | None = None
        self._infer_thread: threading.Thread | None = None
        self._fps_timestamps: deque[float] = deque(maxlen=30)

        self._source_raw: str | None = None
        self._target_fps: float = 0.0
        self._show_boxes: bool = True
        self._motion_tracker = MotionRegionTracker()
        self._motion_reset_flag = threading.Event()
        self._motion_regions: list[dict] = []
        self._motion_ms: float = 0.0
        self._status: str = "stopped"
        self._last_error: str | None = None
        self._latest_prediction: dict | None = None
        self._latest_raw_clean: tuple[np.ndarray, float, dict] | None = None
        self._prob_history: deque[dict[str, float]] = deque(maxlen=5)
        self._prev_gray_small: np.ndarray | None = None
        self._empty_baseline_gray: np.ndarray | None = None
        self._last_motion_ts: float | None = None
        self._latest_lighting: dict = {
            "frame_luma_mean": 0.0,
            "frame_luma_std": 0.0,
            "lighting_status": "unknown",
            "quality_status": "idle",
            "frame_usable": False,
        }
        self._counters: dict[str, int] = self._empty_counters()
        self._telemetry: dict[str, float] = {
            "inference_ms": 0.0,
            "end_to_end_ms": 0.0,
            "processed_fps": 0.0,
        }

    @staticmethod
    def _empty_counters() -> dict[str, int]:
        return {
            "frames_captured": 0,
            "frames_inferred": 0,
            "frames_dropped": 0,
            "invalid_frames": 0,
            "disconnect_events": 0,
            "reconnect_attempts": 0,
        }

    def set_show_boxes(self, enabled: bool) -> dict:
        """Toggle traditional non-ML motion region overlay cleanly without interrupting capture."""
        with self._state_lock:
            self._show_boxes = bool(enabled)
            if not self._show_boxes:
                self._motion_regions = []
                self._motion_ms = 0.0
        if enabled:
            self._motion_reset_flag.set()
        return self.get_status()

    def start(self, raw_source: str, target_fps: float = 0.0, show_boxes: bool = True) -> dict:
        """Start capture and inference worker threads for `raw_source`."""
        target, display_source = parse_camera_source(raw_source)
        fps_limit = max(0.0, float(target_fps or 0.0))

        with self._lifecycle_lock:
            self._stop_locked()
            self._stop_event.clear()
            self._frame_event.clear()
            self._fps_timestamps.clear()
            self._motion_reset_flag.set()

            with self._raw_lock:
                self._raw_slot = None
                self._raw_seq = 0
                self._last_consumed_seq = 0

            with self._state_lock:
                self._source_raw = display_source
                self._target_fps = fps_limit
                self._show_boxes = bool(show_boxes)
                self._motion_regions = []
                self._motion_ms = 0.0
                self._status = "connecting"
                self._last_error = None
                self._latest_prediction = None
                self._latest_raw_clean = None
                self._prob_history.clear()
                self._prev_gray_small = None
                self._empty_baseline_gray = None
                self._last_motion_ts = None
                self._latest_lighting = {
                    "frame_luma_mean": 0.0,
                    "frame_luma_std": 0.0,
                    "lighting_status": "unknown",
                    "quality_status": "idle",
                    "frame_usable": False,
                }
                self._counters = self._empty_counters()
                self._telemetry = {"inference_ms": 0.0, "end_to_end_ms": 0.0, "processed_fps": 0.0}

            with self._jpeg_cond:
                self._latest_jpeg = None
                self._jpeg_seq = 0
                self._jpeg_cond.notify_all()

            self._capture_thread = threading.Thread(
                target=self._capture_loop,
                args=(target, display_source),
                name="camera-capture",
                daemon=True,
            )
            self._infer_thread = threading.Thread(
                target=self._inference_loop,
                args=(fps_limit,),
                name="camera-infer",
                daemon=True,
            )
            self._capture_thread.start()
            self._infer_thread.start()
        return self.get_status()

    def stop(self) -> dict:
        """Stop capture and inference cleanly and release hardware/stream handles."""
        with self._lifecycle_lock:
            self._stop_locked()
        return self.get_status()

    def _stop_locked(self) -> None:
        self._stop_event.set()
        self._frame_event.set()
        with self._jpeg_cond:
            self._jpeg_cond.notify_all()

        for th in (self._capture_thread, self._infer_thread):
            if th is not None and th.is_alive():
                th.join(timeout=4.0)
        self._capture_thread = None
        self._infer_thread = None

        with self._raw_lock:
            self._raw_slot = None
        with self._state_lock:
            self._latest_raw_clean = None
            self._prob_history.clear()
            self._prev_gray_small = None
            self._last_motion_ts = None
            self._status = "stopped"

    def set_empty_baseline(self) -> dict:
        """Calibrate empty-room background comparison from the current raw camera frame."""
        with self._state_lock:
            if self._status == "stopped" or self._latest_raw_clean is None:
                raise ValueError("Start camera and wait for at least one frame before setting an Empty Room Baseline.")
            rgb_copy, _ts, _light = self._latest_raw_clean
            self._empty_baseline_gray = prepare_analysis_gray(rgb_copy)
        return self.get_status()

    def clear_empty_baseline(self) -> dict:
        """Remove empty-room baseline calibration."""
        with self._state_lock:
            self._empty_baseline_gray = None
        return self.get_status()

    def _set_status(self, status: str, error: str | None = None) -> None:
        with self._state_lock:
            self._status = status
            self._last_error = error

    def _capture_loop(self, target: int | str, display_source: str) -> None:
        cap: cv2.VideoCapture | None = None
        consecutive_failures = 0

        try:
            while not self._stop_event.is_set():
                if cap is None or not cap.isOpened():
                    with self._state_lock:
                        had_connected = self._counters["frames_captured"] > 0 or self._counters["reconnect_attempts"] > 0
                        self._status = "reconnecting" if had_connected else "connecting"
                    try:
                        cap = self._capture_factory(target)
                    except Exception as exc:
                        self._set_status("disconnected", f"Open failed for {display_source}: {exc}")
                        with self._state_lock:
                            self._counters["reconnect_attempts"] += 1
                        self._stop_event.wait(self._reconnect_delay_s)
                        continue

                    if cap is None or not cap.isOpened():
                        if cap is not None:
                            cap.release()
                            cap = None
                        self._set_status("disconnected", f"Unable to open camera source '{display_source}'.")
                        with self._state_lock:
                            self._counters["reconnect_attempts"] += 1
                        self._stop_event.wait(self._reconnect_delay_s)
                        continue

                    consecutive_failures = 0
                    self._motion_reset_flag.set()
                    self._set_status("connected", None)

                ok, frame = cap.read()
                if not ok:
                    consecutive_failures += 1
                    if consecutive_failures >= self._max_consecutive_failures:
                        cap.release()
                        cap = None
                        with self._state_lock:
                            self._status = "disconnected"
                            self._counters["disconnect_events"] += 1
                            self._counters["reconnect_attempts"] += 1
                            self._last_error = f"Lost frame stream from '{display_source}'; retrying."
                        self._stop_event.wait(self._reconnect_delay_s)
                    else:
                        self._stop_event.wait(0.02)
                    continue

                rgb = validate_frame_to_rgb(frame)
                if rgb is None:
                    with self._state_lock:
                        self._counters["invalid_frames"] += 1
                    self._stop_event.wait(0.01)
                    continue

                consecutive_failures = 0
                captured_at = time.perf_counter()
                with self._raw_lock:
                    dropped = 1 if self._raw_slot is not None else 0
                    self._raw_seq += 1
                    self._raw_slot = (self._raw_seq, captured_at, rgb)
                with self._state_lock:
                    if self._status != "connected":
                        self._status = "connected"
                        self._last_error = None
                    self._counters["frames_captured"] += 1
                    self._counters["frames_dropped"] += dropped
                self._frame_event.set()
        finally:
            if cap is not None:
                cap.release()

    def _inference_loop(self, target_fps: float) -> None:
        min_period = (1.0 / target_fps) if target_fps > 0.0 else 0.0
        next_deadline = 0.0

        while not self._stop_event.is_set():
            self._frame_event.wait(timeout=0.25)
            self._frame_event.clear()
            if self._stop_event.is_set():
                break

            if min_period > 0.0:
                now = time.perf_counter()
                if now < next_deadline:
                    self._stop_event.wait(next_deadline - now)
                    if self._stop_event.is_set():
                        break
                next_deadline = time.perf_counter() + min_period

            with self._raw_lock:
                slot = self._raw_slot
                self._raw_slot = None
            if slot is None:
                continue

            seq, captured_at, rgb_frame = slot
            if seq <= self._last_consumed_seq:
                continue
            self._last_consumed_seq = seq

            gray_small = prepare_analysis_gray(rgb_frame)
            with self._state_lock:
                draw_boxes = self._show_boxes
                prev_gray = self._prev_gray_small
                empty_ref = self._empty_baseline_gray
                last_mot_ts = self._last_motion_ts

            quality = assess_frame_quality(rgb_frame, gray_small=gray_small, prev_gray_small=prev_gray)
            clean_rgb_copy = rgb_frame.copy()

            if self._motion_reset_flag.is_set():
                self._motion_reset_flag.clear()
                self._motion_tracker.reset()

            # Track non-AI motion continuously for Stage 2 occupancy awareness; draw_boxes controls visual overlay only.
            regions, track_ms = self._motion_tracker.update(rgb_frame)
            now_perf = time.perf_counter()
            if len(regions) > 0:
                last_mot_ts = now_perf
            motion_age = (now_perf - last_mot_ts) if last_mot_ts is not None else None

            baseline_res = (
                compare_to_empty_baseline(gray_small, empty_ref, orig_w=rgb_frame.shape[1], orig_h=rgb_frame.shape[0])
                if empty_ref is not None
                else None
            )
            scene = analyze_scene_understanding(
                quality=quality,
                motion_regions=regions,
                last_motion_age_s=motion_age,
                orig_w=rgb_frame.shape[1],
                orig_h=rgb_frame.shape[0],
                baseline_result=baseline_res,
            )

            try:
                pil_img = Image.fromarray(rgb_frame)
                result = self._infer_fn(pil_img)
            except Exception as exc:
                with self._state_lock:
                    self._counters["invalid_frames"] += 1
                    self._last_error = f"Inference skipped frame: {exc}"
                continue

            probs_dict = result.get("probabilities")
            smoothed_probs = None
            smoothed_cls = None
            smoothed_conf = None
            if not quality["frame_usable"] or scene["scene_occupancy"] == "empty_confirmed_baseline":
                self._prob_history.clear()
            elif isinstance(probs_dict, dict) and probs_dict:
                self._prob_history.append({str(k): float(v) for k, v in probs_dict.items()})
                keys = list(probs_dict.keys())
                avg = {
                    k: round(sum(float(h.get(k, 0.0)) for h in self._prob_history) / len(self._prob_history), 4)
                    for k in keys
                }
                top_k = max(keys, key=lambda k: avg[k])
                smoothed_probs = avg
                smoothed_cls = top_k
                smoothed_conf = avg[top_k]

            reliability = compute_reliability_metadata(
                probs=probs_dict,
                ranked=result.get("ranked"),
                lighting_stats=quality,
                motion_info={"motion_boxes_enabled": draw_boxes, "motion_region_count": len(regions)},
                scene=scene,
                smoothed_probs=smoothed_probs,
                smoothing_window=len(self._prob_history),
            )

            finished_at = time.perf_counter()
            e2e_ms = (finished_at - captured_at) * 1000.0
            self._fps_timestamps.append(finished_at)
            if len(self._fps_timestamps) >= 2:
                elapsed = self._fps_timestamps[-1] - self._fps_timestamps[0]
                proc_fps = (len(self._fps_timestamps) - 1) / elapsed if elapsed > 0 else 0.0
            else:
                proc_fps = 1000.0 / max(1.0, e2e_ms)

            # Display baseline clusters in green preview overlay only if empty-baseline active and motion quiet, else motion boxes.
            preview_boxes = regions if draw_boxes else None
            jpeg_bytes = encode_preview_jpeg(rgb_frame, regions=preview_boxes)

            enriched = dict(result)
            enriched.update(scene)
            enriched.update(reliability)
            enriched["smoothed_predicted_class"] = smoothed_cls
            enriched["smoothed_confidence"] = smoothed_conf
            enriched["smoothed_probabilities"] = smoothed_probs
            enriched["smoothing_window"] = len(self._prob_history)

            with self._state_lock:
                self._prev_gray_small = gray_small
                self._last_motion_ts = last_mot_ts
                self._latest_prediction = enriched
                self._latest_raw_clean = (clean_rgb_copy, captured_at, quality)
                self._latest_lighting = quality
                self._motion_regions = regions if draw_boxes else []
                self._motion_ms = track_ms
                self._counters["frames_inferred"] += 1
                self._telemetry = {
                    "inference_ms": round(float(result.get("inference_ms", 0.0)), 2),
                    "end_to_end_ms": round(float(e2e_ms), 2),
                    "processed_fps": round(float(proc_fps), 2),
                }

            if jpeg_bytes is not None:
                with self._jpeg_cond:
                    self._latest_jpeg = jpeg_bytes
                    self._jpeg_seq += 1
                    self._jpeg_cond.notify_all()

    def get_latest_raw_rgb(self) -> dict | None:
        """Return a safe copy of the latest unannotated RGB camera frame and lighting/model snapshot."""
        with self._state_lock:
            if self._status == "stopped" or self._latest_raw_clean is None:
                return None
            rgb_copy, captured_at, lighting = self._latest_raw_clean
            pred = dict(self._latest_prediction) if self._latest_prediction is not None else {}
            return {
                "rgb_frame": rgb_copy.copy(),
                "captured_at": captured_at,
                "camera_source": self._source_raw,
                "lighting_stats": dict(lighting),
                "model_snapshot": {
                    "predicted_class": pred.get("predicted_class"),
                    "confidence": pred.get("confidence"),
                    "smoothed_predicted_class": pred.get("smoothed_predicted_class"),
                    "smoothed_confidence": pred.get("smoothed_confidence"),
                    "estimated_visible_students": pred.get("estimated_visible_students"),
                    "estimated_target_students": pred.get("estimated_target_students"),
                    "uncertainty_status": pred.get("uncertainty_status"),
                    "normalized_entropy": pred.get("normalized_entropy"),
                    "prob_margin": pred.get("prob_margin"),
                },
            }

    def get_status(self) -> dict:
        """Return a thread-safe snapshot of current connection status, prediction, and telemetry."""
        with self._state_lock:
            pred = dict(self._latest_prediction) if self._latest_prediction is not None else {}
            lighting = dict(self._latest_lighting)
            return {
                "status": self._status,
                "source": self._source_raw,
                "target_fps": self._target_fps,
                "last_error": self._last_error,
                "predicted_class": pred.get("predicted_class"),
                "confidence": pred.get("confidence"),
                "activity_display": pred.get("activity_display", "Uncertain — needs more evidence"),
                "activity_gate_passed": pred.get("activity_gate_passed", False),
                "probabilities": pred.get("probabilities"),
                "ranked": pred.get("ranked"),
                "smoothed_predicted_class": pred.get("smoothed_predicted_class"),
                "smoothed_confidence": pred.get("smoothed_confidence"),
                "smoothed_probabilities": pred.get("smoothed_probabilities"),
                "smoothing_window": pred.get("smoothing_window", 0),
                "uncertainty_status": pred.get("uncertainty_status", "idle"),
                "uncertainty_reasons": pred.get("uncertainty_reasons", []),
                "normalized_entropy": pred.get("normalized_entropy"),
                "prob_margin": pred.get("prob_margin"),
                "scene_advisory": pred.get("scene_advisory", "idle"),
                "frame_usable": pred.get("frame_usable", lighting.get("frame_usable", False)),
                "quality_status": pred.get("quality_status", lighting.get("quality_status", "idle")),
                "quality_reason": pred.get("quality_reason", lighting.get("quality_reason", "")),
                "laplacian_var": pred.get("laplacian_var", lighting.get("laplacian_var")),
                "edge_density": pred.get("edge_density", lighting.get("edge_density")),
                "scene_occupancy": pred.get("scene_occupancy", "idle"),
                "occupancy_confidence": pred.get("occupancy_confidence", "none"),
                "visible_estimate_label": pred.get("visible_estimate_label", "Camera stopped"),
                "estimated_occupancy_count": pred.get("estimated_occupancy_count"),
                "framing_scale": pred.get("framing_scale", "unknown"),
                "posture_cue": pred.get("posture_cue", "unknown"),
                "scene_summary": pred.get("scene_summary", "Start camera to analyze scene quality and occupancy."),
                "occupancy_verified_for_activity": pred.get("occupancy_verified_for_activity", False),
                "empty_baseline_active": bool(self._empty_baseline_gray is not None),
                "frame_luma_mean": pred.get("frame_luma_mean", lighting.get("frame_luma_mean")),
                "frame_luma_std": pred.get("frame_luma_std", lighting.get("frame_luma_std")),
                "lighting_status": pred.get("lighting_status", lighting.get("lighting_status")),
                "count_reliability_note": pred.get("count_reliability_note", DEFAULT_COUNT_CAVEAT),
                "model_caveat": pred.get("model_caveat"),
                "estimated_visible_students": pred.get("estimated_visible_students"),
                "estimated_target_students": pred.get("estimated_target_students"),
                "frame_dimensions": pred.get("original_dimensions"),
                "inference_ms": self._telemetry["inference_ms"],
                "end_to_end_ms": self._telemetry["end_to_end_ms"],
                "processed_fps": self._telemetry["processed_fps"],
                "motion_boxes_enabled": self._show_boxes,
                "motion_regions": list(self._motion_regions),
                "motion_region_count": len(self._motion_regions),
                "motion_tracking_ms": self._motion_ms,
                "localization_mode": "non_ai_motion_mog2" if self._show_boxes else "disabled",
                "localization_note": (
                    "Approximate OpenCV MOG2 foreground motion regions (non-AI): tracks moving subjects only; "
                    "stationary seated students cannot be detected without an object detector."
                ),
                "counters": dict(self._counters),
                "disclaimer": pred.get(
                    "disclaimer",
                    "Whole-image classification and scene-count estimation only (no individual student detection).",
                ),
            }

    def get_latest_jpeg(self) -> bytes | None:
        with self._jpeg_cond:
            return self._latest_jpeg

    def mjpeg_generator(self):
        """Yield multipart/x-mixed-replace JPEG frames while camera is active."""
        last_seq = -1
        while not self._stop_event.is_set():
            with self._jpeg_cond:
                while self._jpeg_seq == last_seq and not self._stop_event.is_set():
                    self._jpeg_cond.wait(timeout=0.5)
                    if self._stop_event.is_set():
                        return
                if self._latest_jpeg is None or self._jpeg_seq == last_seq:
                    continue
                payload = self._latest_jpeg
                last_seq = self._jpeg_seq

            yield (
                b"--frame\r\n"
                b"Content-Type: image/jpeg\r\n"
                b"Content-Length: " + f"{len(payload)}".encode("ascii") + b"\r\n\r\n"
                + payload
                + b"\r\n"
            )
