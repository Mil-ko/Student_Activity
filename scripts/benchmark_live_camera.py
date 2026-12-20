"""Sustained live-camera performance benchmark (CPU, Peak RSS, Latency, FPS).

Spawns the simulated MJPEG camera HTTP stream in an isolated child process so
psutil measurements capture strictly the camera acquisition + ONNX inference
pipeline (zero mock-server CPU/RSS contamination).

Tests across two modes:
1. Unthrottled max-throughput mode (target_fps = 0.0)
2. Edge-paced classroom monitoring mode (target_fps = 10.0)

Writes exact observed measurements to reports/live_camera_benchmark.json.
"""

from __future__ import annotations

import json
import multiprocessing
import socket
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import cv2
import numpy as np
import psutil

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app.camera import LiveCameraManager
from app.server import get_session, infer_image


def find_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


def load_benchmark_frames() -> list[bytes]:
    paths = [
        ROOT / "Student_Activity_Corpus" / "Attending" / "attending_002.png",
        ROOT / "Student_Activity_Corpus" / "Attending" / "attending_008.jpg",
        ROOT / "Student_Activity_Corpus" / "Looking_Back" / "looking_back_003.jpg",
        ROOT / "Student_Activity_Corpus" / "Side_Talking" / "side_talking_003.jpg",
        ROOT / "Student_Activity_Corpus" / "Using_Mobile_Phone" / "using_mobile_phone_003.jpg",
        ROOT / "Student_Activity_Corpus" / "Sleeping" / "sleeping_004.jpg",
    ]
    out = []
    for p in paths:
        bgr = cv2.imread(str(p))
        assert bgr is not None
        h, w = bgr.shape[:2]
        if w > 640:
            bgr = cv2.resize(bgr, (640, max(1, int(round(h * 640 / w)))))
        ok, buf = cv2.imencode(".jpg", bgr, [int(cv2.IMWRITE_JPEG_QUALITY), 85])
        assert ok
        out.append(bytes(buf))
    return out


class BenchServer(ThreadingHTTPServer):
    allow_reuse_address = True
    daemon_threads = True


def _run_mjpeg_child(port: int, source_fps: float, stop_ev) -> None:
    frames = load_benchmark_frames()

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(200)
            self.send_header("Content-Type", "multipart/x-mixed-replace; boundary=frame")
            self.end_headers()
            idx = 0
            gap = 1.0 / source_fps
            try:
                while not stop_ev.is_set():
                    payload = frames[idx % len(frames)]
                    idx += 1
                    self.wfile.write(
                        b"--frame\r\nContent-Type: image/jpeg\r\nContent-Length: "
                        + f"{len(payload)}".encode("ascii")
                        + b"\r\n\r\n"
                        + payload
                        + b"\r\n"
                    )
                    self.wfile.flush()
                    time.sleep(gap)
            except (BrokenPipeError, ConnectionResetError, OSError):
                pass

        def log_message(self, format, *args):
            return

    srv = BenchServer(("127.0.0.1", port), Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    while not stop_ev.is_set():
        time.sleep(0.1)
    srv.shutdown()
    srv.server_close()


def run_phase(stream_url: str, target_fps: float, duration_s: float = 12.0) -> dict:
    proc = psutil.Process()
    inf_samples: list[float] = []
    e2e_samples: list[float] = []
    cpu_samples: list[float] = []
    rss_samples: list[float] = []

    mgr = LiveCameraManager(infer_fn=infer_image)
    rss_before_mb = proc.memory_info().rss / (1024 * 1024)

    mgr.start(stream_url, target_fps=target_fps)
    t_wait = time.time() + 5.0
    while time.time() < t_wait:
        st = mgr.get_status()
        if st["status"] == "connected" and st["counters"]["frames_inferred"] >= 3:
            break
        time.sleep(0.05)

    t0 = time.perf_counter()
    start_inferred = mgr.get_status()["counters"]["frames_inferred"]
    prev_seq = start_inferred
    proc.cpu_percent(interval=None)

    while (time.perf_counter() - t0) < duration_s:
        time.sleep(0.1)
        st = mgr.get_status()
        cur_inf = st["counters"]["frames_inferred"]
        if cur_inf > prev_seq:
            inf_samples.append(st["inference_ms"])
            e2e_samples.append(st["end_to_end_ms"])
            prev_seq = cur_inf
        cpu_samples.append(proc.cpu_percent(interval=None))
        rss_samples.append(proc.memory_info().rss / (1024 * 1024))

    elapsed = time.perf_counter() - t0
    final_st = mgr.get_status()
    mgr.stop()
    rss_after_mb = proc.memory_info().rss / (1024 * 1024)

    total_processed = final_st["counters"]["frames_inferred"] - start_inferred
    avg_fps = total_processed / elapsed if elapsed > 0 else 0.0

    return {
        "target_fps": target_fps,
        "duration_s": round(elapsed, 2),
        "frames_captured": final_st["counters"]["frames_captured"],
        "frames_inferred": total_processed,
        "frames_dropped_in_slot": final_st["counters"]["frames_dropped"],
        "invalid_frames": final_st["counters"]["invalid_frames"],
        "average_fps": round(avg_fps, 2),
        "inference_ms_mean": round(float(np.mean(inf_samples)), 2) if inf_samples else 0.0,
        "inference_ms_p95": round(float(np.percentile(inf_samples, 95)), 2) if inf_samples else 0.0,
        "end_to_end_ms_mean": round(float(np.mean(e2e_samples)), 2) if e2e_samples else 0.0,
        "end_to_end_ms_p95": round(float(np.percentile(e2e_samples, 95)), 2) if e2e_samples else 0.0,
        "cpu_percent_mean_all_cores": round(float(np.mean(cpu_samples)), 1) if cpu_samples else 0.0,
        "cpu_percent_max_all_cores": round(float(np.max(cpu_samples)), 1) if cpu_samples else 0.0,
        "rss_before_mb": round(rss_before_mb, 2),
        "rss_peak_mb": round(float(max(rss_samples)), 2) if rss_samples else rss_before_mb,
        "rss_after_stop_mb": round(rss_after_mb, 2),
    }


def main() -> None:
    get_session()  # Preload ONNX session before steady-state benchmark
    port = find_free_port()
    stop_ev = multiprocessing.Event()
    child = multiprocessing.Process(target=_run_mjpeg_child, args=(port, 30.0, stop_ev), daemon=True)
    child.start()
    time.sleep(0.5)

    url = f"http://127.0.0.1:{port}/video"
    try:
        unthrottled = run_phase(url, target_fps=0.0, duration_s=12.0)
        paced_10fps = run_phase(url, target_fps=10.0, duration_s=12.0)
    finally:
        stop_ev.set()
        child.join(timeout=3.0)
        if child.is_alive():
            child.terminate()

    report = {
        "cpu_logical_cores": psutil.cpu_count(logical=True),
        "source_stream_fps": 30.0,
        "frame_resolution": "640x480_equiv_mjpeg",
        "unthrottled_max_throughput": unthrottled,
        "paced_10fps_mode": paced_10fps,
    }
    out_path = Path(sys.argv[1]) if len(sys.argv) > 1 else (ROOT / "reports" / "live_camera_benchmark.json")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
