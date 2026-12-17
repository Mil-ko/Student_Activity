# Data Collection and Provenance

This document consolidates source collection batches, creator attribution, licensing status, and privacy/provenance gaps documented across [METADATA_AUDIT_REPORT.md](../audit/METADATA_AUDIT_REPORT.md), [METADATA_COMPLETENESS_REPORT.md](../audit/METADATA_COMPLETENESS_REPORT.md), [AUDIT_REPORT_V2.md](../audit/AUDIT_REPORT_V2.md), and [FINAL_CSV_VALIDATION_REPORT.md](../audit/FINAL_CSV_VALIDATION_REPORT.md).

---

## 1. Source Composition (`n = 50`)

The corpus is evenly split between synthetic classroom imagery (`25` images, `50%`) and real-world photographs (`25` images, `50%`):

| `source_type` | `creator` | `license_code` | Count | Share |
|---|---|---|---:|---:|
| `AI-generated photograph` | `Nano Banana (AI generator)` | `none (AI-generated)` | 22 | 44% |
| `AI-generated photograph` | `Gemini (AI generator)` | `none (AI-generated)` | 3 | 6% |
| `Real photograph (Public web)` | `unknown` | `unknown` | 20 | 40% |
| `Real photograph (Public web)` | `unknown` | `CC BY-NC-ND` | 2 | 4% |
| `Real photograph (Public web)` | `unknown` | `CC BY-NC` | 2 | 4% |
| `Real photograph (User classroom video frame)` | `unknown` | `unknown` | 1 | 2% |
| **Total** | | | **50** | **100%** |

---

## 2. Collection Batches (`session_id`)

| `session_id` | Count | Actual Origin | Notes / Known Naming Caveat |
|---|---:|---|---|
| `staged_batch_01` | 14 | **AI-generated (`Nano Banana`)** | **Naming Caveat:** Despite the batch ID `staged_batch_01`, all 14 images (`attending_001`–`007`, `looking_back_001`–`002`, `side_talking_002`, `using_mobile_phone_001`, `sleeping_001`–`003`) are synthetic AI-generated scenes, **not** live-staged photography. |
| `public_batch_01` | 13 | Real public web images | In original `metadata.csv`, stored only generic `"Public CC/educational web & Wikimedia/Openverse"`. MD5 matching against local download logs recovered URLs for **12 of 13** images in `student_activity_dataset.csv`; **1 image (`looking_back_003.jpg`) remains URL-unknown**. |
| `public_batch_02` | 11 | Real public web images | Direct image URLs recorded in both CSVs via Bing CC search filter (`filterui:license-L2_L3_L4_L5_L6_L7`). Specific license subtypes and legal creators remain `unknown`. |
| `ai_replacement_batch_02` | 8 | AI-generated (`Nano Banana`) | Generated during v2 cleanup (`looking_back_004`–`010`, `using_mobile_phone_010`). |
| `user_curated_batch_03` | 4 | Mixed (`3` Gemini AI + `1` user video frame) | Curated v2 upgrades in `Side_Talking`: `side_talking_001.jpg`, `008.jpg`, `010.jpg` (Gemini) and `side_talking_005.jpg` (user classroom video frame). |

---

## 3. Detailed Provenance of Real Photographs (`25` Images)

### A. Verified Openverse / Flickr Images (`4` Rows with Known Licenses)
Recovered via MD5 hash verification from local Openverse scratch logs (note: Flickr NSID handles exist in the URLs, e.g., `52436778@N00`, but legal creator names were not fabricated in `creator`):

| Image | Recorded URL in `student_activity_dataset.csv` | `license_code` | Status Note |
|---|---|---|---|
| `Sleeping/sleeping_004.jpg` | `https://www.flickr.com/photos/52436778@N00/2533808944` | `CC BY-NC-ND` | Also flagged `[REPLACE]` (home desk setting). |
| `Sleeping/sleeping_005.jpg` | `https://www.flickr.com/photos/36575221@N00/524709483` | `CC BY-NC` | Non-commercial coursework only. |
| `Sleeping/sleeping_006.jpg` | `https://www.flickr.com/photos/80883651@N00/305349712` | `CC BY-NC-ND` | Non-commercial, no-derivatives. |
| `Sleeping/sleeping_007.jpg` | `https://www.flickr.com/photos/21274174@N05/2128501604` | `CC BY-NC` | Non-commercial coursework only. |

