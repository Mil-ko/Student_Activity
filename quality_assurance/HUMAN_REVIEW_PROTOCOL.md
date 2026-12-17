# Human Review Protocol (Phase 2 — Dataset Quality Assurance)

**Scope:** The **`11` flagged images** (`review_status == needs_manual_review` in [student_activity_dataset.csv](../Student_Activity_Corpus/student_activity_dataset.csv) and [MANUAL_REVIEW.md](../labels/MANUAL_REVIEW.md))  
**Status:** Ready for human visual review. No flagged image has been approved, reclassified, or replaced yet.

---

## 1. Purpose & Non-Automation Rule

Automated vision labeling ([scripts/auto_label_workflow.py](../scripts/auto_label_workflow.py)) and preliminary audit inspection ([audit/MANUAL_REVIEW_RESULTS.md](../audit/MANUAL_REVIEW_RESULTS.md)) identified **`11`** images with class ambiguity, multi-class interference, weak visual evidence, non-classroom backgrounds, or synthetic anatomical/spatial anomalies.

**Mandatory Rule:** Final quality-assurance outcomes (`APPROVED`, `REPLACE`, or `HUMAN CONFIRMATION`) **must only** be decided after direct human visual inspection of the original full-resolution image alongside its `.txt` annotation file. Do not rubber-stamp preliminary recommendations without viewing the pixels.

---

## 2. Materials Needed by the Reviewer

For each image row in [REVIEW_TRACKER.csv](REVIEW_TRACKER.csv), open:
1. **Original Image:** `Student_Activity_Corpus/<activity_class>/<image_filename>` (use full resolution, not only contact-sheet thumbnails).
2. **Matching Annotation File:** `labels/<activity_class>/<image_id>.txt`.
3. **Consolidated CSV Record:** The corresponding row in [Student_Activity_Corpus/student_activity_dataset.csv](../Student_Activity_Corpus/student_activity_dataset.csv).
4. **Reference Context (Read-Only):**
   - [labels/MANUAL_REVIEW.md](../labels/MANUAL_REVIEW.md) (flagging reasons).
   - [audit/MANUAL_REVIEW_RESULTS.md](../audit/MANUAL_REVIEW_RESULTS.md) (preliminary visual findings).
   - [docs/CLASS_DEFINITIONS.md](../docs/CLASS_DEFINITIONS.md) (authoritative class rules).

---

## 3. Six-Point Per-Image Inspection Checklist

For **every** one of the `11` flagged images, the human reviewer must independently inspect and assess all six items below:

1. **Assigned Activity Class Visual Correctness:**
   - Does the photograph visually depict the assigned `activity_class` (`Attending`, `Looking_Back`, `Side_Talking`, `Using_Mobile_Phone`, or `Sleeping`) as its primary, unambiguous classroom behavior per [CLASS_DEFINITIONS.md](../docs/CLASS_DEFINITIONS.md)?
   - Is the setting genuinely academic/classroom-compatible (or does it introduce a non-classroom domain shortcut such as a corporate office or home bedroom)?
   - Are there synthetic rendering/anatomical defects (missing limbs, impossible furniture, broken classroom geometry) that distort behavioral cues?
2. **Visible Student Count Reliability:**
   - Can every visible student in the image be counted reliably as an exact integer?
   - If not (due to crowding, rear-tier occlusion, heavy edge cropping, or ambiguous student vs. instructor/staff identity), verify that `number_of_visible_students` remains `needs_manual_review` rather than a guessed integer.
3. **Target-Activity Student Count Accuracy:**
   - Is the recorded `number_of_students_showing_target_activity` accurate based on direct inspection, or should it be corrected / marked `needs_manual_review`?
4. **Detailed Description Accuracy:**
   - Read `detailed_description` in the CSV and `Detailed Visual Description:` in the `.txt` annotation file.
   - Does the text accurately describe the student positions, postures, gaze directions, hand/object interactions, and surrounding classroom context without hallucinated or missed critical details?
5. **Camera Perspective and Lighting Reasonableness:**
   - Verify `camera_perspective` and `lighting_conditions` (and `Camera Perspective and Angle:` / `Lighting Conditions:` in the `.txt` file).
   - Confirm the stated viewpoint height/angle and light sources (daylight, fluorescent, dim projector, backlit windows) reasonably match the photograph.
6. **Annotation-to-Image Agreement (`annotation_consistency`):**
   - Confirm whether the `.txt` annotation file as a whole (posture, head orientation, body orientation, evidence, ambiguities, and consistency assessment) agrees accurately with the visible image content.
   - Record agreement explicitly in `REVIEW_TRACKER.csv` (`annotation_consistency`: e.g., `Agree`, `Partial / Needs Minor Edit`, or `Disagree`).

---

## 4. Decision Definitions

Reviewers must assign one of three formal decisions in `final_decision` inside [REVIEW_TRACKER.csv](REVIEW_TRACKER.csv):

