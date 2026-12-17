# Dataset Documentation

> [!NOTE]
> **Historical v2 Milestone Record Preserved Below (`39 approved / 11 needs_manual_review`):** This document preserves the initial CSV-validation baseline statistics prior to Phase-2 v3 replacements and owner count corrections. After Phase-2 replacement ingestion (`9` replaced images archived in `archive/backups/replaced_v3/`) and direct manual image inspection by the dataset owner, the active [student_activity_dataset.csv](../Student_Activity_Corpus/student_activity_dataset.csv) (`SHA-256: dd89c8e74f30f449f5911ce1245f63e023b1604e60132bf9da8ee615100f8331`) stands at **`50 / 50` approved (`0` flagged)**, **`28` AI-generated (`23` Nano Banana, `5` Gemini)** + **`22` real photographs (`21` public web, `1` video frame)**, and **`50 / 50` authoritative integer student counts (`628` visible, `193` target; `0` remaining `needs_manual_review` count cells in `.csv`)**, while original `.txt` files and `metadata.csv` remain unmodified — see [README.md](../README.md) and [Dataset_Report.pdf](../Student_Activity_Corpus/Dataset_Report.pdf).

**Primary Index:** [student_activity_dataset.csv](../Student_Activity_Corpus/student_activity_dataset.csv) (`51` lines: `1` header + `50` records, `22` columns)  
**Original Metadata:** [metadata.csv](../Student_Activity_Corpus/metadata.csv) (`51` lines: `1` header + `50` records, `10` columns)  
**Validation Authority:** [FINAL_CSV_VALIDATION_REPORT.md](../audit/FINAL_CSV_VALIDATION_REPORT.md)

---

## 1. Corpus Overview and Baseline Statistics

| Property | Verified Count / Range | Notes |
|---|---:|---|
| **Total Images** | 50 | `0` duplicate files (verified via MD5 across all 50 images) |
| **Activity Classes** | 5 | Exact class balance (`10` images per class) |
| **Annotation Files (`.txt`)** | 50 | One 12-field description per image in [labels/](../labels/) |
| **Image Formats** | `48` JPG, `2` PNG | `attending_002.png`, `side_talking_004.png` (`.jpeg` standardized as `JPG`) |
| **Width Range (px)** | `441` – `4032` | Most common resolution: `1152×864` (`19` images), `2720×1530` (`4` images) |
| **Height Range (px)** | `350` – `1960` | Verified against actual image headers (`0` corrupted headers) |
| **AI-Generated Photographs** | 25 (`50%`) | `22` Nano Banana, `3` Gemini |
| **Real Photographs** | 25 (`50%`) | `24` Public web photographs, `1` User classroom video frame |
| **Approved Images** | 39 (`78%`) | `review_status == approved`, `manual_review_required == false` |
| **Flagged for Manual Review** | 11 (`22%`) | `review_status == needs_manual_review`, `manual_review_required == true` |

---

## 2. Per-Class Breakdown (`n = 50`)

| `activity_class` | Total | Approved | Needs Review | AI-Generated | Nano Banana | Gemini | Public Web | User Video Frame |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `Attending` | 10 | 8 | 2 | 7 | 7 | 0 | 3 | 0 |
| `Looking_Back` | 10 | 6 | 4 | 9 | 9 | 0 | 1 | 0 |
| `Side_Talking` | 10 | 6 | 4 | 4 | 1 | 3 | 5 | 1 |
| `Using_Mobile_Phone` | 10 | 10 | 0 | 2 | 2 | 0 | 8 | 0 |
| `Sleeping` | 10 | 9 | 1 | 3 | 3 | 0 | 7 | 0 |
| **Total** | **50** | **39** | **11** | **25** | **22** | **3** | **24** | **1** |

---

## 3. Quality, Consistency, and Count Status

### Class Consistency (`class_consistency` in Consolidated CSV)
- **`Consistent`:** `39` images (note: `attending_008.jpg` is rated `Consistent` for dominant class behavior yet flagged `needs_manual_review` due to localized bottom-left phone interference and foreground occlusion).
- **`Contradictory / Ambiguous`:** `8` images (`attending_010.jpg`, `looking_back_002.jpg`, `looking_back_003.jpg`, `looking_back_004.jpg`, `looking_back_005.jpg`, `side_talking_003.jpg`, `side_talking_009.jpg`, `sleeping_004.jpg`).
- **`Weak Evidence`:** `2` images (`side_talking_006.jpg`, `side_talking_010.jpg`).
- **`Not recorded (pre-update label)`:** `1` image (`attending_001.jpg`, whose `.txt` file was created before the `Class-Consistency Assessment` section was added to [scripts/auto_label_workflow.py](../scripts/auto_label_workflow.py); visually verified as `approved`).

