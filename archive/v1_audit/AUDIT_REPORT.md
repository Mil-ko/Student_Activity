# Second-Stage Visual Dataset Audit Report

> [!NOTE]
> **Archival Status (Superseded):** Archived at `archive/v1_audit/AUDIT_REPORT.md`. This report evaluates the **initial v1 50-image corpus** (`29 approved`, `12 replace`, `9 reject`) prior to the replacement pass documented in [AUDIT_REPORT_V2.md](../../audit/AUDIT_REPORT_V2.md) and the subsequent 50-image visual labeling review in [MANUAL_REVIEW.md](../../labels/MANUAL_REVIEW.md) and [FINAL_CSV_VALIDATION_REPORT.md](../../audit/FINAL_CSV_VALIDATION_REPORT.md). Only relocated link paths were updated upon archiving; all original v1 audit data is preserved intact.

**Dataset:** `Student_Activity_Corpus/` (50 images across 5 classes, 10 per class)  
**Audit Date:** December 16, 2026  
**Integrity Status:** All 50 original v1 images and [metadata.csv](../../Student_Activity_Corpus/metadata.csv) (see v1 backup at [archive/backups/Student_Activity_Corpus_v1_backup/](../backups/Student_Activity_Corpus_v1_backup)) were preserved untouched pending visual approval.

---

## 1. Visual Contact Sheets

All five labeled contact sheets (2×5 grid, 800×560 tiles) are archived under `archive/v1_audit/contact_sheets/`:

1. **Attending:** [Attending_contact_sheet.jpg](contact_sheets/Attending_contact_sheet.jpg)
2. **Looking_Back:** [Looking_Back_contact_sheet.jpg](contact_sheets/Looking_Back_contact_sheet.jpg)
3. **Side_Talking:** [Side_Talking_contact_sheet.jpg](contact_sheets/Side_Talking_contact_sheet.jpg)
4. **Using_Mobile_Phone:** [Using_Mobile_Phone_contact_sheet.jpg](contact_sheets/Using_Mobile_Phone_contact_sheet.jpg)
5. **Sleeping:** [Sleeping_contact_sheet.jpg](contact_sheets/Sleeping_contact_sheet.jpg)

Structured CSV version of the full audit: [audit_report.csv](audit_report.csv)

---

## 2. Image-by-Image Audit Summary

*(Full per-image attributes—`filename`, `current_class`, `behavior_clarity`, `visibility`, `occlusion_level`, `lighting_quality`, `perspective_quality`, `decision`, `reason`—are recorded in [audit_report.csv](audit_report.csv) and summarized below.)*

### Attending (`7 approved`, `2 replace`, `1 reject`)
| filename | current_class | behavior_clarity | visibility | occlusion_level | lighting_quality | perspective_quality | decision | reason |
|---|---|---|---|---|---|---|---|---|
| `attending_001.jpg` | Attending | High | Clear | Low | Good (evening fluorescent) | Good (front-side row) | **approved** | Clear note-taking and attention toward lecturer/screen. |
| `attending_002.png` | Attending | High | Clear | Low | Good (bright daylight) | Good (close-medium front) | **approved** | Clear attentive expressions and note-taking. |
| `attending_003.jpeg` | Attending | High | Clear | Moderate | Good (overcast daylight) | Good (elevated back-right) | **approved** | Whole class oriented toward lecturer at whiteboard. |
| `attending_004.jpg` | Attending | Moderate | Partially obscured | Moderate | Fair (vintage B&W) | Fair (rear-only) | **replace** | Historical 1940s B&W scan with thick black borders/margin text. |
| `attending_005.jpg` | Attending | Low | Partially obscured | High | Good (indoor) | Fair (crowded side) | **replace** | High clutter and mixed/ambiguous student orientations. |
| `attending_006.jpg` | Attending | High | Clear | Moderate | Good (fluorescent + daylight) | Good (side-front) | **approved** | Students clearly listening and taking notes facing whiteboard. |
| `attending_007.jpg` | Attending | Low | Partially obscured | High | Good (indoor hall) | Fair (wide overhead) | **reject** | Crowded STEM workshop; many participants turned away/distracted. |
| `attending_008.jpeg` | Attending | High | Clear | Moderate | Good (overcast daylight) | Good (back-left CCTV) | **approved** | Strong CCTV angle of students facing whiteboard. |
| `attending_009.jpg` | Attending | High | Clear | Moderate | Good (warm sunlit blinds) | Good (elevated front-right) | **approved** | Directional sunlight variation; students taking notes. |
| `attending_010.jpg` | Attending | High | Clear | Moderate | Good (dim evening room) | Good (back-right) | **approved** | Valuable low-light variation facing projector screen. |

