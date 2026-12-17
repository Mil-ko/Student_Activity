# Review Decisions Governance & Workflow

This document defines how human review outcomes from [HUMAN_REVIEW_PROTOCOL.md](HUMAN_REVIEW_PROTOCOL.md) must be recorded in [REVIEW_TRACKER.csv](REVIEW_TRACKER.csv), processed downstream, and reconciled with the preserved historical audit trail.

---

## 1. Current State (Pre-Review Baseline)

- **Flagged Queue:** `11` of `50` images (`review_status == needs_manual_review` in [student_activity_dataset.csv](../Student_Activity_Corpus/student_activity_dataset.csv)).
- **Human Decisions Recorded So Far:** **`0`** (all review columns in [REVIEW_TRACKER.csv](REVIEW_TRACKER.csv) are intentionally blank pending actual visual review).
- **Preserved Historical Evidence:**
  - [labels/MANUAL_REVIEW.md](../labels/MANUAL_REVIEW.md): Canonical list of the `11` flagged images and initial `.txt` review triggers.
  - [audit/MANUAL_REVIEW_RESULTS.md](../audit/MANUAL_REVIEW_RESULTS.md): Preliminary independent recommendations (`2 KEEP`, `6 REPLACE`, `3 HUMAN CONFIRMATION`).
  - [audit/METADATA_AUDIT_REPORT.md](../audit/METADATA_AUDIT_REPORT.md) & [audit/METADATA_COMPLETENESS_REPORT.md](../audit/METADATA_COMPLETENESS_REPORT.md): Metadata count and provenance/license findings.

> [!IMPORTANT]
> Preliminary recommendations in `MANUAL_REVIEW_RESULTS.md` (`[KEEP]`, `[REPLACE]`, `[HUMAN CONFIRMATION]`) are **advisory inputs only**. Do not copy them into `final_decision` in `REVIEW_TRACKER.csv` without performing independent human visual verification.

---

## 2. How to Record Decisions in `REVIEW_TRACKER.csv`

Reviewers populate one row per image after completing all six checklist checks in [HUMAN_REVIEW_PROTOCOL.md](HUMAN_REVIEW_PROTOCOL.md):

| Column | Entry Standard |
|---|---|
| `image_id` / `image_filename` / `activity_class` / `original_review_status` | Pre-populated from [student_activity_dataset.csv](../Student_Activity_Corpus/student_activity_dataset.csv). Do not alter `original_review_status`. |
| `assigned_reviewer` | Full name or unique reviewer handle (e.g., `Reviewer A` or institutional ID). |
| `verified_activity_class` | Visually confirmed class (`Attending`, `Looking_Back`, `Side_Talking`, `Using_Mobile_Phone`, `Sleeping`, or `None / Out-of-Scope` for invalid non-classroom images). |
| `verified_visible_student_count` | Exact integer ONLY if unambiguously countable; otherwise `needs_manual_review`. |
| `verified_target_activity_count` | Exact integer of students visibly performing `verified_activity_class`, or `needs_manual_review`. |
| `annotation_consistency` | `Agree`, `Partial / Minor Discrepancy`, or `Disagree` (comparing the `.txt` file + CSV fields against the actual image). |
| `final_decision` | Strictly one of: `APPROVED`, `REPLACE`, or `HUMAN CONFIRMATION`. |
| `reviewer_comments` | Concise justification referencing observed cues, any `.txt`/CSV count corrections, or policy questions. |
| `review_date` | ISO-8601 date (`YYYY-MM-DD`). |

---

## 3. Handling Each Decision Outcome

### Case A — `APPROVED`
1. Confirm whether `detailed_description`, `camera_perspective`, `lighting_conditions`, or student counts require any minor correction based on `reviewer_comments`.
2. In the post-QA dataset release update:
   - Transition `review_status` to `approved` and `manual_review_required` to `false` in the updated dataset CSV (recording the human approval trace in a changelog or QA log).
   - Keep the image and its matching `.txt` label active in `Student_Activity_Corpus/` and `labels/`.

