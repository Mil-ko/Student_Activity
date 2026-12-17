# Project Organization Report

**Organization Date:** December 17, 2026  
**Target Repository:** `Student_Activity` (`50` images across `5` activity classes, `50` `.txt` labels, dual CSV deliverables)  
**Outcome:** Transformed scattered audit/labeling outputs and backups into a structured, reproducible ML dataset project prepared for **Phase 2: Human Review & Dataset Quality Assurance**, with zero alterations to any image, `.txt` annotation, class assignment, `metadata.csv`, or `student_activity_dataset.csv`.

---

## 1. Original Repository Structure

Before project organization, the repository had no root `README.md`, no consolidated `docs/` folder, no `quality_assurance/` workspace, and mixed active audits with superseded v1 reports and 59 MB of historical backups at top level:

```text
Student_Activity/
├── .gitignore
├── Student_Activity_Corpus/
│   ├── metadata.csv                        # 10-column original metadata (51 lines)
│   ├── student_activity_dataset.csv        # 22-column consolidated dataset CSV (51 lines)
│   ├── Attending/                          # 10 images (001–010)
│   ├── Looking_Back/                       # 10 images (001–010)
│   ├── Side_Talking/                       # 10 images (001–010)
│   ├── Using_Mobile_Phone/                 # 10 images (001–010)
│   └── Sleeping/                           # 10 images (001–010)
├── labels/
│   ├── LABELING_GUIDE.md
│   ├── MANUAL_REVIEW.md
│   ├── SUMMARY_REPORT.md
│   ├── processing_log.jsonl
│   └── <Activity_Class>/*.txt              # 50 .txt label files (10 per class)
├── audit/
│   ├── AUDIT_REPORT.md                     # Superseded v1 visual audit
│   ├── audit_report.csv                    # Superseded v1 audit CSV
│   ├── contact_sheets/                     # Superseded v1 contact sheets (5 JPGs)
│   ├── AUDIT_REPORT_V2.md                  # Point-in-time v2 post-replacement audit
│   ├── audit_report_v2.csv                 # v2 screening CSV
│   ├── contact_sheets_v2/                  # Current v2 contact sheets (5 JPGs)
│   ├── FINAL_CSV_VALIDATION_REPORT.md      # Authoritative 22-column CSV validation
│   ├── MANUAL_REVIEW_RESULTS.md            # Independent findings on 11 flagged images
│   ├── METADATA_AUDIT_REPORT.md            # Audit of metadata.csv
│   ├── METADATA_COMPLETENESS_REPORT.md     # Provenance, URL, and licensing audit
│   └── PRE_TRAINING_READINESS.md           # Source bias & splitting assessment
├── backups/
│   ├── Student_Activity_Corpus_v1_backup/  # 50 v1 images + v1 8-column metadata.csv
│   ├── replaced_v1/                        # 21 v1 replaced images
│   ├── replaced_v2/                        # 4 v2 Side_Talking upgraded images
│   └── unused_candidates/                  # 2 unused Gemini candidate JPEGs
└── scripts/
    └── auto_label_workflow.py              # Antigravity vision-labeling script
```

---

## 2. New Repository Structure

```text
Student_Activity/
├── .gitignore
├── README.md                               # NEW: Project entry point, baseline stats, usage
├── docs/                                   # NEW: 7 authoritative project documents
│   ├── PROJECT_OVERVIEW.md
│   ├── DATASET_DOCUMENTATION.md
│   ├── DATA_COLLECTION_AND_PROVENANCE.md
│   ├── ANNOTATION_GUIDELINES.md
│   ├── CLASS_DEFINITIONS.md
│   ├── DATASET_SCHEMA.md
│   └── DATASET_LIMITATIONS.md
├── Student_Activity_Corpus/                # UNCHANGED: 50 images + both CSV deliverables
│   ├── metadata.csv
│   ├── student_activity_dataset.csv
│   └── <Activity_Class>/                   # Attending, Looking_Back, Side_Talking, Using_Mobile_Phone, Sleeping
├── labels/                                 # UNCHANGED: 50 .txt labels, guides, review queue, logs
│   ├── LABELING_GUIDE.md
│   ├── MANUAL_REVIEW.md
│   ├── SUMMARY_REPORT.md
│   ├── processing_log.jsonl
│   └── <Activity_Class>/*.txt
├── quality_assurance/                      # NEW: Phase 2 Human Review & QA toolkit
│   ├── HUMAN_REVIEW_PROTOCOL.md
│   ├── REVIEW_TRACKER.csv
│   └── REVIEW_DECISIONS.md
├── audit/                                  # Authoritative audits + v2 visuals + this report
│   ├── FINAL_CSV_VALIDATION_REPORT.md
│   ├── MANUAL_REVIEW_RESULTS.md
│   ├── METADATA_AUDIT_REPORT.md
│   ├── METADATA_COMPLETENESS_REPORT.md
│   ├── PRE_TRAINING_READINESS.md
│   ├── AUDIT_REPORT_V2.md                  # Annotated w/ historical notice & updated archive paths
│   ├── audit_report_v2.csv
│   ├── contact_sheets_v2/
│   └── PROJECT_ORGANIZATION_REPORT.md      # NEW: This report
├── scripts/                                # UNCHANGED
│   └── auto_label_workflow.py
└── archive/                                # NEW: Consolidated archive of historical v1 artifacts
    ├── README.md
    ├── v1_audit/                           # Moved from audit/ (v1 report, CSV, contact_sheets/)
    └── backups/                            # Moved from root backups/ (78 files preserved)
```