### Student Count Reliability
- **`number_of_visible_students == needs_manual_review`:** **`35` rows** (crowded lecture halls, background occlusion, or edge-cropped figures prevent unambiguous exact integer counting). Exact integer counts are recorded for `15` rows.
- **`number_of_students_showing_target_activity == needs_manual_review`:** **`10` rows**. Exact integer target-activity counts are recorded for `40` rows.
- **Discrepancies Corrected Between `metadata.csv` and `student_activity_dataset.csv`:**
  Per [METADATA_AUDIT_REPORT.md](../audit/METADATA_AUDIT_REPORT.md), four count errors discovered in `metadata.csv` were corrected in `student_activity_dataset.csv` while keeping `metadata.csv` untouched:
  - `attending_002.png`: `5, 5` → `6, 6`
  - `using_mobile_phone_008.jpg`: `3, 3` → `needs_manual_review, 3` (cropped 4th student's lower leg/shoe under desk)
  - `sleeping_005.jpg`: `1, 1` → `needs_manual_review, 1` (occluded second person's foot/shoulder visible behind primary student)
  - `sleeping_008.jpg`: `2, 1` → `needs_manual_review, 1` (cropped 3rd torso at right edge)

---

## 4. Flagged Images Summary (`11` Total)

Preliminary findings from independent inspection in [MANUAL_REVIEW_RESULTS.md](../audit/MANUAL_REVIEW_RESULTS.md) remain **recommendations only** until confirmed by human review in Phase 2 ([quality_assurance/HUMAN_REVIEW_PROTOCOL.md](../quality_assurance/HUMAN_REVIEW_PROTOCOL.md)):

| Image | Class | `class_consistency` | Preliminary Recommendation | Summary of Issue |
|---|---|---|---|---|
| `attending_008.jpg` | `Attending` | `Consistent` | `[KEEP]` | Dominant lecture-hall `Attending`; minor bottom-left phone & rear-view occlusion. |
| `attending_010.jpg` | `Attending` | `Contradictory / Ambiguous` | `[REPLACE]` | Office conference-room meeting (speakerphone, mesh chairs, adults) + occluded faces. |
| `looking_back_002.jpg` | `Looking_Back` | `Contradictory / Ambiguous` | `[REPLACE]` | AI missing right hand anomaly, conflicting row orientations, lateral 3/4 gaze. |
| `looking_back_003.jpg` | `Looking_Back` | `Contradictory / Ambiguous` | `[HUMAN CONFIRMATION]` | Real classroom photo, but dominant foreground raised hand (`Attending`) competes with single midground `Looking_Back` boy. |
| `looking_back_004.jpg` | `Looking_Back` | `Contradictory / Ambiguous` | `[REPLACE]` | Impossible chair geometry, orphaned boots, reversed whiteboard row, `Side_Talking` pair behind. |
| `looking_back_005.jpg` | `Looking_Back` | `Contradictory / Ambiguous` | `[REPLACE]` | Head/eye gaze turns ~75–90° sideways toward aisle/camera rather than rear rows. |
| `side_talking_003.jpg` | `Side_Talking` | `Contradictory / Ambiguous` | `[REPLACE]` | Collaborative library/lounge study table without lecture axis; 2 of 5 students read silently. |
| `side_talking_006.jpg` | `Side_Talking` | `Weak Evidence` | `[HUMAN CONFIRMATION]` | Textbook pointing & reactive smile in informal chalkboard lounge with sofa behind. |
| `side_talking_009.jpg` | `Side_Talking` | `Contradictory / Ambiguous` | `[HUMAN CONFIRMATION]` | Opposing-row structured speaking/vocabulary activity (`'Vocabulary'` sheet, desk tents). |
| `side_talking_010.jpg` | `Side_Talking` | `Weak Evidence` | `[KEEP]` | Prominent front-row pair clearly breaks lecture alignment side-by-side above attending tiers. |
| `sleeping_004.jpg` | `Sleeping` | `Contradictory / Ambiguous` | `[REPLACE]` | Residential/home study desk cues (leaf curtains, camera box, toy, bookshelf). |

---

## 5. Directory & File Inventory

- **Corpus Images & CSVs:** [Student_Activity_Corpus/](../Student_Activity_Corpus/) (`50` images + `metadata.csv` + `student_activity_dataset.csv`).
- **Text Annotations & Logs:** [labels/](../labels/) (`50` `.txt` labels + `LABELING_GUIDE.md` + `MANUAL_REVIEW.md` + `SUMMARY_REPORT.md` + `processing_log.jsonl`).
- **Visual Contact Sheets (Current v2 Corpus):** [audit/contact_sheets_v2/](../audit/contact_sheets_v2/) (`5` 2×5 grids, `800×560` tiles).
- **Superseded v1 Backups & Audit:** [archive/](../archive/).
