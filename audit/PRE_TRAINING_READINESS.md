# Pre-Training Readiness Assessment

**Dataset:** `Student_Activity_Corpus/` (`50` images total: `10` per class across `5` classes)  
**Reference Metadata:** [metadata.csv](file:///home/miko/Work/Student_Activity/Student_Activity_Corpus/metadata.csv) and [audit_report_v2.csv](file:///home/miko/Work/Student_Activity/audit/audit_report_v2.csv)  
**Assessment Date:** December 16, 2026  
**Status:** Read-only pre-training review (no images, labels, metadata, or splits were modified; no training was started).

---

## 1. Executive Summary of Identified Risks

| Risk Area | Severity | Key Finding |
|---|---|---|
| **Source Bias (AI vs. Real)** | **High** | `Looking_Back` (90% AI) and `Attending` (70% AI) are heavily AI-dominated, whereas `Side_Talking` (60% Real), `Using_Mobile_Phone` (80% Public), and `Sleeping` (70% Public) are real-photo dominated. |
| **Sample Size / Statistical Power** | **High** | `50` total images (`10`/class) is only suitable for a frozen-backbone transfer-learning baseline; a single 10–20% test split leaves only `1–2` test images per class (`±10–20%` per-image accuracy swing). |
| **Target Domain Gap (Mobile Camera)** | **High** | Only `1` real classroom video frame (`side_talking_005.jpg`) matches elevated room camera framing; `Looking_Back` still has only `1` real photograph (`looking_back_003.jpg`). |
| **Scene / Style Leakage** | **Medium** | `attending_003.jpeg` and `attending_005.jpeg` depict the same synthetic classroom/instructor/students from opposite corners; several AI scenes share near-identical lecture-hall geometry. |
| **License & Attribution Completeness** | **Medium** | `13` `public_batch_01` rows in `metadata.csv` lack individual source URLs, and `24` public web images + `1` user classroom video frame lack explicit license codes (`CC BY`, `CC BY-SA`, `CC0`, `NC`) and creator/consent records. |
| **Inter-Class Boundary (`Looking_Back` vs. `Side_Talking`)** | **Low–Medium** | Core poses are distinct, though `looking_back_001.jpg`, `looking_back_004.jpg`, and `side_talking_004.png` contain secondary turning/conversational cues, and `side_talking_005.jpg` includes one background student looking down at a phone. |

---

## 2. Source Bias Analysis

### Exact Source Distribution (`metadata.csv`, n = 50)

| Activity Class | Total | AI-Generated (`Nano Banana` / `Gemini`) | Real / Public Photographs | AI Share |
|---|---:|---:|---:|---:|
| `Attending` | 10 | 7 | 3 | **70%** |
| `Looking_Back` | 10 | 9 | 1 | **90%** |
| `Side_Talking` | 10 | 4 | 6 | **40%** |
| `Using_Mobile_Phone` | 10 | 2 | 8 | **20%** |
| `Sleeping` | 10 | 3 | 7 | **30%** |
| **Total** | **50** | **25** | **25** | **50%** |

### Why This Creates Shortcut Learning Risk
- **Strong class-to-source correlation:** A classifier does not need to detect a student turning their head backward or holding a phone if it can simply detect **synthetic rendering texture, uniform warm/cool university lecture lighting, and high-res 1152×864 / 2720×1530 aspect signatures** (`Looking_Back` / `Attending`) versus **real-world JPEG compression, varied aspect ratios, and candid camera color profiles** (`Side_Talking` / `Using_Mobile_Phone` / `Sleeping`).
- **Real-world failure mode:** When deployed on a real mobile phone camera, a model that relies on source shortcuts may systematically over-predict `Side_Talking`, `Using_Mobile_Phone`, or `Sleeping` on real photographs and under-predict `Looking_Back` or `Attending`.
- **Mitigation before/during baseline:**
  1. Do not train a deep network end-to-end from scratch; use a frozen or lightly fine-tuned pretrained backbone (e.g., MobileNetV3-Small/Large or EfficientNet-B0) with strong color/blur/JPEG/crop augmentations to suppress synthetic-vs-real texture cues.
  2. Never report validation accuracy on AI-only `Looking_Back` images as real-world performance; hold out real photos (including `looking_back_003.jpg`) specifically for real-domain evaluation.

---

## 3. Class-Label Consistency (`Looking_Back` vs. `Side_Talking`)

Visual inspection of [Looking_Back_contact_sheet_v2.jpg](file:///home/miko/Work/Student_Activity/audit/contact_sheets_v2/Looking_Back_contact_sheet_v2.jpg) and [Side_Talking_contact_sheet_v2.jpg](file:///home/miko/Work/Student_Activity/audit/contact_sheets_v2/Side_Talking_contact_sheet_v2.jpg) confirms that the primary target behaviors are cleanly separated, with specific multi-person nuances to watch:

- **`Looking_Back` (10 images):** All 10 show a clear backward head or upper-body turn (`~150–180°` or sharp over-shoulder turn) away from the front teaching area (`looking_back_001.jpg`–`010.jpg`).
- **`Side_Talking` (10 images):** All 10 show seated conversational interaction (`side_talking_001.jpg`–`003.jpg`, `004.png`, `005.jpg`–`010.jpg`) with face-to-face orientation or conversational hand gestures rather than passive laptop viewing.
- **Borderline / Multi-Activity Overlap Cases:**
  1. `looking_back_001.jpg`: Front-row student turns backward toward a classmate behind him—physically `Looking_Back`, but socially resembles row-to-row conversation.
  2. `looking_back_004.jpg`: Foreground student is clearly turned `180°` backward gripping her chair, while two background students on the right are visibly `Side_Talking`.
  3. `side_talking_005.jpg`: Foreground center clearly shows two students turned sideways conversing face-to-face in an actual lecture room; one row-2 student on the left looks down at a phone (`Using_Mobile_Phone` secondary background cue).
  4. `side_talking_004.png`: Foreground student turns partially sideways/backward toward two classmates in a row while gesturing.
- **Implication:** For single-label whole-image classification, these are acceptable, but the model's confusion matrix should be watched specifically for `Looking_Back` ↔ `Side_Talking` swaps on `looking_back_001.jpg` and `side_talking_004.png`.

---

## 4. Data Leakage Risks & Scene Overlap Analysis

A pairwise `16×16` grayscale pixel similarity check across all 50 images confirmed **0 exact or near-exact duplicates** (minimum pairwise `MAE = 38.65` on `0–255` scale). However, visual and provenance review identified several **same-scene and same-source clusters** that must be constrained during splitting:

1. **Same Synthetic Scene from Opposite Angles (Direct Scene Leakage):**
   - `Attending/attending_003.jpeg` and `Attending/attending_005.jpeg` show the **same classroom, same whiteboard layout, same instructor in glasses, and matching student outfits** captured from opposite rear corners. **Both must stay in the same split** (prefer `train`).
2. **Same Synthetic Generator Room Style / Lighting Clusters:**
   - `Attending/attending_001.jpg` & `Attending/attending_007.jpg`: Same dim evening projection-screen seminar aesthetic (`MAE = 40.12` with `looking_back_007.jpg`).
   - `Side_Talking/side_talking_001.jpg`, `Sleeping/sleeping_002.jpg`, `Looking_Back/looking_back_006.jpg`, `Looking_Back/looking_back_008.jpg`: Shared tiered wooden lecture-hall geometry with left-side windows (`MAE = 38.65–41.60`).
   - `Using_Mobile_Phone/using_mobile_phone_001.jpg` & `Using_Mobile_Phone/using_mobile_phone_010.jpg`: Very similar classroom window bank, wooden desks, and green/grey sweatshirt male subject.
   - `Looking_Back/looking_back_005.jpg` & `Looking_Back/looking_back_009.jpg`: Similar front-right fluorescent room aesthetic (`MAE = 41.89`).
3. **Same Public Publisher / Domain Clusters:**
   - `Attending/attending_009.jpg` and `Attending/attending_010.jpg` both come from `opentextbc.ca` (`sites/317`), though they depict distinct rooms and scenes.
   - `Using_Mobile_Phone/using_mobile_phone_009.jpg` comes from Flickr rehosted under `s3-us-west-2.amazonaws.com/courses-images`.

---

## 5. Sufficiency for an Initial Baseline Experiment (50 Images)

- **Sufficient for:** A **proof-of-concept / pipeline verification baseline** (testing data loading, preprocessing, frozen-backbone transfer learning, confusion matrix generation, and embedded inference latency/memory benchmarking).
- **Not sufficient for:** Training a model from scratch, hyperparameter sweeping, or claiming reliable real-world generalization.
- **Key statistical limitation:** With `10` images per class, a single train/val/test split (e.g., `7/1/2` or `6/2/2`) leaves only `1–2` validation and `2` test samples per class (`10` test samples total). Each single test image represents **10% overall accuracy** and **50% per-class recall**, making single-split metrics noisy.
- **Assignment alignment note:** While Page 3 of the assignment PDF states a minimum of `50` images (`10` per class), the Page 1 summary table lists `500` images (`100` per class) for RTES—confirming that `50` images is strictly an **initial baseline**, not a full production dataset.

---

## 6. Recommended Splitting Strategy

Given `n = 10` per class and the source/scene dependencies above:

1. **Primary Model Evaluation — Grouped Stratified 5-Fold Cross-Validation (on the 50-image corpus):**
   - Each fold uses `8` images/class (`40` train) and `2` images/class (`10` val), producing out-of-fold predictions across all `50` images instead of relying on a noisy 10-image test slice.
   - **Mandatory group constraints:**
     - Keep `attending_003.jpeg` and `attending_005.jpeg` in the same fold.
     - Keep `using_mobile_phone_001.jpg` and `using_mobile_phone_010.jpg` in the same fold.
     - Keep `attending_001.jpg` and `attending_007.jpg` in the same fold.
2. **Deliverable Split Manifest (Train / Val / Test = 70% / 15% / 15% → `7 / 1 / 2` or `6 / 2 / 2` per class):**
   - If generating the required static `train`/`val`/`test` split for the assignment deliverable (`6/2/2` = `30 train / 10 val / 10 test`, or `7/1/2` = `35 train / 5 val / 10 test`):
     - Place `attending_003.jpeg`, `attending_005.jpeg`, `attending_001.jpg`, `attending_007.jpg` inside **`train`**.
     - Place real public photographs in **`test`** wherever available (e.g., `looking_back_003.jpg` in `test` so `Looking_Back` is tested on an unseen real classroom photo; at least 1–2 real photos in `test` for `Attending`, `Side_Talking`, `Using_Mobile_Phone`, and `Sleeping`).
     - Keep `using_mobile_phone_001.jpg` and `using_mobile_phone_010.jpg` in **`train`**, and assign `using_mobile_phone_002.jpg` / `004.jpg` / `005.jpg` / `007.jpg` across `val`/`test`.

---

## 7. Real-World Evaluation Strategy (Mobile Phone Camera Target)

Because the final application will run on a **mobile phone camera** in real classrooms, **do not evaluate final real-world performance solely on this 50-image mixed web/AI set**:

1. **Collect a Dedicated Real Mobile-Phone Test Set (Recommended: `50–75` images, `10–15` per class):**
   - Capture staged classroom scenes with consenting volunteers using the **actual target mobile phone camera** (never used in training!).
   - Vary: distance (`1.5m`, `3m`, `5m+`), elevation (front podium, side aisle, rear corner), lighting (daylight windows, overhead fluorescent, dim projector), seating positions, and partial occlusion by desks/classmates.
   - Include at least `10` real mobile-phone `Looking_Back` photos to eliminate the current `90%` AI bias during final testing.
2. **Protocol:**
   - Train/cross-validate the baseline model on the `50`-image corpus (with domain-robust augmentations: random brightness/contrast, color jitter, JPEG compression simulation, mild Gaussian blur).
   - Measure **cross-domain generalization** directly on the unseen mobile-phone test set, reporting per-class precision/recall and the `Looking_Back` vs. `Side_Talking` confusion matrix.
   - Benchmark inference speed and RAM at the target embedded resolution (`224×224` vs `320×320`) on the target device/runtime.

---

## 8. Licensing & Attribution Check

| Source Group | Count | Current Documentation in `metadata.csv` | Compatibility & Action Needed |
|---|---:|---|---|
| **AI-generated (`Nano Banana` / `Gemini`)** | 25 | Accurately labeled `AI-generated classroom dataset (Nano Banana)` or `(Gemini)` | Clear provenance for academic prototype; disclose clearly in final report. |
| **User classroom video frame (`user_curated_batch_03`)** | 1 | `User-provided classroom video frame (owais-class-1_mp4-0014_jpg.rf.1ZMQfdaibzMofM1O7xn5.jpg)` | Verify dataset/consent provenance before public release. |
| **Public Batch 02 (`public_batch_02`)** | 11 | Exact image URLs recorded; retrieved via Bing CC filter | **Gap:** Bing CC filter is search-indexed only; specific license type (`CC BY`, `CC BY-SA`, `CC0`, `NC`) and author attribution must be verified at each source URL before public release. |
| **Public Batch 01 (`public_batch_01`)** | 13 | Generic string `"Public CC/educational web & Wikimedia/Openverse"` | **Gap:** Individual source URLs, licenses (`by`, `by-nc-sa`, `cc-by-sa`, etc.), and creators must be backfilled from session logs/landing pages into `metadata.csv`. |

**Privacy & Consent Note:** Several public classroom photographs (`looking_back_003.jpg`, `side_talking_004.png`, `side_talking_005.jpg`, `side_talking_007.jpg`, `using_mobile_phone_007.jpg`, `008.jpg`, `009.jpg`, `sleeping_007.jpg`, `008.jpg`, `010.jpg`) show identifiable student/minor faces. Per Page 5 of the assignment PDF, restrict dataset access to course evaluation, do not publish identifiable faces in public slides/papers, and verify institutional rules before sharing externally.

---

## 9. Final Recommendation

**Verdict: CONDITIONAL GO — Ready for Grouped Baseline Splitting & Transfer-Learning Prototype Only.**

1. **Proceed with:** Creating a grouped stratified `train`/`val`/`test` split manifest (keeping `attending_003.jpeg` + `attending_005.jpeg` and `attending_001.jpg` + `attending_007.jpg` together in `train`, and placing `looking_back_003.jpg` in `test`) and training a **frozen-backbone transfer-learning baseline** evaluated via **5-fold grouped cross-validation**.
2. **Required before claiming real-world mobile-camera readiness:** Capture an **unseen mobile-phone classroom test set** (`10–15` images/class, especially real `Looking_Back` scenes) to verify that the model is not relying on AI-vs-real source shortcuts.
3. **Required before submission/redistribution:** Backfill exact per-image URLs, license codes, and attributions/consent records for the `25` real/public images in `metadata.csv`.

*Awaiting your approval before creating the split manifest or starting baseline model training.*
