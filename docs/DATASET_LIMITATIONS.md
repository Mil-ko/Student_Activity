# Dataset Limitations and Uncertainties

> [!NOTE]
> **Post-v3 & Owner Count Update (`50/50` Approved & Authoritative Integer Counts):** Since this Phase-1 limitation baseline was compiled, all `9` problematic images were replaced (`50/50 approved`, `0` flagged for visual review) and the dataset owner manually reviewed all `50` images and replaced every uncertain student count in [student_activity_dataset.csv](../Student_Activity_Corpus/student_activity_dataset.csv) with exact integer counts (`628` visible students, `193` target-activity students; **`0` remaining uncertain count cells in CSV**). Historical Phase-1 counts are preserved below for audit traceability; remaining active limitations (small sample `n = 50`, `16` unknown-license web images, and `1` `Weak Evidence` record) are summarized in [README.md](../README.md) and [Dataset_Report.pdf](../Student_Activity_Corpus/Dataset_Report.pdf).

This document consolidates every verified limitation, uncertainty, source bias, leakage cluster, and unresolved metadata gap identified across [FINAL_CSV_VALIDATION_REPORT.md](../audit/FINAL_CSV_VALIDATION_REPORT.md), [MANUAL_REVIEW_RESULTS.md](../audit/MANUAL_REVIEW_RESULTS.md), [METADATA_AUDIT_REPORT.md](../audit/METADATA_AUDIT_REPORT.md), [METADATA_COMPLETENESS_REPORT.md](../audit/METADATA_COMPLETENESS_REPORT.md), and [PRE_TRAINING_READINESS.md](../audit/PRE_TRAINING_READINESS.md).

---

## 1. Quantitative Baseline of Known Uncertainties (`n = 50`)

| Limitation Category | Affected Count | Exact Scope / Explanation |
|---|---:|---|
| **Images Flagged for Manual Review** | `11` (`22%`) | `attending_008.jpg`, `attending_010.jpg`, `looking_back_002`–`005.jpg`, `side_talking_003.jpg`, `006.jpg`, `009.jpg`, `010.jpg`, `sleeping_004.jpg`. Preliminary review recommends `6 REPLACE`, `3 HUMAN CONFIRMATION`, `2 KEEP` — awaiting Phase 2 human verification. |
| **Unknown Creator Records** | `25` (`50%`) | All `24` public web photos and `1` user classroom video frame (`side_talking_005.jpg`) have `creator = unknown`. Flickr NSID handles exist in Openverse URLs for `sleeping_004`–`007` but were not promoted to legal creator names. |
| **Unknown License Records** | `21` (`42%`) | `20` public web images (`public_batch_01` excluding Openverse `sleeping_004`–`007`, plus all `11` `public_batch_02` Bing CC search images) and `1` user video frame (`side_talking_005.jpg`) have `license_code = unknown` pending host-page verification. |
| **Untraced Public Image URL** | `1` (`2%`) | `Looking_Back/looking_back_003.jpg` (`public_batch_01`) has no MD5-matched download record in local logs and remains recorded as `(URL unknown)`. |
| **Uncertain Visible-Student Counts** | `35` (`70%`) | Marked `needs_manual_review` in `number_of_visible_students` due to dense tiered seating, background occlusion, or edge-cropped figures. |
| **Uncertain Target-Activity Counts** | `10` (`20%`) | Marked `needs_manual_review` in `number_of_students_showing_target_activity` where background/occluded students prevent exact verification. |
| **Pre-Update Class-Consistency Record** | `1` (`2%`) | `Attending/attending_001.jpg` has `class_consistency = "Not recorded (pre-update label)"` because `labels/Attending/attending_001.txt` was generated prior to adding the `Class-Consistency Assessment:` field to the labeling script (visually verified `approved`). |

---

## 2. Source & Domain Biases (Shortcut Learning Risks)

