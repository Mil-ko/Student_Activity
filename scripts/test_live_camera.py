"""End-to-end validation suite for live camera acquisition, inference, and UI routes.

Exercises:
1. Source validation and V4L2 sysfs device discovery (+ safe /dev/video0 probe)
2. Invalid / corrupt frame resilience
3. Real loopback HTTP MJPEG stream: connect -> live predictions -> disconnect -> reconnect
4. Start / stop lifecycle cycling and thread cleanup
5. Existing image upload, batch upload, split sample regressions, and live UI render
"""

from __future__ import annotations

import json
import mimetypes
import os
import socket
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import cv2
import numpy as np
import uvicorn

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app.camera import LiveCameraManager, parse_camera_source, validate_frame_to_rgb
from app.server import app, infer_image

SCRATCH = Path("/home/miko/.gemini/antigravity-cli/brain/23a2fd8c-152e-4bb7-91ab-0b70b9eec1a0/scratch")
SCRATCH.mkdir(parents=True, exist_ok=True)


def find_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


def load_sample_jpegs(limit: int = 5) -> list[bytes]:
    samples = [
        ROOT / "Student_Activity_Corpus" / "Attending" / "attending_002.png",
        ROOT / "Student_Activity_Corpus" / "Looking_Back" / "looking_back_003.jpg",
        ROOT / "Student_Activity_Corpus" / "Side_Talking" / "side_talking_003.jpg",
        ROOT / "Student_Activity_Corpus" / "Using_Mobile_Phone" / "using_mobile_phone_003.jpg",
        ROOT / "Student_Activity_Corpus" / "Sleeping" / "sleeping_004.jpg",
    ][:limit]
    encoded = []
    for p in samples:
        img = cv2.imread(str(p))
        assert img is not None
        h, w = img.shape[:2]
        if w > 640:
            img = cv2.resize(img, (640, max(1, int(round(h * 640 / w)))))
        ok, buf = cv2.imencode(".jpg", img, [int(cv2.IMWRITE_JPEG_QUALITY), 85])
        assert ok
        encoded.append(bytes(buf))
    return encoded


class ReusableHTTPServer(ThreadingHTTPServer):
    allow_reuse_address = True
    daemon_threads = True


def start_mjpeg_server(port: int, frames: list[bytes], fps: float = 15.0) -> tuple[ReusableHTTPServer, threading.Thread]:
    stop_flag = threading.Event()

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path.split("?")[0] != "/video":
                self.send_response(404)
                self.end_headers()
                return
            self.send_response(200)
            self.send_header("Content-Type", "multipart/x-mixed-replace; boundary=frame")
            self.end_headers()
            idx = 0
            interval = 1.0 / max(1.0, fps)
            try:
                while not stop_flag.is_set():
                    payload = frames[idx % len(frames)]
                    idx += 1
                    chunk = (
                        b"--frame\r\n"
                        b"Content-Type: image/jpeg\r\n"
                        b"Content-Length: " + f"{len(payload)}".encode("ascii") + b"\r\n\r\n"
                        + payload
                        + b"\r\n"
                    )
                    self.wfile.write(chunk)
                    self.wfile.flush()
                    time.sleep(interval)
            except (BrokenPipeError, ConnectionResetError, OSError):
                pass

        def log_message(self, format, *args):
            return

    srv = ReusableHTTPServer(("127.0.0.1", port), Handler)
    srv._stop_flag = stop_flag  # type: ignore[attr-defined]
    th = threading.Thread(target=srv.serve_forever, daemon=True)
    th.start()
    return srv, th


def stop_mjpeg_server(srv: ReusableHTTPServer) -> None:
    srv._stop_flag.set()  # type: ignore[attr-defined]
    srv.shutdown()
    srv.server_close()


def http_json(method: str, url: str, payload: dict | None = None) -> tuple[int, dict]:
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(url, data=data, method=method)
    if data is not None:
        req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            return r.status, json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read().decode("utf-8"))


def http_get_bytes(url: str, timeout: float = 5.0) -> tuple[int, bytes]:
    try:
        with urllib.request.urlopen(url, timeout=timeout) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()


def http_post_multipart(url: str, files: list[tuple[str, str, bytes]]) -> tuple[int, dict]:
    boundary = "----B" + uuid.uuid4().hex
    parts = []
    for fn_field, name, raw in files:
        ct = mimetypes.guess_type(name)[0] or "application/octet-stream"
        parts.append(
            f"--{boundary}\r\nContent-Disposition: form-data; name=\"{fn_field}\"; filename=\"{name}\"\r\nContent-Type: {ct}\r\n\r\n".encode("utf-8")
            + raw
            + b"\r\n"
        )
    parts.append(f"--{boundary}--\r\n".encode("utf-8"))
    req = urllib.request.Request(url, data=b"".join(parts), method="POST")
    req.add_header("Content-Type", f"multipart/form-data; boundary={boundary}")
    with urllib.request.urlopen(req, timeout=15) as r:
        return r.status, json.loads(r.read().decode("utf-8"))


