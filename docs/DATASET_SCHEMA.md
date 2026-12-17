# Dataset Schema Specification

> [!NOTE]
> **Authoritative Post-v3 & Owner Count Update (`n = 50`):** Following Phase-2 replacements and manual image-by-image verification by the dataset owner, [Student_Activity_Corpus/student_activity_dataset.csv](../Student_Activity_Corpus/student_activity_dataset.csv) (`SHA-256: dd89c8e74f30f449f5911ce1245f63e023b1604e60132bf9da8ee615100f8331`) now holds **`50 / 50` `approved`** (`manual_review_required = false`) and **exact owner-corrected positive integer counts (`628` total visible students, `193` total target-activity students; `0` remaining `needs_manual_review` count cells in CSV)** across columns 13 and 14. The original baseline table below retains the historical Phase-1 breakdown for auditability alongside [FINAL_DELIVERABLE_VALIDATION_REPORT.md](../audit/FINAL_DELIVERABLE_VALIDATION_REPORT.md).

This document specifies all **22 columns** of the consolidated dataset index [Student_Activity_Corpus/student_activity_dataset.csv](../Student_Activity_Corpus/student_activity_dataset.csv) (`51` lines: `1` header row + `50` data records) and explains its relationship to the preserved 10-column [Student_Activity_Corpus/metadata.csv](../Student_Activity_Corpus/metadata.csv).

---

## 1. Consolidated CSV File Properties

- **Path:** `Student_Activity_Corpus/student_activity_dataset.csv`
- **Encoding & Format:** UTF-8 CSV, RFC 4180 minimal quoting (`51` lines, `0` empty cells, `0` duplicate `image_id` or `image_filename` values).
- **Relative Path Convention:** Both `image_path` and `annotation_file` resolve relative to the **repository root** (`Student_Activity/`).

---

## 2. Complete 22-Column Reference