### B. Remaining Recovered `public_batch_01` URLs (`8` Rows, License `unknown`)
- `Side_Talking/side_talking_003.jpg` (`durham.autism-uni.org`) — flagged `[REPLACE]`
- `Side_Talking/side_talking_004.png` (`appinventor.mit.edu`)
- `Using_Mobile_Phone/using_mobile_phone_002.jpg` (`technofaq.org`)
- `Using_Mobile_Phone/using_mobile_phone_003.jpg` (`flatworldknowledge.lardbucket.org`)
- `Using_Mobile_Phone/using_mobile_phone_004.jpg` (`childandfamilyblog.com`, filename references `pexels-rdne-stock-project-6936070.jpg`)
- `Using_Mobile_Phone/using_mobile_phone_005.jpg` (`live.staticflickr.com`, photo ID `31170519992`)
- `Sleeping/sleeping_008.jpg` (`upload.wikimedia.org/.../Sleeping_students.jpg`)
- `Sleeping/sleeping_009.jpg` (`upload.wikimedia.org/.../Sleeping_while_studying.JPG`)

### C. Untraced Public Web Image (`1` Row)
- `Looking_Back/looking_back_003.jpg` (`public_batch_01`): No MD5-matched download record exists in local scratch logs; `source` explicitly preserves `"Public CC/educational web & Wikimedia/Openverse (URL unknown)"`, `creator = unknown`, `license_code = unknown`. Currently flagged `[HUMAN CONFIRMATION]`.

### D. `public_batch_02` URLs (`11` Rows, License `unknown`)
Retrieved using Bing's Creative Commons search filter (`filterui:license-L2_L3_L4_L5_L6_L7`), which captures direct image URLs without returning exact author attribution or Creative Commons license variants (`CC BY`, `CC BY-SA`, `CC BY-NC`, `ND`, etc.):
- `Attending`: `attending_008.jpg` (`durham.autism-uni.org`), `009.jpg` & `010.jpg` (`opentextbc.ca`)
- `Side_Talking`: `side_talking_006.jpg` (`open.lib.umn.edu`), `007.jpg` (`live.staticflickr.com`), `009.jpg` (`cristinacabal.com`)
- `Using_Mobile_Phone`: `using_mobile_phone_006.jpg` (`4.bp.blogspot.com`), `007.jpg` (`intellectualtakeout.org`), `008.jpg` (`live.staticflickr.com`), `009.jpg` (`s3-us-west-2.amazonaws.com` Flickr mirror)
- `Sleeping`: `sleeping_010.jpg` (`c1.staticflickr.com`)

### E. User Classroom Video Frame (`1` Row)
- `Side_Talking/side_talking_005.jpg` (`user_curated_batch_03`): Preserves original filename `owais-class-1_mp4-0014_jpg.rf.1ZMQfdaibzMofM1O7xn5.jpg`. Its `.rf.<hash>` naming pattern indicates an exported classroom video frame (`owais-class-1.mp4`), but original repository URL, author, license, and participant consent confirmation remain `unknown`.

---

## 4. Provenance, Licensing, and Privacy Compliance Rules

1. **No Fabricated Attribution:** All `25` non-AI images retain `creator = unknown`, and `21` non-AI images without verified licenses retain `license_code = unknown`.
2. **Non-Commercial / No-Derivatives Constraints:** Verified Openverse images (`sleeping_004`–`007`) carry `CC BY-NC` or `CC BY-NC-ND` licenses, restricting use to non-commercial academic evaluation (`ND` forbids distributing modified/cropped derivatives).
3. **Host-Page Verification Before Redistribution:** Public images outside the `4` verified Openverse records must have their source landing pages verified for exact copyright/license permissions before any external redistribution or publication.
4. **Identifiable Student / Minor Faces:** Several public photographs depict clearly identifiable student faces (including `looking_back_003.jpg`, `side_talking_004.png`, `005.jpg`, `006.jpg`, `007.jpg`, `009.jpg`, `using_mobile_phone_002`–`009`, `sleeping_006`–`010`). Restrict dataset access strictly to academic coursework evaluation and do **not** publish identifiable faces in slides, papers, or public repositories without explicit institutional approval and participant consent.