### Looking_Back (`3 approved`, `2 replace`, `5 reject`)
| filename | current_class | behavior_clarity | visibility | occlusion_level | lighting_quality | perspective_quality | decision | reason |
|---|---|---|---|---|---|---|---|---|
| `looking_back_001.jpg` | Looking_Back | Low | Small/distant | Moderate | Good (daylight) | Fair (wide high CCTV) | **replace** | Only 1 small student turns back while ~30 others attend. |
| `looking_back_002.jpg` | Looking_Back | High | Clear | Moderate | Good (warm fluorescent) | Good (side-front) | **approved** | Front-row student clearly turns head and torso backward. |
| `looking_back_003.jpg` | Looking_Back | High | Clear | Low | Good (afternoon sun) | Good (close-medium front) | **approved** | Student clearly turns head sharply backward away from front. |
| `looking_back_004.jpg` | Looking_Back | Low | Small/distant | High | Good (fluorescent) | Poor (foreground focus) | **reject** | Foreground students are Attending/writing; target students tiny in back. |
| `looking_back_005.jpg` | Looking_Back | Low | Partially obscured | High | Good (indoor) | Fair (wide cluttered) | **replace** | Chaotic multi-activity room; looking-back cue is diluted. |
| `looking_back_006.jpg` | Looking_Back | Low | Unclear | Moderate | Good (daylight) | Poor (lab tables) | **reject** | Table group orientation with no clear front-of-room reference. |
| `looking_back_007.jpg` | Looking_Back | Low | Unclear | Low | Good (indoor) | Poor (square table) | **reject** | Students facing each other around square table; not looking back. |
| `looking_back_008.jpg` | Looking_Back | Low | Small/ambiguous | Moderate | Good (bright classroom) | Fair (wide side) | **reject** | Predominantly Attending classroom; target turn is too subtle. |
| `looking_back_009.jpg` | Looking_Back | High | Clear | Moderate | Good (indoor) | Good (mid-row angle) | **approved** | Student in white shirt clearly turns head back while teacher teaches. |
| `looking_back_010.png` | Looking_Back | Low | Clear faces | Low | Good (bright window) | Poor (posed for camera) | **reject** | Group posing and smiling directly at photographer, not natural class. |