### Case B — `REPLACE`
1. **Quarantine, Do Not Destroy:** Move the replaced image (and its legacy `.txt` file if superseded) to an explicit versioned backup folder (following the precedent in [archive/backups/replaced_v1/](../archive/backups/replaced_v1/) and [archive/backups/replaced_v2/](../archive/backups/replaced_v2/)), preserving all original hashes and records.
2. **Acquire Compliant Replacement:** Select an authentic classroom photograph (prioritizing real classroom/mobile-camera imagery for `Looking_Back` and `Attending` to reduce the `90%` and `70%` AI bias documented in [DATASET_LIMITATIONS.md](../docs/DATASET_LIMITATIONS.md)).
3. **Verify Provenance & License Before Ingestion:** Record exact source URL, legal creator/author, verified license code (`CC BY`, `CC BY-SA`, `CC0`, or consented capture), and privacy compliance before adding the replacement.
4. **Re-Annotate & Re-Validate:** Run visual annotation ([ANNOTATION_GUIDELINES.md](../docs/ANNOTATION_GUIDELINES.md)), verify zero duplicate hashes, regenerate v3 contact sheets, and re-run CSV integrity checks.

### Case C — `HUMAN CONFIRMATION`
1. Document the exact policy or classification ambiguity in `reviewer_comments` (for example:
   - `looking_back_003.jpg`: `RECLASSIFY` to `Attending` vs. `REPLACE` in `Looking_Back` vs. future cropped derivative; also resolve untraced URL.
   - `side_talking_006.jpg`: accept informal chalkboard lounge peer tutoring vs. `REPLACE` with active lecture `Side_Talking`.
   - `side_talking_009.jpg`: accept structured opposing-row speaking exercise vs. restrict `Side_Talking` to unauthorized lateral seatmate talking).
2. Escalate to the project owner / senior ML maintainer for an explicit policy ruling.
3. Once resolved, record the final ruling (`APPROVED`, `RECLASSIFY` + target class, or `REPLACE`) in a **Decision Resolution Log** section appended below — never overwriting earlier audit logs (`MANUAL_REVIEW.md`, `MANUAL_REVIEW_RESULTS.md`, `FINAL_CSV_VALIDATION_REPORT.md`, `METADATA_AUDIT_REPORT.md`, `METADATA_COMPLETENESS_REPORT.md`).

---

## 4. Audit Preservation Policy

- **Immutable Baselines:** Never overwrite [Student_Activity_Corpus/metadata.csv](../Student_Activity_Corpus/metadata.csv), [labels/MANUAL_REVIEW.md](../labels/MANUAL_REVIEW.md), [labels/processing_log.jsonl](../labels/processing_log.jsonl), or the historical audit reports in [audit/](../audit/) and [archive/](../archive/).
- **Append-Only Governance:** Record future Phase 2 outcomes in [REVIEW_TRACKER.csv](REVIEW_TRACKER.csv), a formal resolution log in this file, and versioned validation reports so every dataset state change from `v1` → `v2` → `Phase 2 QA` remains reproducible.

---

## 5. Decision Resolution Log

### 2026-12-17 — Initial Human Visual Review & Owner Sign-Off (`Mil-ko (Dataset Owner)`)
Following visual inspection and Dataset Owner confirmation (`Mil-ko (Dataset Owner)`):
- **`APPROVED` (`2` images):**
  - `Attending/attending_008.jpg`: Visually verified as an authentic tiered university lecture hall `Attending` scene (bottom-left phone is negligible localized peripheral noise; visible student count remains `needs_manual_review`). Updated `review_status` → `approved` and `manual_review_required` → `false` in [Student_Activity_Corpus/student_activity_dataset.csv](../Student_Activity_Corpus/student_activity_dataset.csv).
  - `Side_Talking/side_talking_010.jpg`: Visually verified as a clear foreground `Side_Talking` pair breaking lecture orientation over a shared notebook while background tiers attend. Updated `review_status` → `approved` and `manual_review_required` → `false` in [Student_Activity_Corpus/student_activity_dataset.csv](../Student_Activity_Corpus/student_activity_dataset.csv).
- **`REPLACE` (`9` images — Retained as `needs_manual_review` Pending Verified Replacement Ingestion):**
  - `Attending`: `attending_010.jpg`
  - `Looking_Back`: `looking_back_002.jpg`, `looking_back_003.jpg`, `looking_back_004.jpg`, `looking_back_005.jpg`
  - `Side_Talking`: `side_talking_003.jpg`, `side_talking_006.jpg`, `side_talking_009.jpg`
  - `Sleeping`: `sleeping_004.jpg`
  - All `9` rows remain protected (`review_status = needs_manual_review`, `manual_review_required = true`) in [Student_Activity_Corpus/student_activity_dataset.csv](../Student_Activity_Corpus/student_activity_dataset.csv) until replacement candidates are visually inspected, approved, and ingested.
