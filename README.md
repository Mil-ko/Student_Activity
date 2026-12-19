# Classroom Student Activity Recognition Dataset & Edge Prototype

A curated, audited **50/50 clean image corpus** for single-label classroom student activity recognition across five behavioral classes, paired with structured 12-field `.txt` labels, updated CSV & JSON annotations, leakage-safe train/val/test & 5-fold CV splits, a formal 4th-Year Real-Time Embedded Systems (RTES) PDF report, a trained `MobileNetV3-Small` ONNX edge classifier, and an interactive FastAPI web verification UI.

> [!IMPORTANT]
> **Project Milestone Status (`v3` Production Clean):** Phase-2 human visual review and candidate replacements are **complete (`50 / 50 approved`, `0 flagged`)**. All 9 replaced images (`attending_010`, `looking_back_002..005`, `side_talking_003,006,009`, `sleeping_004`) were visually inspected, re-annotated, archived to [archive/backups/replaced_v3/](archive/backups/replaced_v3/), and integrated across `metadata.csv`, `student_activity_dataset.csv`, `annotations.json`, `splits/split_manifest.csv`, [Dataset_Report.pdf](Student_Activity_Corpus/Dataset_Report.pdf), and the trained edge classifier.

---

## Current `v3` Dataset Baseline (`n = 50`)

| Metric | Verified Value | Reference |
|---|---:|---|
| **Total Images** | 50 (`32.10 MB`, `48` JPG / `2` PNG) | [Student_Activity_Corpus/](Student_Activity_Corpus/) |
| **Activity Classes** | 5 (`10` images / class) | [CLASS_DEFINITIONS.md](docs/CLASS_DEFINITIONS.md) |
| **Annotation Files (`.txt`)** | 50 (`1` per image) | [labels/](labels/) |
| **AI-Generated Photographs** | 28 (`23` Nano Banana, `5` Gemini) | [student_activity_dataset.csv](Student_Activity_Corpus/student_activity_dataset.csv) |
| **Real Photographs** | 22 (`21` public web, `1` classroom video frame) | [student_activity_dataset.csv](Student_Activity_Corpus/student_activity_dataset.csv) |
| **Approved Images** | **50 / 50 (`100%`)** | [REVIEW_TRACKER.csv](quality_assurance/REVIEW_TRACKER.csv) |
| **Student Counts (`student_activity_dataset.csv`)** | **50 / 50 exact owner ints** (`628` visible, `193` target; `0` uncertain) | [student_activity_dataset.csv](Student_Activity_Corpus/student_activity_dataset.csv) |
| **Flagged for Manual Review** | **0** | [MANUAL_REVIEW.md](labels/MANUAL_REVIEW.md) |
| **Unique MD5 Digests / Scene Groups** | 50 MD5 (`0` dupes) / 44 leakage groups | [split_manifest.csv](splits/split_manifest.csv) |

### Class & Split Distribution (`v3`)

| Class | Total | Approved | AI-Generated | Public Web | Video Frame | Static Split (`train/val/test`) |
|---|---:|---:|---:|---:|---:|---:|
| `Attending` | 10 | 10 | 7 | 3 | 0 | `6 / 2 / 2` |
| `Looking_Back` | 10 | 10 | 10 | 0 | 0 | `6 / 2 / 2` |
| `Side_Talking` | 10 | 10 | 6 | 3 | 1 | `6 / 2 / 2` |
| `Using_Mobile_Phone` | 10 | 10 | 2 | 8 | 0 | `6 / 2 / 2` |
| `Sleeping` | 10 | 10 | 3 | 7 | 0 | `6 / 2 / 2` |
| **Total** | **50** | **50** | **28** | **21** | **1** | **`30 / 10 / 10`** |

---

## Trained Embedded Model & Edge UI (`MobileNetV3-Small`)

| Artifact / Metric | Measured Result | Reference |
|---|---:|---|
| **Architecture** | Dual-head `MobileNetV3-Small` (frozen ImageNet `1024-d` L2-norm + class &amp; `log1p` count Ridge heads) | [scripts/train_model.py](scripts/train_model.py) |
| **Parameters / ONNX Size** | `1,525,031` params (`7,175` dual head) / **`5.827 MB`** (`.onnx`) | [model/student_activity_mobilenetv3.onnx](model/student_activity_mobilenetv3.onnx) |
| **CPU Inference Latency** | **`3.0 ms`** mean (`3.69 ms` p95, single-image ONNX Runtime) | [model/training_metrics.json](model/training_metrics.json) |
| **5-Fold Grouped OOF Accuracy** | **`60.0%` (`30 / 50`)** (`80.0%` on 1–5 student scenes; `3x` over `20%` chance) | [model/training_metrics.json](model/training_metrics.json) |
| **5-Fold Count Est. MAE** | **`4.87`** visible (`r = 0.766`), **`2.84`** target students | [model/training_metrics.json](model/training_metrics.json) |
| **Static Split (10 val / 10 test)** | `50.0%` val (`5 / 10`) / `50.0%` test (`5 / 10`) | [model/training_metrics.json](model/training_metrics.json) |

