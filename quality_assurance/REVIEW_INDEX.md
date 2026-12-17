# Human Visual Review Index (Phase 2 — Step 1)

**Queue Scope:** `11` flagged images (`review_status == needs_manual_review` out of `50` total images)  
**Overview Contact Sheet:** [flagged_images_contact_sheet.png](contact_sheets/flagged_images_contact_sheet.png)  
**Review Protocol & Tracker:** [HUMAN_REVIEW_PROTOCOL.md](HUMAN_REVIEW_PROTOCOL.md) · [REVIEW_TRACKER.csv](REVIEW_TRACKER.csv) · [REVIEW_DECISIONS.md](REVIEW_DECISIONS.md)

> [!IMPORTANT]
> **Preparation Only — No Decisions Recorded:** All `11` flagged images remain `needs_manual_review` in [Student_Activity_Corpus/student_activity_dataset.csv](../Student_Activity_Corpus/student_activity_dataset.csv) and unreviewed (`final_decision` blank) in [REVIEW_TRACKER.csv](REVIEW_TRACKER.csv). Original corpus images, `.txt` annotations, `metadata.csv`, and `student_activity_dataset.csv` remain completely unmodified.

---

## 1. Visual Contact Sheet

![Flagged Images Contact Sheet](contact_sheets/flagged_images_contact_sheet.png)

- **File:** [quality_assurance/contact_sheets/flagged_images_contact_sheet.png](contact_sheets/flagged_images_contact_sheet.png)
- **Layout:** `3×4` grid (`11` flagged image tiles + `1` review summary card), original aspect ratios preserved, labeled with `image_filename`, `activity_class`, `class_consistency`, resolution/source type, and the verbatim original manual-review reason from [labels/MANUAL_REVIEW.md](../labels/MANUAL_REVIEW.md).

---

## 2. Index of the 11 Individual Review Packages

Each directory under `quality_assurance/individual_reviews/<image_id>/` contains:
- `REVIEW_PACKAGE.md`: Integrated visual review sheet linking directly to the canonical source files, displaying all metadata fields, original review reason, full annotation text, and the 6-point assessment checklist.
- `<image_filename>`: Byte-identical copy of the original photograph (canonical source preserved in `Student_Activity_Corpus/`).
- `<image_id>.txt`: Byte-identical copy of the original `.txt` annotation (canonical source preserved in `labels/`).
- `metadata.json`: Machine-readable package metadata with SHA-256 verification checksums.

