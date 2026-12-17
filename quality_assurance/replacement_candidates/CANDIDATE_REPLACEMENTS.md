# Staged Replacement Candidates (`9` Flagged Slots)

**Visual Overview:** [replacement_candidates_contact_sheet.png](../contact_sheets/replacement_candidates_contact_sheet.png)  
**Machine-Readable Manifest:** [candidates_manifest.json](candidates_manifest.json)  
**Status:** Staged for Dataset Owner visual confirmation — **no canonical images in `Student_Activity_Corpus/` have been overwritten yet.**

---

## 1. Primary 1-to-1 Replacement Mapping (`9` Candidates)

| # | Flagged Slot (`REPLACE`) | Staged Candidate | Resolution | Source & Creator | Verified License | Visual Assessment |
|---:|---|---|---|---|---|---|
| 1 | `Attending/attending_010.jpg` | [wiki_Classroom_in_College_of_Nursing_at_University_of_Texas_at_Arlington_10010719.jpg](Attending/wiki_Classroom_in_College_of_Nursing_at_University_of_Texas_at_Arlington_10010719.jpg) | `1280×872` | Wikimedia Commons (`University of Texas at Arlington Photograph Collection`) | `CC BY 4.0` | Authentic college classroom; standing professor lecturing beside screen/projector with ~12 seated students facing forward with open binders/notes. Replaces corporate conference room. |
| 2 | `Looking_Back/looking_back_002.jpg` | [nb_looking_back_cand_02.jpg](Looking_Back/nb_looking_back_cand_02.jpg) | `1152×864` | `Nano Banana (AI generator)` | `none (AI-generated)` | Rear-aisle college seminar classroom; standing instructor at front-left screen, foreground student twists ~170° backward resting natural 5-fingered hand on chair back while peers attend forward. Zero anatomical defects. |
| 3 | `Looking_Back/looking_back_003.jpg` | [nb_looking_back_cand_03.jpg](Looking_Back/nb_looking_back_cand_03.jpg) | `1152×864` | `Nano Banana (AI generator)` | `none (AI-generated)` | Elevated front-corner lecture hall; second-row olive-hoodie student twists shoulders and head ~160° backward toward rear-row classmate away from laptop/notebook while all other tiers attend forward. |
| 4 | `Looking_Back/looking_back_004.jpg` | [nb_looking_back_cand_04.jpg](Looking_Back/nb_looking_back_cand_04.jpg) | `1152×864` | `Nano Banana (AI generator)` | `none (AI-generated)` | Side-front aisle view with professor at whiteboard; foreground middle-row student pauses pen on open notebook and turns ~160° backward over left shoulder toward rear-row student. Coherent chairs/hands. |
| 5 | `Looking_Back/looking_back_005.jpg` | [nb_looking_back_cand_05.jpg](Looking_Back/nb_looking_back_cand_05.jpg) | `1152×864` | `Nano Banana (AI generator)` | `none (AI-generated)` | Front-right classroom view; foreground navy-hoodie student twists upper body and turns head ~140° backward-left toward rear rows away from open textbook/notebook while surrounding peers face front-right. |
| 6 | `Side_Talking/side_talking_003.jpg` | [ov_ba9056a7-2ed.jpg](Side_Talking/ov_ba9056a7-2ed.jpg) | `1024×768` | Openverse / Flickr (`ictyphotos`) | `CC BY` | Real university classroom lecture (professor beside projection screen on right; two female students on left row lean closely sideways conversing while other peers face front). |
| 7 | `Side_Talking/side_talking_006.jpg` | [gemini_side_talking_cand_06.jpg](Side_Talking/gemini_side_talking_cand_06.jpg) | `1152×864` | `Gemini (AI generator)` *(from `archive/backups/unused_candidates/`)* | `none (AI-generated)` | Active lecture classroom (`~20+` attending students); right-center foreground pair turn sideways toward each other smiling and conversing at shared desk. |
| 8 | `Side_Talking/side_talking_009.jpg` | [gemini_side_talking_cand_09.jpg](Side_Talking/gemini_side_talking_cand_09.jpg) | `1152×864` | `Gemini (AI generator)` *(from `archive/backups/unused_candidates/`)* | `none (AI-generated)` | Active window-lit classroom (`~20+` attending students); front-right pair turn sideways toward one another holding pen over notebooks in direct peer conversation. |
| 9 | `Sleeping/sleeping_004.jpg` | [wiki_Free_College_Pathology_Student_Sleeping_Creative_Commons_6961676525.jpg](Sleeping/wiki_Free_College_Pathology_Student_Sleeping_Creative_Commons_6961676525.jpg) | `1280×853` | Wikimedia Commons (`D. Sharon Pruitt / Pink Sherbet Photography`) | `CC BY 2.0` | High-resolution student fast asleep face-down on folded arms atop `"Pathology"` textbook and blue binder on academic desk with untouched flip phone nearby. *(See candid library backup below if preferred.)* |

---

## 2. Verified Real Creative Commons Backup Options (`4` Additional Candidates)

If you prefer alternative real-photo choices before swapping:

| Slot | Backup Candidate | Resolution | Source & Creator | License | Notes |
|---|---|---|---|---|---|
| `attending_010` | [wiki_Students_in_lecture.jpg](Attending/wiki_Students_in_lecture.jpg) | `1280×853` | Wikimedia Commons (`ZC Comms`) | `CC BY-SA 4.0` | Tiered lecture hall with professor at whiteboard holding notes and students gazing forward. |
| `attending_010` | [wiki_Students_in_classroom.jpg](Attending/wiki_Students_in_classroom.jpg) | `1280×853` | Wikimedia Commons (`Esthee2010`) | `CC BY-SA 4.0` | Classroom scene with students facing front whiteboard raising hands attentively. |
| `side_talking_009` | [ov_e41243c0-c30.jpg](Side_Talking/ov_e41243c0-c30.jpg) | `1024×680` | Openverse / Flickr (`USAG-Humphreys`) | `CC BY` | Real photo of two seated students side-by-side gesturing with pen and talking (executive chairs/wood paneling look slightly seminar-like). |
| `sleeping_004` | [ov2_3ff9a83e-d06.jpg](Sleeping/ov2_3ff9a83e-d06.jpg) | `500×375` | Openverse / Flickr (`umjanedoan`) | `CC BY` | Completely candid unposed student sleeping face-down on folded arms in university library carrel next to open textbook (lower `500×375` resolution). |

---

## 3. Important Source-Balance & Leakage Caveats

1. **`Looking_Back` Synthetic Bias:** Public Creative Commons repositories contained zero unambiguous real `Looking_Back` photos. Adopting all `4` `Nano Banana` replacements cleans all anatomical/gaze defects in `Looking_Back`, while increasing its AI share from `90%` to `100%` (`10/10`) — making real-world mobile-camera evaluation photos even more critical for Phase 3 testing.
2. **Same-Character / Same-Style Constraints:** Note that `nb_looking_back_cand_02.jpg` and `nb_looking_back_cand_04.jpg` depict a similar sweater/student aesthetic (in distinct seminar vs. classroom rooms), and `gemini_side_talking_cand_06.jpg` / `cand_09.jpg` share similar Gemini lecture room styling. Keep related synthetic scenes in the **same** CV fold or `train` split during model training.
3. **Zero MD5 Duplicates:** All `13` candidates were verified against all `50` active images in `Student_Activity_Corpus/` (`0` MD5 duplicates).