### A. Strong Class-to-Source Correlation
While the overall corpus is balanced (`25` AI / `25` Real), **individual classes are heavily skewed**:
- **`Looking_Back`:** **90% AI-generated** (`9/10` Nano Banana; only `looking_back_003.jpg` is real, and it is flagged `[HUMAN CONFIRMATION]`).
- **`Attending`:** **70% AI-generated** (`7/10` Nano Banana; `3/10` public web, of which `attending_010.jpg` is flagged `[REPLACE]`).
- **`Using_Mobile_Phone`:** **80% Real/Public** (`8/10` public web; `2/10` Nano Banana).
- **`Sleeping`:** **70% Real/Public** (`7/10` public web; `3/10` Nano Banana).
- **`Side_Talking`:** **60% Real / 40% AI** (`5` public web, `1` user video frame, `1` Nano Banana, `3` Gemini).

**Risk:** A classifier trained naively can exploit rendering texture, color profiles, JPEG compression, or image dimensions (e.g., `19` synthetic images are `1152×864`, `4` are `2720×1530`) as shortcuts instead of learning behavioral posture.

### B. Target Deployment Domain Gap (Mobile Camera)
Only `1` image (`Side_Talking/side_talking_005.jpg`) comes from an actual classroom camera/video frame. Performance measured solely on this mixed AI/web set cannot validate real-world mobile-phone classroom deployment without an unseen mobile-camera evaluation set.

### C. `session_id` Naming Ambiguity
In both CSVs, `14` AI-generated (`Nano Banana`) images retain `session_id = staged_batch_01`. Readers must note that `staged_batch_01` denotes **synthetic AI scenes**, not live staged classroom photography.

---

## 3. Small Sample Size & Scene Leakage Constraints

1. **Statistical Sample Size (`n = 50`, `10` per class):**
   - Suitable **only** for pipeline verification, frozen/lightly fine-tuned transfer learning, and grouped 5-fold cross-validation (`8` train / `2` val per class per fold).
   - A single static `10`-image test split (`2` per class) gives `±10%` overall accuracy and `±50%` per-class recall swings per single misclassified image.
2. **Same-Scene & Shared-Style Leakage Clusters (`PRE_TRAINING_READINESS.md`):**
   - **Direct Same-Scene Pair:** `Attending/attending_003.jpeg` and `Attending/attending_005.jpeg` depict the **same synthetic classroom, whiteboard, instructor, and students from opposite corners** — they must **never** be separated across train and val/test splits.
   - **Shared Synthetic Clusters:** `Attending/attending_001.jpg` & `attending_007.jpg`; `Using_Mobile_Phone/using_mobile_phone_001.jpg` & `010.jpg`; `Side_Talking/side_talking_001.jpg`, `Sleeping/sleeping_002.jpg`, `Looking_Back/looking_back_006.jpg`, & `008.jpg`; `Looking_Back/looking_back_005.jpg` & `009.jpg`.
   - **Shared Web Publisher:** `Attending/attending_009.jpg` & `010.jpg` (both `opentextbc.ca`, distinct scenes).

---

## 4. Original `metadata.csv` Legacy Issues (Preserved Read-Only)

Because [Student_Activity_Corpus/metadata.csv](../Student_Activity_Corpus/metadata.csv) is preserved untouched as the original baseline deliverable, researchers should know it exhibits:
- Stale `review_status = approved` on all `50` rows (ignoring the `11` flagged images).
- `4` student-count errors corrected in `student_activity_dataset.csv` (`attending_002.png`, `using_mobile_phone_008.jpg`, `sleeping_005.jpg`, `sleeping_008.jpg`).
- Generic source labels on `13` `public_batch_01` rows (missing the `12` URLs backfilled in `student_activity_dataset.csv`).

Always use [student_activity_dataset.csv](../Student_Activity_Corpus/student_activity_dataset.csv) for dataset loading and QA tracking.

---

## 5. Privacy & Ethical Redistribution Limits

- Several real public images contain clearly recognizable faces (potentially including minors or unconsented classroom subjects), and `side_talking_005.jpg` lacks verified participant consent records.
- Do **not** publish identifiable classroom faces externally or distribute derivative datasets beyond coursework/academic review without explicit host-page license confirmation and institutional/participant consent.
- Note that `sleeping_004.jpg` and `sleeping_006.jpg` carry `CC BY-NC-ND` (NoDerivs), which prohibits redistributing cropped or modified image derivatives.
