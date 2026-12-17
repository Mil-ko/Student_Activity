# Manual Quality Review Results (Flagged Dataset Images)

**Scope:** All `11` images listed in [MANUAL_REVIEW.md](file:///home/miko/Work/Student_Activity/labels/MANUAL_REVIEW.md)  
**Review Method:** Independent visual inspection of each original image alongside its generated `.txt` description under `labels/<Class>/`  
**Corpus Status:** Read-only audit — **no images, labels, class folders, or [metadata.csv](file:///home/miko/Work/Student_Activity/Student_Activity_Corpus/metadata.csv) rows were modified.**

---

## Summary Table

| # | Image | Current Class | Realistic Classroom? | Recommendation | Key Finding |
|---|---|---|---|---|---|
| 1 | `attending_008.jpg` | `Attending` | Yes | **KEEP** | Overwhelming lecture-hall `Attending` scene; bottom-left phone is tiny localized distraction (<3% of hall). |
| 2 | `attending_010.jpg` | `Attending` | No | **REPLACE** | Corporate office conference room (speakerphone, mesh chairs, adult meeting) + rear-view face occlusion. |
| 3 | `looking_back_002.jpg` | `Looking_Back` | No (AI defects) | **REPLACE** | AI hand defect (right forearm ends without hand/fingers), conflicting row directions, lateral ~3/4 gaze. |
| 4 | `looking_back_003.jpg` | `Looking_Back` | Yes (real photo) | **HUMAN CONFIRMATION** | Dominant foreground raised hand (`Attending`) overshadows single small midground boy looking back; confirm `RECLASSIFY` to `Attending` vs. `REPLACE`. |
| 5 | `looking_back_004.jpg` | `Looking_Back` | No (AI defects) | **REPLACE** | Physically impossible chair (backrest in front of torso), orphaned boots under rear desk, reversed whiteboard row, `Side_Talking` pair behind. |
| 6 | `looking_back_005.jpg` | `Looking_Back` | Yes (AI room) | **REPLACE** | Head turns ~90–100° sideways while eyes glance further right toward empty aisle rather than clearly turning back toward rear peers. |
| 7 | `side_talking_003.jpg` | `Side_Talking` | Marginal (study table) | **REPLACE** | Collaborative library/commons small-group study table with no front-facing class axis and 2 peers reading silently. |
| 8 | `side_talking_006.jpg` | `Side_Talking` | Marginal (study lounge) | **HUMAN CONFIRMATION** | Real chalkboard room with peer textbook pointing/smiling, but informal sofa lounge (legs reclining behind) with no active lecture. |
| 9 | `side_talking_009.jpg` | `Side_Talking` | Yes (real class) | **HUMAN CONFIRMATION** | Real classroom active talking with gestures, but structured opposing-row speaking exercise (prompt cards / `'Vocabulary'` list) rather than turning sideways. |
| 10 | `side_talking_010.jpg` | `Side_Talking` | Yes | **KEEP** | **AI over-flag override:** Prominent foreground pair clearly leans side-by-side turning away from lecture; attending background tiers are normal in a lecture hall. |
| 11 | `sleeping_004.jpg` | `Sleeping` | No (home desk) | **REPLACE** | Unambiguous sleeping posture, but residential/home desk background (leaf curtains, Nikon box, toy vehicle, bookshelf) creates domain shortcut. |

**Recommendation Totals (`11` reviewed):** `2 KEEP` · `6 REPLACE` · `3 HUMAN CONFIRMATION`

---

## Detailed Image-by-Image Review

### 1. [attending_008.jpg](file:///home/miko/Work/Student_Activity/Student_Activity_Corpus/Attending/attending_008.jpg) (`Attending`)
- **Label File:** [attending_008.txt](file:///home/miko/Work/Student_Activity/labels/Attending/attending_008.txt)
- **Actual Visible Activity:** Curved tiered university lecture hall (~31–35 students) during a live lecture; an instructor stands behind the front lectern with two active projection screens illuminated, while nearly all students across left, center, and right seating banks orient upright toward the instructor, screens, open laptops, or notebooks.
- **Evidence Supporting Assigned Class:** Clear lecturer at podium, active dual projection slides, student typing with both hands on laptop (right tier), two students resting chins while watching the presenter, and uniform forward/presenter orientation across ~30+ students.
- **Evidence Contradicting Assigned Class:** In the bottom-left foreground behind an open silver laptop, a partially occluded hand holds a small bright smartphone (and another phone lies flat on the desk); one lower-left-tier student bows their head slightly behind a laptop/peer; foreground-center rows are viewed from behind.
- **Realistic Classroom Scenario:** **Yes** — authentic wide-angle university lecture theater.
- **Final Recommendation:** **KEEP**
- **Detailed Explanation:** The automated label correctly rated consistency as `Consistent`. In a real ~35-student wide-angle lecture room, a tiny partially hidden smartphone on the far corner desk is realistic background noise rather than the image's dominant class signal. Removing every wide lecture hall with a tiny peripheral distraction would eliminate vital crowded real-world lecture diversity needed for `Attending`.

---

### 2. [attending_010.jpg](file:///home/miko/Work/Student_Activity/Student_Activity_Corpus/Attending/attending_010.jpg) (`Attending`)
- **Label File:** [attending_010.txt](file:///home/miko/Work/Student_Activity/labels/Attending/attending_010.txt)
- **Actual Visible Activity:** Four adults in a corporate meeting room: one standing presenter in a grey blazer draws green diagram shapes on a wall whiteboard while three seated adults around a white conference table watch or face the board.
- **Evidence Supporting Assigned Class:** All three seated people orient toward the standing presenter/whiteboard; the rightmost woman's unobstructed profile clearly looks directly at the presenter; smartphones, a tablet, and a closed laptop sit untouched on the table.
- **Evidence Contradicting Assigned Class:** Depicts a corporate office meeting rather than a classroom (large white conference table, black spider-style conference speakerphone on the right, mesh-back ergonomic office chairs, blazer attire), and the left and middle seated attendees are seen from behind/rear-3/4 with eyes and faces occluded.
- **Realistic Classroom Scenario:** **No** — unrelated office conference scene.
- **Final Recommendation:** **REPLACE**
- **Detailed Explanation:** The automated assessment is accurate. Project criteria explicitly exclude unrelated conference/corporate meeting scenes, and 2 of 3 seated faces are occluded from behind. Replacing this with a real student classroom photo prevents office-table/speakerphone bias in `Attending`.

---

### 3. [looking_back_002.jpg](file:///home/miko/Work/Student_Activity/Student_Activity_Corpus/Looking_Back/looking_back_002.jpg) (`Looking_Back`)
- **Label File:** [looking_back_002.txt](file:///home/miko/Work/Student_Activity/labels/Looking_Back/looking_back_002.txt)
- **Actual Visible Activity:** Synthetic medium shot of a foreground male student at a wooden tablet-arm desk turning his head toward frame-left away from an untouched notebook and pen, while four background students sit facing forward toward the camera working over their desks.
- **Evidence Supporting Assigned Class:** Foreground student turns his head ~100–115° over his right shoulder away from his open spiral notebook and pen.
- **Evidence Contradicting Assigned Class:** (1) Severe AI anatomical anomaly: the foreground student's right forearm rests on the desk beside his notebook and ends smoothly without a hand or fingers; (2) contradictory classroom geometry: foreground/right desks face bottom-right while the four background students face directly toward the camera, making his head turn appear as a forward-3/4 lateral glance toward the left frame edge rather than a backward turn toward rear rows; (3) no visible target peer/activity behind him.
- **Realistic Classroom Scenario:** **No** — broken synthetic spatial layout and missing hand anatomy.
- **Final Recommendation:** **REPLACE**
- **Detailed Explanation:** Independent inspection confirms both the directional contradiction and the missing right hand caught in the automated `.txt` review. Because `Looking_Back` relies heavily on fine upper-body/head posture relative to desk geometry, keeping an image with corrupted desk coordinates and a deformed limb risks teaching spurious synthetic artifacts.

---

### 4. [looking_back_003.jpg](file:///home/miko/Work/Student_Activity/Student_Activity_Corpus/Looking_Back/looking_back_003.jpg) (`Looking_Back`)
- **Label File:** [looking_back_003.txt](file:///home/miko/Work/Student_Activity/labels/Looking_Back/looking_back_003.txt)
- **Actual Visible Activity:** Authentic rear-of-room photograph facing a teacher at the chalkboard: a prominent foreground-right student raises his left hand straight up (`Attending`), six classmates face forward toward the teacher (`Attending`), two foreground-left girls turn sideways right across the aisle, and one smaller midground-left boy (white shirt) turns his head sharply backward over his right shoulder toward the rear-right/camera.
- **Evidence Supporting Assigned Class:** The midground boy in the white shirt unmistakably turns his head ~120–150° backward over his right shoulder looking directly toward the rear/camera while his lower body stays oriented toward the desk/aisle.
- **Evidence Contradicting Assigned Class:** Visually, `Attending` cues dominate the frame: the largest, most salient foreground gesture is the raised left hand of the center-right student (`Attending`), backed by the standing teacher at the chalkboard and six forward-facing peers, while two left-foreground girls turn ~90° sideways rather than backward. The backward-looking boy occupies a relatively small midground region.
- **Realistic Classroom Scenario:** **Yes** — genuine real-world classroom photograph.
- **Final Recommendation:** **HUMAN CONFIRMATION**
- **Detailed Explanation:** Unlike the synthetic anomalies elsewhere, this is a genuine classroom photograph (and currently the **only** real-world photograph in `Looking_Back/`). However, for whole-image single-label classification without bounding boxes, the prominent foreground raised hand makes the overall frame conflict strongly between `Attending` and `Looking_Back`. Please confirm whether to: (a) **`REPLACE`** in `Looking_Back` once a cleaner real backward-looking classroom photo is available, (b) **`RECLASSIFY`** to `Attending` (since the dominant foreground student + teacher + majority of class are `Attending`), or (c) derive a tighter crop around the midground student in a future curated stage.

---

### 5. [looking_back_004.jpg](file:///home/miko/Work/Student_Activity/Student_Activity_Corpus/Looking_Back/looking_back_004.jpg) (`Looking_Back`)
- **Label File:** [looking_back_004.txt](file:///home/miko/Work/Student_Activity/labels/Looking_Back/looking_back_004.txt)
- **Actual Visible Activity:** Synthetic classroom where a center foreground student sits on a backwards/impossible chair facing left with hands gripping the backrest in front of her chest while looking laterally right; immediately behind her, two peers clearly engage in `Side_Talking`; surrounding students face four conflicting directions including three students seated right in front of the whiteboard facing away from it toward the camera.
- **Evidence Supporting Assigned Class:** Center student grips a chair backrest and rotates her head ~90–110° relative to her torso.
- **Evidence Contradicting Assigned Class:** Multiple severe AI hallucinations and class conflicts: (1) physically impossible chair where the backrest is positioned directly across her chest while her legs pass underneath it and the seat pan sticks out behind her; (2) an unattached pair of brown-booted lower legs beneath a rear-right chair with no torso; (3) no coherent classroom front-to-back axis (board-row students face away from the whiteboard); (4) center student gazes laterally/forward-right in a 3/4 view rather than backward toward peers behind her; (5) prominent active `Side_Talking` pair directly behind her.
- **Realistic Classroom Scenario:** **No** — severe AI spatial and structural breakdown.
- **Final Recommendation:** **REPLACE**
- **Detailed Explanation:** Both the automated review and independent visual inspection confirm undeniable synthetic failures and heavy multi-class confusion. Should be replaced promptly.

---

### 6. [looking_back_005.jpg](file:///home/miko/Work/Student_Activity/Student_Activity_Corpus/Looking_Back/looking_back_005.jpg) (`Looking_Back`)
- **Label File:** [looking_back_005.txt](file:///home/miko/Work/Student_Activity/labels/Looking_Back/looking_back_005.txt)
- **Actual Visible Activity:** Classroom tablet-arm rows aligned consistently toward a front-right whiteboard and projector screen; all surrounding peers face forward-right writing or using laptops, while the center foreground student turns his head ~85–100° right over his right shoulder toward the camera/empty right aisle with his eyes shifted slightly toward frame-right.
- **Evidence Supporting Assigned Class:** Center student rotates his head ~85–100° away from his open spiral notebook and the front-right whiteboard while keeping his torso forward on the desk.
- **Evidence Contradicting Assigned Class:** Rather than clearly turning backward (`~150–180°`) toward rear peers behind him (to frame-left), his head stops near a ~90° sideways angle toward the empty right aisle/camera and his pupils shift slightly toward frame-right, reading closer to a sideways glance toward the aisle/camera than genuine `Looking_Back`; all visible classmates show `Attending`.
- **Realistic Classroom Scenario:** **Yes** (coherent synthetic classroom layout without structural defects).
- **Final Recommendation:** **REPLACE**
- **Detailed Explanation:** Project guidelines specifically require avoiding borderline sideways glances in `Looking_Back`. Because the student's head does not clearly turn into the rear rows behind him and his eyes glance sideways toward empty aisle seats/camera-right, keeping it blurs the boundary between a casual glance and `Looking_Back`. Replacing it with an unambiguous backward turn toward rear rows (ideally a real classroom photo) will sharpen class separation.

---

### 7. [side_talking_003.jpg](file:///home/miko/Work/Student_Activity/Student_Activity_Corpus/Side_Talking/side_talking_003.jpg) (`Side_Talking`)
- **Label File:** [side_talking_003.txt](file:///home/miko/Work/Student_Activity/labels/Side_Talking/side_talking_003.txt)
- **Actual Visible Activity:** Five students gathered around a dark study table in front of tall sunlit windows in a campus lounge/library area; three laugh and converse across the table (`hand gesture`, `open mouths`) while two look down reading/writing in books.
- **Evidence Supporting Assigned Class:** Clear active conversational laughter, mutual across-table gaze, and an open-hand conversational gesture.
- **Evidence Contradicting Assigned Class:** Setting is an open study lounge/library table rather than a seated classroom lecture/lesson (no teacher, board, or forward-facing rows), interaction occurs face-to-face across a collaborative group table rather than turning sideways to speak to a seatmate during class, and 2 of 5 students are silently reading/writing downward.
- **Realistic Classroom Scenario:** **No / Marginal** — depicts small-group study in a commons/library area rather than a classroom lesson.
- **Final Recommendation:** **REPLACE**
- **Detailed Explanation:** Dataset selection rules explicitly discourage ordinary group-study table discussions (`"Prefer seated classroom interactions during a lesson. Do not use ordinary group discussions"`). While photo quality and lighting diversity are high, it conflates collaborative study tables with in-class `Side_Talking`.

---

### 8. [side_talking_006.jpg](file:///home/miko/Work/Student_Activity/Student_Activity_Corpus/Side_Talking/side_talking_006.jpg) (`Side_Talking`)
- **Label File:** [side_talking_006.txt](file:///home/miko/Work/Student_Activity/labels/Side_Talking/side_talking_006.txt)
- **Actual Visible Activity:** Two students seated side-by-side at a round table in a brick-walled seminar/department lounge (with a green chalkboard and periodic table poster behind, plus leather sofas where another person's denim-clad legs lie reclining at the far left); the right student leans in pointing at a textbook diagram while the left student tilts her head sideways smiling at him.
- **Evidence Supporting Assigned Class:** Real photograph showing clear shoulder-to-shoulder proximity, lateral head turn, smiling engagement, and explanatory textbook pointing between adjacent seated students inside a room with a chalkboard.
- **Evidence Contradicting Assigned Class:** Scene is an informal study lounge (leather couch, open unattended laptop on sofa, someone's feet reclining on couch) with no instructor or active class lesson in session; visually depicts 1-on-1 peer study/tutoring rather than off-task `Side_Talking` during a lecture. *(Note: the `.txt` review's complaint about "closed teeth / obscured mouth" in a single still frame is overly strict — visually, the pointing and reactive smile clearly imply conversation — the real weakness is the casual lounge setting.)*
- **Realistic Classroom Scenario:** **Marginal** — academic study room/lounge rather than an active classroom lesson.
- **Final Recommendation:** **HUMAN CONFIRMATION**
- **Detailed Explanation:** Visual peer interaction is genuine and natural, and retaining real-world photographs helps prevent AI-vs-real shortcut learning in `Side_Talking`. However, if your deployment scenario strictly focuses on active front-facing classrooms rather than casual study rooms with sofas, replacing it with an in-class real photo is cleaner. Please confirm whether to **KEEP** (as real-domain peer discussion near a chalkboard) or **REPLACE**.

---

### 9. [side_talking_009.jpg](file:///home/miko/Work/Student_Activity/Student_Activity_Corpus/Side_Talking/side_talking_009.jpg) (`Side_Talking`)
- **Label File:** [side_talking_009.txt](file:///home/miko/Work/Student_Activity/labels/Side_Talking/side_talking_009.txt)
- **Actual Visible Activity:** Real evening language/seminar classroom with seven participants seated along two opposing rows facing one another across green tables lined with white desk prompt tents, handwritten papers, and an upright spiral notebook titled `'Vocabulary'`; participants speak animatedly with open mouths and expressive hand gestures.
- **Evidence Supporting Assigned Class:** Unmistakable conversational speaking cues (open mouths, motion-blurred conversational hand gestures, leaning forward, mutual engagement) inside an authentic real classroom.
- **Evidence Contradicting Assigned Class:** Participants are NOT turning sideways from forward-facing lecture seats to talk to a neighbor — instead they sit face-to-face across opposing tables as part of a structured classroom speaking/vocabulary activity (`desk tents` + `'Vocabulary'` sheet), include adult-aged faces (possible teacher/adult learners), and crop both foreground edges.
- **Realistic Classroom Scenario:** **Yes** — authentic classroom photo (paired speaking activity).
- **Final Recommendation:** **HUMAN CONFIRMATION**
- **Detailed Explanation:** This image captures extraordinarily realistic candid talking gestures and indoor fluorescent/nighttime classroom lighting. Its only conflict is semantic: whether your system treats **face-to-face pair discussion during a classroom activity** as `Side_Talking`, or restricts `Side_Talking` strictly to **unauthorized lateral whispering between adjacent desks during a forward-facing lecture**. Please confirm **KEEP** (for real-world gesture/lighting generalization) vs. **REPLACE** (for strict off-task posture definition).

---

### 10. [side_talking_010.jpg](file:///home/miko/Work/Student_Activity/Student_Activity_Corpus/Side_Talking/side_talking_010.jpg) (`Side_Talking`)
- **Label File:** [side_talking_010.txt](file:///home/miko/Work/Student_Activity/labels/Side_Talking/side_talking_010.txt)
- **Actual Visible Activity:** Elevated front-diagonal view of a full tiered university lecture hall (~50–65 students). In the prominent front-center row (closest and largest in frame), two students break forward lecture alignment: the left student turns her head ~70° toward her neighbor, leaning inward with a pen held near her neighbor's open notebook, while her right-side neighbor leans subtly inward with a warm smile and slightly parted lips; behind them, ~50+ classmates attend to laptops, notes, and the front.
- **Evidence Supporting Assigned Class:** Clear spatial isolation of an in-row side-talking pair right in the primary foreground zone of an active lecture hall, with strong sideways ~70° head rotation, torso lean-in, pen/notebook hand coordination, and smiling engagement contrasting visibly against ~50+ forward-facing peers behind them.
- **Evidence Contradicting Assigned Class:** In a single frozen video frame, the left student's lips happen to be together rather than mid-syllable open, and ~50+ background students are attending forward.
- **Realistic Classroom Scenario:** **Yes** — highly realistic elevated lecture-hall perspective matching real mobile/CCTV classroom monitoring.
- **Final Recommendation:** **KEEP**
- **Detailed Explanation:** **Independent override of the overly conservative AI `.txt` flag (`Weak Evidence`).** Requiring every frame of natural speech to catch a wide-open mouth or demanding that a whole 60-seat lecture hall turn sideways simultaneously is unrealistic for real classroom monitoring. Just like `attending_008.jpg` in `Attending`, the salient foreground pair dominates camera focus and provides clear, classroom-authentic `Side_Talking` evidence without any structural anomalies.

---

### 11. [sleeping_004.jpg](file:///home/miko/Work/Student_Activity/Student_Activity_Corpus/Sleeping/sleeping_004.jpg) (`Sleeping`)
- **Label File:** [sleeping_004.txt](file:///home/miko/Work/Student_Activity/labels/Sleeping/sleeping_004.txt)
- **Actual Visible Activity:** Tightly cropped close-up of a young adult asleep with both eyes firmly closed and head tilted sideways onto folded forearms on a light-wood desk, eyeglasses removed in front, beside an open laptop edge, mouse, and spiral notebook edge.
- **Evidence Supporting Assigned Class:** Textbook closed-eye sleeping posture on folded forearms.
- **Evidence Contradicting Assigned Class:** Completely non-classroom home/bedroom environment clearly visible in background: leaf-patterned window curtains, white home desk lamp, `'Nikon'` camera retail box, small yellow toy bulldozer, private bookshelf, and zero peers or classroom furniture.
- **Realistic Classroom Scenario:** **No** — residential/home study desk scene.
- **Final Recommendation:** **REPLACE**
- **Detailed Explanation:** The automated review rightly caught this domain mismatch. While the sleeping pose itself is crisp, background household clues (curtains, camera box, toy) risk introducing non-classroom shortcuts, and we already have stronger in-class `Sleeping` photos (`sleeping_001`–`003`, `005`–`010`). Replace with an authentic classroom sleeping photo (showing real desks/peers/lighting).

---

## Actionable Replacement Plan (Awaiting Your Approval)

No dataset files have been touched. Pending your sign-off:
1. **Unconditional `KEEP` (clear review flag? wait until human approval):** `Attending/attending_008.jpg`, `Side_Talking/side_talking_010.jpg`.
2. **Recommended `REPLACE` (`6` images):**
   - `Attending`: `attending_010.jpg` (1 image)
   - `Looking_Back`: `looking_back_002.jpg`, `looking_back_004.jpg`, `looking_back_005.jpg` (3 images — ideally replaced with **real classroom photographs** rather than synthetic images to also reduce `Looking_Back`'s 90% AI source bias)
   - `Side_Talking`: `side_talking_003.jpg` (1 image)
   - `Sleeping`: `sleeping_004.jpg` (1 image)
3. **Awaiting Your Confirmation (`3` images):**
   - `Looking_Back/looking_back_003.jpg`: `REPLACE` in `Looking_Back` vs. `RECLASSIFY` to `Attending`?
   - `Side_Talking/side_talking_006.jpg`: `KEEP` vs. `REPLACE`?
   - `Side_Talking/side_talking_009.jpg`: `KEEP` vs. `REPLACE`?