### Side_Talking (`5 approved`, `3 replace`, `2 reject`)
| filename | current_class | behavior_clarity | visibility | occlusion_level | lighting_quality | perspective_quality | decision | reason |
|---|---|---|---|---|---|---|---|---|
| `side_talking_001.jpg` | Side_Talking | Moderate | Clear | Low | Good (indoor) | Fair (standing around laptop) | **replace** | Low resolution (500×333) and standing huddle rather than seated class. |
| `side_talking_002.jpg` | Side_Talking | High | Clear | Moderate | Good (bright window) | Good (elevated lecture hall) | **approved** | Pair in front-center clearly leaning sideways talking in lecture. |
| `side_talking_003.jpg` | Side_Talking | High | Clear | Low | Good (fluorescent) | Good (medium front) | **approved** | Two students at shared desk clearly turned sideways conversing. |
| `side_talking_004.jpg` | Side_Talking | Moderate | Clear | Moderate | Fair (vintage B&W) | Good (aisle angle) | **replace** | Vintage B&W print with white border; domain mismatch. |
| `side_talking_005.jpg` | Side_Talking | High | Clear | Low | Good (daylight) | Good (table level) | **approved** | High-res group of college students talking across study table. |
| `side_talking_006.png` | Side_Talking | High | Clear | Moderate | Good (indoor + projector) | Good (side-front row) | **approved** | Three foreground students turned sideways gesturing/talking in class. |
| `side_talking_007.jpg` | Side_Talking | Low | Small/blurry | Moderate | Good (indoor) | Fair (wide circle) | **reject** | Very low resolution (400×266); depicts seminar listening/reading. |
| `side_talking_008.jpg` | Side_Talking | High | Clear | Low | Good (indoor) | Good (medium desk) | **approved** | Two students leaning together conversing over laptop; background pair too. |
| `side_talking_009.jpg` | Side_Talking | Low | Small/distant | Moderate | Good (indoor) | Poor (conference wide) | **reject** | Formal debate/conference layout; side-talking not clearly visible. |
| `side_talking_010.jpg` | Side_Talking | Low | Background blurred | Moderate | Good (bright classroom) | Poor (wrong focal subject) | **replace** | Foreground sharp subject stares at camera; talking students blurred behind. |

### Using_Mobile_Phone (`5 approved`, `4 replace`, `1 reject`)
| filename | current_class | behavior_clarity | visibility | occlusion_level | lighting_quality | perspective_quality | decision | reason |
|---|---|---|---|---|---|---|---|---|
| `using_mobile_phone_001.jpg` | Using_Mobile_Phone | High | Clear | Low | Good (bright window) | Good (medium front-side) | **approved** | Student clearly holding smartphone in both hands looking at screen. |
| `using_mobile_phone_002.jpg` | Using_Mobile_Phone | Low | Small/distant | Moderate | Good (fluorescent) | Fair (wide high CCTV) | **replace** | Phone (~25px) is too small in 25+ student shot; overlaps visually with Attending. |
| `using_mobile_phone_003.jpg` | Using_Mobile_Phone | Low | Small/distant | Moderate | Good (bright daylight) | Fair (wide high CCTV) | **replace** | Phone is tiny in 35-student shot; indistinguishable from Attending wide shots. |
| `using_mobile_phone_004.jpg` | Using_Mobile_Phone | High | Clear | Low | Good (daylight) | Good (front-side depth) | **approved** | Foreground student clearly looking down at smartphone in both hands. |
| `using_mobile_phone_005.jpg` | Using_Mobile_Phone | Moderate | Clear | Low | Good (daylight) | Good (over-shoulder) | **replace** | Low resolution (380×380) and heavy blur; replace with sharper sample. |
| `using_mobile_phone_006.jpg` | Using_Mobile_Phone | Moderate | Partially occluded | Moderate | Good (daylight) | Good (side profile) | **replace** | Low resolution (334×500) and small flip phone partially occluded. |
| `using_mobile_phone_007.jpg` | Using_Mobile_Phone | High | Clear | Low | Good (daylight) | Good (front classroom) | **approved** | Student clearly holding and viewing open flip phone with peers behind. |
| `using_mobile_phone_008.jpg` | Using_Mobile_Phone | Moderate | Low-res/small | Low | Good (indoor) | Good (side angle) | **reject** | Extremely low resolution (240×320) and mixed tablet/phone devices. |
| `using_mobile_phone_009.jpg` | Using_Mobile_Phone | High | Clear | Low | Good (bright classroom) | Good (front desk) | **approved** | Student at classroom desk clearly holding smartphone in both hands. |
| `using_mobile_phone_010.jpg` | Using_Mobile_Phone | High | Clear | Low | Good (indoor) | Good (close side profile) | **approved** | College student clearly holding and viewing lit smartphone screen. |

