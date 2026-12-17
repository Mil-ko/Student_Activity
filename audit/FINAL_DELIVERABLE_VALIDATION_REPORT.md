# Final Deliverable & RTES Validation Report (`v3` Production Release + Owner Count Corrections)

**Verification Date:** `2026-12-17`  
**Milestone:** Complete Stage-1 Clean Corpus (`50/50 approved`), Owner-Corrected Authoritative Student Counts (`50/50` exact integers), Leakage-Safe Splits, Dual-Head `MobileNetV3-Small` ONNX Classifier, Interactive Verification UI & 4th-Year RTES `Dataset_Report.pdf`  
**Preservation Note:** All historical `v1`/`v2` audit reports, pre-replacement backups, [metadata.csv](../Student_Activity_Corpus/metadata.csv), and all `50` original `.txt` annotation files under [labels/](../labels/) remain preserved untouched. Final ZIP packaging was intentionally left to the project owner per user instruction.

---

## 1. Authoritative Owner Count Verification (`student_activity_dataset.csv`)

- **Manually Corrected Fields:** `number_of_visible_students` and `number_of_students_showing_target_activity` were personally inspected image-by-image by the dataset owner (`Mil-ko`) and updated across `38` rows (`49` individual cell updates).
- **Spreadsheet Sync Transparency:** Owner edits saved in LibreOffice Calc (`Student_Activity_Corpus/student_activity_dataset.ods`, where Calc left `.csv` unmodified and introduced Latin-1 import artifacts on other columns) were synchronized **strictly for those two count columns only** into clean UTF-8 [student_activity_dataset.csv](../Student_Activity_Corpus/student_activity_dataset.csv) (`SHA-256: dd89c8e74f30f449f5911ce1245f63e023b1604e60132bf9da8ee615100f8331`). Pre-update snapshot archived at [student_activity_dataset_pre_owner_counts.csv](../archive/backups/replaced_v3/student_activity_dataset_pre_owner_counts.csv).
- **Strict Diff & Logical Verification:**
  - **`0` unintended edits** across all other `20` CSV columns (`100%` clean UTF-8 preserved).
  - **`50 / 50` valid positive integers** (`1 <= target <= visible` on every row; `0` remaining `needs_manual_review` count cells in `.csv`).
  - **Aggregates:** **`628`** total visible students (`1..42`, mean `12.56`), **`193`** total target-activity students (`1..42`, mean `3.86`).
    - `Attending`: `143` visible / `130` target (`4..42`)
    - `Looking_Back`: `168` visible / `13` target (`6..25` visible)
    - `Side_Talking`: `197` visible / `21` target (`2..42` visible)
    - `Using_Mobile_Phone`: `60` visible / `16` target (`2..15` visible)
    - `Sleeping`: `60` visible / `13` target (`1..31` visible)
- **Workflow Protection:** Updated [scripts/auto_label_workflow.py](../scripts/auto_label_workflow.py) documentation guard, propagated owner counts read-only into [splits/split_manifest.csv](../splits/split_manifest.csv) (`10` columns) via [scripts/create_splits.py](../scripts/create_splits.py), and verified SHA-256 read-only inside [scripts/train_model.py](../scripts/train_model.py).

---

## 2. Corpus & Annotation Validation

| Verification Check | Result |
|---|---|
| [Student_Activity_Corpus/metadata.csv](../Student_Activity_Corpus/metadata.csv) | **PASS** — `51` lines (`50` records &times; `10` columns), preserved unchanged |
| [Student_Activity_Corpus/student_activity_dataset.csv](../Student_Activity_Corpus/student_activity_dataset.csv) | **PASS** — `51` lines (`50` records &times; `22` columns), `50/50 approved`, `50/50` exact integer counts, `0` flagged |
| [Student_Activity_Corpus/annotations.json](../Student_Activity_Corpus/annotations.json) | **PASS** — preserved unchanged (`50` records) |
| Class Distribution & Folders | **PASS** — `10` images each in `Attending`, `Looking_Back`, `Side_Talking`, `Using_Mobile_Phone`, `Sleeping` (`32.10 MB` total; `48` JPG, `2` PNG) |
| Paired `.txt` Annotations | **PASS** — `50/50` matching 12-field files under [labels/](../labels/), preserved untouched per instruction |
| Duplicate Check (MD5) | **PASS** — `50/50` unique binary MD5 digests (`0` duplicates) |
| Provenance & Consistency | **PASS** — `28` AI (`23` Nano Banana, `5` Gemini) + `22` Real (`21` public web, `1` video frame); `side_talking_010` retains `Weak Evidence` |

