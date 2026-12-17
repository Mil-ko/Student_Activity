# Second-Stage Visual Dataset Audit Report (v2 — Post-Replacement)

> [!NOTE]
> **Historical Point-in-Time Notice:** This report records the initial post-replacement contact-sheet screening (`50/50` approved at replacement time). Subsequent image-by-image vision inspection (`labels/*.txt`) and independent manual quality review ([MANUAL_REVIEW.md](../labels/MANUAL_REVIEW.md), [MANUAL_REVIEW_RESULTS.md](MANUAL_REVIEW_RESULTS.md), and [FINAL_CSV_VALIDATION_REPORT.md](FINAL_CSV_VALIDATION_REPORT.md)) identified **`11` flagged images** (`39` approved, `11` `needs_manual_review`), which supersede the initial 50/50 approval count below. Backup paths below were updated to reflect archiving under `archive/backups/`.

**Dataset:** `Student_Activity_Corpus/` (50 images across 5 classes, 10 per class)  
**Update Date:** December 16, 2026  
**Backup Status:** Full pre-replacement corpus preserved at [Student_Activity_Corpus_v1_backup](../archive/backups/Student_Activity_Corpus_v1_backup), v1 replaced files archived at [replaced_v1](../archive/backups/replaced_v1), v2 `Side_Talking` replaced files archived at [replaced_v2](../archive/backups/replaced_v2), unused candidates moved to [unused_candidates](../archive/backups/unused_candidates), and original v1 audit reports archived under [archive/v1_audit/](../archive/v1_audit).

---

## 1. Updated Visual Contact Sheets (v2)

All five labeled v2 contact sheets (2×5 grid, 800×560 tiles) are saved under `audit/contact_sheets_v2/`:

1. **Attending (v2):** [Attending_contact_sheet_v2.jpg](file:///home/miko/Work/Student_Activity/audit/contact_sheets_v2/Attending_contact_sheet_v2.jpg)
2. **Looking_Back (v2):** [Looking_Back_contact_sheet_v2.jpg](file:///home/miko/Work/Student_Activity/audit/contact_sheets_v2/Looking_Back_contact_sheet_v2.jpg)
3. **Side_Talking (v2):** [Side_Talking_contact_sheet_v2.jpg](file:///home/miko/Work/Student_Activity/audit/contact_sheets_v2/Side_Talking_contact_sheet_v2.jpg)
4. **Using_Mobile_Phone (v2):** [Using_Mobile_Phone_contact_sheet_v2.jpg](file:///home/miko/Work/Student_Activity/audit/contact_sheets_v2/Using_Mobile_Phone_contact_sheet_v2.jpg)
5. **Sleeping (v2):** [Sleeping_contact_sheet_v2.jpg](file:///home/miko/Work/Student_Activity/audit/contact_sheets_v2/Sleeping_contact_sheet_v2.jpg)

Structured CSV audit table: [audit_report_v2.csv](file:///home/miko/Work/Student_Activity/audit/audit_report_v2.csv)  
Updated dataset metadata: [metadata.csv](file:///home/miko/Work/Student_Activity/Student_Activity_Corpus/metadata.csv)

---

## 2. Replacement Mapping (21 Replaced/Rejected → 21 New Unique Files, Sequentially Renumbered `001`–`010`)

| Class | Archived Original (`archive/backups/replaced_v1/`) | Current Sequential Filenames (`001`–`010`) | Source Type (Replacements) |
|---|---|---|---|
| `Attending` | `attending_004.jpg`, `attending_005.jpg`, `attending_007.jpg` | `attending_001.jpg` .. `010.jpg` (replacements at `008`–`010`) | 3 Public CC web photos |
| `Looking_Back` | `looking_back_001.jpg`, `004.jpg`, `005.jpg`, `006.jpg`, `007.jpg`, `008.jpg`, `010.png` | `looking_back_001.jpg` .. `010.jpg` (replacements at `004`–`010`) | 7 AI-generated (Nano Banana) |
| `Side_Talking` | `side_talking_001.jpg`, `004.jpg`, `007.jpg`, `009.jpg`, `010.jpg` (+ v2 `001, 005, 008, 010` at `replaced_v2`) | `side_talking_001.jpg` .. `010.jpg` (curated upgrades at `001, 005, 008, 010`) | 5 Public CC + 1 real camera frame + 3 Gemini AI |
| `Using_Mobile_Phone` | `using_mobile_phone_002.jpg`, `003.jpg`, `005.jpg`, `006.jpg`, `008.jpg` | `using_mobile_phone_001.jpg` .. `010.jpg` (replacements at `006`–`010`) | 4 Public CC web + 1 AI-generated |
| `Sleeping` | `sleeping_008.jpg` | `sleeping_001.jpg` .. `010.jpg` (replacement at `010`) | 1 Public CC web photo |

---

## 3. Dataset Statistics & Verification Summary

| Class | Total Images | Approved | Replace / Reject | Source Mix (AI-Generated / Public CC) |
|---|---:|---:|---:|---|
| `Attending` | 10 | **10** | 0 | 7 AI-generated / 3 Public CC |
| `Looking_Back` | 10 | **10** | 0 | 9 AI-generated / 1 Public CC |
| `Side_Talking` | 10 | **10** | 0 | 4 AI-generated / 6 Real classroom/public |
| `Using_Mobile_Phone` | 10 | **10** | 0 | 2 AI-generated / 8 Public CC |
| `Sleeping` | 10 | **10** | 0 | 3 AI-generated / 7 Public CC |
| **TOTAL** | **50** | **50 (100%)** | **0** | **25 AI-generated (50%) / 25 Real & Public (50%)** |

### Technical & Metadata Verification
- **Exact class balance:** 10 images per class (`50` total).
- **Exact duplicates:** `0` (verified via MD5 across all 50 files).
- **Missing dimensions / corrupted headers:** `0`.
- **Metadata fields (`metadata.csv`):** Preserved all 8 original fields (`image_filename`, `activity_class`, `image_width`, `image_height`, `image_format`, `source`, `session_id`, `review_status`) and added the two assignment-required count fields (`number_of_visible_students`, `number_of_students_showing_target_activity`), marking crowded/ambiguous scenes as `needs_manual_review` instead of inventing counts.

*(See [audit_report_v2.csv](file:///home/miko/Work/Student_Activity/audit/audit_report_v2.csv) for the full 50-row per-image evaluation.)*