---

## Essential Project Deliverables

1. **Formal RTES Engineering Report:** [Student_Activity_Corpus/Dataset_Report.pdf](Student_Activity_Corpus/Dataset_Report.pdf) (6 pages answering Assignment Questions 1–5 & 7 with contact sheets, architecture diagram, confusion matrices, UI screenshot, privacy analysis, and submission checklist).
2. **Consolidated Dataset CSV (Authoritative):** [Student_Activity_Corpus/student_activity_dataset.csv](Student_Activity_Corpus/student_activity_dataset.csv) (`51` lines, `22` columns, `50 / 50 approved`, manually verified `50/50` exact integer student counts `628` visible / `193` target; `0` other fields altered).
3. **Assignment Schema CSV & JSON (Preserved Untouched):** [Student_Activity_Corpus/metadata.csv](Student_Activity_Corpus/metadata.csv) (`51` lines, `10` columns) & [Student_Activity_Corpus/annotations.json](Student_Activity_Corpus/annotations.json).
4. **Classroom Image Folders & `.txt` Labels:** [Student_Activity_Corpus/](Student_Activity_Corpus/) (`Attending/`, `Looking_Back/`, `Side_Talking/`, `Using_Mobile_Phone/`, `Sleeping/`) & [labels/](labels/).
5. **Leakage-Safe Splits:** [splits/split_manifest.csv](splits/split_manifest.csv) (`30 train / 10 val / 10 test` + `5` grouped CV folds, `0` scene-group leakage).
6. **Embedded Architecture Diagram:** [docs/diagrams/system_architecture.png](docs/diagrams/system_architecture.png) ([.dot](docs/diagrams/system_architecture.dot), [.svg](docs/diagrams/system_architecture.svg)).
7. **Trained Model & Live UI:** [model/](model/) & [app/server.py](app/server.py) ([index.html](app/static/index.html)).
8. **Quality Assurance & Audit History:** [quality_assurance/](quality_assurance/), [audit/](audit/), and pre-replacement historical archives in [archive/](archive/).

---

## Run the Interactive Verification UI & Training Pipeline

Launch the local FastAPI verification server to perform live camera inference (Android phone via USB/Wi-Fi or Linux USB webcam), upload single/batch images, or inspect predictions across the `test` / `val` / `train` splits:

```bash
/home/miko/Work/Student_Activity/.venv/bin/python /home/miko/Work/Student_Activity/app/server.py
# Then open http://127.0.0.1:8000 in your browser
```

For Android USB/ADB, `v4l2loopback`, Wi-Fi stream, and Linux V4L2 setup details, see [docs/LIVE_CAMERA_SETUP.md](docs/LIVE_CAMERA_SETUP.md). For capturing genuine close-up webcam training samples into isolated `Real_World_Corpus/` (without touching the preserved `50` `v3` files), see [docs/REAL_WORLD_DATA_COLLECTION.md](docs/REAL_WORLD_DATA_COLLECTION.md).

Re-create leakage-safe splits or evaluate / safely promote the embedded ONNX model:

```bash
/home/miko/Work/Student_Activity/.venv/bin/python /home/miko/Work/Student_Activity/scripts/create_splits.py
# Safe non-destructive candidate evaluation in model_candidates/latest/ (4-view density-weighted count head)
/home/miko/Work/Student_Activity/.venv/bin/python /home/miko/Work/Student_Activity/scripts/train_model.py
# Include owner-verified Real_World_Corpus captures & promote to model/ ONLY if quality gate passes
/home/miko/Work/Student_Activity/.venv/bin/python /home/miko/Work/Student_Activity/scripts/train_model.py --include-collected --balance-classes --real-weight 1.5 --promote
```

---

## Repository Structure

