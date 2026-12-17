# Individual Human Review Package #01: `attending_008.jpg`

> [!IMPORTANT]
> **Status:** `needs_manual_review` (Pending Human Visual Verification)  
> **Canonical Original Files (Read-Only):** [Student_Activity_Corpus/Attending/attending_008.jpg](../../../Student_Activity_Corpus/Attending/attending_008.jpg) · [labels/Attending/attending_008.txt](../../../labels/Attending/attending_008.txt)  
> **Package Copies (SHA-256 Verified Identical):** [attending_008.jpg](attending_008.jpg) · [attending_008.txt](attending_008.txt) · [metadata.json](metadata.json)

---

## 1. Visual Preview (Original Image)

![attending_008.jpg](../../../Student_Activity_Corpus/Attending/attending_008.jpg)

- **Original Image Path:** `Student_Activity_Corpus/Attending/attending_008.jpg` (SHA-256: `c9978637c5f8156b38338bbbe095d266ed5c68ce536473354666ec75a018caec`)
- **Original Annotation Path:** `labels/Attending/attending_008.txt` (SHA-256: `9e562037224276dd3aebbe04b29a12a25d36eee1f9462e5a35fc573e285c60e5`)

---

## 2. Original Manual-Review Reason (`labels/MANUAL_REVIEW.md`)

- **Assigned Class:** `Attending`
- **Class Consistency Status:** `Consistent`
- **Original Manual-Review Reason:** Multi-class interference and notable occlusion: although the dominant classroom behavior supports Attending, a partially occluded student in the bottom-left foreground visibly holds an illuminated smartphone (with another phone resting on the desk), an occluded lower-left-tier student has an ambiguous downward-bowed head, and several foreground students are viewed strictly from behind or cropped at edges so direct gaze cannot be confirmed.

*(Advisory Context Only: Preliminary independent visual notes are recorded in [audit/MANUAL_REVIEW_RESULTS.md](../../../audit/MANUAL_REVIEW_RESULTS.md). Reviewers must inspect the full-resolution image and `.txt` annotation independently before recording a final decision in [REVIEW_TRACKER.csv](../../REVIEW_TRACKER.csv).)*

---

## 3. Relevant Metadata Fields

### Consolidated Dataset CSV (`Student_Activity_Corpus/student_activity_dataset.csv`)

| Field | Value |
|---|---|
| `image_id` | `attending_008` |
| `image_filename` | `attending_008.jpg` |
| `activity_class` | `Attending` |
| `image_width` × `image_height` (`image_format`) | `864` × `576` (`JPG`) |
| `source_type` | `Real photograph (Public web)` |
| `source` | `Public CC web (http://durham.autism-uni.org/wp-content/uploads/2020/07/78815.jpg)` |
| `creator` | `unknown` |
| `license_code` | `unknown` |
| `session_id` | `public_batch_02` |
| `number_of_visible_students` | `needs_manual_review` |
| `number_of_students_showing_target_activity` | `needs_manual_review` |
| `review_status` | `needs_manual_review` |
| `class_consistency` | `Consistent` |
| `manual_review_required` | `true` |
| `camera_perspective` | Wide-angle elevated view from the rear/upper-left side behind the foreground curved desk row, looking forward and across the curved tiered seating toward the front lectern and projection screens. |
| `lighting_conditions` | Bright, even indoor artificial lighting from recessed overhead ceiling fixtures and wall sconces, producing slight glare on desks and washing out fine text detail on the bright projection screens. |

### Original Baseline Comparison (`Student_Activity_Corpus/metadata.csv`)

| Baseline Field | `metadata.csv` Value |
|---|---|
| `review_status` | `approved` *(stale historical baseline prior to review flagging)* |
| `number_of_visible_students` | `needs_manual_review` |
| `number_of_students_showing_target_activity` | `needs_manual_review` |
| `source` | `Public CC web (http://durham.autism-uni.org/wp-content/uploads/2020/07/78815.jpg)` |
| `session_id` | `public_batch_02` |

---

## 4. Corresponding Annotation Text (`labels/Attending/attending_008.txt`)

