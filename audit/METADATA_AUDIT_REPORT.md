# Metadata Audit Report (`Student_Activity_Corpus/metadata.csv`)

**Target File:** [metadata.csv](file:///home/miko/Work/Student_Activity/Student_Activity_Corpus/metadata.csv) (`50` records + header = `51` lines)  
**Authoritative Specification:** `Classroom_Student_Activity_Monitoring_Assignment ES.pdf` (Pages 3–5) & [LABELING_GUIDE.md](file:///home/miko/Work/Student_Activity/labels/LABELING_GUIDE.md)  
**Audit Status:** **Read-only verification completed.** Zero changes were made to images, class folders, `.txt` labels, or `metadata.csv`. All `11` flagged images and original class assignments remain unchanged.

---

## 1. Required Assignment Metadata Fields vs. Existing Schema

### Authoritative Requirements (`Assignment PDF`, Pages 3–4)
Page 3 (*Question 3: Image annotation*) and Page 4 (*Suggested metadata fields*) define **10 required/suggested metadata fields** for a whole-image classification corpus:

| # | Field Name | Assignment Authority | Present in `metadata.csv`? | Status |
|---|---|---|---|---|
| 1 | `image_filename` | Page 3 & Page 4 (`filename`) | Yes | **Present (`50/50`)** |
| 2 | `activity_class` | Page 3 & Page 4 | Yes | **Present (`50/50`)** |
| 3 | `image_width` | Page 3 & Page 4 | Yes | **Present (`50/50`)** |
| 4 | `image_height` | Page 3 & Page 4 | Yes | **Present (`50/50`)** |
| 5 | `image_format` | Page 3 & Page 4 | Yes | **Present (`50/50`)** |
| 6 | `source` | Page 3 & Page 4 | Yes | **Present, but partially incomplete (see Section 4)** |
| 7 | `session_id` | Page 3 & Page 4 | Yes | **Present (`50/50`), one misleading batch label (`staged_batch_01`)** |
| 8 | `review_status` | Page 4 | Yes | **Present, but stale (`approved` on all `50` rows despite `11` flagged images)** |
| 9 | `number_of_visible_students` | Page 3 (`Question 3`) | Yes | **Present, 4 count discrepancies vs. `labels/` found** |
| 10 | `number_of_students_showing_target_activity` | Page 3 (`Question 3`) | Yes | **Present, 1 count discrepancy (`attending_002.png`) found** |

*(Page 3 also notes conditional bounding-box fields `(x, y, width, height)` + student identifier + coordinate convention **only if** the intended model locates each student in group images; intentionally omitted for whole-image documentation.)*

---

## 2. Record-to-Image, Dimension, Format, and Class Verification

Automated verification across all `50` records in [metadata.csv](file:///home/miko/Work/Student_Activity/Student_Activity_Corpus/metadata.csv), all `50` files on disk, and `magick identify` image headers confirmed:

| Check | Result | Notes |
|---|---|---|
| 1-to-1 image-to-metadata mapping | **PASS (`50 / 50`)** | Every image has exactly 1 record; `0` missing files, `0` extra disk files. |
| Duplicate rows or duplicate filenames | **PASS (`0`)** | `0` duplicate `(activity_class, image_filename)` rows; `0` duplicate MD5 image hashes. |
| Folder vs. `activity_class` match | **PASS (`50 / 50`)** | Every row's `activity_class` matches its parent folder name. |
| Class distribution balance | **PASS (`10 / class`)** | `Attending: 10`, `Looking_Back: 10`, `Side_Talking: 10`, `Using_Mobile_Phone: 10`, `Sleeping: 10`. |
| Pixel dimensions (`image_width`, `image_height`) | **PASS (`50 / 50`)** | `0` width/height mismatches against actual image headers. |
| Image formats (`image_format`) | **PASS (`50 / 50`)** | `48` `JPG` + `2` `PNG` (`attending_002.png`, `side_talking_004.png`). Note: `attending_003.jpeg` & `attending_005.jpeg` use `.jpeg` extensions and valid `JPEG` file headers, standardized as `JPG`. |

---

## 3. Consistency Check Against `labels/` & `MANUAL_REVIEW_RESULTS.md`

### A. `review_status` Staleness (`11` Flagged Rows)
- Currently, **all `50` rows** in `metadata.csv` record `review_status = approved`.
- However, visual labeling ([MANUAL_REVIEW.md](file:///home/miko/Work/Student_Activity/labels/MANUAL_REVIEW.md)) flagged **`11` images**, and manual inspection ([MANUAL_REVIEW_RESULTS.md](file:///home/miko/Work/Student_Activity/audit/MANUAL_REVIEW_RESULTS.md)) recommended **`REPLACE` (`6`)** or **`HUMAN CONFIRMATION` (`3`)** on **`9` images** (`attending_010.jpg`, `looking_back_002.jpg`, `003.jpg`, `004.jpg`, `005.jpg`, `side_talking_003.jpg`, `006.jpg`, `009.jpg`, `sleeping_004.jpg`), while recommending `KEEP` on `attending_008.jpg` and `side_talking_010.jpg`.
- **Inconsistency:** Leaving `approved` in `metadata.csv` for unconfirmed/rejected candidates contradicts Page 4 (`checked` or `needs_review`).

### B. Student-Count Annotation Discrepancies (`metadata.csv` vs. Visual Verification)
Directly comparing existing numeric counts in `metadata.csv` against `labels/<Class>/*.txt` and direct visual inspection uncovered **4 concrete count discrepancies** (plus `6` scenes conservatively left as `needs_manual_review` where `labels/` identified exact countable totals):

| Image | Current `metadata.csv` (`visible`, `target_activity`) | Observed in `labels/*.txt` & Visual Check | Issue Found |
|---|---|---|---|
| `Attending/attending_002.png` | `5`, `5` | **`6` seated students clearly visible** (plus 1 partial standing speaker) | **Undercount (`5` vs. `6`):** 2 foreground + 4 second-row seated students are all clearly attending. Proposed fix: `(6, 6)`. |
| `Using_Mobile_Phone/using_mobile_phone_008.jpg` | `3`, `3` | **`4` visible (`3` upper-body students on devices + `1` cropped student's lower leg/shoe at bottom-right)** | **Partial-body student omitted:** Bottom-right leg/shoe next to 4th white laptop is visible under desk. Proposed fix: `(4, 3)` or `(needs_manual_review, 3)`. |
| `Sleeping/sleeping_005.jpg` | `1`, `1` | **`Uncertain` (`1` primary student + `sandal-clad foot` and dark shoulder of occluded peer behind him)** | **Overconfident `1` count:** Occluded 2nd person visible on raised step behind primary student. Proposed fix: `(needs_manual_review, 1)`. |
| `Sleeping/sleeping_008.jpg` | `2`, `1` | **`2–3` (`1` primary + `1` midground + `1` cropped white-shirt torso at bottom-right edge)** | **Border-cropped 3rd student omitted:** Seated torso in white shirt at right edge. Proposed fix: `(needs_manual_review, 1)`. |

Additionally, **`6` images** marked `needs_manual_review` for `number_of_visible_students` in `metadata.csv` had exact countable student totals in `labels/*.txt` (`attending_003.jpeg`=`17`, `attending_004.jpg`=`9`, `attending_005.jpeg`=`12`, `attending_007.jpg`=`19`, `side_talking_005.jpg`=`11`, `sleeping_001.jpg`=`8`), while crowded/occluded scenes (`attending_006`, `008`, `looking_back_001`, `006`, `008`, `010`, `side_talking_001`, `007`, `008`, `010`, etc.) properly remain `needs_manual_review`.

### C. Class Assignments & Source Naming Inconsistency
- **Class labels preserved:** All `50` rows preserve their exact original `activity_class`. No relabeling was performed even on the `11` flagged images.
- **`session_id` naming inaccuracy:** `14` rows use `session_id = staged_batch_01`, yet their `source` is `AI-generated classroom dataset (Nano Banana)`. Calling an AI-generated batch `staged_batch_01` can mislead readers into assuming live staged photography; clearer documentation (e.g., `ai_generated_batch_01`) avoids confusion.

---

## 4. Source & Licensing Audit Summary

- **AI-generated (`25` images = `50%`):** `22` Nano Banana (`staged_batch_01`, `ai_replacement_batch_02`) + `3` Gemini (`user_curated_batch_03`). Clearly distinguished from real photographs.
- **Public CC web (`24` images = `48%`):**
  - `11` (`public_batch_02`) list exact image file URLs in `source`, retrieved via Bing CC filter (`filterui:license-L2_L3_L4_L5_L6_L7`), **missing creator names and specific verified license codes** (`CC BY`, `CC BY-SA`, `NC`, etc.).
  - `13` (`public_batch_01`) store only the generic label `"Public CC/educational web & Wikimedia/Openverse"`. Local scratch download logs hold **MD5-verified source URLs for `12` of `13`** (including explicit Openverse license codes `by-nc-nd`/`by-nc` on `sleeping_004`–`007`), leaving **`1` (`Looking_Back/looking_back_003.jpg`) completely untraced locally**.
- **User-provided classroom video frame (`1` image = `2%`):** `Side_Talking/side_talking_005.jpg` (`owais-class-1_mp4-0014_jpg.rf.1ZMQfdaibzMofM1O7xn5.jpg`) records the filename truthfully, but lacks original video dataset URL, author, license, and consent documentation.

*(See [METADATA_COMPLETENESS_REPORT.md](file:///home/miko/Work/Student_Activity/audit/METADATA_COMPLETENESS_REPORT.md) for the complete row-level provenance and gap breakdown.)*

---

## 5. Proposed Changes to `metadata.csv` (Awaiting Approval)

**Do NOT modify `metadata.csv` until approved.** Proposed updates:
1. Update `review_status` from `approved` to `needs_review` on the `9` unconfirmed/recommended-for-replacement rows (`attending_010.jpg`, `looking_back_002`–`005.jpg`, `side_talking_003.jpg`, `006.jpg`, `009.jpg`, `sleeping_004.jpg`) — or all `11` flagged rows — while setting verified rows to `checked` or keeping `approved`.
2. Correct the `4` observed student-count discrepancies (`attending_002.png` → `6, 6`; `using_mobile_phone_008.jpg` → `4, 3` or `needs_manual_review, 3`; `sleeping_005.jpg` → `needs_manual_review, 1`; `sleeping_008.jpg` → `needs_manual_review, 1`).
3. Backfill the `12` MD5-verified `public_batch_01` URLs and the `4` verified Openverse license codes (`by-nc`, `by-nc-nd`) into `source` (plus add optional `license_code` / `attribution` columns if desired).
4. Clarify `staged_batch_01` provenance notes in final documentation (and verify or replace `looking_back_003.jpg` and `side_talking_005.jpg` provenance).
