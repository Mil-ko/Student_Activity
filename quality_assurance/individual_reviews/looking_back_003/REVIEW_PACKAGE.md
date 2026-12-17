# Individual Human Review Package #04: `looking_back_003.jpg`

> [!IMPORTANT]
> **Status:** `needs_manual_review` (Pending Human Visual Verification)  
> **Canonical Original Files (Read-Only):** [Student_Activity_Corpus/Looking_Back/looking_back_003.jpg](../../../Student_Activity_Corpus/Looking_Back/looking_back_003.jpg) · [labels/Looking_Back/looking_back_003.txt](../../../labels/Looking_Back/looking_back_003.txt)  
> **Package Copies (SHA-256 Verified Identical):** [looking_back_003.jpg](looking_back_003.jpg) · [looking_back_003.txt](looking_back_003.txt) · [metadata.json](metadata.json)

---

## 1. Visual Preview (Original Image)

![looking_back_003.jpg](../../../Student_Activity_Corpus/Looking_Back/looking_back_003.jpg)

- **Original Image Path:** `Student_Activity_Corpus/Looking_Back/looking_back_003.jpg` (SHA-256: `a00f001d7724bf284a937af6a000bbd0012339648f8e60675d159e925a66e95f`)
- **Original Annotation Path:** `labels/Looking_Back/looking_back_003.txt` (SHA-256: `757351234ca37c268f390aed8f27df368b4c591f22f97012bf12655da95f64ea`)

---

## 2. Original Manual-Review Reason (`labels/MANUAL_REVIEW.md`)

- **Assigned Class:** `Looking_Back`
- **Class Consistency Status:** `Contradictory / Ambiguous`
- **Original Manual-Review Reason:** Mixed dominant activities / multi-class interference: only one midground student clearly exhibits Looking_Back, while a prominent foreground student actively raises a hand (Attending), six visible peers face forward toward the teacher (Attending), and two foreground-left peers look ~90 degrees sideways across the aisle; additionally, one far-left student is heavily occluded and one bottom-right student is cropped to a partial head.

*(Advisory Context Only: Preliminary independent visual notes are recorded in [audit/MANUAL_REVIEW_RESULTS.md](../../../audit/MANUAL_REVIEW_RESULTS.md). Reviewers must inspect the full-resolution image and `.txt` annotation independently before recording a final decision in [REVIEW_TRACKER.csv](../../REVIEW_TRACKER.csv).)*

---

## 3. Relevant Metadata Fields

### Consolidated Dataset CSV (`Student_Activity_Corpus/student_activity_dataset.csv`)

| Field | Value |
|---|---|
| `image_id` | `looking_back_003` |
| `image_filename` | `looking_back_003.jpg` |
| `activity_class` | `Looking_Back` |
| `image_width` × `image_height` (`image_format`) | `960` × `640` (`JPG`) |
| `source_type` | `Real photograph (Public web)` |
| `source` | `Public CC/educational web & Wikimedia/Openverse (URL unknown)` |
| `creator` | `unknown` |
| `license_code` | `unknown` |
| `session_id` | `public_batch_01` |
| `number_of_visible_students` | `needs_manual_review` |
| `number_of_students_showing_target_activity` | `1` |
| `review_status` | `needs_manual_review` |
| `class_consistency` | `Contradictory / Ambiguous` |
| `manual_review_required` | `true` |
| `camera_perspective` | Rear-classroom eye-level (slightly elevated) perspective looking forward toward the front chalkboard, capturing most students from behind or in side profile while facing the teacher and the backward-looking midground student. |
| `lighting_conditions` | Bright, even indoor classroom lighting providing clear facial and postural visibility with soft shadows and minor specular sheen on the right-wall map. |

### Original Baseline Comparison (`Student_Activity_Corpus/metadata.csv`)

| Baseline Field | `metadata.csv` Value |
|---|---|
| `review_status` | `approved` *(stale historical baseline prior to review flagging)* |
| `number_of_visible_students` | `needs_manual_review` |
| `number_of_students_showing_target_activity` | `1` |
| `source` | `Public CC/educational web & Wikimedia/Openverse` |
| `session_id` | `public_batch_01` |

---

## 4. Corresponding Annotation Text (`labels/Looking_Back/looking_back_003.txt`)