---

## 3. Files Moved

All moves were non-destructive relocations of historical v1 audit and backup artifacts into `archive/` (`0` files deleted):

| Original Location | New Location | Count |
|---|---|---:|
| `audit/AUDIT_REPORT.md` | `archive/v1_audit/AUDIT_REPORT.md` | 1 |
| `audit/audit_report.csv` | `archive/v1_audit/audit_report.csv` | 1 |
| `audit/contact_sheets/*` (5 JPGs) | `archive/v1_audit/contact_sheets/*` | 5 |
| `backups/Student_Activity_Corpus_v1_backup/*` (50 images + `metadata.csv`) | `archive/backups/Student_Activity_Corpus_v1_backup/*` | 51 |
| `backups/replaced_v1/*` (21 images) | `archive/backups/replaced_v1/*` | 21 |
| `backups/replaced_v2/*` (4 images) | `archive/backups/replaced_v2/*` | 4 |
| `backups/unused_candidates/*` (2 images) | `archive/backups/unused_candidates/*` | 2 |

*(Total files relocated into `archive/`: `85` files — `84` byte-for-byte identical via SHA-256 plus `AUDIT_REPORT.md`, which retained all original v1 audit tables while updating relocated link paths and adding an archival status banner.)*

---

## 4. Files Consolidated

Information scattered across 10+ reports, guides, logs, and scripts was consolidated into `README.md` and `7` authoritative documents under `docs/` without deleting or discarding any original source document:

| Authoritative Document | Source Materials Consolidated |
|---|---|
| [README.md](../README.md) | `FINAL_CSV_VALIDATION_REPORT.md`, `MANUAL_REVIEW.md`, `DATASET_SCHEMA.md`, repository tree, usage snippet |
| [docs/PROJECT_OVERVIEW.md](../docs/PROJECT_OVERVIEW.md) | Project lifecycle across `archive/v1_audit/AUDIT_REPORT.md`, `AUDIT_REPORT_V2.md`, `SUMMARY_REPORT.md`, `PRE_TRAINING_READINESS.md`, `FINAL_CSV_VALIDATION_REPORT.md` |
| [docs/DATASET_DOCUMENTATION.md](../docs/DATASET_DOCUMENTATION.md) | `FINAL_CSV_VALIDATION_REPORT.md`, `METADATA_AUDIT_REPORT.md`, `MANUAL_REVIEW_RESULTS.md`, `audit_report_v2.csv`, `student_activity_dataset.csv` stats |
| [docs/DATA_COLLECTION_AND_PROVENANCE.md](../docs/DATA_COLLECTION_AND_PROVENANCE.md) | `METADATA_COMPLETENESS_REPORT.md`, `METADATA_AUDIT_REPORT.md`, `AUDIT_REPORT_V2.md`, `FINAL_CSV_VALIDATION_REPORT.md` |
| [docs/ANNOTATION_GUIDELINES.md](../docs/ANNOTATION_GUIDELINES.md) | `labels/LABELING_GUIDE.md`, `scripts/auto_label_workflow.py`, `labels/SUMMARY_REPORT.md`, `labels/MANUAL_REVIEW.md` |
| [docs/CLASS_DEFINITIONS.md](../docs/CLASS_DEFINITIONS.md) | `labels/LABELING_GUIDE.md`, `scripts/auto_label_workflow.py`, `MANUAL_REVIEW_RESULTS.md`, `PRE_TRAINING_READINESS.md` |
| [docs/DATASET_SCHEMA.md](../docs/DATASET_SCHEMA.md) | `FINAL_CSV_VALIDATION_REPORT.md`, `METADATA_AUDIT_REPORT.md`, `Student_Activity_Corpus/student_activity_dataset.csv`, `metadata.csv` |
| [docs/DATASET_LIMITATIONS.md](../docs/DATASET_LIMITATIONS.md) | `FINAL_CSV_VALIDATION_REPORT.md`, `METADATA_COMPLETENESS_REPORT.md`, `METADATA_AUDIT_REPORT.md`, `PRE_TRAINING_READINESS.md`, `MANUAL_REVIEW_RESULTS.md` |