```text
Image Filename: attending_008.jpg
Assigned Class: Attending

Detailed Visual Description:
Wide-angle view of a curved, tiered university lecture hall during a presentation. At the front center, an instructor stands upright behind a wooden lectern facing the audience, while two large projection screens (front wall and upper-left wall) display bright, low-contrast presentation slides. Approximately 31 to 35 students sit along curved wooden desks in three main visible groupings (left-side tiers, foreground arc, and right-side tiers), with inner front-row seats left unoccupied. Across the left-side tiered rows (~15 to 17 individuals), nearly all visible students sit upright facing right/front-right toward the standing instructor and front screen, with open laptops or notebooks/folders on the desks in front of them; one lower-tier student rests his chin on his hand while looking toward the presenter, whereas an adjacent partially occluded student has a downward-bowed head. Across the right-side curved rows (~6 students), students face left/front-left toward the instructor, desk papers, and laptops; one foreground-right student actively types with both hands on an open silver laptop, while a student further forward in the same tier rests their chin on one hand while looking toward the presenter. In the foreground curved rows (~11 individuals, several seen from behind or cropped at the frame edge), the far-left student turns his head right toward the presenter behind an open laptop, and central foreground students face forward toward open laptops and a tablet. However, at the bottom-left foreground desk, a hand belonging to a partially occluded student behind an open silver laptop visibly holds a small illuminated smartphone, while a second smartphone lies face-up on the desk beside a laptop and black external device.

Number of Visible Students:
Approximately 31 to 35 visible students (plus 1 standing instructor at the front lectern, and 1 individual in formal attire at the far front-left whose student vs. staff/observer role is uncertain); exact count is uncertain because several foreground individuals are heavily cropped at the bottom and right edges and multiple students in the foreground-left and upper-left tiers are partially occluded by open laptops or adjacent peers.

Primary Student's Posture:
Upright seated lecture posture across the tiered rows, with forearms resting on curved desks, hands positioned on laptop keyboards or desk materials, and at least two students leaning slightly forward with a chin resting on one hand while watching the front.

Head Orientation:
Most visible students in the left-side and right-side tiered banks direct their heads and gazes toward the standing presenter and front projection screen (right/front-right on the left bank; left/front-left on the right bank). Foreground-center students and active laptop users direct their heads forward or slightly downward toward their laptops, tablets, or notebooks. Exceptions include one partially occluded student in the lower-left tier with a downward-bowed head and the partially occluded bottom-left foreground student whose head angles downward behind a laptop lid near the hand-held phone.

Body Orientation:
Students' torsos are aligned with the semicircular desk tiers: left-bank students have torsos angled right/front-right toward the center floor and front wall; right-bank students have torsos angled left/front-left toward the center floor; foreground-arc students have torsos facing forward away from the camera toward their desks and the front of the hall. In several left-bank and far-left foreground students, torsos remain angled squarely toward their curved desks/laptops while heads turn slightly further toward the presenter.

Visible Behavior and Evidence Supporting Assigned Class:
An instructor stands actively facing the class behind the front lectern; both projection screens are powered on displaying slides; multiple open laptops with active screens, notebooks/papers, and a tablet are open on student desks; a foreground-right student actively types on a laptop; and the overwhelming majority of visible students sit upright with bodies and heads oriented toward the presenter, front screen, or study materials without visible off-task peer conversation or sleeping.

Classroom Environment:
Curved, tiered university lecture hall featuring continuous light-wood desks, red padded seats arranged in semicircular rows, a carpeted central floor, light walls with horizontal wood trim, exposed ceiling wood beams, recessed circular lights, three ceiling-mounted projectors, two large wall-mounted projection screens, front whiteboards, double wooden doors at front-left, and a single wooden door with a wall clock at front-right.

Camera Perspective and Angle:
Wide-angle elevated view from the rear/upper-left side behind the foreground curved desk row, looking forward and across the curved tiered seating toward the front lectern and projection screens.

Lighting Conditions:
Bright, even indoor artificial lighting from recessed overhead ceiling fixtures and wall sconces, producing slight glare on desks and washing out fine text detail on the bright projection screens.

Image-Specific Characteristics:
Wide-angle framing captures an entire amphitheater lecture hall; foreground figures are viewed largely from behind or cropped at the bottom/right edges, middle and upper-left students appear at small scale with partial overlap, and intense overhead illumination/screen brightness washes out text contrast on both projection screens.

Ambiguities or Limitations:
1) Localized multi-class interference: at the bottom-left foreground desk, a partially occluded student holds a small illuminated rectangular smartphone in hand next to an open silver laptop, and a second phone rests face-up on the desk; the student's face is partly obscured behind the laptop screen, so direct gaze on the held phone cannot be fully verified. 2) Rear-view and edge cropping occlusion: multiple foreground bottom-center students are viewed strictly from behind (preventing direct observation of gaze/facial focus on their laptops/tablet), and individuals at the bottom-left, bottom-center, and far-right borders are cropped. 3) Left-tier occlusion: one student beside/behind the chin-resting student in the lower-left tier has a downward-bowed head mostly occluded by the adjacent student, leaving their exact activity ambiguous, and upper-left corner students partially overlap. 4) Role ambiguity: an individual seated at the far front-left end in formal attire may be a mature student, teaching assistant, or observer.

Class-Consistency Assessment:
Status: Consistent
Consistent for the dominant whole-classroom activity: the standing instructor actively presenting at the front lectern, two illuminated projection screens, and the forward/presenter- or laptop/notebook-directed posture and orientation of the vast majority of visible students across all seating banks provide clear visual support for Attending. Manual review is flagged due to localized multi-class interference (one partially occluded student in the bottom-left foreground holding an illuminated smartphone) and notable rear-view/cropping occlusion in the foreground and lower-left tier.

Manual Review Required: Yes — Multi-class interference and notable occlusion: although the dominant classroom behavior supports Attending, a partially occluded student in the bottom-left foreground visibly holds an illuminated smartphone (with another phone resting on the desk), an occluded lower-left-tier student has an ambiguous downward-bowed head, and several foreground students are viewed strictly from behind or cropped at edges so direct gaze cannot be confirmed.
```

---

## 5. Human Reviewer Assessment Checklist

Follow [HUMAN_REVIEW_PROTOCOL.md](../../HUMAN_REVIEW_PROTOCOL.md) and record the verified findings in [REVIEW_TRACKER.csv](../../REVIEW_TRACKER.csv):

- [ ] Is the assigned activity class (`Attending`) visually correct?
- [ ] Can the visible students be counted reliably (or should `needs_manual_review` remain)?
- [ ] Is `number_of_students_showing_target_activity` (`needs_manual_review`) accurate?
- [ ] Does `detailed_description` accurately represent the photograph?
- [ ] Are `camera_perspective` and `lighting_conditions` reasonable?
- [ ] Does `labels/Attending/attending_008.txt` agree with the image (`annotation_consistency`)?
- [ ] Assign `final_decision`: `APPROVED`, `REPLACE`, or `HUMAN CONFIRMATION` in [REVIEW_TRACKER.csv](../../REVIEW_TRACKER.csv).
