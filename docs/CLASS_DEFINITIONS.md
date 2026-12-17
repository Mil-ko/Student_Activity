# Activity Class Definitions

The dataset defines **five classroom behavioral classes** (`10` images per class, `50` total). Class definitions and visual boundary criteria below are derived from [labels/LABELING_GUIDE.md](../labels/LABELING_GUIDE.md), [scripts/auto_label_workflow.py](../scripts/auto_label_workflow.py), [audit/MANUAL_REVIEW_RESULTS.md](../audit/MANUAL_REVIEW_RESULTS.md), and [audit/PRE_TRAINING_READINESS.md](../audit/PRE_TRAINING_READINESS.md).

---

## 1. Class Overview

| Class Name | Count | Approved | Flagged | Primary Behavioral Focus |
|---|---:|---:|---:|---|
| `Attending` | 10 | 8 | 2 | Active listening, forward gaze toward instruction, or engaged note-taking/coursework. |
| `Looking_Back` | 10 | 6 | 4 | Clear backward head and/or torso turn away from the classroom front toward rear rows. |
| `Side_Talking` | 10 | 6 | 4 | Lateral peer-to-peer conversation between adjacent seated students during class. |
| `Using_Mobile_Phone` | 10 | 10 | 0 | Active holding, viewing, operating, or speaking into a handheld mobile phone. |
| `Sleeping` | 10 | 9 | 1 | Visible sleeping/dozing posture with eyes closed or head collapsed onto desk/arms/book. |

---

## 2. Detailed Class Definitions & Positive Evidence

### `Attending`
- **Definition:** Students are actively participating in instruction or individual desk work aligned with the classroom session.
- **Required Visual Cues:**
  - Upright or slightly forward-leaning seated posture oriented toward the instructor, whiteboard, projection screen, or personal coursework.
  - Direct active evidence beyond passive sitting: eye gaze fixed on lecturer/board/screen, pen actively writing in an open notebook, reading printed handouts/textbooks, raising a hand to participate, or typing on a lecture laptop.
- **Exclusions:** Corporate/office conference meetings without clear student/classroom cues (e.g., flagged in `attending_010.jpg`), or frames dominated by off-task behaviors.

### `Looking_Back`
- **Definition:** A seated student breaks forward classroom orientation to turn their head and/or upper torso sharply backward (`~120°–180°` or clear over-the-shoulder twist) away from the front teaching axis toward rear rows or behind-seat areas.
- **Required Visual Cues:**
  - Clear front-of-room reference (whiteboard, screen, instructor, or uniform forward-facing desk alignment).
  - Explicit separation between forward leg/desk position and backward-twisted torso/head/gaze direction.
- **Exclusions:** Casual sideways glances (`~75°–90°` lateral look without rear orientation, e.g., flagged in `looking_back_002.jpg`, `looking_back_005.jpg`), posed camera smiles, or ambiguous multi-direction group tables without a front axis.

### `Side_Talking`
- **Definition:** Two or more seated classmates break individual task focus to engage in lateral/adjacent peer-to-peer conversation during a classroom session.
- **Required Visual Cues:**
  - Lateral head turn (`~65°–90°`) toward a seatmate/neighbor while lower bodies generally stay in forward-oriented rows.
  - Explicit conversational indicators: open mouth mid-speech, smiling/laughing exchange, mutual eye contact, leaning closer, or conversational hand/pen gesturing.
- **Exclusions:** Ordinary collaborative library/lounge study-table meetings with no lecture orientation (flagged in `side_talking_003.jpg`), or silent shared-screen viewing without conversational indicators. *(Structured opposing-row pair speaking activities such as `side_talking_009.jpg` and casual chalkboard lounges such as `side_talking_006.jpg` are awaiting human policy confirmation.)*

### `Using_Mobile_Phone`
- **Definition:** One or more students visibly hold and interact with a mobile phone (smartphone or flip phone) during a class or academic study session.
- **Required Visual Cues:**
  - Mobile phone directly visible in hand(s) (held at desk level, lap level, chest height, or against an ear).
  - Clear visual/motor engagement: downward gaze at screen, thumbs operating/scrolling/typing, or active phone call posture, usually accompanied by untouched notebooks/pens.
- **Exclusions:** Mobile phones lying **flat and untouched** on a desk while a student writes notes or watches a lecturer do **not** qualify as `Using_Mobile_Phone` (such untouched desk phones appear as realistic distractors in several `Attending`, `Looking_Back`, `Side_Talking`, and `Sleeping` images).

### `Sleeping`
- **Definition:** One or more students exhibit unmistakable sleeping or dozing behavior at a classroom/academic desk.
- **Required Visual Cues:**
  - Visibly closed eyes with relaxed facial muscles, OR head slumped face-down/sideways onto folded forearms, desk surface, propped hand, improvised pillow, or behind an upright book shield.
  - Complete disengagement from pens, notebooks, laptops, and peers.
- **Exclusions:** Non-classroom residential/bedroom study scenes (flagged in `sleeping_004.jpg`).

---

## 3. Key Inter-Class Boundary Distinctions

| Boundary Pair | How to Distinguish | Known Corpus Watchpoints |
|---|---|---|
| **`Looking_Back` vs. `Side_Talking`** | `Looking_Back` involves an individual turning backward (`~120°–180°`) toward rear rows away from the classroom front; `Side_Talking` involves mutual conversational cues between adjacent/same-row peers. | `looking_back_001.jpg` (turns backward toward a rear peer), `looking_back_004.jpg` (contains a secondary `Side_Talking` pair behind), `side_talking_004.png`. |
| **`Attending` vs. `Using_Mobile_Phone`** | An untouched phone lying flat on a desk during note-taking is `Attending`; holding/gazing at or operating a phone in hand is `Using_Mobile_Phone`. | `attending_001.jpg`, `003.jpeg`, `006.jpg`, `007.jpg` contain untouched desk phones; `attending_008.jpg` contains a tiny peripheral handheld phone (`<3%` of lecture hall). |
| **`Looking_Back` vs. `Attending`** | Whole-image classification requires the backward-looking student to be visually salient rather than overpowered by foreground attending cues. | `looking_back_003.jpg` (prominent foreground raised hand vs. single midground backward-looking student — flagged `[HUMAN CONFIRMATION]`). |
| **`Side_Talking` vs. `Attending` / Silent Study** | Requires active conversational cues rather than silent reading or collaborative laptop work. | `side_talking_010.jpg` (front-row pair leans over notebook while ~50–65 background students attend — flagged `[KEEP]` recommendation). |