| # | `image_id` | `activity_class` | `class_consistency` | Review Package | Canonical Image | Canonical Annotation | Original Review Reason Summary (`MANUAL_REVIEW.md`) |
|---:|---|---|---|---|---|---|---|
| 1 | `attending_008` | `Attending` | `Consistent` | [REVIEW_PACKAGE.md](individual_reviews/attending_008/REVIEW_PACKAGE.md) ([json](individual_reviews/attending_008/metadata.json)) | [attending_008.jpg](../Student_Activity_Corpus/Attending/attending_008.jpg) | [attending_008.txt](../labels/Attending/attending_008.txt) | Bottom-left foreground illuminated phone + untouched desk phone, occluded lower-left student head, rear-view foreground cropping. |
| 2 | `attending_010` | `Attending` | `Contradictory / Ambiguous` | [REVIEW_PACKAGE.md](individual_reviews/attending_010/REVIEW_PACKAGE.md) ([json](individual_reviews/attending_010/metadata.json)) | [attending_010.jpg](../Student_Activity_Corpus/Attending/attending_010.jpg) | [attending_010.txt](../labels/Attending/attending_010.txt) | Office conference-room meeting cues (speakerphone, mesh chairs, adults) + rear-view face/gaze occlusion on 2 of 3 seated people. |
| 3 | `looking_back_002` | `Looking_Back` | `Contradictory / Ambiguous` | [REVIEW_PACKAGE.md](individual_reviews/looking_back_002/REVIEW_PACKAGE.md) ([json](individual_reviews/looking_back_002/metadata.json)) | [looking_back_002.jpg](../Student_Activity_Corpus/Looking_Back/looking_back_002.jpg) | [looking_back_002.txt](../labels/Looking_Back/looking_back_002.txt) | Lateral front-3/4 gaze toward left frame edge, conflicting row orientations, 4 Attending background peers, missing right hand anomaly. |
| 4 | `looking_back_003` | `Looking_Back` | `Contradictory / Ambiguous` | [REVIEW_PACKAGE.md](individual_reviews/looking_back_003/REVIEW_PACKAGE.md) ([json](individual_reviews/looking_back_003/metadata.json)) | [looking_back_003.jpg](../Student_Activity_Corpus/Looking_Back/looking_back_003.jpg) | [looking_back_003.txt](../labels/Looking_Back/looking_back_003.txt) | Mixed dominant activities: single midground `Looking_Back` boy vs. prominent foreground raised hand (`Attending`), 6 Attending peers, 2 sideways-looking peers, occlusion/cropping. *(Also `URL unknown`.)* |
| 5 | `looking_back_004` | `Looking_Back` | `Contradictory / Ambiguous` | [REVIEW_PACKAGE.md](individual_reviews/looking_back_004/REVIEW_PACKAGE.md) ([json](individual_reviews/looking_back_004/metadata.json)) | [looking_back_004.jpg](../Student_Activity_Corpus/Looking_Back/looking_back_004.jpg) | [looking_back_004.txt](../labels/Looking_Back/looking_back_004.txt) | No consistent front/back axis, lateral/forward-right gaze, impossible chair posture anomaly, competing `Side_Talking` pair & `Attending` peers. |
| 6 | `looking_back_005` | `Looking_Back` | `Contradictory / Ambiguous` | [REVIEW_PACKAGE.md](individual_reviews/looking_back_005/REVIEW_PACKAGE.md) ([json](individual_reviews/looking_back_005/metadata.json)) | [looking_back_005.jpg](../Student_Activity_Corpus/Looking_Back/looking_back_005.jpg) | [looking_back_005.txt](../labels/Looking_Back/looking_back_005.txt) | Head turns ~75–90° sideways toward aisle/camera with eyes pointing side-front right rather than backward toward rear rows; surrounding peers `Attending`. |
| 7 | `side_talking_003` | `Side_Talking` | `Contradictory / Ambiguous` | [REVIEW_PACKAGE.md](individual_reviews/side_talking_003/REVIEW_PACKAGE.md) ([json](individual_reviews/side_talking_003/metadata.json)) | [side_talking_003.jpg](../Student_Activity_Corpus/Side_Talking/side_talking_003.jpg) | [side_talking_003.txt](../labels/Side_Talking/side_talking_003.txt) | Collaborative small-group study table in library/lounge setting without lecture axis; mixed talking/laughing (`3`) vs. downward book/notebook reading (`2`). |
| 8 | `side_talking_006` | `Side_Talking` | `Weak Evidence` | [REVIEW_PACKAGE.md](individual_reviews/side_talking_006/REVIEW_PACKAGE.md) ([json](individual_reviews/side_talking_006/metadata.json)) | [side_talking_006.jpg](../Student_Activity_Corpus/Side_Talking/side_talking_006.jpg) | [side_talking_006.txt](../labels/Side_Talking/side_talking_006.txt) | Indirect speech evidence (turned downward profile + closed-teeth smile) in informal chalkboard study lounge with no active instruction. |
| 9 | `side_talking_009` | `Side_Talking` | `Contradictory / Ambiguous` | [REVIEW_PACKAGE.md](individual_reviews/side_talking_009/REVIEW_PACKAGE.md) ([json](individual_reviews/side_talking_009/metadata.json)) | [side_talking_009.jpg](../Student_Activity_Corpus/Side_Talking/side_talking_009.jpg) | [side_talking_009.txt](../labels/Side_Talking/side_talking_009.txt) | Opposing face-to-face rows with aligned heads/torsos in structured `'Vocabulary'` speaking exercise (`desk tents`); possible adult facilitators and cropped edges. |
| 10 | `side_talking_010` | `Side_Talking` | `Weak Evidence` | [REVIEW_PACKAGE.md](individual_reviews/side_talking_010/REVIEW_PACKAGE.md) ([json](individual_reviews/side_talking_010/metadata.json)) | [side_talking_010.jpg](../Student_Activity_Corpus/Side_Talking/side_talking_010.jpg) | [side_talking_010.txt](../labels/Side_Talking/side_talking_010.txt) | Still-frame speech ambiguity (closed mouth, shared downward gaze at notebook) plus ~50–65 background students `Attending`. |
| 11 | `sleeping_004` | `Sleeping` | `Contradictory / Ambiguous` | [REVIEW_PACKAGE.md](individual_reviews/sleeping_004/REVIEW_PACKAGE.md) ([json](individual_reviews/sleeping_004/metadata.json)) | [sleeping_004.jpg](../Student_Activity_Corpus/Sleeping/sleeping_004.jpg) | [sleeping_004.txt](../labels/Sleeping/sleeping_004.txt) | Clear sleeping posture, but non-classroom home/private desk setting (leaf curtains, camera box, toy, bookshelf, no peers). |

---

## 3. Reviewer Workflow Summary

1. Start by scanning [flagged_images_contact_sheet.png](contact_sheets/flagged_images_contact_sheet.png) for an overview of all `11` cases.
2. Open each image's `REVIEW_PACKAGE.md` (and inspect the full-resolution original photograph alongside its `.txt` file).
3. Assess all six checklist items in [HUMAN_REVIEW_PROTOCOL.md](HUMAN_REVIEW_PROTOCOL.md) and record verified findings (`APPROVED`, `REPLACE`, or `HUMAN CONFIRMATION`) in [REVIEW_TRACKER.csv](REVIEW_TRACKER.csv).
4. Follow [REVIEW_DECISIONS.md](REVIEW_DECISIONS.md) for handling approved, replacement, and policy-confirmation cases without modifying historical baselines.