---

## 3. Splits, Re-Trained Dual-Head Model & PDF Report

| Component | Verified Metrics & Outcome | Artifact |
|---|---|---|
| Leakage-Safe Data Splits | **PASS** — `30` train / `10` val / `10` test (`6/2/2` per class) + `5`-fold grouped CV (`0` leakage across `44` scene groups; owner counts preserved) | [splits/split_manifest.csv](../splits/split_manifest.csv) |
| Dual-Head Embedded Model | **PASS** — `MobileNetV3-Small` (`1,525,031` params, `5.827 MB` ONNX / `5.948 MB` PyTorch; max PyTorch–ONNX diff `5.2e-06` logits, `2.1e-06` counts) | [model/student_activity_mobilenetv3.onnx](../model/student_activity_mobilenetv3.onnx) |
| CPU Inference Benchmark | **PASS** — `3.0 ms` mean / `3.69 ms` p95 single-image ONNX Runtime latency | [model/training_metrics.json](../model/training_metrics.json) |
| Classification Accuracy | **PASS** — `60.0%` (`30/50`) 5-Fold OOF (`80.0%` `12/15` on Small 1–5 student scenes, `47.6%` `10/21` Medium 6–15, `57.1%` `8/14` Large 16+); `50.0%` (`5/10`) static val & `50.0%` (`5/10`) static test | [model/training_metrics.json](../model/training_metrics.json) |
| Auxiliary Count Head (5-Fold CV) | **PASS** — Visible Student `MAE = 4.87` (Pearson `r = 0.766`), Target Activity `MAE = 2.84` | [model/training_metrics.json](../model/training_metrics.json) |
| System Architecture Diagram | **PASS** — Six-block embedded pipeline diagram rendered clean | [docs/diagrams/system_architecture.png](../docs/diagrams/system_architecture.png) |
| Written RTES Deliverable Report | **PASS** — `6` pages rendered cleanly, incorporating owner counts, density analysis, and dual-head telemetry | [Student_Activity_Corpus/Dataset_Report.pdf](../Student_Activity_Corpus/Dataset_Report.pdf) |

---

## 4. Interactive Verification UI & Documentation Checks

| Check | Outcome |
|---|---|
| `GET /` & `GET /api/info` | **PASS** — HTTP `200`, `50` split records (with owner counts) + dual-head metrics served |
| `POST /api/predict` & `POST /api/predict-batch` | **PASS** — Real classroom single (`Using_Mobile_Phone`, `72.1%`, `3.41 ms`) & 3-image batch uploads classified cleanly via ONNX Runtime |
| `GET /api/sample/{image_id}` & `/corpus-image/{class}/{file}` | **PASS** — Displays owner counts alongside ONNX predictions & matches (`sleeping_004` `match=True`); `404`/`400` error guards passed |
| Headless Chromium UI Render | **PASS** — Clean DOM/CSS/JS screenshot verified (`exit=0`) |
| Markdown Cross-Link Audit | **PASS** — Verified `0` broken relative links across active docs (`audit`, `docs`, `labels`, `quality_assurance`, `README.md`) |

---

## 5. Launch Command for Local Verification UI

```bash
/home/miko/Work/Student_Activity/.venv/bin/python /home/miko/Work/Student_Activity/app/server.py
```

Open `http://127.0.0.1:8000` in a browser to upload classroom images or browse samples with your manually verified student counts and live model predictions.
