# Live Camera to ONNX Implementation Report

**Date:** `2026-12-17`  
**Scope:** Real-time Android / USB webcam integration on top of the existing FastAPI + `MobileNetV3-Small` ONNX Runtime dashboard ([app/server.py](../app/server.py), [app/static/index.html](../app/static/index.html)), reusing existing preprocessing and inference logic without modifying any dataset assets.

---

## 1. Existing Architecture Reused (Zero Duplication)

- **Shared Model & Preprocessing:** [app/server.py](../app/server.py) retains `get_session()`, `preprocess_pil()`, and `infer_image()` as the single authoritative inference path over [student_activity_mobilenetv3.onnx](../model/student_activity_mobilenetv3.onnx) (`input: [batch, 3, 224, 224]`, outputs: `logits [batch, 5]` and `count_log1p [batch, 2]`).
- **Session Configuration Upgrade:** `get_session()` configures `onnxruntime.SessionOptions` with bounded intra-op threads (`min(4, cpu_count)`), `inter_op_num_threads = 1`, and `session.intra_op.allow_spinning = 0` to keep CPU utilization low on embedded edge devices without degrading inference latency.
- **Preserved Existing Endpoints:** `GET /`, `GET /api/info`, `POST /api/predict`, `POST /api/predict-batch`, `GET /api/sample/{image_id}`, and `GET /corpus-image/{activity_class}/{filename}` remain intact.

---

## 2. Live Camera Module ([app/camera.py](../app/camera.py))

- **Configurable Sources (`parse_camera_source`):** Supports integer V4L2 camera indices (`"0"`, `"2"`), Linux `/dev/videoN` paths, or HTTP/HTTPS/RTSP/UDP/TCP stream URLs (`http://.../video`, `rtsp://...`). Rejects empty or non-existent targets cleanly (`ValueError` -> HTTP `400`).
- **Linux Device Discovery (`discover_linux_cameras`):** Reads `/sys/class/video4linux/video*/{name,index}` without acquiring V4L2 hardware locks, filtering out UVC metadata-only nodes (`index > 0`, e.g., `/dev/video1` beside `/dev/video0`). On the test host, V4L2 discovery returned `HP HD Camera: HP HD Camera (/dev/video0)`.
- **Decoupled 2-Thread Pipeline & Bounded Memory (`LiveCameraManager`):**
  1. `_capture_loop`: Continuously reads frames via `cv2.VideoCapture` (`CAP_V4L2` for indices, `CAP_FFMPEG` with 3 s open/read timeouts for network URLs, `CAP_PROP_BUFFERSIZE = 1`), validates frames (`validate_frame_to_rgb`), timestamps `captured_at`, and overwrites a single 1-slot `_raw_slot` protected by `_raw_lock` (`O(1)` memory, tracking dropped stale slots in `frames_dropped`).
  2. `_inference_loop`: Consumes the newest slot (respecting optional `target_fps` cap without spin-polling), wraps the RGB numpy frame via `Image.fromarray`, calls injected `infer_image()`, measures end-to-end latency (`end_to_end_ms`) and sliding 30-sample `processed_fps`, encodes a `<= 720px` JPEG preview, and wakes streaming MJPEG clients via `_jpeg_cond`.
- **Disconnect, Reconnect & Invalid-Frame Resilience:** Rejects `None`, empty, tiny (`< 16 px`), and malformed-channel frames cleanly (`invalid_frames` counter); detects read failures after `max_consecutive_failures`, releases the capture handle, transitions status cleanly (`disconnected` / `reconnecting`), and retries automatically without crashing.

---

## 3. FastAPI Endpoints & Web Dashboard Updates

- **New Routes Added to [app/server.py](../app/server.py):**
  - `GET /api/camera/devices`: Discovers active Linux V4L2 capture nodes.
  - `POST /api/camera/start`: Validates `CameraStartRequest(source, target_fps)` and starts capture/inference threads.
  - `POST /api/camera/stop`: Stops threads and releases camera handles cleanly (also called on FastAPI `lifespan` shutdown).
  - `GET /api/camera/status`: Returns connection status, predicted activity, confidence, ranked probabilities, visible/target count estimates, inference latency, end-to-end latency, processed FPS, frame counters, errors, and non-bounding-box disclaimer.
  - `GET /api/camera/stream` & `GET /api/camera/snapshot`: Multipart MJPEG stream and JPEG snapshot endpoints.
- **Dashboard ([app/static/index.html](../app/static/index.html)):** Added the **Live Android / USB Camera Activity Monitoring** panel at the top with configurable source input, V4L2 dropdown + refresh button, FPS processing cap selector, **Start Camera** / **Stop Camera** controls, live preview, connection status badge, probability bars, student-count estimates, latency/FPS cards, and behavioral whole-image disclaimer.

---

## 4. Lifecycle & Regression Validation Summary

Executed via [scripts/test_live_camera.py](../scripts/test_live_camera.py):

| Test Scenario | Verified Outcome |
|---|---|
| Source parsing & invalid frame guards | **PASS** — empty sources rejected (`HTTP 400`); `None`, empty, `< 16 px`, and 2-channel arrays rejected cleanly |
| Fault injection (`FakeCap`) | **PASS** — injected `3` corrupt/invalid frames + simulated drop recovered cleanly (`disconnects=1`, `reconnects=1`, `recovered_inferred=26`) |
| Linux V4L2 discovery | **PASS** — `GET /api/camera/devices` detected `HP HD Camera (/dev/video0)` (`index=0`, filtering `/dev/video1` metadata) |
| Live HTTP MJPEG connect & inference | **PASS** — connected to loopback HTTP `/video`, inferred frames (`inf=4.36 ms`, `e2e=94.45 ms`, `10.01 FPS`), streamed valid MJPEG/JPEG snapshots |
| Disconnection & auto-reconnection | **PASS** — dropping stream triggered `status=disconnected` (`disconnects=1`); restarting stream automatically recovered `status=connected` (`frames_inferred=25`) |
| Start/stop lifecycle stability | **PASS** — `3x` start/stop HTTP cycles exited cleanly to `stopped` state |
| Dashboard live UI & regression checks | **PASS** — Chromium UI render verified (`467,158` byte PNG); `POST /api/predict` (`Using_Mobile_Phone`) & `GET /api/sample/sleeping_004` (`match=True`) passed |

---

## 5. Dataset Preservation Verification

All `50` corpus images, all `50` original `.txt` annotations under [labels/](../labels/), [metadata.csv](../Student_Activity_Corpus/metadata.csv), [student_activity_dataset.csv](../Student_Activity_Corpus/student_activity_dataset.csv) (`SHA-256: dd89c8e74f30f449f5911ce1245f63e023b1604e60132bf9da8ee615100f8331`), [split_manifest.csv](../splits/split_manifest.csv), and model weights remain unchanged. See [docs/LIVE_CAMERA_SETUP.md](../docs/LIVE_CAMERA_SETUP.md) for USB/ADB and Wi-Fi setup instructions.