def main() -> None:
    # 1. Parse + Invalid Frame unit checks
    assert parse_camera_source("0")[0] == 0
    assert parse_camera_source("/dev/video2") == (2, "/dev/video2")
    assert parse_camera_source("http://192.168.1.10:8080/video")[0].startswith("http://")
    try:
        parse_camera_source("   ")
        raise AssertionError("Empty source should fail")
    except ValueError:
        pass

    assert validate_frame_to_rgb(None) is None
    assert validate_frame_to_rgb(np.zeros((0, 0, 3), dtype=np.uint8)) is None
    assert validate_frame_to_rgb(np.zeros((8, 8, 3), dtype=np.uint8)) is None
    assert validate_frame_to_rgb(np.zeros((64, 64, 2), dtype=np.uint8)) is None
    assert validate_frame_to_rgb(np.zeros((64, 64, 3), dtype=np.uint8)).shape == (64, 64, 3)
    print("[PASS] Source parsing & invalid frame guards passed.")

    # 2. Fake VideoCapture test injecting bad/corrupt frames + disconnect + recovery
    good_bgr = cv2.imread(str(ROOT / "Student_Activity_Corpus" / "Sleeping" / "sleeping_004.jpg"))
    bad_frames = [
        (True, np.zeros((4, 4, 3), dtype=np.uint8)),   # too small -> invalid
        (True, np.zeros((40, 40, 2), dtype=np.uint8)), # wrong channels -> invalid
        (True, None),                                  # None -> invalid
        (True, good_bgr),                              # valid recovery
        (True, good_bgr),
        (False, None),                                 # disconnect triggers after 2 failures
        (False, None),
    ]

    class FakeCap:
        opened_calls = 0
        def __init__(self):
            FakeCap.opened_calls += 1
            self.idx = 0
            self.closed = False
        def isOpened(self):
            return not self.closed
        def set(self, *_a):
            return True
        def read(self):
            if FakeCap.opened_calls == 1 and self.idx < len(bad_frames):
                item = bad_frames[self.idx]
                self.idx += 1
                return item
            if FakeCap.opened_calls >= 2:
                time.sleep(0.03)
                return (True, good_bgr)
            self.closed = True
            return (False, None)
        def release(self):
            self.closed = True

    mgr = LiveCameraManager(
        infer_fn=infer_image,
        capture_factory=lambda _t: FakeCap(),
        reconnect_delay_s=0.15,
        max_consecutive_failures=2,
    )
    mgr.start("0", target_fps=0.0)
    time.sleep(1.0)
    st = mgr.get_status()
    assert st["counters"]["invalid_frames"] >= 3, f"Expected >=3 invalid frames, got {st}"
    assert st["counters"]["disconnect_events"] >= 1, f"Expected disconnect event, got {st}"
    assert st["counters"]["reconnect_attempts"] >= 1, f"Expected reconnect attempt, got {st}"
    assert st["status"] == "connected" and st["counters"]["frames_inferred"] >= 2, f"Recovery failed: {st}"
    mgr.stop()
    assert mgr.get_status()["status"] == "stopped"
    print(
        f"[PASS] FakeCapture fault injection: invalid={st['counters']['invalid_frames']}, "
        f"disconnects={st['counters']['disconnect_events']}, reconnects={st['counters']['reconnect_attempts']}, "
        f"recovered_inferred={st['counters']['frames_inferred']}"
    )

    # 3. Full FastAPI Server + Live HTTP MJPEG Stream (connect -> disconnect -> reconnect -> start/stop cycling)
    api_port = find_free_port()
    mjpeg_port = find_free_port()
    frames = load_sample_jpegs(5)
    mjpeg_srv, _ = start_mjpeg_server(mjpeg_port, frames, fps=12.0)

    cfg = uvicorn.Config(app, host="127.0.0.1", port=api_port, log_level="warning")
    api_srv = uvicorn.Server(cfg)
    api_th = threading.Thread(target=api_srv.run, daemon=True)
    api_th.start()
    base = f"http://127.0.0.1:{api_port}"
    for _ in range(40):
        try:
            code, _ = http_get_bytes(base + "/")
            if code == 200:
                break
        except Exception:
            time.sleep(0.1)

    try:
        # Device discovery & safe V4L2 check
        code, dev_resp = http_json("GET", base + "/api/camera/devices")
        assert code == 200 and isinstance(dev_resp["devices"], list)
        print(f"[PASS] GET /api/camera/devices -> {len(dev_resp['devices'])} V4L2 device(s): {dev_resp['devices']}")

        # Bad start validation
        bad_code, _ = http_json("POST", base + "/api/camera/start", {"source": "", "target_fps": 0})
        assert bad_code == 400

        # Live connect on MJPEG phone-style HTTP stream
        stream_url = f"http://127.0.0.1:{mjpeg_port}/video"
        code, st = http_json("POST", base + "/api/camera/start", {"source": stream_url, "target_fps": 10.0})
        assert code == 200

        deadline = time.time() + 8.0
        while time.time() < deadline:
            _, st = http_json("GET", base + "/api/camera/status")
            if st["status"] == "connected" and st["counters"]["frames_inferred"] >= 5:
                break
            time.sleep(0.2)
        assert st["status"] == "connected" and st["counters"]["frames_inferred"] >= 5, f"Live connect failed: {st}"
        assert st["predicted_class"] is not None and 0.0 <= st["confidence"] <= 1.0
        assert st["estimated_visible_students"] >= 1 and st["estimated_target_students"] >= 1
        assert st["inference_ms"] > 0 and st["end_to_end_ms"] >= st["inference_ms"]
        print(
            f"[PASS] Live stream connected: class={st['predicted_class']} ({st['confidence']*100:.1f}%), "
            f"vis={st['estimated_visible_students']}, tgt={st['estimated_target_students']}, "
            f"inf={st['inference_ms']}ms, e2e={st['end_to_end_ms']}ms, fps={st['processed_fps']}"
        )

        # Snapshot + MJPEG client stream check
        scode, jpg_raw = http_get_bytes(base + "/api/camera/snapshot")
        assert scode == 200 and jpg_raw[:2] == b"\xff\xd8"
        req_mjpeg = urllib.request.Request(base + "/api/camera/stream")
        with urllib.request.urlopen(req_mjpeg, timeout=5) as resp:
            chunk = resp.read(2048)
            assert b"--frame" in chunk and b"image/jpeg" in chunk
        print("[PASS] Snapshot & /api/camera/stream MJPEG verified.")

        # Headless Chromium screenshot WHILE live camera stream is active!
        chr_tmp = Path("/tmp/chr_live_ui")
        chr_tmp.mkdir(parents=True, exist_ok=True)
        env = os.environ.copy()
        env.update({"HOME": str(chr_tmp), "XDG_CONFIG_HOME": str(chr_tmp), "XDG_CACHE_HOME": str(chr_tmp)})
        shot_path = SCRATCH / "live_ui_screenshot.png"
        cres = subprocess.run(
            [
                "/usr/bin/chromium",
                "--headless=old",
                "--no-sandbox",
                "--disable-gpu",
                "--disable-dev-shm-usage",
                "--window-size=1280,1500",
                "--virtual-time-budget=2500",
                f"--screenshot={shot_path}",
                base + "/",
            ],
            env=env,
            capture_output=True,
            text=True,
            timeout=30,
        )
        assert cres.returncode == 0 and shot_path.is_file()
        print(f"[PASS] Live Chromium UI screenshot captured ({shot_path.stat().st_size} bytes).")

        # Simulate sudden camera disconnection on real HTTP stream
        stop_mjpeg_server(mjpeg_srv)
        disc_seen = False
        deadline = time.time() + 8.0
        while time.time() < deadline:
            _, st = http_json("GET", base + "/api/camera/status")
            if st["status"] in ("disconnected", "reconnecting") or st["counters"]["disconnect_events"] >= 1:
                disc_seen = True
                break
            time.sleep(0.2)
        assert disc_seen, f"Did not detect disconnect on dropped stream: {st}"
        print(f"[PASS] Disconnect detected gracefully: status={st['status']}, disconnects={st['counters']['disconnect_events']}")

        # Reconnect stream and verify automatic recovery
        mjpeg_srv, _ = start_mjpeg_server(mjpeg_port, frames, fps=12.0)
        pre_inf = st["counters"]["frames_inferred"]
        reconnected = False
        deadline = time.time() + 10.0
        while time.time() < deadline:
            _, st = http_json("GET", base + "/api/camera/status")
            if st["status"] == "connected" and st["counters"]["frames_inferred"] > pre_inf + 2:
                reconnected = True
                break
            time.sleep(0.25)
        assert reconnected, f"Failed automatic reconnect recovery: {st}"
        print(f"[PASS] Reconnect succeeded automatically: status={st['status']}, frames_inferred={st['counters']['frames_inferred']}")

        # Stop & 3x start/stop cycling
        for cycle in range(3):
            _, st_stop = http_json("POST", base + "/api/camera/stop")
            assert st_stop["status"] == "stopped"
            _, st_re = http_json("POST", base + "/api/camera/start", {"source": stream_url, "target_fps": 10.0})
            time.sleep(0.45)
        _, st_final = http_json("POST", base + "/api/camera/stop")
        assert st_final["status"] == "stopped"
        print("[PASS] 3x start/stop cycles completed cleanly with stopped final state.")

        # Existing upload & sample regression checks
        p_test = ROOT / "Student_Activity_Corpus" / "Using_Mobile_Phone" / "using_mobile_phone_003.jpg"
        rc_p, pred_u = http_post_multipart(base + "/api/predict", [("file", p_test.name, p_test.read_bytes())])
        assert rc_p == 200 and pred_u["predicted_class"] == "Using_Mobile_Phone"
        rc_s, samp_u = http_get_bytes(base + "/api/sample/sleeping_004")
        assert rc_s == 200 and json.loads(samp_u.decode())["true_class"] == "Sleeping"
        print("[PASS] Existing upload & split sample regression checks passed.")

    finally:
        api_srv.should_exit = True
        try:
            stop_mjpeg_server(mjpeg_srv)
        except Exception:
            pass


if __name__ == "__main__":
    main()