### Documentation Conflicts Identified & Reconciled
1. **`AUDIT_REPORT_V2.md` (`50/50` approved) vs. `MANUAL_REVIEW.md` / `FINAL_CSV_VALIDATION_REPORT.md` (`39` approved / `11` flagged):** Reconciled via an explicit historical note in [AUDIT_REPORT_V2.md](../audit/AUDIT_REPORT_V2.md) clarifying that v2's `50/50` figure reflected initial post-replacement contact-sheet screening prior to detailed `.txt` visual verification.
2. **`metadata.csv` (`approved` on all `50` rows, `4` stale student counts, `staged_batch_01` label) vs. `student_activity_dataset.csv`:** Documented explicitly in [README.md](../README.md), [DATASET_SCHEMA.md](../docs/DATASET_SCHEMA.md), and [DATASET_LIMITATIONS.md](../docs/DATASET_LIMITATIONS.md) while keeping `metadata.csv` untouched.
3. **`PRE_TRAINING_READINESS.md` pre-review assumptions:** Still active in `audit/` for its source-bias (`90%` AI in `Looking_Back`), scene-leakage clusters (`attending_003.jpeg` + `attending_005.jpeg`), and grouped CV strategy, while noting that 11 images remain in QA review.

---

## 5. Files Archived

Archived under [archive/](../archive/) (indexed in [archive/README.md](../archive/README.md)):
- **`archive/v1_audit/`**: Superseded v1 visual audit (`AUDIT_REPORT.md`, `audit_report.csv`, `contact_sheets/`).
- **`archive/backups/`**: Pre-replacement v1 corpus backup (`Student_Activity_Corpus_v1_backup/`), v1 replaced images (`replaced_v1/`), v2 replaced images (`replaced_v2/`), and unused candidate images (`unused_candidates/`).

---

## 6. Files Preserved Unchanged

Verified via baseline vs. post-organization **SHA-256 checksums** (`118` in-place files + `84` relocated backup/CSV/contact-sheet files = `202` files byte-for-byte identical):

| Preserved Asset Group | File Count | Verification |
|---|---:|---|
| Corpus images (`Student_Activity_Corpus/<Class>/`) | 50 | `50 / 50` SHA-256 match (`0` renamed, resized, or modified) |
| Original `Student_Activity_Corpus/metadata.csv` | 1 | SHA-256 `0b524cbafbed04179b815093eddaab71e8e68c8dba5eb21e4210ea28a4baeb5f` (`51` lines, `10` cols) |
| Consolidated `Student_Activity_Corpus/student_activity_dataset.csv` | 1 | SHA-256 `f75dd6655061d6bcf46fa73d9f2b761963fa81dd7ab29845ac8ebb67523a0652` (`51` lines, `22` cols) |
| Natural-language `.txt` labels (`labels/<Class>/*.txt`) | 50 | `50 / 50` SHA-256 match |
| Labeling guides, logs & review queue (`labels/LABELING_GUIDE.md`, `MANUAL_REVIEW.md`, `SUMMARY_REPORT.md`, `processing_log.jsonl`) | 4 | `4 / 4` SHA-256 match |
| Authoritative audit reports (`FINAL_CSV_VALIDATION_REPORT.md`, `MANUAL_REVIEW_RESULTS.md`, `METADATA_AUDIT_REPORT.md`, `METADATA_COMPLETENESS_REPORT.md`, `PRE_TRAINING_READINESS.md`, `audit_report_v2.csv`, `contact_sheets_v2/`) | 11 | `11 / 11` SHA-256 match |
| Labeling workflow script (`scripts/auto_label_workflow.py`) | 1 | SHA-256 match |
| Archived backup images, v1 `metadata.csv`, `audit_report.csv`, and v1 contact sheets | 84 | `84 / 84` SHA-256 match after relocation to `archive/` |

*(Note: Only `archive/v1_audit/AUDIT_REPORT.md` and `audit/AUDIT_REPORT_V2.md` had path links updated for relocated archive folders plus archival status banners; all tables and findings inside both remain preserved.)*

---

## 7. Validation Results

