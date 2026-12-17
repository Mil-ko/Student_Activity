# Individual Human Review Package #05: `looking_back_004.jpg`

> [!IMPORTANT]
> **Status:** `needs_manual_review` (Pending Human Visual Verification)  
> **Canonical Original Files (Read-Only):** [Student_Activity_Corpus/Looking_Back/looking_back_004.jpg](../../../Student_Activity_Corpus/Looking_Back/looking_back_004.jpg) · [labels/Looking_Back/looking_back_004.txt](../../../labels/Looking_Back/looking_back_004.txt)  
> **Package Copies (SHA-256 Verified Identical):** [looking_back_004.jpg](looking_back_004.jpg) · [looking_back_004.txt](looking_back_004.txt) · [metadata.json](metadata.json)

---

## 1. Visual Preview (Original Image)

![looking_back_004.jpg](../../../Student_Activity_Corpus/Looking_Back/looking_back_004.jpg)

- **Original Image Path:** `Student_Activity_Corpus/Looking_Back/looking_back_004.jpg` (SHA-256: `de4e4b0c3b87cf9409bba12e50154f8cb7c93a1b96e52390aec22ff266c194f3`)
- **Original Annotation Path:** `labels/Looking_Back/looking_back_004.txt` (SHA-256: `a14c698484e96782eccd38ba1c52c888966e5a0d979326526950125f74d61e8a`)

---

## 2. Original Manual-Review Reason (`labels/MANUAL_REVIEW.md`)

- **Assigned Class:** `Looking_Back`
- **Class Consistency Status:** `Contradictory / Ambiguous`
- **Original Manual-Review Reason:** Contradictory and ambiguous visual cues for Looking_Back: the classroom lacks a consistent front/back orientation, the central student's gaze points laterally/forward-right rather than backward toward rear peers, her chair posture exhibits a spatial anomaly, and prominent competing activities (a Side_Talking pair in the middle-right and Attending students at desks) appear in the frame.

*(Advisory Context Only: Preliminary independent visual notes are recorded in [audit/MANUAL_REVIEW_RESULTS.md](../../../audit/MANUAL_REVIEW_RESULTS.md). Reviewers must inspect the full-resolution image and `.txt` annotation independently before recording a final decision in [REVIEW_TRACKER.csv](../../REVIEW_TRACKER.csv).)*

---

## 3. Relevant Metadata Fields

### Consolidated Dataset CSV (`Student_Activity_Corpus/student_activity_dataset.csv`)

| Field | Value |
|---|---|
| `image_id` | `looking_back_004` |
| `image_filename` | `looking_back_004.jpg` |
| `activity_class` | `Looking_Back` |
| `image_width` × `image_height` (`image_format`) | `1152` × `864` (`JPG`) |
| `source_type` | `AI-generated photograph` |
| `source` | `AI-generated classroom dataset (Nano Banana)` |
| `creator` | `Nano Banana (AI generator)` |
| `license_code` | `none (AI-generated)` |
| `session_id` | `ai_replacement_batch_02` |
| `number_of_visible_students` | `needs_manual_review` |
| `number_of_students_showing_target_activity` | `1` |
| `review_status` | `needs_manual_review` |
| `class_consistency` | `Contradictory / Ambiguous` |
| `manual_review_required` | `true` |
| `camera_perspective` | Slightly elevated chest-to-eye-level medium-wide shot captured from the camera-left aisle area, looking diagonally across the desks toward the back-right whiteboard wall, placing the primary student prominently in the center foreground. |
| `lighting_conditions` | Bright, diffused natural daylight entering through the large left-side windows combined with even indoor ambient illumination, producing soft shadows toward the right and clear visibility of foreground and midground facial expressions, hand positions, and desk objects, with slightly softer background focus. |

### Original Baseline Comparison (`Student_Activity_Corpus/metadata.csv`)

| Baseline Field | `metadata.csv` Value |
|---|---|
| `review_status` | `approved` *(stale historical baseline prior to review flagging)* |
| `number_of_visible_students` | `needs_manual_review` |
| `number_of_students_showing_target_activity` | `1` |
| `source` | `AI-generated classroom dataset (Nano Banana)` |
| `session_id` | `ai_replacement_batch_02` |

---