- **Preserved Baseline:** [Student_Activity_Corpus/metadata.csv](../Student_Activity_Corpus/metadata.csv) remains byte-for-byte unchanged (`SHA-256: 0b524cbafbed04179b815093eddaab71e8e68c8dba5eb21e4210ea28a4baeb5f`). Current dataset tally in `student_activity_dataset.csv`: **`41` `approved`**, **`9` `needs_manual_review`**.

### 2026-12-17 — Phase 2 `v3` Replacement Ingestion & Final `50/50` Completion
Following user authorization to ingest the 9 visually verified replacement candidates:
- **Quarantined Legacy Artifacts (`archive/backups/replaced_v3/`):** Moved the 9 replaced v2 images, their legacy `.txt` labels, and immutable pre-v3 CSV snapshots (`metadata_v2_before_v3.csv`, `student_activity_dataset_v2_before_v3.csv`) into [archive/backups/replaced_v3/](../archive/backups/replaced_v3/).
- **Verified Replacements Ingested (`9` slots):**
  - `Attending/attending_010.jpg` (Wikimedia Commons `CC BY 4.0`)
  - `Looking_Back/looking_back_002.jpg`, `looking_back_003.jpg`, `looking_back_004.jpg`, `looking_back_005.jpg` (Nano Banana `AI-generated`)
  - `Side_Talking/side_talking_003.jpg` (Openverse/Flickr `CC BY`), `side_talking_006.jpg`, `side_talking_009.jpg` (Gemini `AI-generated`)
  - `Sleeping/sleeping_004.jpg` (Wikimedia Commons `CC BY 2.0`)
- **Re-Annotated & Verified:** Generated 9 updated 12-field `.txt` labels under [labels/](../labels/), updated [Student_Activity_Corpus/metadata.csv](../Student_Activity_Corpus/metadata.csv) (`50/50` `review_status=checked`), [Student_Activity_Corpus/student_activity_dataset.csv](../Student_Activity_Corpus/student_activity_dataset.csv) (`50/50 approved`, `0` `needs_manual_review`), [Student_Activity_Corpus/annotations.json](../Student_Activity_Corpus/annotations.json), [REVIEW_TRACKER.csv](REVIEW_TRACKER.csv) (`APPROVED (v3 Replacement)`), and v3 contact sheets in [audit/contact_sheets_v3/](../audit/contact_sheets_v3/).
- **Preserved Caution Flags:** Honest count uncertainties remain flagged as `needs_manual_review` on dense/occluded student-count fields (`38/50` visible counts, `10/50` target counts), and `side_talking_010.jpg` retains `class_consistency = Weak Evidence`.

### 2026-12-17 — Dataset Owner Manual Count Corrections (`student_activity_dataset.csv`)
Following direct image-by-image manual inspection by the dataset owner (`Mil-ko (Dataset Owner)`):
- **Corrected Fields (`2` columns only):** Updated `number_of_visible_students` (`628` total across `50` images, range `1..42`) and `number_of_students_showing_target_activity` (`193` total across `50` images, range `1..42`) to **authoritative integer values across all `50/50` rows** (`0` remaining `needs_manual_review` count cells in [Student_Activity_Corpus/student_activity_dataset.csv](../Student_Activity_Corpus/student_activity_dataset.csv), `1 <= target <= visible` verified on all `50` rows).
- **Synchronization Transparency Note:** Owner edits saved in LibreOffice Calc (`Student_Activity_Corpus/student_activity_dataset.ods`) across `38` rows (`49` individual cell updates, `0` edits to other columns outside encoding import) were synchronized verbatim into clean UTF-8 `student_activity_dataset.csv` (`SHA-256: dd89c8e74f30f449f5911ce1245f63e023b1604e60132bf9da8ee615100f8331`), with the pre-update snapshot archived at `archive/backups/replaced_v3/student_activity_dataset_pre_owner_counts.csv`.
- **Untouched Deliverables Preserved:** All `50` images, all `50` original `.txt` annotation files under [labels/](../labels/), [Student_Activity_Corpus/metadata.csv](../Student_Activity_Corpus/metadata.csv), and all other `20` CSV columns remain completely unmodified.



