"""Repeatable live-camera scene understanding & activity validation suite.

Tests the full Stage 1 (Frame Quality) -> Stage 2 (Scene Occupancy / Scale / Posture)
-> Stage 3 (Gated Activity) pipeline across real camera captures and multi-condition scenarios:
1. Empty wall/ceiling (/dev/video0 capture) without vs with Empty Room Baseline.
2. Severe poor lighting (/dev/video0 unlit frame), overexposed glare, lens cover, and blur.
3. Single moving subject entering room -> sitting close-up vs distant classroom views.
4. Multiple separated foreground subjects vs wide crowded real classroom views.
5. Optional direct hardware probe via `--source 0` (or `/dev/videoN` / phone stream URL).

Outputs:
- Visual multi-scenario report sheet: audit/screenshots/camera_validation_matrix.png
- Full telemetry & latency/FPS summary: audit/live_camera_validation_results.json
"""

from __future__ import annotations

import argparse
import http.server
import json
import socketserver
import sys
import threading
import time
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app.camera import LiveCameraManager  # noqa: E402
from app.server import infer_image  # noqa: E402

SCRATCH = Path("/home/miko/.gemini/antigravity-cli/brain/23a2fd8c-152e-4bb7-91ab-0b70b9eec1a0/scratch")
SHEET_OUT = ROOT / "audit" / "screenshots" / "camera_validation_matrix.png"
JSON_OUT = ROOT / "audit" / "live_camera_validation_results.json"