| # | Column Name | Type / Allowed Values | Description & Observed Distribution (`n = 50`) |
|---:|---|---|---|
| 1 | `image_id` | `string` (unique) | Unique stem identifier matching `<class_lower>_<001..010>` (e.g., `attending_001`). `50` unique values. |
| 2 | `image_filename` | `string` (unique) | Exact image filename with extension (`attending_002.png`, `attending_003.jpeg`, etc.). Matches disk filenames `50/50`. |
| 3 | `image_path` | `string` (relative path) | Repository-root relative path to the image (`Student_Activity_Corpus/<Class>/<image_filename>`). Resolves `50/50`. |
| 4 | `activity_class` | `enum` | Target class label: `Attending`, `Looking_Back`, `Side_Talking`, `Using_Mobile_Phone`, or `Sleeping` (`10` each). |
| 5 | `image_width` | `integer` (`441`–`4032`) | Pixel width verified against image file headers (`0` mismatches). |
| 6 | `image_height` | `integer` (`350`–`1960`) | Pixel height verified against image file headers (`0` mismatches). |
| 7 | `image_format` | `enum` (`JPG`, `PNG`) | Standardized image format (`48` `JPG`, `2` `PNG`; `.jpeg` files use JPEG headers and standardize as `JPG`). |
| 8 | `source_type` | `enum` | High-level origin category: `AI-generated photograph` (`25`), `Real photograph (Public web)` (`24`), or `Real photograph (User classroom video frame)` (`1`). |
| 9 | `source` | `string` | Detailed origin string or recovered source URL (e.g., `AI-generated classroom dataset (Nano Banana)`, `Public CC web (https://...)`, or `Public CC/educational web & Wikimedia/Openverse (URL unknown)` for `looking_back_003.jpg`). |
| 10 | `creator` | `string` | Generator or verified legal creator: `Nano Banana (AI generator)` (`22`), `Gemini (AI generator)` (`3`), or `unknown` (`25` real/public images). |
| 11 | `license_code` | `string` | License status: `none (AI-generated)` (`25`), `CC BY-NC-ND` (`2`), `CC BY-NC` (`2`), or `unknown` (`21`). |
| 12 | `session_id` | `string` | Collection/curation batch identifier: `staged_batch_01` (`14`), `public_batch_01` (`13`), `public_batch_02` (`11`), `ai_replacement_batch_02` (`8`), `user_curated_batch_03` (`4`). |
| 13 | `number_of_visible_students` | `integer` or `needs_manual_review` | Exact visible student count where unambiguously countable (`15` rows), otherwise `needs_manual_review` (`35` rows). |
| 14 | `number_of_students_showing_target_activity` | `integer` or `needs_manual_review` | Exact count of students visibly performing `activity_class` (`40` rows), otherwise `needs_manual_review` (`10` rows). |
| 15 | `review_status` | `enum` (`approved`, `needs_manual_review`) | Current QA state: `approved` (`39`) or `needs_manual_review` (`11`). Flagged rows are protected from premature approval. |
| 16 | `class_consistency` | `enum` | Automated/visual consistency rating: `Consistent` (`39`), `Contradictory / Ambiguous` (`8`), `Weak Evidence` (`2`), or `Not recorded (pre-update label)` (`1`: `attending_001.jpg`). |
| 17 | `detailed_description` | `string` | Full narrative visual description extracted verbatim from the `Detailed Visual Description:` block of the matching `.txt` label file. |
| 18 | `camera_perspective` | `string` | Camera height, distance, and viewing angle extracted verbatim from `Camera Perspective and Angle:` in the `.txt` label file. |
| 19 | `lighting_conditions` | `string` | Lighting source, direction, shadows, and glare notes extracted verbatim from `Lighting Conditions:` in the `.txt` label file. |
| 20 | `annotation_file` | `string` (relative path) | Repository-root relative path to the `.txt` annotation (`labels/<Class>/<image_id>.txt`). Resolves `50/50`. |
| 21 | `manual_review_required` | `boolean` (`true`, `false`) | Explicit lowercase string boolean flag (`false`: `39`, `true`: `11`). Matches `review_status == needs_manual_review`. |
| 22 | `manual_review_reason` | `string` | `None` for the `39` approved rows; for the `11` flagged rows, prefixed with the preliminary audit tag (`[KEEP]`, `[REPLACE]`, or `[HUMAN CONFIRMATION]`) followed by the review reason from [MANUAL_REVIEW.md](../labels/MANUAL_REVIEW.md). |

---

## 3. Comparison with Original `metadata.csv` (`10` Columns)

[Student_Activity_Corpus/metadata.csv](../Student_Activity_Corpus/metadata.csv) contains the original `10` fields:
`image_filename`, `activity_class`, `image_width`, `image_height`, `image_format`, `source`, `session_id`, `review_status`, `number_of_visible_students`, `number_of_students_showing_target_activity`.

Key differences resolved in `student_activity_dataset.csv` (without altering `metadata.csv`):
1. **Added 12 new fields:** `image_id`, `image_path`, `source_type`, `creator`, `license_code`, `class_consistency`, `detailed_description`, `camera_perspective`, `lighting_conditions`, `annotation_file`, `manual_review_required`, `manual_review_reason`.
2. **Preserved flagging guard:** Updated `review_status` on the `11` flagged rows from stale `approved` (in `metadata.csv`) to `needs_manual_review`.
3. **Corrected 4 student-count discrepancies:** Fixed `attending_002.png` (`5,5` → `6,6`), `using_mobile_phone_008.jpg` (`3,3` → `needs_manual_review,3`), `sleeping_005.jpg` (`1,1` → `needs_manual_review,1`), and `sleeping_008.jpg` (`2,1` → `needs_manual_review,1`).
4. **Backfilled MD5-verified URLs & Openverse licenses:** Populated `12` of `13` `public_batch_01` URLs and `4` Openverse license codes (`CC BY-NC`, `CC BY-NC-ND`), leaving `looking_back_003.jpg` honestly marked `(URL unknown)`.