### Sleeping (`9 approved`, `1 replace`, `0 reject`)
| filename | current_class | behavior_clarity | visibility | occlusion_level | lighting_quality | perspective_quality | decision | reason |
|---|---|---|---|---|---|---|---|---|
| `sleeping_001.jpg` | Sleeping | High | Clear | Low | Good (overcast daylight) | Good (medium front-left) | **approved** | Student in hoodie clearly asleep on folded arms beside note-taking peers. |
| `sleeping_002.jpg` | Sleeping | High | Clear | Moderate | Good (warm sunlight) | Good (elevated lecture hall) | **approved** | Student slumped forward asleep on arms; clear even at lecture-hall distance. |
| `sleeping_003.jpg` | Sleeping | High | Clear | Low | Good (dim evening room) | Good (medium side-front) | **approved** | Student leaning head on hand with eyes closed asleep; great low-light sample. |
| `sleeping_004.jpg` | Sleeping | High | Clear | Low | Good (bright window) | Good (close-up desk) | **approved** | Student clearly asleep on folded arms next to laptop and glasses. |
| `sleeping_005.jpg` | Sleeping | High | Clear | Low | Good (indoor) | Good (side lecture row) | **approved** | Student slumped asleep on tablet-arm lecture hall desk. |
| `sleeping_006.jpg` | Sleeping | Moderate | Face occluded by book | Moderate | Good (bright window) | Good (classroom side) | **approved** | Student slumped asleep sideways on desk; book over face adds occlusion diversity. |
| `sleeping_007.jpg` | Sleeping | High | Clear | Moderate | Good (indoor + window) | Good (front-row aisle) | **approved** | Multiple classroom students visibly asleep face-down on desks. |
| `sleeping_008.jpg` | Sleeping | Moderate | Faces hidden | Low | Poor (green-yellow cast) | Fair (front webcam) | **replace** | Severe green-yellow color cast, low res (500×375), unnatural uniform pose. |
| `sleeping_009.jpg` | Sleeping | High | Clear | Low | Good (indoor) | Good (side desk) | **approved** | High-res student sleeping face-down on folded arms on wooden desk. |
| `sleeping_010.jpg` | Sleeping | High | Clear | Low | Good (indoor) | Good (high overhead) | **approved** | Student in pink hoodie sleeping on desk; useful overhead angle. |

---

## 3. List of Rejected Images (`reject` — 9 total)

| Class | Filename | Reason |
|---|---|---|
| `Attending` | `attending_007.jpg` | Wrong context: crowded auditorium workshop with round tables where many participants are turned away or distracted. |
| `Looking_Back` | `looking_back_004.jpg` | Foreground students are clearly Attending/writing; target looking-back students are tiny in the far background. |
| `Looking_Back` | `looking_back_006.jpg` | Lab table group orientation with no clear front-of-room reference; ambiguous behavior. |
| `Looking_Back` | `looking_back_007.jpg` | Students seated around square lab table facing each other; does not depict turning backward from a lesson. |
| `Looking_Back` | `looking_back_008.jpg` | Predominantly Attending/reading classroom; single sideways glance is too subtle/ambiguous. |
| `Looking_Back` | `looking_back_010.png` | Group posing and smiling directly for photographer rather than natural classroom looking-back behavior. |
| `Side_Talking` | `side_talking_007.jpg` | Very low resolution (400×266) and depicts seminar listening/reading in a circle rather than side talking. |
| `Side_Talking` | `side_talking_009.jpg` | Formal conference/Model-UN layout; side-talking behavior is not clearly identifiable. |
| `Using_Mobile_Phone` | `using_mobile_phone_008.jpg` | Extremely low resolution (240×320) with mixed tablet/phone devices; insufficient visual detail. |

---

## 4. List of Images Requiring Replacement (`replace` — 12 total)