```text
Image Filename: looking_back_003.jpg
Assigned Class: Looking_Back

Detailed Visual Description:
In the midground left-center, one seated student (white shirt) rotates his head sharply backward over his right shoulder to gaze toward the rear-right of the classroom/camera while his seated legs angle rightward into the aisle and his torso stays oriented partially sideways/forward; his hands and forearms are occluded below shoulder level. In the foreground center-right, a seated student facing forward raises his left arm high straight into the air with an open hand oriented toward the front to participate, while five additional students across the center-right and right columns sit facing forward toward the front chalkboard (one middle-right student rests a right arm on the desk). On the left side, the foreground-left student sits leaning slightly forward with a right forearm resting on a desk beside a red folder and turns her head ~90 degrees sideways to the right across the aisle; immediately ahead of her, an adjacent left-row student behind a desk with white paper and a pencil also turns her head sideways to the right (mouths closed, no visible peer conversation). An adult teacher stands at the front chalkboard holding eyeglasses in her right hand and looking toward the class. No mobile phones or laptops are visible.

Number of Visible Students:
Approximately 10 visible students (9 clearly identifiable across the left, center-right, and right columns, plus 1 heavily occluded dark-haired crown visible on the far left behind foreground peers and 1 partial head cropped at the bottom-right corner; additional seated students in the occluded far-left front area cannot be ruled out).

Primary Student's Posture:
Target Looking_Back student (midground left-center): seated on an orange chair with legs angled rightward out into the aisle, upper torso angled partially sideways/forward, and head turned sharply backward over his right shoulder; hands/arms below the shoulder are occluded. Competing foreground postures include a forward-facing center-right student with his left arm raised vertically, and a foreground-left student seated leaning slightly forward at a desk with her right forearm resting beside a folder.

Head Orientation:
Target Looking_Back student (midground left-center): head turned ~120-150 degrees backward over his right shoulder toward the rear-right/camera, clearly distinct from his forward/sideways torso. Foreground-left and adjacent middle-left students: heads turned ~90 degrees sideways to their right in right-side profile, looking across the aisle toward the center-right rather than forward or backward. Six students on the center-right and right sides: heads face straight forward toward the front chalkboard.

Body Orientation:
Target Looking_Back student (midground left-center): seated lower body and legs are angled rightward out into the center aisle, while his upper torso is oriented partially sideways/forward (right shoulder toward the aisle, back/left side toward the left-rear). Foreground-left student: torso faces forward toward her desk. Six students in the center-right and right columns: torsos face forward toward the chalkboard with backs toward the camera.

Visible Behavior and Evidence Supporting Assigned Class:
Clear, unobstructed rear-three-quarter facial view and eye gaze of the midground left-center student looking backward over his right shoulder toward the rear-right of the classroom, contrasted against his aisle-angled legs and sideways/forward torso; competing Attending cues from the foreground student's raised left hand, the teacher standing at the labeled chalkboard holding eyeglasses, and six forward-facing peers, plus sideways ~90-degree head turns by two left-row peers.

Classroom Environment:
Traditional classroom viewed from the rear toward a front green chalkboard featuring cursive topic notes ("If Someone in Your Family Has Cancer", "Definition", "Feelings", "Treatment"). Surrounding walls display educational posters and question-word cards on the left and right, student drawings along the top, a map of Europe on the right wall, and an audio playback unit on a front-right table. Student desks with under-desk book shelves and orange chairs with metal frames are arranged in columns facing the front.

Camera Perspective and Angle:
Rear-classroom eye-level (slightly elevated) perspective looking forward toward the front chalkboard, capturing most students from behind or in side profile while facing the teacher and the backward-looking midground student.

Lighting Conditions:
Bright, even indoor classroom lighting providing clear facial and postural visibility with soft shadows and minor specular sheen on the right-wall map.

Image-Specific Characteristics:
Sharp, evenly exposed color photograph with clear facial detail on the midground Looking_Back student and foreground-left profile, slight framing crop along the bottom edge affecting foreground desks/chairs and a partial head in the bottom-right corner.

Ambiguities or Limitations:
Mixed classroom behaviors across focal regions: while one midground left-center student clearly looks backward, the prominent foreground center-right student raises a hand toward the teacher (Attending), six visible peers face forward toward the chalkboard, and two foreground-left students turn sideways (~90 degrees right) rather than clearly backward. One far-left student is heavily occluded behind foreground peers (only the crown of dark hair is visible, making exact student count in that area uncertain), a foreground-right student is cropped to a partial head at the bottom-right edge, and the target Looking_Back student's lower arms/hands and immediate desk surface are occluded.

Class-Consistency Assessment:
Status: Contradictory / Ambiguous
Clear, direct visual evidence of Looking_Back is present in the midground left-center student, whose head is turned sharply backward over his right shoulder toward the rear-right of the room while his seated body remains angled sideways/forward. However, at the whole-image level the scene contains mixed dominant activities and strong multi-class interference: the largest foreground action on the center-right is a student raising his left hand toward the lecturing teacher (Attending), six of the visible students face forward toward the chalkboard (Attending), and two foreground-left students turn roughly 90 degrees sideways across the aisle rather than backward. Because Attending cues are at least as visually dominant as the single Looking_Back subject, the primary whole-image activity is ambiguous.

Manual Review Required: Yes — Mixed dominant activities / multi-class interference: only one midground student clearly exhibits Looking_Back, while a prominent foreground student actively raises a hand (Attending), six visible peers face forward toward the teacher (Attending), and two foreground-left peers look ~90 degrees sideways across the aisle; additionally, one far-left student is heavily occluded and one bottom-right student is cropped to a partial head.
```

---

## 5. Human Reviewer Assessment Checklist

Follow [HUMAN_REVIEW_PROTOCOL.md](../../HUMAN_REVIEW_PROTOCOL.md) and record the verified findings in [REVIEW_TRACKER.csv](../../REVIEW_TRACKER.csv):

- [ ] Is the assigned activity class (`Looking_Back`) visually correct?
- [ ] Can the visible students be counted reliably (or should `needs_manual_review` remain)?
- [ ] Is `number_of_students_showing_target_activity` (`1`) accurate?
- [ ] Does `detailed_description` accurately represent the photograph?
- [ ] Are `camera_perspective` and `lighting_conditions` reasonable?
- [ ] Does `labels/Looking_Back/looking_back_003.txt` agree with the image (`annotation_consistency`)?
- [ ] Assign `final_decision`: `APPROVED`, `REPLACE`, or `HUMAN CONFIRMATION` in [REVIEW_TRACKER.csv](../../REVIEW_TRACKER.csv).
