# Final CSV Validation Report

**Generated Dataset File:** [student_activity_dataset.csv](file:///home/miko/Work/Student_Activity/Student_Activity_Corpus/student_activity_dataset.csv)  
**Validation Date:** December 17, 2026  
**Source Inputs Integrated (Read-Only):** [metadata.csv](file:///home/miko/Work/Student_Activity/Student_Activity_Corpus/metadata.csv), all `50` descriptions in [labels/](file:///home/miko/Work/Student_Activity/labels), [MANUAL_REVIEW.md](file:///home/miko/Work/Student_Activity/labels/MANUAL_REVIEW.md), [MANUAL_REVIEW_RESULTS.md](file:///home/miko/Work/Student_Activity/audit/MANUAL_REVIEW_RESULTS.md), [METADATA_AUDIT_REPORT.md](file:///home/miko/Work/Student_Activity/audit/METADATA_AUDIT_REPORT.md), and [METADATA_COMPLETENESS_REPORT.md](file:///home/miko/Work/Student_Activity/audit/METADATA_COMPLETENESS_REPORT.md).

> [!NOTE]
> All existing workspace files—including all `50` images, all `50` `.txt` labels, original class assignments, and [metadata.csv](file:///home/miko/Work/Student_Activity/Student_Activity_Corpus/metadata.csv)—were preserved untouched. None of the `11` flagged images were modified, deleted, or marked `approved`.

---

## 1. CSV Schema (`22` Columns)

1. `image_id`
2. `image_filename`
3. `image_path`
4. `activity_class`
5. `image_width`
6. `image_height`
7. `image_format`
8. `source_type`
9. `source`
10. `creator`
11. `license_code`
12. `session_id`
13. `number_of_visible_students`
14. `number_of_students_showing_target_activity`
15. `review_status`
16. `class_consistency`
17. `detailed_description`
18. `camera_perspective`
19. `lighting_conditions`
20. `annotation_file`
21. `manual_review_required`
22. `manual_review_reason`

---

## 2. Structural & Integrity Validation Results

All programmatic checks run via Python `csv.DictReader`, filesystem path resolution, and `magick identify` header inspection passed:

| Validation Check | Result | Verified Outcome |
|---|---|---|
| Physical & parsed row count | **PASS** | `51` lines (`1` header + `50` data rows), RFC 4180 minimal quoting/escaping cleanly parsed. |
| Exact column count & order | **PASS** | All `50` records expose all `22` required columns in exact order (`0` empty cells). |
| Unique `image_filename` & `image_id` | **PASS** | `50` unique filenames and `50` unique `image_id` values (`0` duplicates). |
| Disk image resolution (`image_path`) | **PASS** | `50 / 50` relative image paths resolve on disk and match actual `image_width`, `image_height`, and `image_format`. |
| Label file resolution (`annotation_file`) | **PASS** | `50 / 50` relative `.txt` paths under `labels/` resolve on disk. |
| Original class & filename preservation | **PASS** | `50 / 50` match `metadata.csv` and disk directories unchanged. |
| Flagged-image approval guard | **PASS** | All `11` flagged images carry `review_status = needs_manual_review` and `manual_review_required = true` (`0` marked `approved`). |

---

## 3. Class & Field Distributions (`n = 50`)

### Class Balance & Review Status

| `activity_class` | Rows | `approved` | `needs_manual_review` | AI-Generated | Real Photos (Web / Video Frame) |
|---|---:|---:|---:|---:|---:|
| `Attending` | 10 | 8 | 2 (`attending_008.jpg`, `010.jpg`) | 7 | 3 |
| `Looking_Back` | 10 | 6 | 4 (`looking_back_002.jpg`–`005.jpg`) | 9 | 1 |
| `Side_Talking` | 10 | 6 | 4 (`side_talking_003.jpg`, `006.jpg`, `009.jpg`, `010.jpg`) | 4 | 6 |
| `Using_Mobile_Phone` | 10 | 10 | 0 | 2 | 8 |
| `Sleeping` | 10 | 9 | 1 (`sleeping_004.jpg`) | 3 | 7 |
| **Total** | **50** | **39** | **11** | **25** | **25** |

### Breakdown of Provenance, Consistency, and Review Recommendations
- **`source_type`:** `AI-generated photograph` (`25`), `Real photograph (Public web)` (`24`), `Real photograph (User classroom video frame)` (`1`: `side_talking_005.jpg`).
- **`class_consistency`:** `Consistent` (`39`), `Contradictory / Ambiguous` (`8`), `Weak Evidence` (`2`), `Not recorded (pre-update label)` (`1`: `attending_001.jpg`, which was labeled before the consistency field was introduced and visually verified in test approval).
- **`manual_review_reason` tags across the `11` flagged images:** `6` marked `[REPLACE]`, `3` marked `[HUMAN CONFIRMATION]`, `2` marked `[KEEP]` (reflecting [MANUAL_REVIEW_RESULTS.md](file:///home/miko/Work/Student_Activity/audit/MANUAL_REVIEW_RESULTS.md)).

---

## 4. Explicitly Identified Incomplete Fields & Uncertainty

No creator names, URLs, license codes, or student counts were fabricated. All uncertain or unverified entries remain explicitly marked:

1. **Missing Legal Creator Attribution (`creator == unknown`: `25` rows):**
   - Covers all `24` public web photos (`Attending/008–010`, `Looking_Back/003`, `Side_Talking/003, 004, 006, 007, 009`, `Using_Mobile_Phone/002–009`, `Sleeping/004–010`) and `1` user classroom video frame (`Side_Talking/005`). *(Note: Openverse Flickr URLs for `sleeping_004`–`007` contain user ID handles such as `52436778@N00`, which were not promoted to legal creator names.)*
   - The `25` synthetic images accurately record their AI generator (`Nano Banana (AI generator)`: `22`, `Gemini (AI generator)`: `3`).
2. **Unverified Public License Codes (`license_code == unknown`: `21` rows):**
   - `4` Openverse Flickr rows retain verified license codes (`sleeping_004.jpg`, `006.jpg`: `CC BY-NC-ND`; `sleeping_005.jpg`, `007.jpg`: `CC BY-NC`), and all `25` AI-generated images record `none (AI-generated)`.
   - The remaining `20` public web images (`Attending/008–010`, `Looking_Back/003`, `Side_Talking/003, 004, 006, 007, 009`, `Using_Mobile_Phone/002–009`, `Sleeping/008–010`) and `1` user video frame (`Side_Talking/005`) are marked `unknown` pending host-page verification.
3. **Untraced Source URL (`URL unknown`: `1` row):**
   - `Looking_Back/looking_back_003.jpg` retains `"Public CC/educational web & Wikimedia/Openverse (URL unknown)"` because no MD5-matched download record exists in local scratch logs (the other `12` `public_batch_01` rows were backfilled cleanly from MD5-verified URLs documented in [METADATA_COMPLETENESS_REPORT.md](file:///home/miko/Work/Student_Activity/audit/METADATA_COMPLETENESS_REPORT.md)).
4. **Uncertain Student Counts Preserved (`needs_manual_review`):**
   - `number_of_visible_students == needs_manual_review`: **`35` rows** (including `using_mobile_phone_008.jpg`, `sleeping_005.jpg`, and `sleeping_008.jpg`, updated per [METADATA_AUDIT_REPORT.md](file:///home/miko/Work/Student_Activity/audit/METADATA_AUDIT_REPORT.md) where partial cropping or occlusion prevented exact certainty; `attending_002.png` was updated to verified `6, 6`).
   - `number_of_students_showing_target_activity == needs_manual_review`: **`10` rows**.