| Class | Filename | Reason |
|---|---|---|
| `Attending` | `attending_004.jpg` | Historical 1940s B&W scan with thick black film borders and handwritten margin text (domain mismatch). |
| `Attending` | `attending_005.jpg` | High clutter and mixed/ambiguous student orientations with no visible board or lecturer reference. |
| `Looking_Back` | `looking_back_001.jpg` | Only 1 small student turns back while ~30 others attend; weak signal for image-level classification. |
| `Looking_Back` | `looking_back_005.jpg` | Chaotic multi-activity room (students on floor/desks); target looking-back cue is diluted. |
| `Side_Talking` | `side_talking_001.jpg` | Low resolution (500×333) and students are standing huddled over a laptop rather than seated side-talking. |
| `Side_Talking` | `side_talking_004.jpg` | Vintage B&W print with white border (domain mismatch with modern color cameras). |
| `Side_Talking` | `side_talking_010.jpg` | Sharp foreground student stares straight at camera (not talking) while side-talking students are blurred behind. |
| `Using_Mobile_Phone` | `using_mobile_phone_002.jpg` | Phone (~25px) is too small in a 25+ student wide shot; visually almost indistinguishable from Attending. |
| `Using_Mobile_Phone` | `using_mobile_phone_003.jpg` | Phone is tiny in a 35-student wide shot; high confusion risk with Attending wide shots. |
| `Using_Mobile_Phone` | `using_mobile_phone_005.jpg` | Low resolution (380×380) and heavy background blur; replace with sharper modern classroom photo. |
| `Using_Mobile_Phone` | `using_mobile_phone_006.jpg` | Low resolution (334×500) and small feature phone partially occluded by hands/backpack. |
| `Sleeping` | `sleeping_008.jpg` | Severe greenish-yellow color cast, low webcam resolution (500×375), and unnaturally uniform pose. |

---

## 5. Updated Dataset Statistics (Pre-Cleanup vs. Post-Audit Approved Pool)

| Class | Current Count | Approved | Replace | Reject | Total Needing Replacement (`Replace + Reject`) | Source Mix (Current 10) |
|---|---:|---:|---:|---:|---:|---|
| `Attending` | 10 | **7** | 2 | 1 | **3** | 7 AI-staged / 3 Public |
| `Looking_Back` | 10 | **3** | 2 | 5 | **7** | 3 AI-staged / 7 Public |
| `Side_Talking` | 10 | **5** | 3 | 2 | **5** | 2 AI-staged / 8 Public |
| `Using_Mobile_Phone` | 10 | **5** | 4 | 1 | **5** | 3 AI-staged / 7 Public |
| `Sleeping` | 10 | **9** | 1 | 0 | **1** | 3 AI-staged / 7 Public |
| **TOTAL** | **50** | **29 (58%)** | **12 (24%)** | **9 (18%)** | **21 (42%)** | **18 AI-staged (36%) / 32 Public (64%)** |

### Key Takeaways for Next Stage
1. **`Sleeping` is nearly ready (9/10 approved)** and only needs **1** replacement (`sleeping_008.jpg`).
2. **`Attending` is strong (7/10 approved)** and needs **3** replacements (`attending_004.jpg`, `005.jpg`, `007.jpg`).
3. **`Side_Talking` (5/10 approved)** and **`Using_Mobile_Phone` (5/10 approved)** each need **5** cleaner, higher-resolution / closer-framed replacements.
4. **`Looking_Back` is the weakest class (3/10 approved)** and needs **7** clear replacements where the backward head/torso turn is unmistakable relative to the classroom front.
5. Note on source balance: **15 of the 18 AI-staged images** passed audit (83.3% approval rate), compared to **14 of 32 public web images** (43.8% approval rate). Once image-generation quota resets (or via staged volunteer photos / cleaner public datasets), replacing the 21 flagged images will give a high-quality, balanced 50-image corpus ready for splitting and training.
