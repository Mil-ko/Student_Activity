# Phase 2 — Two-Image Approval & Candidate Replacement Report

**Date:** December 17, 2026  
**Reviewer / Owner Sign-Off:** `Mil-ko (Dataset Owner)`  
**Scope:**
1. Record formal approval for the `2` `[KEEP]` flagged images (`attending_008.jpg`, `side_talking_010.jpg`) and `REPLACE` decisions for the remaining `9` flagged images.
2. Source, visually inspect, and stage replacement candidates for all `9` remaining flagged images under [quality_assurance/replacement_candidates/](../quality_assurance/replacement_candidates/).

---

## 1. Recorded Review Decisions (`11 / 11` Updated in Tracker)

Updated [quality_assurance/REVIEW_TRACKER.csv](../quality_assurance/REVIEW_TRACKER.csv), appended Decision Resolution Log in [quality_assurance/REVIEW_DECISIONS.md](../quality_assurance/REVIEW_DECISIONS.md), and updated [Student_Activity_Corpus/student_activity_dataset.csv](../Student_Activity_Corpus/student_activity_dataset.csv) while preserving [Student_Activity_Corpus/metadata.csv](../Student_Activity_Corpus/metadata.csv) byte-for-byte unchanged (`SHA-256: 0b524cbafbed04179b815093eddaab71e8e68c8dba5eb21e4210ea28a4baeb5f`).

| Outcome | Count | Image IDs | `student_activity_dataset.csv` State |
|---|---:|---|---|
| **Previously Approved Baseline** | 39 | All non-flagged rows | `review_status = approved`, `manual_review_required = false` |
| **Newly `APPROVED` (2026-12-17)** | 2 | `attending_008`, `side_talking_010` | `review_status = approved`, `manual_review_required = false`, `manual_review_reason = None` |
| **Marked `REPLACE` in Tracker (Pending Ingestion)** | 9 | `attending_010`, `looking_back_002`–`005`, `side_talking_003`, `006`, `009`, `sleeping_004` | Retained protected (`review_status = needs_manual_review`, `manual_review_required = true`) until replacement swap-in is confirmed |
| **Total Active Dataset** | **50** | **`41` `approved` / `9` `needs_manual_review`** | All `50` canonical images and `.txt` labels preserved untouched |

---

## 2. Candidate Sourcing & Visual Screening Summary

- **Real Public CC Searches:** Queried Wikimedia Commons API, Openverse API, and web search across `Attending`, `Looking_Back`, `Side_Talking`, and `Sleeping`, screening `140+` downloaded raw candidates visually and pruning off-topic/low-quality/posed hits down to `7` verified Creative Commons real photographs (`CC BY 4.0`, `CC BY-SA 4.0`, `CC BY 2.0`, `CC BY`).
- **Local Unused Gemini Candidates:** Inspected and promoted `2` clean classroom `Side_Talking` images from [archive/backups/unused_candidates/](../archive/backups/unused_candidates/) (`(4).jpeg` and `(5).jpeg`).
- **Synthetic `Looking_Back` Candidates:** Because public CC repositories yielded zero unambiguous real classroom `Looking_Back` photos, generated and visually verified `4` defect-free `Nano Banana` candidates with uniform forward desk alignment, normal hands/chairs, and clear `140°–170°` backward head/torso turns.

### Curated Staged Deliverables
- **Visual Overview Sheet:** [quality_assurance/contact_sheets/replacement_candidates_contact_sheet.png](../quality_assurance/contact_sheets/replacement_candidates_contact_sheet.png)
- **Full Candidate Index & Provenance:** [quality_assurance/replacement_candidates/CANDIDATE_REPLACEMENTS.md](../quality_assurance/replacement_candidates/CANDIDATE_REPLACEMENTS.md)
- **Structured Manifest (Hashes, URLs, Creators, Licenses):** [quality_assurance/replacement_candidates/candidates_manifest.json](../quality_assurance/replacement_candidates/candidates_manifest.json)

---

## 3. Exact Next Steps (Pending Owner Confirmation)

1. Visually inspect [replacement_candidates_contact_sheet.png](../quality_assurance/contact_sheets/replacement_candidates_contact_sheet.png) and confirm the `9` primary replacement picks (or choose any of the `4` listed real CC backup options in [CANDIDATE_REPLACEMENTS.md](../quality_assurance/replacement_candidates/CANDIDATE_REPLACEMENTS.md)).
2. Once confirmed, execute the corpus swap-in:
   - Archive the `9` replaced images into `archive/backups/replaced_v3/` (never deleting history).
   - Copy the `9` confirmed replacements into `Student_Activity_Corpus/<Class>/` keeping sequential IDs (`attending_010.jpg`, `looking_back_002.jpg`–`005.jpg`, `side_talking_003.jpg`, `006.jpg`, `009.jpg`, `sleeping_004.jpg`).
   - Run visual `.txt` annotation (`scripts/auto_label_workflow.py`) on the `9` newly ingested images.
   - Regenerate v3 contact sheets and update `student_activity_dataset.csv` with verified dimensions, URLs, creators, licenses, and `review_status = approved`.
