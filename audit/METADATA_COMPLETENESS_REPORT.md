# Metadata Completeness, Source Provenance & Licensing Report

**Evaluated File:** [metadata.csv](file:///home/miko/Work/Student_Activity/Student_Activity_Corpus/metadata.csv) (`50` records)  
**Comparison Sources:** Assignment PDF (Pages 3–5), [METADATA_AUDIT_REPORT.md](file:///home/miko/Work/Student_Activity/audit/METADATA_AUDIT_REPORT.md), [MANUAL_REVIEW_RESULTS.md](file:///home/miko/Work/Student_Activity/audit/MANUAL_REVIEW_RESULTS.md), and local download provenance logs in scratch (`candidates*/meta.json`, `wiki_classrooms/meta.json`, `bing*/meta.json`, `replacements*/meta.json`).

---

## 1. Field-Level Completeness Matrix (`50` Rows)

| Field | Populated Rows | Scientifically / Audit-Verified Accurate | Completeness Assessment |
|---|---:|---:|---|
| `image_filename` | 50 / 50 (100%) | 50 / 50 (100%) | Complete; unique filenames (`001`–`010` per class). |
| `activity_class` | 50 / 50 (100%) | 50 / 50 matches folders | Structurally 100% synced; semantically, `9` of `11` flagged rows require replacement or human confirmation ([MANUAL_REVIEW_RESULTS.md](file:///home/miko/Work/Student_Activity/audit/MANUAL_REVIEW_RESULTS.md)). |
| `image_width` | 50 / 50 (100%) | 50 / 50 (100%) | Complete and verified against headers. |
| `image_height` | 50 / 50 (100%) | 50 / 50 (100%) | Complete and verified against headers. |
| `image_format` | 50 / 50 (100%) | 50 / 50 (100%) | Complete (`48` `JPG`, `2` `PNG`). |
| `source` | 50 / 50 (100%) | **25 / 50 complete** (`AI`); **11 URLs-only**; **14 incomplete/generic** | **Major Gap:** `13` `public_batch_01` rows lack individual URLs in CSV; `24` public web photos + `1` video frame lack author/creator attribution and verified license strings in CSV. |
| `session_id` | 50 / 50 (100%) | 36 clear; `14` misnamed (`staged_batch_01`) | `staged_batch_01` actually contains AI-generated images (`Nano Banana`), not live-staged photographs. |
| `review_status` | 50 / 50 (100%) | **39 / 50 accurate** (`approved`) | **Stale on `11` flagged rows:** All `50` currently say `approved`, ignoring `MANUAL_REVIEW.md` (`11` flagged) and `MANUAL_REVIEW_RESULTS.md` (`6 REPLACE`, `3 HUMAN CONFIRMATION`). |
| `number_of_visible_students` | 50 / 50 (100%) (`18` ints, `32` `needs_manual_review`) | `46 / 50` consistent; **`4` discrepancies** | `attending_002.png` (`5`→`6`), `using_mobile_phone_008.jpg` (`3`→`4` w/ cropped leg), `sleeping_005.jpg` (`1`→`needs_manual_review`), `sleeping_008.jpg` (`2`→`needs_manual_review`). |
| `number_of_students_showing_target_activity` | 50 / 50 (100%) (`39` ints, `11` `needs_manual_review`) | `49 / 50` consistent; **`1` discrepancy** | `attending_002.png` (`5`→`6`). Uncertain counts appropriately remain `needs_manual_review`. |
| **Dedicated `license` & `creator` columns** | **0 / 50 (0%)** | N/A | **Missing schema columns** needed to cleanly fulfill Page 4–5 public-dataset citation and license verification requirements. |

---

## 2. Source Distribution by Class (`n = 50`)

| Activity Class | Total | AI-Generated (`Nano Banana` / `Gemini`) | Public Web w/ URL (`public_batch_02`) | Public Web Generic String (`public_batch_01`) | User Video Frame (`user_curated_batch_03`) |
|---|---:|---:|---:|---:|---:|
| `Attending` | 10 | 7 (`Nano Banana`) | 3 | 0 | 0 |
| `Looking_Back` | 10 | 9 (`Nano Banana`) | 0 | 1 | 0 |
| `Side_Talking` | 10 | 4 (`1 Nano Banana`, `3 Gemini`) | 3 | 2 | 1 |
| `Using_Mobile_Phone` | 10 | 2 (`Nano Banana`) | 4 | 4 | 0 |
| `Sleeping` | 10 | 3 (`Nano Banana`) | 1 | 6 | 0 |
| **Total** | **50** | **25 (50%)** | **11 (22%)** | **13 (26%)** | **1 (2%)** |

---

## 3. Public Image Provenance, URL, and Licensing Audit (`25` Non-AI Images)

### A. `public_batch_01` (`13` rows currently storing generic `"Public CC/educational web & Wikimedia/Openverse"`)
Cross-checking MD5 file hashes against preserved local scratch download logs (`candidates*/meta.json`, `bing*/meta.json`, `replacements*/meta.json`) recovered exact provenance for **`12` of `13`** images, leaving **`1` untraced**:

| Image | Recoverable from Local Scratch Logs? | Recorded URL / Provenance Found (MD5-Verified) | License / Creator Status |
|---|---|---|---|
| `Looking_Back/looking_back_003.jpg` | **No MD5 match** | None in local scratch logs (legacy initial batch) | **Missing URL, creator, & license** (flagged `HUMAN CONFIRMATION`). |
| `Side_Talking/side_talking_003.jpg` | Yes (`bing_candidates`) | `https://durham.autism-uni.org/wp-content/uploads/2020/06/74008-2048x1366.jpg` | Missing verified creator & license code (flagged `REPLACE`). |
| `Side_Talking/side_talking_004.png` | Yes (`bing_cc_round3`) | `https://appinventor.mit.edu/images/preface-students-engage.png` | Missing verified creator & license code (verify MIT App Inventor page). |
| `Using_Mobile_Phone/using_mobile_phone_002.jpg` | Yes (`bing_cc_round3`) | `https://technofaq.org/wp-content/uploads/2019/06/word-image-34-620x350.jpeg` | Missing verified creator & license code (Bing CC search result). |
| `Using_Mobile_Phone/using_mobile_phone_003.jpg` | Yes (`replacements_v2`) | `https://flatworldknowledge.lardbucket.org/books/success-in-college/section_10/e52fc45af17c1fbaedac2e138f0c2c21.jpg` | Missing verified creator & license code (open textbook resource). |
| `Using_Mobile_Phone/using_mobile_phone_004.jpg` | Yes (`replacements_r2`) | `https://childandfamilyblog.com/wp-content/uploads/2023/06/pexels-rdne-stock-project-6936070.jpg` | Filename references Pexels (`RDNE Stock project`); verify license on landing page. |
| `Using_Mobile_Phone/using_mobile_phone_005.jpg` | Yes (`bing_cc_round3`) | `https://live.staticflickr.com/5606/31170519992_4fc3bef510_b.jpg` | Flickr image; creator & exact CC license must be verified via Flickr ID `31170519992`. |
| `Sleeping/sleeping_004.jpg` | Yes (`candidates`, Openverse) | `https://www.flickr.com/photos/52436778@N00/2533808944` | **`by-nc-nd`** (NonCommercial-NoDerivs; creator handle `52436778@N00`; flagged `REPLACE`). |
| `Sleeping/sleeping_005.jpg` | Yes (`candidates2`, Openverse) | `https://www.flickr.com/photos/36575221@N00/524709483` | **`by-nc`** (NonCommercial; creator handle `36575221@N00`). |
| `Sleeping/sleeping_006.jpg` | Yes (`candidates2`, Openverse) | `https://www.flickr.com/photos/80883651@N00/305349712` | **`by-nc-nd`** (NonCommercial-NoDerivs; creator handle `80883651@N00`). |
| `Sleeping/sleeping_007.jpg` | Yes (`candidates2`, Openverse) | `https://www.flickr.com/photos/21274174@N05/2128501604` | **`by-nc`** (NonCommercial; creator handle `21274174@N05`). |
| `Sleeping/sleeping_008.jpg` | Yes (`replacements_v2`) | `https://upload.wikimedia.org/wikipedia/commons/7/7e/Sleeping_students.jpg` | Wikimedia Commons file; exact license (`CC BY`/`CC0`/etc.) & author on file page needed. |
| `Sleeping/sleeping_009.jpg` | Yes (`bing_candidates`) | `https://upload.wikimedia.org/wikipedia/commons/thumb/d/de/Sleeping_while_studying.JPG/1280px-Sleeping_while_studying.JPG` | Wikimedia Commons file; exact license & author on file page needed. |

### B. `public_batch_02` (`11` rows with URL already recorded in `metadata.csv`)
All `11` rows already store exact direct image URLs in `metadata.csv`:
- `Attending/attending_008.jpg` (`durham.autism-uni.org`)
- `Attending/attending_009.jpg`, `010.jpg` (`opentextbc.ca`)
- `Side_Talking/side_talking_006.jpg` (`open.lib.umn.edu`)
- `Side_Talking/side_talking_007.jpg` (`live.staticflickr.com`)
- `Side_Talking/side_talking_009.jpg` (`cristinacabal.com`)
- `Using_Mobile_Phone/using_mobile_phone_006.jpg` (`4.bp.blogspot.com`), `007.jpg` (`intellectualtakeout.org`), `008.jpg` (`live.staticflickr.com`), `009.jpg` (`s3-us-west-2.amazonaws.com` Flickr mirror)
- `Sleeping/sleeping_010.jpg` (`c1.staticflickr.com`)

**Common gap across all `11` rows:** Retrieved under Bing's Creative Commons search filter (`filterui:license-L2_L3_L4_L5_L6_L7`), which does not return per-image author names or exact license subtypes (`CC BY` vs. `CC BY-SA` vs. `CC BY-NC` vs. `ND`). Each host page must be checked before external redistribution.

### C. User-Provided Video Frame (`1` row in `user_curated_batch_03`)
- `Side_Talking/side_talking_005.jpg`: Source preserves the original filename `owais-class-1_mp4-0014_jpg.rf.1ZMQfdaibzMofM1O7xn5.jpg`. Its `.rf.<hash>` naming pattern suggests an exported video frame (`owais-class-1.mp4`), but **original repository URL, dataset author, license, and student consent confirmation** are unrecorded.

---

## 4. Critical Licensing, Consent & Privacy Compliance Findings (`Assignment PDF`, Page 5)

1. **Non-Commercial & No-Derivatives (`by-nc`, `by-nc-nd`) Restrictions:** Four `Sleeping` images (`004`–`007`) already carry verified Openverse `CC BY-NC` or `CC BY-NC-ND` licenses. `NC` permits non-commercial academic coursework only; `ND` restricts redistributing cropped/modified derivatives (`sleeping_004` is also already recommended for `REPLACE` due to home-desk setting).
2. **Unverified Search-Filtered Images (`19` web images + `1` video frame):** Without checking the actual landing pages for exact license tags and authors, compatibility for any publication or external ZIP distribution beyond internal course submission cannot be certified.
3. **Identifiable Student / Minor Faces:** Multiple public photographs depict clearly identifiable faces (`looking_back_003`, `side_talking_004`, `005`, `006`, `007`, `009`, `using_mobile_phone_002`–`009`, `sleeping_006`–`010`). Per Page 5 of the assignment PDF: restrict dataset access strictly to coursework evaluation, avoid publishing identifiable faces in reports/slides, and do not publish externally without explicit permission.

---

## 5. Completeness Readiness Verdict

- **For Assignment Technical Schema (`10` fields + file integrity):** **Substantially Ready (`92%` clean)** — needs only the `4` student-count fixes and updating `review_status` (`approved` → `needs_review` on flagged items).
- **For Attribution, Licensing & Academic Submission Compliance:** **Incomplete (`Action Required`)** — backfill the `12` locally recovered `public_batch_01` URLs and `4` Openverse licenses into `metadata.csv`, trace or replace `looking_back_003.jpg` and verify `side_talking_005.jpg` provenance/consent, and verify per-URL licenses/creators on the remaining public web photos before submission.
