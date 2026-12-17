# Individual Human Review Package #02: `attending_010.jpg`

> [!IMPORTANT]
> **Status:** `needs_manual_review` (Pending Human Visual Verification)  
> **Canonical Original Files (Read-Only):** [Student_Activity_Corpus/Attending/attending_010.jpg](../../../Student_Activity_Corpus/Attending/attending_010.jpg) · [labels/Attending/attending_010.txt](../../../labels/Attending/attending_010.txt)  
> **Package Copies (SHA-256 Verified Identical):** [attending_010.jpg](attending_010.jpg) · [attending_010.txt](attending_010.txt) · [metadata.json](metadata.json)

---

## 1. Visual Preview (Original Image)

![attending_010.jpg](../../../Student_Activity_Corpus/Attending/attending_010.jpg)

- **Original Image Path:** `Student_Activity_Corpus/Attending/attending_010.jpg` (SHA-256: `80a8d4b258cddc15d41a01bf8e03089c2d9268d485847c43e1acd3e94cf61c4b`)
- **Original Annotation Path:** `labels/Attending/attending_010.txt` (SHA-256: `c08ee247911733231d1b5350d783f6c8805e17ce4b9ca184eb7c58b9c0735aca`)

---

## 2. Original Manual-Review Reason (`labels/MANUAL_REVIEW.md`)

- **Assigned Class:** `Attending`
- **Class Consistency Status:** `Contradictory / Ambiguous`
- **Original Manual-Review Reason:** The scene appears to depict an office conference-room meeting (white conference table, conference speakerphone, mesh office chairs, adult participants) rather than a clear student classroom, and rear-view occlusion hides the faces and eye gaze of two of the three seated individuals.

*(Advisory Context Only: Preliminary independent visual notes are recorded in [audit/MANUAL_REVIEW_RESULTS.md](../../../audit/MANUAL_REVIEW_RESULTS.md). Reviewers must inspect the full-resolution image and `.txt` annotation independently before recording a final decision in [REVIEW_TRACKER.csv](../../REVIEW_TRACKER.csv).)*

---

## 3. Relevant Metadata Fields

### Consolidated Dataset CSV (`Student_Activity_Corpus/student_activity_dataset.csv`)

| Field | Value |
|---|---|
| `image_id` | `attending_010` |
| `image_filename` | `attending_010.jpg` |
| `activity_class` | `Attending` |
| `image_width` × `image_height` (`image_format`) | `2048` × `1365` (`JPG`) |
| `source_type` | `Real photograph (Public web)` |
| `source` | `Public CC web (https://opentextbc.ca/studentsuccess/wp-content/uploads/sites/317/2019/07/My_Post_11-2048x1365.jpg)` |
| `creator` | `unknown` |
| `license_code` | `unknown` |
| `session_id` | `public_batch_02` |
| `number_of_visible_students` | `3` |
| `number_of_students_showing_target_activity` | `3` |
| `review_status` | `needs_manual_review` |
| `class_consistency` | `Contradictory / Ambiguous` |
| `manual_review_required` | `true` |
| `camera_perspective` | Medium-wide shot taken from approximately eye level (slightly elevated relative to the seated participants) from behind and to the right of the near side of the table, looking diagonally forward-left toward the whiteboard and presenter. This rear-diagonal perspective leaves two of the three seated individuals facing away from the camera. |
| `lighting_conditions` | Bright, even indoor overhead commercial lighting producing noticeable glare/reflections across the upper whiteboard surface and white tabletop, with clear contrast and minimal noise. |

### Original Baseline Comparison (`Student_Activity_Corpus/metadata.csv`)

| Baseline Field | `metadata.csv` Value |
|---|---|
| `review_status` | `approved` *(stale historical baseline prior to review flagging)* |
| `number_of_visible_students` | `3` |
| `number_of_students_showing_target_activity` | `3` |
| `source` | `Public CC web (https://opentextbc.ca/studentsuccess/wp-content/uploads/sites/317/2019/07/My_Post_11-2048x1365.jpg)` |
| `session_id` | `public_batch_02` |

---

## 4. Corresponding Annotation Text (`labels/Attending/attending_010.txt`)

