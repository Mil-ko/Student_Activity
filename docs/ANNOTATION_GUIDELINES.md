# Annotation Guidelines

This document consolidates the labeling rules, `.txt` annotation structure, and consistency criteria originally defined in [labels/LABELING_GUIDE.md](../labels/LABELING_GUIDE.md) and implemented in [scripts/auto_label_workflow.py](../scripts/auto_label_workflow.py).

---

## 1. Core Annotation Principles

1. **Direct Visual Inspection Only:** Every `.txt` description must be produced strictly from inspecting the actual image pixels (`read_file` vision inspection in [scripts/auto_label_workflow.py](../scripts/auto_label_workflow.py)), never from filenames, metadata fields, or assumptions.
2. **Evidence-Focused Observation:** Prioritize posture, head orientation vs. body/torso orientation, eye gaze direction, hand/arm actions, desk/object interaction (pen, notebook, textbook, laptop, smartphone), peer interaction, and functional classroom layout. Avoid irrelevant descriptions of clothing or clutter unless needed to disambiguate a student or explain occlusion.
3. **Honest Uncertainty Handling:**
   - Record an exact integer for visible student counts **only** when every visible student is unambiguously countable.
   - Otherwise record an honest bounded estimate or `"Uncertain (...)"` in the `.txt` file, and record `needs_manual_review` in the CSV numeric count columns.
   - Never guess mobile phone usage unless a phone and physical/visual interaction with it are visibly present (an untouched phone lying flat on a desk is explicitly noted as non-use).
4. **Preserve Assigned Class:** Annotators and automated labeling workflows **never** silently alter the folder-level `Assigned Class`, even when visual evidence contradicts it. Discrepancies are flagged via `Class-Consistency Assessment` and `Manual Review Required`.
5. **Whole-Image Granularity:** Annotations document the whole image in natural language; bounding boxes `(x, y, width, height)` are out of scope for this milestone.

---

## 2. File Naming & Directory Mapping

Each image in `Student_Activity_Corpus/<Activity_Class>/<stem>.<ext>` maps 1-to-1 to a plain-text UTF-8 file at:

```text
labels/<Activity_Class>/<stem>.txt
```

- Supported image extensions (`.jpg`, `.jpeg`, `.png`) map to `.txt` (for example, `Attending/attending_002.png` → `labels/Attending/attending_002.txt`; `Side_Talking/side_talking_004.png` → `labels/Side_Talking/side_talking_004.txt`).
- All `50` `.txt` files are present and verified on disk.

---

## 3. Standardized `.txt` Annotation Format

Every `.txt` file (with one pre-update exception noted below) follows this exact layout produced by `format_label_text()` in [scripts/auto_label_workflow.py](../scripts/auto_label_workflow.py):

```text
Image Filename: <exact filename, e.g., attending_002.png>
Assigned Class: <Attending | Looking_Back | Side_Talking | Using_Mobile_Phone | Sleeping>

Detailed Visual Description:
<2–4+ sentences covering classroom scene, primary student(s), peers/instructor, and objects.>

Number of Visible Students:
<Exact integer OR qualified count / "Uncertain (...)" explanation.>

Primary Student's Posture:
<Seated/leaning posture and identifying position.>

Head Orientation:
<Head and eye-gaze direction relative to classroom front/desk.>

Body Orientation:
<Torso/shoulder alignment distinguished explicitly from head orientation.>

Visible Behavior and Evidence Supporting Assigned Class:
<Concrete pixel-level behavioral cues supporting (or contrasting with) the class.>

Classroom Environment:
<Learning space type, seating geometry, board/screen, study materials.>

Camera Perspective and Angle:
<Camera height, distance, and viewpoint angle.>

Lighting Conditions:
<Light sources, brightness, shadows, backlighting, or glare.>

Image-Specific Characteristics:
<Visual characteristics relevant to robustness (real vs. AI look, blur, density, resolution, occlusion).>

Ambiguities or Limitations:
<"None observed" OR concrete occlusion, multi-class interference, or boundary risks.>

Class-Consistency Assessment:
Status: <Consistent | Weak Evidence | Contradictory / Ambiguous>
<Critical evaluation of whether visible evidence supports Assigned Class.>

Manual Review Required: <Yes — <reason> | No>
```

> [!NOTE]
> **Pre-Update Annotation (`attending_001.txt`):** `labels/Attending/attending_001.txt` was generated during the initial workflow test run before the `Class-Consistency Assessment:` section was added. It includes all 11 visual sections plus `Manual Review Required: No`, and is recorded as `Not recorded (pre-update label)` in the `class_consistency` column of [student_activity_dataset.csv](../Student_Activity_Corpus/student_activity_dataset.csv).

---

## 4. Class-Consistency & Flagging Criteria

During labeling ([scripts/auto_label_workflow.py](../scripts/auto_label_workflow.py)), each image is evaluated against three consistency statuses:

| `class_consistency` | Definition | Mandatory Flagging Rule |
|---|---|---|
| `Consistent` | Clear, direct visual evidence supports `Assigned Class`. | Flagged `Yes` only if notable occlusion, cropping, or localized multi-class interference exists (e.g., `attending_008.jpg`). |
| `Weak Evidence` | Activity is plausible, but evidence is indirect, passive, subtle, low-resolution, or partially occluded. | **Always** sets `Manual Review Required: Yes` (`2` images: `side_talking_006.jpg`, `side_talking_010.jpg`). |
| `Contradictory / Ambiguous` | Visual cues conflict with `Assigned Class`, depict a non-classroom domain, resemble another class, or exhibit mixed dominant activities / AI structural defects. | **Always** sets `Manual Review Required: Yes` (`8` images). |

All flagged records are logged in [labels/MANUAL_REVIEW.md](../labels/MANUAL_REVIEW.md) (`11` images total) and tracked in [labels/SUMMARY_REPORT.md](../labels/SUMMARY_REPORT.md) and [labels/processing_log.jsonl](../labels/processing_log.jsonl).