| Decision | When to Assign | Required Follow-Up |
|---|---|---|
| **`APPROVED`** | Visual inspection confirms the image authentically depicts the assigned `activity_class` in a valid classroom/study context, any secondary cues are minor background noise, and the annotation/counts are verified (or any minor count/text fix is documented). | Update `review_status` → `approved` in a post-QA revision of the active dataset (never overwriting original historical records), preserving exact verified counts and reviewer attribution. |
| **`REPLACE`** | Visual inspection confirms the image should **not** remain in its current class due to non-classroom domain mismatch (corporate office, residential bedroom), severe AI defects, wrong/ambiguous posture, or overpowering multi-class interference. | Quarantine/archive the rejected image to a preserved backup folder (never deleting history), source a clean classroom replacement photo, generate a fresh verified `.txt` annotation, and log provenance/license. |
| **`HUMAN CONFIRMATION`** | Visual evidence is genuinely borderline or depends on a project-level class policy decision (e.g., whether `looking_back_003.jpg` should be reclassified to `Attending` vs. replaced; whether structured pair activities like `side_talking_009.jpg` or chalkboard study lounges like `side_talking_006.jpg` fall within `Side_Talking` policy). | Escalate to the project lead / dataset owner to resolve the class-definition policy or confirm `RECLASSIFY` vs. `KEEP` vs. `REPLACE`, then record the resolved final outcome in [REVIEW_DECISIONS.md](REVIEW_DECISIONS.md). |

---

## 5. Reference Queue of the 11 Flagged Images

For reviewer convenience, the table below summarizes the existing repository evidence without pre-filling any decision in [REVIEW_TRACKER.csv](REVIEW_TRACKER.csv):

| `image_id` | `activity_class` | Current CSV Counts (`visible`, `target`) | `class_consistency` | Preliminary Audit Note (`MANUAL_REVIEW_RESULTS.md`) | Image & Label Files |
|---|---|---|---|---|---|
| `attending_008` | `Attending` | `needs_manual_review`, `needs_manual_review` | `Consistent` | `[KEEP]` — Lecture hall `Attending`; tiny bottom-left phone & rear occlusion. | [img](../Student_Activity_Corpus/Attending/attending_008.jpg) · [txt](../labels/Attending/attending_008.txt) |
| `attending_010` | `Attending` | `3`, `3` | `Contradictory / Ambiguous` | `[REPLACE]` — Corporate office conference room + occluded rear faces. | [img](../Student_Activity_Corpus/Attending/attending_010.jpg) · [txt](../labels/Attending/attending_010.txt) |
| `looking_back_002` | `Looking_Back` | `5`, `1` | `Contradictory / Ambiguous` | `[REPLACE]` — AI missing right hand, conflicting desk rows, lateral 3/4 gaze. | [img](../Student_Activity_Corpus/Looking_Back/looking_back_002.jpg) · [txt](../labels/Looking_Back/looking_back_002.txt) |
| `looking_back_003` | `Looking_Back` | `needs_manual_review`, `1` | `Contradictory / Ambiguous` | `[HUMAN CONFIRMATION]` — Real photo (`URL unknown`), dominant foreground raised hand (`Attending`). | [img](../Student_Activity_Corpus/Looking_Back/looking_back_003.jpg) · [txt](../labels/Looking_Back/looking_back_003.txt) |
| `looking_back_004` | `Looking_Back` | `needs_manual_review`, `1` | `Contradictory / Ambiguous` | `[REPLACE]` — Impossible chair geometry, orphaned boots, `Side_Talking` pair behind. | [img](../Student_Activity_Corpus/Looking_Back/looking_back_004.jpg) · [txt](../labels/Looking_Back/looking_back_004.txt) |
| `looking_back_005` | `Looking_Back` | `needs_manual_review`, `1` | `Contradictory / Ambiguous` | `[REPLACE]` — ~75–90° sideways look toward empty aisle rather than rear rows. | [img](../Student_Activity_Corpus/Looking_Back/looking_back_005.jpg) · [txt](../labels/Looking_Back/looking_back_005.txt) |
| `side_talking_003` | `Side_Talking` | `5`, `5` | `Contradictory / Ambiguous` | `[REPLACE]` — Library/lounge group study table without lecture axis; 2 reading silently. | [img](../Student_Activity_Corpus/Side_Talking/side_talking_003.jpg) · [txt](../labels/Side_Talking/side_talking_003.txt) |
| `side_talking_006` | `Side_Talking` | `2`, `2` | `Weak Evidence` | `[HUMAN CONFIRMATION]` — Textbook pointing & reactive smile in informal chalkboard lounge. | [img](../Student_Activity_Corpus/Side_Talking/side_talking_006.jpg) · [txt](../labels/Side_Talking/side_talking_006.txt) |
| `side_talking_009` | `Side_Talking` | `7`, `needs_manual_review` | `Contradictory / Ambiguous` | `[HUMAN CONFIRMATION]` — Structured opposing-row `'Vocabulary'` speaking exercise. | [img](../Student_Activity_Corpus/Side_Talking/side_talking_009.jpg) · [txt](../labels/Side_Talking/side_talking_009.txt) |
| `side_talking_010` | `Side_Talking` | `needs_manual_review`, `2` | `Weak Evidence` | `[KEEP]` — Foreground lecture-hall pair leans sideways over notebook above attending tiers. | [img](../Student_Activity_Corpus/Side_Talking/side_talking_010.jpg) · [txt](../labels/Side_Talking/side_talking_010.txt) |
| `sleeping_004` | `Sleeping` | `1`, `1` | `Contradictory / Ambiguous` | `[REPLACE]` — Home bedroom desk background (leaf curtains, camera box, toy, bookshelf). | [img](../Student_Activity_Corpus/Sleeping/sleeping_004.jpg) · [txt](../labels/Sleeping/sleeping_004.txt) |