Programmatic validation checks run after final organization confirmed:

| Check | Outcome | Observed Result |
|---|---|---|
| Both CSV files exist & unchanged | **PASS** | `metadata.csv` (`51` lines, `10` cols) and `student_activity_dataset.csv` (`51` lines, `22` cols) match baseline SHA-256 hashes. |
| Image & annotation path resolution | **PASS** | `50 / 50` `image_path` values and `50 / 50` `annotation_file` values resolve on disk. |
| Class balance preserved | **PASS** | `Attending: 10`, `Looking_Back: 10`, `Side_Talking: 10`, `Using_Mobile_Phone: 10`, `Sleeping: 10`. |
| Flagged images protected | **PASS** | `39` `approved`, `11` `needs_manual_review` (`manual_review_required == true`, `0` prematurely approved). |
| `REVIEW_TRACKER.csv` readiness | **PASS** | `12` columns, `11` rows matching flagged IDs; all `8` human-review fields left blank. |
| Internal Markdown link integrity | **PASS** | All internal links across every `.md` file in the repository resolve on disk (`0` broken links). |

---

## 8. Unresolved Issues (Baseline Carried into Phase 2)

These known dataset limitations are intentionally preserved without fabrication or premature overrides:
1. **`11` Flagged Images Pending Visual Verification:** `2` `Attending` (`008`, `010`), `4` `Looking_Back` (`002`–`005`), `4` `Side_Talking` (`003`, `006`, `009`, `010`), and `1` `Sleeping` (`004`).
2. **Incomplete Provenance & Licensing:** `25` `creator == unknown`, `21` `license_code == unknown`, `1` untraced URL (`looking_back_003.jpg`), and unverified video consent/source on `side_talking_005.jpg`.
3. **Uncertain Student Counts:** `35` rows marked `needs_manual_review` for `number_of_visible_students`; `10` rows marked `needs_manual_review` for `number_of_students_showing_target_activity`.
4. **Source & Domain Imbalance:** `Looking_Back` (`90%` AI) and `Attending` (`70%` AI) skew heavily synthetic, while only `1` sample (`side_talking_005.jpg`) is a real classroom video frame.
5. **Pre-Update Annotation Format (`attending_001.txt`):** Missing the `Class-Consistency Assessment:` block (`Not recorded (pre-update label)` in CSV).
6. **Legacy `.gitignore` Pattern:** Root `.gitignore` lists bare class directory names (`Attending`, `Looking_Back`, `Side_Talking`, `Sleeping`, `Using_Mobile_Phone`), which hides untracked subdirectories matching those names anywhere in the tree during `git status` (left untouched to avoid altering workspace git behavior unasked).

---

## 9. Exact Next Steps for Human Review & Dataset Quality Assurance

1. **Assign Human Reviewer(s):** Designate one or more reviewers to inspect the `11` flagged images independently using [quality_assurance/HUMAN_REVIEW_PROTOCOL.md](../quality_assurance/HUMAN_REVIEW_PROTOCOL.md).
2. **Complete the 6-Point Inspection & Record Decisions:** For each row in [quality_assurance/REVIEW_TRACKER.csv](../quality_assurance/REVIEW_TRACKER.csv), view the full-resolution image alongside its `.txt` file and record `verified_activity_class`, `verified_visible_student_count`, `verified_target_activity_count`, `annotation_consistency`, `final_decision` (`APPROVED`, `REPLACE`, or `HUMAN CONFIRMATION`), `reviewer_comments`, and `review_date`.
3. **Resolve Policy Confirmations:** For `HUMAN CONFIRMATION` items (especially `looking_back_003.jpg`, `side_talking_006.jpg`, `side_talking_009.jpg`), obtain project-lead sign-off and document the ruling in [quality_assurance/REVIEW_DECISIONS.md](../quality_assurance/REVIEW_DECISIONS.md).
4. **Execute Approved Replacements & Provenance Verification:** Quarantine any confirmed `REPLACE` images into a new versioned backup directory, acquire real classroom replacements (prioritizing `Looking_Back` and `Attending` to reduce AI-vs-real domain bias), verify host-page licenses/attributions/consents for all retained public images, and resolve `looking_back_003.jpg` if retained.
5. **Publish Post-QA Dataset Version & Split Manifest:** Update a new validated revision of `student_activity_dataset.csv`, verify `attending_001` consistency if re-reviewed, and generate a **grouped stratified split** honoring scene-leakage constraints (`attending_003.jpeg` + `attending_005.jpeg`, etc.) per [audit/PRE_TRAINING_READINESS.md](../audit/PRE_TRAINING_READINESS.md).
