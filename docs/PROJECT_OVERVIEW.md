# Project Overview

## 1. Research Objective

This project builds a structured, audited **Classroom Student Activity Recognition** dataset supporting automated monitoring of student engagement and off-task behaviors from classroom photographs (with an eventual downstream deployment target of mobile-phone classroom camera inference).

The corpus focuses on **five mutually distinct whole-image classroom activity classes**:

1. `Attending`
2. `Looking_Back`
3. `Side_Talking`
4. `Using_Mobile_Phone`
5. `Sleeping`

Each image is paired with a rich, human-auditable 12-field natural-language visual description and consolidated into a single 22-column dataset index ([student_activity_dataset.csv](../Student_Activity_Corpus/student_activity_dataset.csv)).

---

## 2. Project Scope and Current Milestone

### Completed Phases
1. **Phase 1A — Initial Corpus Collection (`v1`) & Visual Screening:**
   - Collected 50 images (`10` per class) across synthetic and public sources.
   - Conducted visual contact-sheet screening ([archive/v1_audit/AUDIT_REPORT.md](../archive/v1_audit/AUDIT_REPORT.md)), identifying 21 images (`12` replace, `9` reject) for replacement.
2. **Phase 1B — Corpus Replacement & Metadata Construction (`v2`):**
   - Replaced the 21 low-resolution, mismatched, or ambiguous v1 samples (plus 4 curated upgrades in `Side_Talking`), preserving backups in [archive/backups/](../archive/backups/).
   - Generated the 10-column [Student_Activity_Corpus/metadata.csv](../Student_Activity_Corpus/metadata.csv) and v2 contact sheets ([audit/contact_sheets_v2/](../audit/contact_sheets_v2/)).
3. **Phase 1C — Natural-Language Labeling & Consistency Audit:**
   - Produced 50 structured `.txt` annotations under [labels/](../labels/) using [scripts/auto_label_workflow.py](../scripts/auto_label_workflow.py) following [labels/LABELING_GUIDE.md](../labels/LABELING_GUIDE.md).
   - Flagged `11` images in [labels/MANUAL_REVIEW.md](../labels/MANUAL_REVIEW.md) due to multi-class interference, weak evidence, non-classroom backgrounds, or synthetic visual defects.
4. **Phase 1D — Independent Quality, Metadata, Provenance & CSV Validation:**
   - Conducted independent visual review of the 11 flagged images ([audit/MANUAL_REVIEW_RESULTS.md](../audit/MANUAL_REVIEW_RESULTS.md)).
   - Audited `metadata.csv` against image headers and `.txt` labels ([audit/METADATA_AUDIT_REPORT.md](../audit/METADATA_AUDIT_REPORT.md)) and recovered provenance/licensing records ([audit/METADATA_COMPLETENESS_REPORT.md](../audit/METADATA_COMPLETENESS_REPORT.md)).
   - Evaluated pre-training biases and data-splitting constraints ([audit/PRE_TRAINING_READINESS.md](../audit/PRE_TRAINING_READINESS.md)).
   - Consolidated and validated the 22-column [student_activity_dataset.csv](../Student_Activity_Corpus/student_activity_dataset.csv) ([audit/FINAL_CSV_VALIDATION_REPORT.md](../audit/FINAL_CSV_VALIDATION_REPORT.md)).
5. **Phase 1E — Project Organization & QA Preparation (Current Deliverable):**
   - Consolidated project documentation under `docs/`, archived superseded v1 artifacts under `archive/`, and prepared the `quality_assurance/` toolkit.

### Upcoming Phase (Not Yet Executed)
- **Phase 2 — Human Review & Dataset Quality Assurance:**
  - Human reviewers will visually inspect the **11 flagged images** following [quality_assurance/HUMAN_REVIEW_PROTOCOL.md](../quality_assurance/HUMAN_REVIEW_PROTOCOL.md) and record verified decisions (`APPROVED`, `REPLACE`, or `HUMAN CONFIRMATION`) in [quality_assurance/REVIEW_TRACKER.csv](../quality_assurance/REVIEW_TRACKER.csv).
  - Resolve incomplete public-web licensing/attribution records and verify `side_talking_005.jpg` consent/provenance before any external distribution or model benchmark claims.
  - Perform **grouped stratified splitting** or **cross-validation** alongside unseen mobile-camera evaluation prior to production deployment (see [audit/PRE_TRAINING_READINESS.md](../audit/PRE_TRAINING_READINESS.md)).

---

## 3. Scope Boundaries & Non-Goals of This Deliverable

- **Whole-Image Classification Only:** The dataset provides image-level activity labels and narrative descriptions. Per-student bounding boxes `(x, y, width, height)` are intentionally excluded at this stage.
- **No Unverified Approvals:** The 11 flagged images remain explicitly marked `needs_manual_review` in [student_activity_dataset.csv](../Student_Activity_Corpus/student_activity_dataset.csv) until a human reviewer performs direct visual verification.
- **Baseline Size Notice:** `50` images (`10` per class) constitute an **initial proof-of-concept and pipeline-verification corpus**, suitable for frozen-backbone transfer learning and grouped 5-fold cross-validation, not full end-to-end training from scratch or standalone real-world accuracy claims.