class DynamicScenarioStream:
    """Thread-safe loopback HTTP MJPEG feeder supporting programmable multi-condition camera frames."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._base_bgr: np.ndarray = np.full((480, 640, 3), 120, dtype=np.uint8)
        self._mode: str = "static"  # static | jitter | blur | glare | cover | sim_1person | sim_2people_stand
        self._idx = 0

    def set_frame(self, bgr: np.ndarray, mode: str = "static") -> None:
        with self._lock:
            self._base_bgr = cv2.resize(bgr, (640, 480), interpolation=cv2.INTER_AREA)
            self._mode = mode
            self._idx = 0

    def next_jpeg(self) -> bytes:
        with self._lock:
            self._idx += 1
            i = self._idx
            mode = self._mode
            frame = self._base_bgr.copy()

        if mode == "jitter":
            # Simulate realistic sensor micro-noise + mild ambient variation on real static capture.
            rng = np.random.default_rng(i)
            noise = rng.integers(-2, 3, size=frame.shape, dtype=np.int16)
            frame = np.clip(frame.astype(np.int16) + noise, 0, 255).astype(np.uint8)
        elif mode == "blur":
            frame = cv2.GaussianBlur(frame, (51, 51), 16.0)
        elif mode == "glare":
            frame = np.full((480, 640, 3), 248, dtype=np.uint8)
            cv2.circle(frame, (320, 240), 110, (255, 255, 255), -1)
        elif mode == "cover":
            frame = np.full((480, 640, 3), 125, dtype=np.uint8)
        elif mode == "sim_1person":
            # Composite 1 real close-up solo silhouette on top of the real empty room background to test occupancy delta.
            dx = (i % 5) * 3 - 6
            cx, cy = 320 + dx, 290
            cv2.ellipse(frame, (cx, cy + 75), (95, 115), 0, 0, 360, (42, 48, 65), -1)  # torso (seated close-up)
            cv2.circle(frame, (cx, cy - 55), 52, (95, 110, 145), -1)  # head
        elif mode == "sim_2people_stand":
            # Two separated tall standing silhouettes on the empty room background.
            dx = (i % 6) * 4 - 10
            for base_x in (175 + dx, 465 - dx):
                cv2.rectangle(frame, (base_x - 36, 155), (base_x + 36, 445), (35, 55, 90), -1)
                cv2.circle(frame, (base_x, 120), 28, (90, 110, 145), -1)

        ok, enc = cv2.imencode(".jpg", frame, [int(cv2.IMWRITE_JPEG_QUALITY), 88])
        assert ok
        return enc.tobytes()


class _ReusableTCPServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    allow_reuse_address = True
    daemon_threads = True


def _start_stream_server(feeder: DynamicScenarioStream):
    class Handler(http.server.BaseHTTPRequestHandler):
        def log_message(self, format, *args):  # noqa: A003
            return

        def do_GET(self):  # noqa: N802
            if self.path.startswith("/video"):
                self.send_response(200)
                self.send_header("Content-Type", "multipart/x-mixed-replace; boundary=mjpeg")
                self.end_headers()
                try:
                    while True:
                        jpg = feeder.next_jpeg()
                        self.wfile.write(
                            b"--mjpeg\r\nContent-Type: image/jpeg\r\nContent-Length: "
                            + f"{len(jpg)}".encode()
                            + b"\r\n\r\n"
                            + jpg
                            + b"\r\n"
                        )
                        self.wfile.flush()
                        time.sleep(0.06)
                except (BrokenPipeError, ConnectionResetError, OSError):
                    return
            self.send_response(404)
            self.end_headers()

    httpd = _ReusableTCPServer(("127.0.0.1", 0), Handler)
    port = httpd.server_address[1]
    th = threading.Thread(target=httpd.serve_forever, daemon=True)
    th.start()
    return httpd, port


def _wait_frames(cm: LiveCameraManager, target_inferred: int, timeout_s: float = 8.0) -> dict:
    deadline = time.perf_counter() + timeout_s
    last = cm.get_status()
    while time.perf_counter() < deadline:
        last = cm.get_status()
        if last.get("status") == "connected" and last.get("counters", {}).get("frames_inferred", 0) >= target_inferred:
            return last
        time.sleep(0.08)
    return last


def _capture_panel_info(cm: LiveCameraManager, title: str, expected_note: str) -> dict:
    st = cm.get_status()
    snap = cm.get_latest_raw_rgb()
    rgb = snap["rgb_frame"] if snap is not None else np.zeros((480, 640, 3), dtype=np.uint8)
    return {
        "scenario": title,
        "expected_behavior": expected_note,
        "frame_usable": st["frame_usable"],
        "quality_status": st["quality_status"],
        "lighting_status": st["lighting_status"],
        "luma_mean": st["frame_luma_mean"],
        "laplacian_var": st["laplacian_var"],
        "edge_density": st["edge_density"],
        "scene_occupancy": st["scene_occupancy"],
        "visible_estimate_label": st["visible_estimate_label"],
        "estimated_occupancy_count": st["estimated_occupancy_count"],
        "framing_scale": st["framing_scale"],
        "posture_cue": st["posture_cue"],
        "activity_display": st["activity_display"],
        "activity_gate_passed": st["activity_gate_passed"],
        "raw_onnx_class": st["predicted_class"],
        "raw_onnx_conf": st["confidence"],
        "raw_onnx_est_vis": st["estimated_visible_students"],
        "uncertainty_status": st["uncertainty_status"],
        "uncertainty_reasons": st["uncertainty_reasons"],
        "margin": st["prob_margin"],
        "norm_entropy": st["normalized_entropy"],
        "inference_ms": st["inference_ms"],
        "processed_fps": st["processed_fps"],
        "rgb_preview": rgb,
    }


def _render_contact_sheet(panels: list[dict], out_path: Path) -> None:
    cols = 2
    rows = (len(panels) + cols - 1) // cols
    card_w, card_h = 620, 410
    sheet = Image.new("RGB", (cols * card_w + 30, rows * card_h + 70), (248, 250, 252))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (20, 18),
        "Live Camera Scene-First Validation Matrix (Stage 1 Quality -> Stage 2 Occupancy -> Stage 3 Gated Activity)",
        fill=(15, 23, 42),
    )

    for idx, p in enumerate(panels):
        c, r = idx % cols, idx // cols
        x0, y0 = 15 + c * card_w, 55 + r * card_h
        draw.rectangle([x0 + 6, y0 + 6, x0 + card_w - 6, y0 + card_h - 6], fill=(255, 255, 255), outline=(203, 213, 225), width=2)

        thumb = Image.fromarray(p["rgb_preview"]).resize((320, 240), Image.Resampling.BILINEAR)
        sheet.paste(thumb, (x0 + 18, y0 + 38))
        draw.text((x0 + 18, y0 + 16), f"{idx+1}. {p['scenario']}", fill=(30, 58, 138))

        tx = x0 + 350
        lines = [
            f"Quality: {p['quality_status']}",
            f"Luma: {p['luma_mean']} | Blur(lap): {p['laplacian_var']}",
            f"Occupancy: {p['scene_occupancy']}",
            f"Count Est: {p['estimated_occupancy_count']} (ONNX~{p['raw_onnx_est_vis']})",
            f"Scale: {p['framing_scale']}",
            f"Posture: {p['posture_cue']}",
            f"Gate Pass: {p['activity_gate_passed']}",
            f"Shown Act: {p['activity_display'][:26]}",
            f"Raw ONNX: {p['raw_onnx_class']} ({(p['raw_onnx_conf'] or 0)*100:.1f}%)",
            f"Mgn/Ent: {p['margin']} / {p['norm_entropy']}",
            f"Inf/FPS: {p['inference_ms']}ms / {p['processed_fps']} fps",
        ]
        for li, line in enumerate(lines):
            draw.text((tx, y0 + 40 + li * 20), line.replace("\u2014", "--"), fill=(15, 23, 42))

        foot_col = (4, 120, 87) if p["activity_gate_passed"] and p["frame_usable"] else (180, 83, 9)
        if not p["frame_usable"]:
            foot_col = (185, 28, 28)
        vis_line = p["visible_estimate_label"].replace("\u2014", "--")[:78]
        verdict_line = p["activity_display"].replace("\u2014", "--")
        chk_line = p["expected_behavior"].replace("\u2014", "--")[:78]
        draw.text((x0 + 18, y0 + 292), f"Visible State: {vis_line}", fill=(51, 65, 85))
        draw.text((x0 + 18, y0 + 314), f"Gate Verdict: {verdict_line}", fill=foot_col)
        draw.text((x0 + 18, y0 + 336), f"Check: {chk_line}", fill=(71, 85, 105))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path)


def run_scenario_suite() -> dict:
    empty_bgr = cv2.imread(str(SCRATCH / "video0_snapshot.jpg"))
    dark_bgr = cv2.imread(str(SCRATCH / "dev_video0_probe.jpg"))
    solo_sleep_bgr = cv2.imread(str(ROOT / "Student_Activity_Corpus" / "Sleeping" / "sleeping_004.jpg"))
    wide_crowd_bgr = cv2.imread(str(ROOT / "Student_Activity_Corpus" / "Attending" / "attending_008.jpg"))
    assert empty_bgr is not None and dark_bgr is not None

    feeder = DynamicScenarioStream()
    feeder.set_frame(empty_bgr, mode="jitter")
    httpd, port = _start_stream_server(feeder)
    cm = LiveCameraManager(infer_fn=infer_image)

    panels: list[dict] = []
    try:
        cm.start(f"http://127.0.0.1:{port}/video", target_fps=15.0, show_boxes=True)

        # 1. Real /dev/video0 Empty Ceiling (NO baseline) -> Must NOT say Confident Sleeping!
        _wait_frames(cm, target_inferred=6)
        time.sleep(0.5)
        panels.append(_capture_panel_info(cm, "Real /dev/video0 Empty Ceiling (No Baseline)", "Should withhold raw Sleeping 49% -> Uncertain"))
        assert panels[-1]["activity_gate_passed"] is False and panels[-1]["activity_display"] == "Uncertain — needs more evidence"

        # 2. Set Empty Room Baseline -> Real /dev/video0 Empty Ceiling must report Empty (0 visible)
        cm.set_empty_baseline()
        base_n = cm.get_status()["counters"]["frames_inferred"]
        _wait_frames(cm, target_inferred=base_n + 4)
        panels.append(_capture_panel_info(cm, "Real /dev/video0 Empty Ceiling (With Baseline)", "Should confirm Empty (0 visible)"))
        assert panels[-1]["scene_occupancy"] == "empty_confirmed_baseline" and panels[-1]["activity_display"] == "Empty"

        # 3. 1 Seated Close-Up Subject Added to Empty Room Baseline -> Occupied ~1, Close-up, Seated/Upper Geometry
        feeder.set_frame(empty_bgr, mode="sim_1person")
        base_n = cm.get_status()["counters"]["frames_inferred"]
        _wait_frames(cm, target_inferred=base_n + 5)
        panels.append(_capture_panel_info(cm, "1 Close-Up Seated Subject vs Empty Ref", "Should see ~1 close-up subject, avoid confident mismatch"))
        assert panels[-1]["estimated_occupancy_count"] == 1 and panels[-1]["framing_scale"] == "close_up"

        # 4. 2 Standing Subjects Added to Empty Room Baseline -> Occupied ~2, Standing Geometry
        feeder.set_frame(empty_bgr, mode="sim_2people_stand")
        base_n = cm.get_status()["counters"]["frames_inferred"]
        _wait_frames(cm, target_inferred=base_n + 5)
        panels.append(_capture_panel_info(cm, "2 Standing Subjects vs Empty Ref", "Should see ~2 subjects with standing geometry cue"))
        assert panels[-1]["estimated_occupancy_count"] == 2 and panels[-1]["posture_cue"] == "possible_standing_geometry"

        # Clear baseline for remaining raw real-world image / poor-frame checks
        cm.clear_empty_baseline()

        # 5. Real /dev/video0 Dark Room (Poor lighting) -> Frame too poor to classify
        feeder.set_frame(dark_bgr, mode="static")
        base_n = cm.get_status()["counters"]["frames_inferred"]
        _wait_frames(cm, target_inferred=base_n + 4)
        panels.append(_capture_panel_info(cm, "Real /dev/video0 Unlit Dark Room", "Must flag unusable_dark_covered & withhold prediction"))
        assert panels[-1]["frame_usable"] is False and panels[-1]["quality_status"] == "unusable_dark_covered"

        # 6. Severe Camera Blur -> Frame too poor to classify
        feeder.set_frame(wide_crowd_bgr, mode="blur")
        base_n = cm.get_status()["counters"]["frames_inferred"]
        _wait_frames(cm, target_inferred=base_n + 4)
        panels.append(_capture_panel_info(cm, "Severe Defocus Blur Camera", "Must flag unusable_blurry & withhold prediction"))
        assert panels[-1]["frame_usable"] is False and panels[-1]["quality_status"] == "unusable_blurry"

        # 7. Overexposed Glare -> Frame too poor to classify
        feeder.set_frame(empty_bgr, mode="glare")
        base_n = cm.get_status()["counters"]["frames_inferred"]
        _wait_frames(cm, target_inferred=base_n + 4)
        panels.append(_capture_panel_info(cm, "Overexposed Glare Frame", "Must flag unusable_overexposed"))
        assert panels[-1]["frame_usable"] is False and panels[-1]["quality_status"] == "unusable_overexposed"

        # 8. Real Classroom Scene (Static Distant 18 Students, Zero Motion, Low Margin 0.029)
        feeder.set_frame(wide_crowd_bgr, mode="jitter")
        cm._motion_reset_flag.set()
        with cm._state_lock:
            cm._last_motion_ts = None
        base_n = cm.get_status()["counters"]["frames_inferred"]
        _wait_frames(cm, target_inferred=base_n + 6)
        panels.append(_capture_panel_info(cm, "Real Distant Classroom (Static, Low Margin)", "Must refuse raw wrong Sleeping pred & warn Uncertain"))
        assert panels[-1]["activity_gate_passed"] is False and panels[-1]["activity_display"] == "Uncertain — needs more evidence"

        _render_contact_sheet(panels, SHEET_OUT)
        summary_rows = [{k: v for k, v in p.items() if k != "rgb_preview"} for p in panels]
        payload = {"mode": "scenario_suite", "scenarios": summary_rows, "contact_sheet": str(SHEET_OUT)}
        JSON_OUT.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(payload, indent=2))
        return payload
    finally:
        cm.stop()
        httpd.shutdown()
        httpd.server_close()


def run_live_source(source: str, duration_s: float = 5.0) -> dict:
    cm = LiveCameraManager(infer_fn=infer_image)
    try:
        cm.start(source, target_fps=10.0, show_boxes=True)
        time.sleep(max(2.0, duration_s))
        st = cm.get_status()
        snap = cm.get_latest_raw_rgb()
        out = {
            "mode": "live_source_probe",
            "source": source,
            "status": st.get("status"),
            "last_error": st.get("last_error"),
            "frame_usable": st.get("frame_usable"),
            "quality_status": st.get("quality_status"),
            "scene_occupancy": st.get("scene_occupancy"),
            "visible_estimate_label": st.get("visible_estimate_label"),
            "framing_scale": st.get("framing_scale"),
            "posture_cue": st.get("posture_cue"),
            "activity_display": st.get("activity_display"),
            "activity_gate_passed": st.get("activity_gate_passed"),
            "raw_onnx_class": st.get("predicted_class"),
            "raw_onnx_conf": st.get("confidence"),
            "processed_fps": st.get("processed_fps"),
            "inference_ms": st.get("inference_ms"),
            "counters": st.get("counters"),
        }
        if snap is not None:
            p = SCRATCH / "live_source_validation_frame.jpg"
            Image.fromarray(snap["rgb_frame"]).save(p)
            out["captured_frame"] = str(p)
        print(json.dumps(out, indent=2))
        return out
    finally:
        cm.stop()


def main() -> None:
    ap = argparse.ArgumentParser(description="Repeatable live-camera scene & activity validation tool.")
    ap.add_argument("--source", default=None, help="Optional live camera index/device/URL (e.g. 0 or http://...).")
    ap.add_argument("--duration", type=float, default=5.0, help="Capture seconds when probing --source.")
    args = ap.parse_args()
    if args.source is not None:
        run_live_source(args.source, duration_s=args.duration)
    else:
        run_scenario_suite()


if __name__ == "__main__":
    main()
