# Final Deliverable & RTES Validation Report (`v3` Production Release)

**Verification Date:** `2026-12-17`  
**Milestone:** Complete Stage-1 Clean Corpus (`50/50 approved`), Leakage-Safe Splits, Embedded `MobileNetV3-Small` Classifier, Interactive Verification UI & 4th-Year RTES `Dataset_Report.pdf`  
**Preservation Note:** All historical `v1`/`v2` audit reports and replaced assets remain preserved under [archive/](../archive/) and [audit/](../audit/); final ZIP packaging was intentionally left to the project owner per user instruction.

---

## 1. Corpus & Annotation Validation

| Verification Check | Result |
|---|---|
| [Student_Activity_Corpus/metadata.csv](../Student_Activity_Corpus/metadata.csv) | **PASS** — `51` lines (`50` records &times; `10` columns), `50/50` `review_status = checked` |
| [Student_Activity_Corpus/student_activity_dataset.csv](../Student_Activity_Corpus/student_activity_dataset.csv) | **PASS** — `51` lines (`50` records &times; `22` columns), `50/50` `approved`, `0` `needs_manual_review` |
| [Student_Activity_Corpus/annotations.json](../Student_Activity_Corpus/annotations.json) | **PASS** — valid JSON export synced to all `50` records |
| Class Distribution & Folders | **PASS** — `10` images each in `Attending`, `Looking_Back`, `Side_Talking`, `Using_Mobile_Phone`, `Sleeping` (`32.10 MB` total; `48` JPG, `2` PNG) |
| Paired `.txt` Annotations | **PASS** — `50/50` matching 12-field files resolve under [labels/](../labels/) |
| Duplicate Check (MD5) | **PASS** — `50/50` unique binary MD5 digests (`0` duplicates) |
| Provenance & Conservative Uncertainty | **PASS** — `28` AI (`23` Nano Banana, `5` Gemini) + `22` Real (`21` public web, `1` video frame); `38/50` visible counts and `10/50` target counts honestly flagged `needs_manual_review`; `side_talking_010` retains `Weak Evidence` |

---

## 2. Splits, Trained Edge Model & PDF Report

| Component | Verified Metrics & Outcome | Artifact |
|---|---|---|
| Leakage-Safe Data Splits | **PASS** — `30` train / `10` val / `10` test (`6/2/2` per class) + `5`-fold grouped CV (`0` leakage across `44` scene groups) | [splits/split_manifest.csv](../splits/split_manifest.csv) |
| Embedded Classifier | **PASS** — `MobileNetV3-Small` (`1,522,981` params, `5.819 MB` ONNX / `5.939 MB` PyTorch, `5.2e-06` PyTorch-ONNX max logit diff) | [model/student_activity_mobilenetv3.onnx](../model/student_activity_mobilenetv3.onnx) |
| CPU Inference Benchmark | **PASS** — `2.73 ms` mean / `3.3 ms` p95 single-image ONNX Runtime latency (`training_metrics.json`) | [model/training_metrics.json](../model/training_metrics.json) |
| Classification Accuracy | **PASS** — `60.0%` (`30/50`) 5-Fold Grouped OOF accuracy (`20%` random baseline); `50.0%` (`5/10`) static val & `50.0%` (`5/10`) static test | [model/training_metrics.json](../model/training_metrics.json) |
| System Architecture Diagram | **PASS** — Six-block embedded pipeline diagram rendered clean | [docs/diagrams/system_architecture.png](../docs/diagrams/system_architecture.png) |
| Written RTES Deliverable Report | **PASS** — `6` pages rendered (`3,515.9 KB`), cover fields formatted, visual inspection passed across all rendered pages | [Student_Activity_Corpus/Dataset_Report.pdf](../Student_Activity_Corpus/Dataset_Report.pdf) |

---

## 3. Interactive Verification UI & Documentation Checks

| Check | Outcome |
|---|---|
| `GET /` & `GET /api/info` | **PASS** — HTTP `200`, `50` split records + model metrics served |
| `POST /api/predict` & `POST /api/predict-batch` | **PASS** — Real classroom single & 3-image batch uploads classified cleanly via ONNX Runtime |
| `GET /api/sample/{image_id}` & `/corpus-image/{class}/{file}` | **PASS** — Ground-truth comparison & static serving verified (`404`/`400` error guards passed) |
| Headless Chromium UI Render | **PASS** — Clean DOM/CSS/JS render screenshot verified (`0` asset failures) |
| Markdown Cross-Link Audit | **PASS** — `24` documentation files checked, `0` broken relative links |

---

## 4. Launch Command for Local Verification UI

```bash
/home/miko/Work/Student_Activity/.venv/bin/python /home/miko/Work/Student_Activity/app/server.py
```

Open `http://127.0.0.1:8000` in a desktop browser to upload classroom photographs or browse the Held-Out Test, Validation, and Training splits interactively.