```text
Image Filename: attending_010.jpg
Assigned Class: Attending

Detailed Visual Description:
Four adults are visible inside an office-like meeting or seminar room around a large white conference table in front of a wall-mounted whiteboard. In the center, one person stands in front of the whiteboard with her body angled left, her right arm raised holding a marker against faint green markings on the board, and her left arm bent across her midsection as she draws or explains a diagram. Three seated individuals sit facing toward her and the whiteboard. At the near left, one seated person is viewed directly from behind sitting upright toward the whiteboard; her face, gaze, and hands are occluded. Beside her toward the center-right, a second seated person is viewed from a rear-right three-quarter angle sitting upright facing the presenter and whiteboard, with her hands resting together in her lap near the table edge. On the far side of the table to the right, a third seated person sits in left profile looking directly toward the presenter and whiteboard while her hands remain largely hidden behind the middle chair back near papers in her lap. On the tabletop sit two untouched smartphones, a closed dark laptop, two tablets (one with an active illuminated screen), and a conference speakerphone; none of the seated individuals touch or look down at these devices.

Number of Visible Students:
3 seated participants clearly visible (plus 1 standing presenter; 4 people visible in total, though their status as classroom students vs. adult meeting attendees is ambiguous, and empty chair backs at the far left and right edges indicate space outside the frame)

Primary Student's Posture:
All three seated individuals sit upright in mesh-backed swivel chairs around the table, facing toward the standing presenter and whiteboard. The leftmost person sits squarely facing the board from behind; the middle person sits upright facing forward-left with hands resting together in her lap; the rightmost person sits upright on the far side of the table leaning slightly forward toward the presentation.

Head Orientation:
Leftmost seated person: head faces forward away from the camera toward the whiteboard/presenter (face and eyes occluded from behind). Middle seated person: head faces forward-left toward the whiteboard/presenter from a rear three-quarter view (eyes and face occluded). Rightmost seated person: head is turned sharply leftward and slightly tilted forward in left profile, with gaze directly fixed on the standing presenter and whiteboard. Standing presenter: head is turned left toward the whiteboard area where she holds a marker.

Body Orientation:
Leftmost seated person: torso faces directly forward away from the camera toward the whiteboard and presenter, aligned with her head. Middle seated person: torso is angled forward-left toward the presenter and whiteboard, aligned with her head. Rightmost seated person: torso faces forward toward the table and slightly toward camera-left, angled less sharply left than her head. Standing presenter: torso is in three-quarter view facing leftward toward the whiteboard.

Visible Behavior and Evidence Supporting Assigned Class:
1) All three seated participants have torsos and heads oriented toward the standing presenter and whiteboard, with no visible backward looking, peer conversation, sleeping, or device interaction. 2) The rightmost seated person's unobstructed profile shows eye gaze directed straight toward the presenter and whiteboard. 3) The middle seated person rests her hands together in her lap away from the nearby closed laptop and lit tablet. 4) Two smartphones, two tablets, and a laptop sit flat and untouched on the table. 5) The standing presenter holds a marker against faint green diagram lines on the whiteboard.

Classroom Environment:
Indoor meeting or seminar room resembling a corporate conference room rather than a traditional school classroom. Features a large wall-mounted whiteboard with faint green diagram shapes and a tray holding sticky-note pads, an eraser, and markers; a white conference table with a conference speakerphone, closed laptop, tablets, and smartphones; five at least partially visible mesh-backed swivel office chairs; and a plain background wall with a closed flush door on the right.

Camera Perspective and Angle:
Medium-wide shot taken from approximately eye level (slightly elevated relative to the seated participants) from behind and to the right of the near side of the table, looking diagonally forward-left toward the whiteboard and presenter. This rear-diagonal perspective leaves two of the three seated individuals facing away from the camera.

Lighting Conditions:
Bright, even indoor overhead commercial lighting producing noticeable glare/reflections across the upper whiteboard surface and white tabletop, with clear contrast and minimal noise.

Image-Specific Characteristics:
Well-exposed, sharp digital photo with slight shallow depth of field softening the near table edges while keeping the standing presenter and whiteboard crisp. Significant rear-view occlusion affects the leftmost and middle seated individuals, hiding their faces, eye gaze, and the leftmost person's hands.

Ambiguities or Limitations:
1) Setting and participant role ambiguity: the environment (large white conference table, black conference speakerphone on the right edge, ergonomic mesh office chairs, and adult participants) strongly resembles an office conference-room meeting rather than an unambiguous academic classroom with students. 2) Gaze and facial occlusion: the leftmost seated participant is viewed directly from behind and the middle seated participant from a rear three-quarter angle (face obscured by head position and hair), preventing direct visual verification of their eyes or facial attentiveness. 3) Hand occlusion: the leftmost and rightmost seated participants' hands are hidden behind the chair backs/table edge. 4) Untouched devices: an illuminated tablet screen and multiple phones/devices lie on the table, though no physical interaction is visible.

Class-Consistency Assessment:
Status: Contradictory / Ambiguous
Contradictory / Ambiguous: Behaviorally, the three seated individuals are oriented toward the standing presenter writing on the whiteboard, the rightmost participant visibly gazes directly at the presenter/board, and nobody interacts with nearby phones, tablets, or the closed laptop—cues consistent with attending a presentation. However, the scene depicts an office conference-room meeting setting (white conference table, conference speakerphone, mesh office chairs, and adult participants) rather than an unambiguous classroom with students, and rear-view occlusion hides the faces and eye gaze of two of the three seated participants.

Manual Review Required: Yes — The scene appears to depict an office conference-room meeting (white conference table, conference speakerphone, mesh office chairs, adult participants) rather than a clear student classroom, and rear-view occlusion hides the faces and eye gaze of two of the three seated individuals.
```

---

## 5. Human Reviewer Assessment Checklist

Follow [HUMAN_REVIEW_PROTOCOL.md](../../HUMAN_REVIEW_PROTOCOL.md) and record the verified findings in [REVIEW_TRACKER.csv](../../REVIEW_TRACKER.csv):

- [ ] Is the assigned activity class (`Attending`) visually correct?
- [ ] Can the visible students be counted reliably (or should `needs_manual_review` remain)?
- [ ] Is `number_of_students_showing_target_activity` (`3`) accurate?
- [ ] Does `detailed_description` accurately represent the photograph?
- [ ] Are `camera_perspective` and `lighting_conditions` reasonable?
- [ ] Does `labels/Attending/attending_010.txt` agree with the image (`annotation_consistency`)?
- [ ] Assign `final_decision`: `APPROVED`, `REPLACE`, or `HUMAN CONFIRMATION` in [REVIEW_TRACKER.csv](../../REVIEW_TRACKER.csv).
