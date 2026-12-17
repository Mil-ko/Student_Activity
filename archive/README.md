# Archive Directory

This directory preserves superseded v1 audit artifacts and pre-replacement dataset backups so historical decisions and provenance remain auditable without cluttering the active deliverable directories.

## Contents

### 1. [v1_audit/](v1_audit/) — Superseded First-Pass Visual Audit
Moved from `audit/` because it evaluated the **initial v1 50-image corpus** (`29` approved, `12` replace, `9` reject) prior to the v2 image replacement pass.
- [v1_audit/AUDIT_REPORT.md](v1_audit/AUDIT_REPORT.md): v1 visual audit summary (21 images flagged for replacement/rejection).
- [v1_audit/audit_report.csv](v1_audit/audit_report.csv): 50-row per-image v1 audit table (byte-for-byte unchanged).
- [v1_audit/contact_sheets/](v1_audit/contact_sheets/): 5 v1 contact sheets (`Attending`, `Looking_Back`, `Side_Talking`, `Using_Mobile_Phone`, `Sleeping`).

### 2. [backups/](backups/) — Historical Image & Metadata Backups
Moved from root `backups/` unchanged (all image files and v1 metadata preserved byte-for-byte):
- [backups/Student_Activity_Corpus_v1_backup/](backups/Student_Activity_Corpus_v1_backup/): Full v1 50-image corpus plus original 8-column `metadata.csv` prior to replacements.
- [backups/replaced_v1/](backups/replaced_v1/): The 21 v1 images (`3` Attending, `7` Looking_Back, `5` Side_Talking, `5` Using_Mobile_Phone, `1` Sleeping) replaced during v2 curation.
- [backups/replaced_v2/](backups/replaced_v2/): The 4 `Side_Talking` images (`001`, `005`, `008`, `010`) superseded by curated upgrades during v2 refinement.
- [backups/unused_candidates/](backups/unused_candidates/): 2 unused Gemini-generated candidate images (`Gemini_Generated_Image_94a8470cdf97a0db (4).jpeg`, `(5).jpeg`).

## Current Authoritative References
Do **not** train on or cite `archive/` files as the active dataset. For the active 50-image dataset, schema, and quality status, refer to:
- [README.md](../README.md)
- [Student_Activity_Corpus/student_activity_dataset.csv](../Student_Activity_Corpus/student_activity_dataset.csv)
- [audit/FINAL_CSV_VALIDATION_REPORT.md](../audit/FINAL_CSV_VALIDATION_REPORT.md)
- [quality_assurance/HUMAN_REVIEW_PROTOCOL.md](../quality_assurance/HUMAN_REVIEW_PROTOCOL.md)