## 4. Corresponding Annotation Text (`labels/Looking_Back/looking_back_004.txt`)

```text
Image Filename: looking_back_004.jpg
Assigned Class: Looking_Back

Detailed Visual Description:
In the center foreground, the primary female student sits on a chair positioned in front of a desk holding an open notebook and resting pen, adjacent to a desk section with an open laptop and a flat dark-screen smartphone lying untouched. Her torso is angled roughly 45 degrees toward the bottom-left (away from the desks behind her), with both arms extended forward and both hands gripping the top rim of the chair backrest positioned directly in front of her chest, while her legs extend down-left underneath the backrest. Her head is turned sharply to her left (viewer's right, ~90–110 degrees from her torso), placing her face in a three-quarter view directed laterally/forward-right toward the right edge of the frame with lips slightly parted and no visible peer along her immediate gaze line. Immediately behind her in the middle-right, two peers engage in direct Side_Talking: a male student in a dark hoodie holds a pen over a desk while angling his torso and gaze right toward a female peer in a grey sweater, whose torso faces the desk/whiteboard while she turns her head ~90 degrees left in profile to look directly back at him. On the left side, a male student faces upper-left toward the window holding a pen near a partially visible laptop while an adjacent open laptop faces outward/right with no user seated at it; beside him at the far-left edge, a partially cropped student faces upper-left with one hand resting against her chin. In the background, one student near the right window is seen from behind facing away near a desktop monitor, and three students in the back-right row sit in front of the whiteboard facing toward the camera—one working with both hands at an open laptop and two looking downward writing with pens in open notebooks.

Number of Visible Students:
9–10 (9 clearly visible students—including 1 partially cropped at the far-left edge, 1 partially cropped at the far-right edge, and 1 seen from behind near the right window—plus an anomalous pair of lower legs beneath a rear-right chair without a corresponding upper body)

Primary Student's Posture:
Seated on a chair in the center foreground in front of the center-right desk (facing away from it), with hips on the seat pan, torso angled roughly 45 degrees toward the bottom-left and leaning slightly toward the chair backrest positioned directly across her chest/abdomen; both forearms extend forward with both hands gripping the top edge of the backrest while her legs angle downward toward the bottom-left underneath the backrest.

Head Orientation:
The central foreground student's head is turned sharply to her left (viewer's right), rotated roughly 90–110 degrees relative to her front-left torso, showing a three-quarter view facing horizontally toward the right/forward-right side of the frame rather than backward into the rear rows, with slightly parted lips. In the middle-right pair, the hoodie-wearing student's head faces right toward his peer, while the opposite student turns her head ~90 degrees left from her desk-facing torso to look directly at him. Back-row and left-side students orient their heads downward or toward their notebooks, laptops, or windows.

Body Orientation:
The central foreground student's torso and shoulders are angled roughly 45 degrees toward the bottom-left (camera-left), facing directly into her chair backrest and away from the open-notebook desk behind her and the whiteboard wall. Elsewhere, body orientations conflict across the room: the two left-side students face upper-left toward the windows; the middle-right student (grey sweater) faces upper-right toward the whiteboard; her conversational partner (dark hoodie) angles his torso right toward her; the back-left student faces away toward the right window; and the three back-right students face forward toward the camera with their backs to the whiteboard.

Visible Behavior and Evidence Supporting Assigned Class:
Partial cues consistent with turning away include the central student gripping the backrest while facing away from the open-notebook desk behind her and turning her head ~90–110 degrees relative to her torso. Conflicting cues include: her torso facing camera-left rather than a shared classroom front; her head turned into a right-facing three-quarter view aimed laterally/forward-right rather than toward rear students; an impossible/contradictory chair configuration; the absence of any visible peer returning her gaze; no visible phone interaction (the flat smartphone on the desk behind her is untouched); and strong competing behaviors nearby—specifically mutual gaze and conversational head/torso orientation between the middle-right pair (Side_Talking) and focused pen-and-notebook or laptop work among left and back-row students (Attending).

Classroom Environment:
Indoor classroom furnished with rows of light-wood rectangular desks on grey metal legs, beige plastic-shell chairs, a tiled floor, a wall-mounted whiteboard with a marker tray on the upper-right wall, and large multi-pane brick-framed windows along the left wall. Active and idle study objects visible on desks include open notebooks, pens, open laptops, a rear desktop monitor, and an untouched flat smartphone. Desk and chair orientations vary inconsistently across rows rather than forming uniform forward-facing columns.

Camera Perspective and Angle:
Slightly elevated chest-to-eye-level medium-wide shot captured from the camera-left aisle area, looking diagonally across the desks toward the back-right whiteboard wall, placing the primary student prominently in the center foreground.

Lighting Conditions:
Bright, diffused natural daylight entering through the large left-side windows combined with even indoor ambient illumination, producing soft shadows toward the right and clear visibility of foreground and midground facial expressions, hand positions, and desk objects, with slightly softer background focus.

Image-Specific Characteristics:
Likely synthetic/AI-generated classroom scene exhibiting clear spatial and anatomical anomalies: (1) the central foreground student's chair backrest sits directly across her front torso while her thighs extend forward-left underneath the backrest and the seat pan sticks out behind her hips; (2) classroom rows face conflicting directions (including three students seated right in front of the whiteboard facing away from it toward the camera); (3) an anomalous pair of booted lower legs appears beneath a rear-right chair with no visible torso seated above it; and (4) an open laptop on the left-center desk faces outward toward an empty aisle/jacket-draped chair.

Ambiguities or Limitations:
1) Conflicting classroom front/back axis: students face four different directions across the room (toward the camera in front of the whiteboard, toward the left windows, toward the whiteboard in the middle-right, and toward the front-left in the foreground), leaving no consistent front/back reference frame. 2) Ambiguous gaze target and head angle: while the central foreground student turns her head ~90–110 degrees left relative to her front-left torso, her gaze aims laterally/forward-right (3/4 view toward the right edge or off-frame right) rather than backward toward rear peers, with no visible peer returning her gaze. 3) Anomalous seating geometry: her chair backrest is directly in front of her torso while her legs extend down-left underneath the backrest and the seat pan extends behind her, and an unattached pair of lower legs appears beneath a rear-right chair with no seated torso above it. 4) Multi-class interference: the middle-right pair clearly exhibits Side_Talking while left and rear students exhibit Attending.

Class-Consistency Assessment:
Status: Contradictory / Ambiguous
Contradictory / Ambiguous. Although the central foreground student turns her head roughly 90–110 degrees away from her front-left torso orientation and sits turned away from the desk behind her while gripping the chair backrest, direct visual cues conflict with Looking_Back. The classroom has no consistent forward-facing direction (students directly in front of the whiteboard face the camera, left-row students face the windows, and a middle-right student faces the whiteboard), making backward orientation ill-defined. Moreover, the central student's gaze is directed laterally/forward-right in a three-quarter view rather than toward rear students behind her, her chair geometry is spatially contradictory, and prominent competing activities appear in the same frame—specifically a clear Side_Talking pair immediately behind her in the middle-right and multiple Attending students writing or using laptops.

Manual Review Required: Yes — Contradictory and ambiguous visual cues for Looking_Back: the classroom lacks a consistent front/back orientation, the central student's gaze points laterally/forward-right rather than backward toward rear peers, her chair posture exhibits a spatial anomaly, and prominent competing activities (a Side_Talking pair in the middle-right and Attending students at desks) appear in the frame.
```

---

## 5. Human Reviewer Assessment Checklist

Follow [HUMAN_REVIEW_PROTOCOL.md](../../HUMAN_REVIEW_PROTOCOL.md) and record the verified findings in [REVIEW_TRACKER.csv](../../REVIEW_TRACKER.csv):

- [ ] Is the assigned activity class (`Looking_Back`) visually correct?
- [ ] Can the visible students be counted reliably (or should `needs_manual_review` remain)?
- [ ] Is `number_of_students_showing_target_activity` (`1`) accurate?
- [ ] Does `detailed_description` accurately represent the photograph?
- [ ] Are `camera_perspective` and `lighting_conditions` reasonable?
- [ ] Does `labels/Looking_Back/looking_back_004.txt` agree with the image (`annotation_consistency`)?
- [ ] Assign `final_decision`: `APPROVED`, `REPLACE`, or `HUMAN CONFIRMATION` in [REVIEW_TRACKER.csv](../../REVIEW_TRACKER.csv).
