# Live Camera Performance Benchmark Report

**Date:** `2026-12-17`  
**Benchmark Script:** [scripts/benchmark_live_camera.py](../scripts/benchmark_live_camera.py)  
**Raw Measurements:** [audit/live_camera_benchmark.json](live_camera_benchmark.json)  
**Host Hardware Context:** `8` logical CPU cores (`CPUExecutionProvider`, ONNX Runtime `intra_op_num_threads=4`, `allow_spinning=0`)  
**Stream Setup:** Isolated child-process `30.0 FPS` HTTP MJPEG stream (`640x480`-equivalent real classroom frames) consumed end-to-end by OpenCV `VideoCapture` -> BGR-to-RGB -> shared `preprocess_pil()` -> dual-head `MobileNetV3-Small` ONNX Runtime -> JPEG preview encoding.

> [!NOTE]
> **Measurement Methodology:** Running the HTTP MJPEG producer in a separate `multiprocessing.Process` ensures `psutil` CPU% and RSS memory metrics capture strictly the **acquisition + ONNX inference pipeline**, excluding synthetic camera-server overhead. Raw end-to-end latency includes frame queue age inside the 1-slot buffer since acquisition (`captured_at`) through prediction completion and preview readiness.

---

## 1. Sustained Benchmark Comparison (`12.0 s` Continuous Streaming per Mode)

| Metric | Unthrottled Max Speed (`target_fps = 0`) | Edge-Paced Classroom Mode (`target_fps = 10.0`) |
|---|---:|---:|
| **Duration** | `12.02 s` | `12.01 s` |
| **Frames Captured (Source 30 FPS)** | `360` | `364` |
| **Frames Inferred** | `357` | `120` |
| **Frames Dropped in 1-Slot Buffer** | `0` | `241` *(intentional pacing skips)* |
| **Invalid / Failed Frames** | `0` | `0` |
| **Actual Sustained Throughput** | **`29.71 FPS`** | **`9.99 FPS`** |
| **Model Inference Latency (Mean)** | **`4.63 ms`** | **`4.81 ms`** |
| **Model Inference Latency (p95)** | **`5.18 ms`** | **`5.41 ms`** |
| **End-to-End Latency (Mean)** | **`9.18 ms`** | **`26.19 ms`** *(includes up to `33 ms` arrival wait)* |
| **End-to-End Latency (p95)** | **`10.72 ms`** | **`42.79 ms`** |
| **Process CPU Load (`all cores sum / % of 8 cores`)** | `107.1%` (~`13.4%` system CPU) | **`60.5%`** (~`7.6%` system CPU) |
| **Peak CPU Load (`all cores sum / % of 8 cores`)** | `129.2%` (~`16.2%` system CPU) | **`79.4%`** (~`9.9%` system CPU) |
| **Memory RSS (Before -> Peak -> After Stop)** | `133.18 MB -> 168.20 MB -> 168.05 MB` | `169.04 MB -> 180.82 MB -> 180.69 MB` |

---

## 2. Engineering Findings

1. **Real-Time Embedded Headroom:** Even unthrottled at **`29.71 FPS` sustained throughput**, the pipeline completes single-frame ONNX inference in **`4.63 ms` mean** (`9.18 ms` mean end-to-end) using only ~`13.4%` of total 8-core CPU capacity.
2. **Bounded Memory Stability (`O(1)` 1-Slot Buffer):** Across `357 + 120 = 477` continuous predictions (and `724` captured camera frames), RSS stabilizes at **`~168–181 MB`** (`python` + `numpy` + `cv2` + `onnxruntime` runtime baseline), confirming zero frame-queue accumulation even when intentional pacing skips `241` surplus capture frames cleanly in 10 FPS mode.
3. **10 FPS Edge Mode Trade-off:** Capping processing to `10 FPS` cuts mean CPU usage by **43.5% relative** (`107.1% -> 60.5%`, or ~`7.6%` total CPU), making it ideal for continuous laptop battery operation or SBC deployment while tracking at `9.99 FPS`.
4. **Thread Spin Tuning Impact:** Disabling ONNX Runtime intra-op busy-wait spinning (`allow_spinning=0`) reduced observed process CPU usage cleanly without sacrificing `< 5.5 ms` p95 model inference latency.
5. **Scope Disclaimer:** Measured pipeline outputs whole-frame 5-class probabilities and scene-level student-count estimates; individual student bounding-box detection is outside Stage-1 model scope.
