# Classroom Student Activity — Natural-Language Image Labeling Guide

**Corpus Location:** [Student_Activity_Corpus](file:///home/miko/Work/Student_Activity/Student_Activity_Corpus) (`50` images across `5` classes, `001`–`010` per class)  
**Labels Directory:** [labels](file:///home/miko/Work/Student_Activity/labels)  
**Reference Metadata:** [metadata.csv](file:///home/miko/Work/Student_Activity/Student_Activity_Corpus/metadata.csv)

---

## 1. Core Principles & Project Constraints

1. **Human-Verified Visual Inspection Only:** Every `.txt` label must be written only after inspecting the actual image collaboratively. Never batch-generate descriptions from filenames, metadata, or assumptions.
2. **Zero Invented Details & Evidence Priority:** Describe only what is directly visible in the frame, focusing on behaviorally relevant posture, gaze direction, hand/arm actions, and desk/device/peer interactions. Avoid unnecessary descriptions of clothing, hairstyles, footwear, or unrelated clutter unless briefly needed to identify a target student or occlusion. If student count or gaze is obscured, state `"Uncertain (...)"` cleanly.
3. **Preserve Corpus Integrity:** Do **not** modify, move, or rename files inside `Student_Activity_Corpus/`, its metadata files, or the active labels without recording the corresponding dataset update.
4. **No Splits, Training, or Bounding Boxes:** This stage builds natural-language image documentation only. Do not create dataset splits, training scripts, or coordinate/bounding-box annotations.

---

## 2. Directory Structure & File Naming Convention

Each image in `Student_Activity_Corpus/<Class>/` receives one matching plain-text `.txt` file under `labels/<Class>/` using the exact base filename stem (replacing the image extension `.jpg`, `.jpeg`, or `.png` with `.txt`):

```text
labels/
├── LABELING_GUIDE.md
├── Attending/
│   ├── attending_001.txt          # documents Attending/attending_001.jpg
│   ├── attending_002.txt          # documents Attending/attending_002.png
│   └── ...                        # through attending_010.txt
├── Looking_Back/
│   ├── looking_back_001.txt       # documents Looking_Back/looking_back_001.jpg
│   └── ...                        # through looking_back_010.txt
├── Side_Talking/
│   ├── side_talking_001.txt       # documents Side_Talking/side_talking_001.jpg
│   ├── side_talking_004.txt       # documents Side_Talking/side_talking_004.png
│   └── ...                        # through side_talking_010.txt
├── Using_Mobile_Phone/
│   ├── using_mobile_phone_001.txt # documents Using_Mobile_Phone/using_mobile_phone_001.jpg
│   └── ...                        # through using_mobile_phone_010.txt
└── Sleeping/
    ├── sleeping_001.txt           # documents Sleeping/sleeping_001.jpg
    └── ...                        # through sleeping_010.txt
```

---

## 3. Required `.txt` Documentation Template

Copy this exact 12-field structure into each image's `.txt` file and replace the bracketed guidance with direct visual observations:

```text
Image Filename: <exact image filename with extension, e.g., attending_001.jpg>
Assigned Class: <Attending | Looking_Back | Side_Talking | Using_Mobile_Phone | Sleeping>

Detailed Visual Description:
<2–4 clear sentences describing the overall classroom scene, where the primary student(s) sit, what surrounding classmates or instructors are doing, and visible objects (desks, notebooks, laptops, phones, boards, bags).>

Number of Visible Students:
<Exact integer count if every student is clearly countable, OR an honest bounded/qualified note such as "Approximately 18–22 (rear rows partially occluded)" or "Uncertain (dense lecture hall; >25 visible)". Also note how many students visibly exhibit the assigned class activity if clear.>

Primary Student's Posture:
<Describe seated/leaning posture: upright at desk, leaning forward writing, slumped forward with head on folded arms, twisted sideways in chair, gripping seatback, etc. Identify the primary student clearly by clothing/seat position if multiple students are present.>

Head Orientation:
<Direction relative to the front teaching area or desk: facing front/board, turned ~90 degrees sideways toward peer, turned ~150–180 degrees backward toward rear rows, tilted down toward desk/lap/phone, resting sideways/face-down on arms.>

Body Orientation:
<Torso/shoulder alignment: torso squared forward toward front of room, upper torso twisted backward over chair backrest, torso angled laterally toward adjacent classmate, slumped forward across desk.>

Visible Behavior and Evidence Supporting Assigned Class:
<Concrete visual evidence justifying the label: e.g., pen on open notebook + gaze toward lecturer/board (Attending); sharp backward head/torso twist away from board (Looking_Back); mutual gaze + animated mouth/hand gestures between peers (Side_Talking); smartphone clearly held in hands/ear with downward gaze (Using_Mobile_Phone); closed eyes + limp arms/head resting on desk (Sleeping).>

Classroom Environment:
<Type and layout of learning space: flat row-desk classroom, tiered wooden university lecture hall, seminar table room, computer/projector room; note visible furniture, whiteboard/chalkboard/screen, backpacks, notebooks, laptops.>

Camera Perspective and Angle:
<Height, distance, and viewpoint relative to subjects: eye-level close/medium shot, elevated rear-corner CCTV angle, elevated front podium/aisle angle, side-row profile, wide lecture overview.>

Lighting Conditions:
<Light source quality and contrast: bright natural window daylight, cool overhead fluorescent/LED lighting, dim evening projection-screen illumination, harsh backlight, warm afternoon sunlight, shadows/haze.>

Image-Specific Characteristics:
<Notable visual attributes relevant to model robustness: real photograph vs. AI-generated look, shallow depth-of-field bokeh, wide crowd density, resolution/compression clarity, clothing/appearance cues, occlusion by foreground desks/peers.>

Ambiguities or Limitations:
<State "None observed" if clean, OR note genuine risks such as: secondary background students showing another class (e.g., side talking or phone use), borderline Looking_Back vs. Side_Talking turning angle, partial face/hand occlusion, cropped edges, or posed/synthetic uniformity.>

Class-Consistency Assessment:
Status: <Consistent | Weak Evidence | Contradictory / Ambiguous>
<Verify whether the observed posture, gaze, and behavior genuinely support the assigned class. If Weak Evidence or Contradictory / Ambiguous, explain why without changing the original class.>

Manual Review Required: <Yes — <reason> | No>
```

---

## 4. Field-by-Field Inspection Guidance

### Class-Specific Cues to Document Carefully
- **`Attending`:** Distinguish passive forward orientation from active evidence (eye gaze toward whiteboard/screen/lecturer, pen writing in notebook, hand raised, laptop open for notetaking). Record whether the instructor or front board is directly visible or inferred from shared student orientation.
- **`Looking_Back`:** Record the approximate turn angle (`~120°–180°` vs. slight glance), whether the torso twists with the head, hand placement on seatback, and whether any rear peer appears to be conversing with the turned student.
- **`Side_Talking`:** Document conversational evidence explicitly (open mouth, smiling, pointing/hand gestures, mutual eye contact, leaning closer across desk/aisle) and distinguish it from `Looking_Back` when adjacent seats span tiered rows.
- **`Using_Mobile_Phone`:** Confirm the phone itself is directly visible (specify hand position: chest/desk level, under desk, held to ear; screen visibility/glare) and note any background students attending or side-talking.
- **`Sleeping`:** Record posture indicators (eyes closed if visible, head dropped forward or turned sideways on folded arms/desk/book/backpack, lack of active pen/hand posture) and contrast with peers who are awake around them.

---

## 5. Verification Checklist Before Marking an Image Label Complete

- [ ] Filename matches the image stem (`<image_stem>.txt` inside `labels/<Class>/`).
- [ ] Every one of the 12 required fields is filled from direct inspection of the image.
- [ ] Visible student counts are never fabricated when distant or occluded.
- [ ] Secondary background activities and boundary ambiguities are honestly recorded.
- [ ] Original corpus images and [metadata.csv](file:///home/miko/Work/Student_Activity/Student_Activity_Corpus/metadata.csv) remain untouched.
