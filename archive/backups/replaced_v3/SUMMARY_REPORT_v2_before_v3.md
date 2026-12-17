# Automated Image-Reading & Labeling Summary Report

**Updated:** 2026-12-16 20:54:26 UTC  
**Vision Runtime:** Gemini 4 Hydrogen (via Antigravity `run_workflow` + `read_file`)  
**Processing Log:** `/home/miko/Work/Student_Activity/labels/processing_log.jsonl`

## Corpus Coverage

| Metric | Count |
|---|---:|
| Total corpus images | 50 |
| Total `.txt` labels saved on disk | 50 |
| Remaining unlabeled images | 0 |
| Flagged for manual review | 11 |
| Class-consistency concerns | 10 |
| Failed images (still unlabeled) | 0 |

### Class Breakdown

| Class | Total Images | Labeled | Remaining Unlabeled |
|---|---:|---:|---:|
| `Attending` | 10 | 10 | 0 |
| `Looking_Back` | 10 | 10 | 0 |
| `Side_Talking` | 10 | 10 | 0 |
| `Using_Mobile_Phone` | 10 | 10 | 0 |
| `Sleeping` | 10 | 10 | 0 |

## Latest Run Breakdown

- **Newly labeled:** 49
- **Skipped (existing approved label preserved):** 1
- **Failed:** 0

## Class-Consistency Concerns