```text
Student_Activity/
├── README.md                                  # Project overview, v3 stats, UI launch guide
├── Student_Activity_Corpus/                   # Core RTES deliverable directory
│   ├── Dataset_Report.pdf                     # Formal 6-page RTES assignment report
│   ├── metadata.csv                           # 10-column RTES metadata (51 lines)
│   ├── student_activity_dataset.csv           # 22-column enriched dataset CSV (51 lines)
│   ├── annotations.json                       # Structured JSON export (50 records)
│   ├── Attending/ ... Sleeping/               # 50 clean v3 classroom images (10/class)
├── splits/
│   └── split_manifest.csv                     # 30/10/10 static split + 5-fold grouped CV
├── model/
│   ├── student_activity_mobilenetv3.onnx      # Standalone dual-head ONNX model (5.827 MB)
│   ├── student_activity_mobilenetv3.pt        # PyTorch state checkpoint (5.939 MB)
│   └── training_metrics.json                  # Exact CV, static test & latency telemetry
├── app/
│   ├── camera.py                              # Decoupled OpenCV capture, lighting, smoothing & uncertainty worker
│   ├── collection.py                          # Real-world webcam capture review, MD5 dedup & storage manager
│   ├── motion_tracker.py                      # Non-AI OpenCV MOG2 moving foreground region tracker
│   ├── scene_analyzer.py                      # Stage 1 quality, Stage 2 occupancy & Stage 3 activity gate
│   ├── server.py                              # FastAPI + ONNX Runtime API (uploads, live camera & collection)
│   └── static/index.html                      # Interactive live camera, reliability warnings & webcam collector UI
├── scripts/
│   ├── create_splits.py                       # Scene-grouped stratified split generator
│   ├── train_model.py                         # Embedded MobileNetV3 trainer, calibration & --promote gate exporter
│   ├── test_live_camera.py                    # Live camera lifecycle, fault & UI tests
│   ├── validate_live_camera.py                # Multi-condition scene-first camera validation suite
│   ├── benchmark_live_camera.py               # Sustained CPU, memory, FPS & latency benchmark
│   └── auto_label_workflow.py                 # Original vision-labeling workflow
├── labels/                                    # 50 structured 12-field .txt annotation files
├── quality_assurance/                         # QA protocol, tracker, contact sheets & logs
├── audit/                                     # Historical v1/v2 reports & contact_sheets_v3/
├── docs/                                      # Project docs & diagrams/system_architecture.*
└── archive/                                   # Preserved v1/v2 pre-replacement backups & CSVs
```

---

## Documentation Index

- **Objective & Scope:** [docs/PROJECT_OVERVIEW.md](docs/PROJECT_OVERVIEW.md)
- **Dataset Stats (Historical v2 Baseline + v3 Note):** [docs/DATASET_DOCUMENTATION.md](docs/DATASET_DOCUMENTATION.md)
- **Sources, Creators & Licenses:** [docs/DATA_COLLECTION_AND_PROVENANCE.md](docs/DATA_COLLECTION_AND_PROVENANCE.md)
- **Annotation Format & Rules:** [docs/ANNOTATION_GUIDELINES.md](docs/ANNOTATION_GUIDELINES.md)
- **Activity Class Definitions:** [docs/CLASS_DEFINITIONS.md](docs/CLASS_DEFINITIONS.md)
- **22-Column CSV Schema:** [docs/DATASET_SCHEMA.md](docs/DATASET_SCHEMA.md)
- **Known Uncertainties & Biases:** [docs/DATASET_LIMITATIONS.md](docs/DATASET_LIMITATIONS.md)
- **QA Protocol & Decision Log:** [quality_assurance/HUMAN_REVIEW_PROTOCOL.md](quality_assurance/HUMAN_REVIEW_PROTOCOL.md), [quality_assurance/REVIEW_DECISIONS.md](quality_assurance/REVIEW_DECISIONS.md)
- **Live Camera Setup (Linux & Android):** [docs/LIVE_CAMERA_SETUP.md](docs/LIVE_CAMERA_SETUP.md)
- **Real-World Webcam Collection Guide:** [docs/REAL_WORLD_DATA_COLLECTION.md](docs/REAL_WORLD_DATA_COLLECTION.md)
- **Live Camera Audit & Scene Understanding:** [LIVE_CAMERA_IMPLEMENTATION_REPORT.md](audit/LIVE_CAMERA_IMPLEMENTATION_REPORT.md), [LIVE_CAMERA_PERFORMANCE_REPORT.md](audit/LIVE_CAMERA_PERFORMANCE_REPORT.md), [PERSON_BOUNDING_BOX_REPORT.md](audit/PERSON_BOUNDING_BOX_REPORT.md), [LIVE_CAMERA_RELIABILITY_AND_SCENE_REPORT.md](audit/LIVE_CAMERA_RELIABILITY_AND_SCENE_REPORT.md)
- **Accuracy Diagnostic & Phase 3 Reports:** [MODEL_ACCURACY_DIAGNOSTIC_REPORT.md](audit/MODEL_ACCURACY_DIAGNOSTIC_REPORT.md), [DATASET_IMPROVEMENT_REPORT.md](audit/DATASET_IMPROVEMENT_REPORT.md), [MODEL_ACCURACY_REPORT.md](audit/MODEL_ACCURACY_REPORT.md)