| Image | Consistency Status | Assessment |
|---|---|---|
| `Attending/attending_010.jpg` | Contradictory / Ambiguous | Contradictory / Ambiguous: Behaviorally, the three seated individuals are oriented toward the standing presenter writing on the whiteboard, the rightmost participant visibly gazes directly at the presenter/board, and nobody interacts with nearby phones, tablets, or the closed laptop—cues consistent with attending a presentation. However, the scene depicts an office conference-room meeting setting (white conference table, conference speakerphone, mesh office chairs, and adult participants) rather than an unambiguous classroom with students, and rear-view occlusion hides the faces and eye gaze of two of the three seated participants. |
| `Looking_Back/looking_back_002.jpg` | Contradictory / Ambiguous | Although the foreground student is clearly turned away from his open notebook and forward-right desk orientation, the visible evidence for Looking_Back is contradictory and ambiguous. In classroom coordinates established by the four background students facing toward the camera, the foreground student's head remains in a front three-quarter view looking horizontally toward the left edge of the frame—resembling a lateral glance rather than turning backward toward the rear rows or peers behind him—and his gaze has no visible target. Combined with conflicting desk orientations between the foreground and background rows and the four background students displaying Attending behavior, the primary visual cues do not cleanly or unambiguously support Looking_Back. |
| `Looking_Back/looking_back_003.jpg` | Contradictory / Ambiguous | Clear, direct visual evidence of Looking_Back is present in the midground left-center student, whose head is turned sharply backward over his right shoulder toward the rear-right of the room while his seated body remains angled sideways/forward. However, at the whole-image level the scene contains mixed dominant activities and strong multi-class interference: the largest foreground action on the center-right is a student raising his left hand toward the lecturing teacher (Attending), six of the visible students face forward toward the chalkboard (Attending), and two foreground-left students turn roughly 90 degrees sideways across the aisle rather than backward. Because Attending cues are at least as visually dominant as the single Looking_Back subject, the primary whole-image activity is ambiguous. |
| `Looking_Back/looking_back_004.jpg` | Contradictory / Ambiguous | Contradictory / Ambiguous. Although the central foreground student turns her head roughly 90–110 degrees away from her front-left torso orientation and sits turned away from the desk behind her while gripping the chair backrest, direct visual cues conflict with Looking_Back. The classroom has no consistent forward-facing direction (students directly in front of the whiteboard face the camera, left-row students face the windows, and a middle-right student faces the whiteboard), making backward orientation ill-defined. Moreover, the central student's gaze is directed laterally/forward-right in a three-quarter view rather than toward rear students behind her, her chair geometry is spatially contradictory, and prominent competing activities appear in the same frame—specifically a clear Side_Talking pair immediately behind her in the middle-right and multiple Attending students writing or using laptops. |
| `Looking_Back/looking_back_005.jpg` | Contradictory / Ambiguous | Primary visual cues conflict with Looking_Back and reflect mixed dominant classroom activity. Although the center foreground student turns his head ~75–90 degrees over his right shoulder away from his desk and the front screen, his torso remains oriented forward, his head stops at a sideways orientation toward the right aisle/camera rather than facing the rear rows behind him, and his eye gaze points toward the viewer's right (side-front right toward empty desks/off-frame right) rather than backward toward the back of the classroom. No backward-directed gaze target or peer interaction is visible, while nearly all other visible students across the room are engaged in Attending (writing in notebooks or using laptops). |
| `Side_Talking/side_talking_003.jpg` | Contradictory / Ambiguous | Contradictory / Ambiguous: While three students clearly show active across-table conversational cues (open-mouth smiling/laughing, mutual gaze, and the right-foreground student's raised hand gesture over a notebook), the primary visual cues conflict with a clean classroom Side_Talking label. First, the environment depicts a collaborative small-group study table in a sunlit lounge/library-like space with no visible teacher, board, or forward-facing lecture orientation from which a student could turn sideways. Second, the interaction is a face-to-face group discussion across a shared table rather than lateral side-talking between adjacent seatmates. Third, the scene contains mixed dominant activities: the left-foreground and back-right students are looking downward at open books/notebooks (touching pages / holding pens) rather than conversing face-to-face, and the overall scene aligns more closely with collaborative group study than classroom Side_Talking. |
| `Side_Talking/side_talking_006.jpg` | Weak Evidence | Weak Evidence: Side-by-side peer interaction is plausible because the two foreground students sit close together at a shared table, the right-side student leans in and points at an open textbook page, and the left-side student angles her head sideways toward him with a responsive smile. However, direct visual evidence of active talking is weak and indirect—the right-side student's downward side profile obscures clear mouth movement (lips only faintly parted) and the left-side student is smiling silently with teeth together. Additionally, the scene takes place in an informal study lounge without an instructor or active class lesson (with another person reclining on a sofa in the background), indicating collaborative peer study rather than clear classroom Side_Talking. |
| `Side_Talking/side_talking_009.jpg` | Contradictory / Ambiguous | Although active face-to-face talking and conversational gesturing are unmistakably visible, the primary visual cues conflict with or create substantial ambiguity for 'Side_Talking'. Participants are not turning sideways toward an adjacent classmate during a forward-facing class; instead, the seating is arranged in two opposing rows facing each other across a table, with heads and torsos aligned forward toward opposite partners. Combined with folded desk name/prompt cards, handwritten notes, and an upright 'Vocabulary' notebook held toward the opposite row—plus adult-aged participants who may be instructors or adult learners—the scene appears to depict a structured face-to-face classroom speaking activity (overlapping with attending/task participation) rather than clear side-talking, and has no single primary student target. |
| `Side_Talking/side_talking_010.jpg` | Weak Evidence | Weak Evidence: Side_Talking is plausible for the prominent front-row pair because the left student turns her head ~65–75 degrees sideways away from the lecture toward her neighbor, leans slightly inward, and extends a pen toward the neighbor's open notebook while the neighbor shows a subtle smile with minimally parted lips. However, direct visual proof of talking specifically is subtle and indirect—the left student's mouth is closed, neither student makes face-to-face eye contact (both look downward at the right student's notebook), and the interaction could alternatively reflect silent collaborative note-pointing. Furthermore, the overwhelming majority of visible midground and rear students are clearly Attending, creating strong multi-class interference at the whole-image level. |
| `Sleeping/sleeping_004.jpg` | Contradictory / Ambiguous | The primary physical cues—firmly closed eyelids, relaxed face, head resting sideways on folded arms on the desk, and eyeglasses removed in front of the person—directly support the Sleeping activity. However, under the classroom-corpus consistency criteria, the sample is classified as 'Contradictory / Ambiguous' because the scene appears to depict an unrelated, non-classroom setting (a residential/home or private workspace featuring leaf-patterned curtains, a desk lamp, a personal camera box, a small toy, a bookshelf, and an adult-appearing subject with no peers or classroom cues). |

## Successfully Labeled Images

- `Attending/attending_001.jpg` -> `/home/miko/Work/Student_Activity/labels/Attending/attending_001.txt`
- `Attending/attending_002.png` -> `/home/miko/Work/Student_Activity/labels/Attending/attending_002.txt`
- `Attending/attending_003.jpeg` -> `/home/miko/Work/Student_Activity/labels/Attending/attending_003.txt`
- `Attending/attending_004.jpg` -> `/home/miko/Work/Student_Activity/labels/Attending/attending_004.txt`
- `Attending/attending_005.jpeg` -> `/home/miko/Work/Student_Activity/labels/Attending/attending_005.txt`
- `Attending/attending_006.jpg` -> `/home/miko/Work/Student_Activity/labels/Attending/attending_006.txt`
- `Attending/attending_007.jpg` -> `/home/miko/Work/Student_Activity/labels/Attending/attending_007.txt`
- `Attending/attending_008.jpg` -> `/home/miko/Work/Student_Activity/labels/Attending/attending_008.txt`
- `Attending/attending_009.jpg` -> `/home/miko/Work/Student_Activity/labels/Attending/attending_009.txt`
- `Attending/attending_010.jpg` -> `/home/miko/Work/Student_Activity/labels/Attending/attending_010.txt`
- `Looking_Back/looking_back_001.jpg` -> `/home/miko/Work/Student_Activity/labels/Looking_Back/looking_back_001.txt`
- `Looking_Back/looking_back_002.jpg` -> `/home/miko/Work/Student_Activity/labels/Looking_Back/looking_back_002.txt`
- `Looking_Back/looking_back_003.jpg` -> `/home/miko/Work/Student_Activity/labels/Looking_Back/looking_back_003.txt`
- `Looking_Back/looking_back_004.jpg` -> `/home/miko/Work/Student_Activity/labels/Looking_Back/looking_back_004.txt`
- `Looking_Back/looking_back_005.jpg` -> `/home/miko/Work/Student_Activity/labels/Looking_Back/looking_back_005.txt`
- `Looking_Back/looking_back_006.jpg` -> `/home/miko/Work/Student_Activity/labels/Looking_Back/looking_back_006.txt`
- `Looking_Back/looking_back_007.jpg` -> `/home/miko/Work/Student_Activity/labels/Looking_Back/looking_back_007.txt`
- `Looking_Back/looking_back_008.jpg` -> `/home/miko/Work/Student_Activity/labels/Looking_Back/looking_back_008.txt`
- `Looking_Back/looking_back_009.jpg` -> `/home/miko/Work/Student_Activity/labels/Looking_Back/looking_back_009.txt`
- `Looking_Back/looking_back_010.jpg` -> `/home/miko/Work/Student_Activity/labels/Looking_Back/looking_back_010.txt`
- `Side_Talking/side_talking_001.jpg` -> `/home/miko/Work/Student_Activity/labels/Side_Talking/side_talking_001.txt`
- `Side_Talking/side_talking_002.jpg` -> `/home/miko/Work/Student_Activity/labels/Side_Talking/side_talking_002.txt`
- `Side_Talking/side_talking_003.jpg` -> `/home/miko/Work/Student_Activity/labels/Side_Talking/side_talking_003.txt`
- `Side_Talking/side_talking_004.png` -> `/home/miko/Work/Student_Activity/labels/Side_Talking/side_talking_004.txt`
- `Side_Talking/side_talking_005.jpg` -> `/home/miko/Work/Student_Activity/labels/Side_Talking/side_talking_005.txt`
- `Side_Talking/side_talking_006.jpg` -> `/home/miko/Work/Student_Activity/labels/Side_Talking/side_talking_006.txt`
- `Side_Talking/side_talking_007.jpg` -> `/home/miko/Work/Student_Activity/labels/Side_Talking/side_talking_007.txt`
- `Side_Talking/side_talking_008.jpg` -> `/home/miko/Work/Student_Activity/labels/Side_Talking/side_talking_008.txt`
- `Side_Talking/side_talking_009.jpg` -> `/home/miko/Work/Student_Activity/labels/Side_Talking/side_talking_009.txt`
- `Side_Talking/side_talking_010.jpg` -> `/home/miko/Work/Student_Activity/labels/Side_Talking/side_talking_010.txt`
- `Using_Mobile_Phone/using_mobile_phone_001.jpg` -> `/home/miko/Work/Student_Activity/labels/Using_Mobile_Phone/using_mobile_phone_001.txt`
- `Using_Mobile_Phone/using_mobile_phone_002.jpg` -> `/home/miko/Work/Student_Activity/labels/Using_Mobile_Phone/using_mobile_phone_002.txt`
- `Using_Mobile_Phone/using_mobile_phone_003.jpg` -> `/home/miko/Work/Student_Activity/labels/Using_Mobile_Phone/using_mobile_phone_003.txt`
- `Using_Mobile_Phone/using_mobile_phone_004.jpg` -> `/home/miko/Work/Student_Activity/labels/Using_Mobile_Phone/using_mobile_phone_004.txt`
- `Using_Mobile_Phone/using_mobile_phone_005.jpg` -> `/home/miko/Work/Student_Activity/labels/Using_Mobile_Phone/using_mobile_phone_005.txt`
- `Using_Mobile_Phone/using_mobile_phone_006.jpg` -> `/home/miko/Work/Student_Activity/labels/Using_Mobile_Phone/using_mobile_phone_006.txt`
- `Using_Mobile_Phone/using_mobile_phone_007.jpg` -> `/home/miko/Work/Student_Activity/labels/Using_Mobile_Phone/using_mobile_phone_007.txt`
- `Using_Mobile_Phone/using_mobile_phone_008.jpg` -> `/home/miko/Work/Student_Activity/labels/Using_Mobile_Phone/using_mobile_phone_008.txt`
- `Using_Mobile_Phone/using_mobile_phone_009.jpg` -> `/home/miko/Work/Student_Activity/labels/Using_Mobile_Phone/using_mobile_phone_009.txt`
- `Using_Mobile_Phone/using_mobile_phone_010.jpg` -> `/home/miko/Work/Student_Activity/labels/Using_Mobile_Phone/using_mobile_phone_010.txt`
- `Sleeping/sleeping_001.jpg` -> `/home/miko/Work/Student_Activity/labels/Sleeping/sleeping_001.txt`
- `Sleeping/sleeping_002.jpg` -> `/home/miko/Work/Student_Activity/labels/Sleeping/sleeping_002.txt`
- `Sleeping/sleeping_003.jpg` -> `/home/miko/Work/Student_Activity/labels/Sleeping/sleeping_003.txt`
- `Sleeping/sleeping_004.jpg` -> `/home/miko/Work/Student_Activity/labels/Sleeping/sleeping_004.txt`
- `Sleeping/sleeping_005.jpg` -> `/home/miko/Work/Student_Activity/labels/Sleeping/sleeping_005.txt`
- `Sleeping/sleeping_006.jpg` -> `/home/miko/Work/Student_Activity/labels/Sleeping/sleeping_006.txt`
- `Sleeping/sleeping_007.jpg` -> `/home/miko/Work/Student_Activity/labels/Sleeping/sleeping_007.txt`
- `Sleeping/sleeping_008.jpg` -> `/home/miko/Work/Student_Activity/labels/Sleeping/sleeping_008.txt`
- `Sleeping/sleeping_009.jpg` -> `/home/miko/Work/Student_Activity/labels/Sleeping/sleeping_009.txt`
- `Sleeping/sleeping_010.jpg` -> `/home/miko/Work/Student_Activity/labels/Sleeping/sleeping_010.txt`

See `MANUAL_REVIEW.md` for the full list of images flagged for manual verification.
