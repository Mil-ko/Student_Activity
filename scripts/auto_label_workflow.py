"""Automated vision-based classroom image labeling workflow for Antigravity.

Reads actual classroom images in Student_Activity_Corpus/<class>/ via the
configured vision-capable model (Gemini 4 Hydrogen, using read_file inside
run_workflow agents) and saves structured 12-field natural-language descriptions
to labels/<class>/<image_stem>.txt.

Note:
    This script uses Antigravity `run_workflow` top-level `await` syntax and
    built-in workflow primitives (`agent`, `parallel`, `phase`, `log`,
    `WORKSPACES`), where the configured vision-capable model (`Gemini 4
    Hydrogen`) inspects images directly via `read_file`. Running it directly
    with standard `python3` outside `run_workflow` is not supported because no
    standalone external Hydrogen API/key is configured in this environment.

Usage via Antigravity `run_workflow`:
    Single-image test:
        Args={"target_images": ["Attending/attending_001.jpg"]}
    Process all remaining unlabeled images:
        Args={"target_images": None, "max_images": None, "concurrency": 4}
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

CLASSES = (
    "Attending",
    "Looking_Back",
    "Side_Talking",
    "Using_Mobile_Phone",
    "Sleeping",
)
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}

LABEL_SCHEMA = {
    "type": "object",
    "properties": {
        "image_read_confirmed": {"type": "boolean"},
        "image_filename": {"type": "string"},
        "assigned_class": {"type": "string", "enum": list(CLASSES)},
        "detailed_visual_description": {"type": "string"},
        "number_of_visible_students": {"type": "string"},
        "primary_student_posture": {"type": "string"},
        "head_orientation": {"type": "string"},
        "body_orientation": {"type": "string"},
        "supporting_visual_evidence": {"type": "string"},
        "classroom_environment": {"type": "string"},
        "camera_perspective_and_angle": {"type": "string"},
        "lighting_conditions": {"type": "string"},
        "image_specific_characteristics": {"type": "string"},
        "ambiguities_or_limitations": {"type": "string"},
        "class_consistency_status": {
            "type": "string",
            "enum": ["Consistent", "Weak Evidence", "Contradictory / Ambiguous"],
        },
        "class_consistency_assessment": {"type": "string"},
        "needs_manual_review": {"type": "boolean"},
        "manual_review_reason": {"type": "string"},
    },
    "required": [
        "image_read_confirmed",
        "image_filename",
        "assigned_class",
        "detailed_visual_description",
        "number_of_visible_students",
        "primary_student_posture",
        "head_orientation",
        "body_orientation",
        "supporting_visual_evidence",
        "classroom_environment",
        "camera_perspective_and_angle",
        "lighting_conditions",
        "image_specific_characteristics",
        "ambiguities_or_limitations",
        "class_consistency_status",
        "class_consistency_assessment",
        "needs_manual_review",
        "manual_review_reason",
    ],
    "additionalProperties": False,
}


def build_prompt(image_path: Path, cls: str) -> str:
    """Build strict vision-inspection instructions for a single corpus image."""
    return f"""Inspect ONE classroom image and produce an accurate, evidence-based natural-language label.

Target image file (MUST inspect visually): {image_path}
Assigned dataset class (preserve as given): {cls}

MANDATORY FIRST STEP:
1. Call `read_file(Path="{image_path}")` to visually inspect the actual image pixels before answering.
2. Only set `image_read_confirmed: true` after you have directly viewed the image via `read_file`.

CRITICAL ACCURACY & EVIDENCE RULES:
- Describe ONLY what is directly visible in the image pixels. Never extrapolate or guess from the filename or class label.
- PRIORITY ON ACTIVITY EVIDENCE: Keep descriptions detailed on posture, gaze direction, hand/arm actions, direct object interaction (pen/notebook/laptop/phone/desk), peer interaction, and functional classroom cues. Avoid unnecessary descriptions of clothing styles/colors, hairstyles, footwear, or unrelated clutter (bags, water bottles, pencil cases, jewelry) unless briefly needed to identify which student is the primary target or explain occlusion.
- Never invent exact student counts. Give an exact integer ONLY if every visible student is unambiguously countable; otherwise provide an honest qualified range or write "Uncertain (rear/background students occluded or too dense)" and explain why.
- Never assume phone use unless a mobile phone and clear physical/visual interaction with it are visibly present.
- Explicitly distinguish HEAD orientation from BODY/torso orientation (e.g., head turned 180 degrees backward while torso stays angled forward or partially twisted).
- CLASS-CONSISTENCY ASSESSMENT (MANDATORY): Critically evaluate whether the visible primary behavior truly supports `{cls}` without relying on context assumptions. Never alter `assigned_class`. Classify consistency as:
  * "Consistent": Clear, direct visual evidence supports `{cls}`.
  * "Weak Evidence": Assigned activity is plausible but evidence is indirect, low-resolution, partially occluded, passive, or overly subtle.
  * "Contradictory / Ambiguous": Primary visual cues conflict with `{cls}`, depict an unrelated setting, look closer to another class (e.g. `Looking_Back` vs. `Side_Talking` or students passively looking at a shared laptop rather than talking), or contain mixed dominant activities.
- If `class_consistency_status` is "Weak Evidence" or "Contradictory / Ambiguous", or if the target activity has notable occlusion, multi-class interference, or ambiguity, you MUST set `needs_manual_review: true` and explain the exact reason concisely in `ambiguities_or_limitations`, `class_consistency_assessment`, and `manual_review_reason`.
- Do NOT modify any image file, `metadata.csv`, or `Student_Activity_Corpus/student_activity_dataset.csv` (the owner-corrected `number_of_visible_students` and `number_of_students_showing_target_activity` CSV columns are authoritative and must never be overwritten). Do NOT invent bounding boxes.
- Set `image_filename` to `{image_path.name}` and `assigned_class` to `{cls}`.
- Set `manual_review_reason` to "" (empty string) when `needs_manual_review` is `false`.
"""


def format_label_text(data: dict) -> str:
    """Format validated model output into the standardized 12-field .txt template."""
    lines = [
        f"Image Filename: {data['image_filename'].strip()}",
        f"Assigned Class: {data['assigned_class'].strip()}",
        "",
        "Detailed Visual Description:",
        data["detailed_visual_description"].strip(),
        "",
        "Number of Visible Students:",
        data["number_of_visible_students"].strip(),
        "",
        "Primary Student's Posture:",
        data["primary_student_posture"].strip(),
        "",
        "Head Orientation:",
        data["head_orientation"].strip(),
        "",
        "Body Orientation:",
        data["body_orientation"].strip(),
        "",
        "Visible Behavior and Evidence Supporting Assigned Class:",
        data["supporting_visual_evidence"].strip(),
        "",
        "Classroom Environment:",
        data["classroom_environment"].strip(),
        "",
        "Camera Perspective and Angle:",
        data["camera_perspective_and_angle"].strip(),
        "",
        "Lighting Conditions:",
        data["lighting_conditions"].strip(),
        "",
        "Image-Specific Characteristics:",
        data["image_specific_characteristics"].strip(),
        "",
        "Ambiguities or Limitations:",
        data["ambiguities_or_limitations"].strip(),
        "",
        "Class-Consistency Assessment:",
        f"Status: {data['class_consistency_status'].strip()}",
        data["class_consistency_assessment"].strip(),
        "",
        f"Manual Review Required: {'Yes' if data['needs_manual_review'] else 'No'}"
        + (
            f" — {data['manual_review_reason'].strip()}"
            if data["needs_manual_review"] and data["manual_review_reason"].strip()
            else ""
        ),
        "",
    ]
    return "\n".join(lines)


def scan_corpus(corpus_root: Path, labels_root: Path) -> list[dict]:
    """Scan all five class folders and map each image to its target .txt label."""
    items: list[dict] = []
    for cls in CLASSES:
        cls_dir = corpus_root / cls
        if not cls_dir.is_dir():
            continue
        for img_path in sorted(cls_dir.iterdir()):
            if not img_path.is_file() or img_path.suffix.lower() not in IMAGE_EXTENSIONS:
                continue
            label_path = labels_root / cls / f"{img_path.stem}.txt"
            has_label = label_path.is_file() and label_path.stat().st_size > 0
            items.append(
                {
                    "cls": cls,
                    "rel_id": f"{cls}/{img_path.name}",
                    "image_path": img_path,
                    "label_path": label_path,
                    "has_label": has_label,
                }
            )
    return items


def append_log_entries(log_path: Path, entries: list[dict]) -> None:
    """Append JSONL audit records of every processed/skipped/failed image."""
    with log_path.open("a", encoding="utf-8") as f:
        for entry in entries:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")


def read_all_log_records(log_path: Path) -> list[dict]:
    """Load full JSONL processing history if present."""
    if not log_path.is_file():
        return []
    records = []
    for line in log_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line:
            records.append(json.loads(line))
    return records


def parse_label_metadata(label_text: str) -> dict:
    """Extract review and class-consistency metadata from a saved .txt label."""
    consistency_status = "Not recorded (pre-update label)"
    consistency_note = ""
    manual_review = "Manual Review Required: Yes" in label_text
    manual_reason = ""

    lines = label_text.splitlines()
    for idx, line in enumerate(lines):
        if line.startswith("Status: "):
            consistency_status = line[len("Status: ") :].strip()
            if idx + 1 < len(lines):
                consistency_note = lines[idx + 1].strip()
        elif line.startswith("Manual Review Required: Yes"):
            manual_review = True
            if "—" in line:
                manual_reason = line.split("—", 1)[1].strip()
    return {
        "consistency_status": consistency_status,
        "consistency_note": consistency_note,
        "manual_review": manual_review,
        "manual_reason": manual_reason,
    }


def write_reports(
    labels_root: Path,
    corpus_items: list[dict],
    latest_run_entries: list[dict],
    log_path: Path,
) -> None:
    """Write SUMMARY_REPORT.md and MANUAL_REVIEW.md from disk labels and log history."""
    history = read_all_log_records(log_path)
    latest_by_id: dict[str, dict] = {}
    for rec in history:
        if rec.get("rel_id"):
            latest_by_id[rec["rel_id"]] = rec

    labeled_items: list[dict] = []
    unlabeled_items: list[dict] = []
    manual_review_items: list[dict] = []
    consistency_concerns: list[dict] = []
    failed_items: list[dict] = []

    for item in corpus_items:
        label_exists = item["label_path"].is_file() and item["label_path"].stat().st_size > 0
        rec = latest_by_id.get(item["rel_id"], {})
        if label_exists:
            labeled_items.append(item)
            parsed = parse_label_metadata(item["label_path"].read_text(encoding="utf-8"))
            status = rec.get("class_consistency_status") or parsed["consistency_status"]
            assessment = rec.get("class_consistency_assessment") or parsed["consistency_note"]
            if status in ("Weak Evidence", "Contradictory / Ambiguous"):
                consistency_concerns.append(
                    {
                        "rel_id": item["rel_id"],
                        "status": status,
                        "assessment": assessment,
                    }
                )
            if parsed["manual_review"] or rec.get("needs_manual_review"):
                manual_review_items.append(
                    {
                        "rel_id": item["rel_id"],
                        "label_path": item["label_path"],
                        "consistency_status": status,
                        "reason": rec.get("manual_review_reason")
                        or parsed["manual_reason"]
                        or "Flagged inside generated .txt label (see Ambiguities or Limitations).",
                    }
                )
        else:
            unlabeled_items.append(item)
            if rec.get("status") == "failed":
                failed_items.append(rec)

    ts = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    run_success = sum(1 for e in latest_run_entries if e["status"] == "labeled")
    run_skipped = sum(1 for e in latest_run_entries if e["status"] == "skipped_existing")
    run_failed = sum(1 for e in latest_run_entries if e["status"] == "failed")

    summary_lines = [
        "# Automated Image-Reading & Labeling Summary Report",
        "",
        f"**Updated:** {ts}  ",
        "**Vision Runtime:** Gemini 4 Hydrogen (via Antigravity `run_workflow` + `read_file`)  ",
        f"**Processing Log:** `{log_path}`",
        "",
        "## Corpus Coverage",
        "",
        "| Metric | Count |",
        "|---|---:|",
        f"| Total corpus images | {len(corpus_items)} |",
        f"| Total `.txt` labels saved on disk | {len(labeled_items)} |",
        f"| Remaining unlabeled images | {len(unlabeled_items)} |",
        f"| Flagged for manual review | {len(manual_review_items)} |",
        f"| Class-consistency concerns | {len(consistency_concerns)} |",
        f"| Failed images (still unlabeled) | {len(failed_items)} |",
        "",
        "### Class Breakdown",
        "",
        "| Class | Total Images | Labeled | Remaining Unlabeled |",
        "|---|---:|---:|---:|",
    ]
    for cls in CLASSES:
        cls_all = [x for x in corpus_items if x["cls"] == cls]
        cls_done = [x for x in labeled_items if x["cls"] == cls]
        summary_lines.append(
            f"| `{cls}` | {len(cls_all)} | {len(cls_done)} | {len(cls_all) - len(cls_done)} |"
        )

    summary_lines.extend(
        [
            "",
            "## Latest Run Breakdown",
            "",
            f"- **Newly labeled:** {run_success}",
            f"- **Skipped (existing approved label preserved):** {run_skipped}",
            f"- **Failed:** {run_failed}",
            "",
            "## Class-Consistency Concerns",
            "",
        ]
    )

    if not consistency_concerns:
        summary_lines.append("No `Weak Evidence` or `Contradictory / Ambiguous` labels identified.")
    else:
        summary_lines.append("| Image | Consistency Status | Assessment |")
        summary_lines.append("|---|---|---|")
        for c_item in consistency_concerns:
            note = c_item["assessment"].replace("|", "\\|")
            summary_lines.append(f"| `{c_item['rel_id']}` | {c_item['status']} | {note} |")

    summary_lines.extend(["", "## Successfully Labeled Images", ""])
    if not labeled_items:
        summary_lines.append("None yet.")
    else:
        for item in labeled_items:
            summary_lines.append(f"- `{item['rel_id']}` -> `{item['label_path']}`")

    if failed_items:
        summary_lines.extend(["", "### Failed Images Requiring Retry", ""])
        for f_rec in failed_items:
            summary_lines.append(f"- `{f_rec['rel_id']}`: {f_rec.get('error', 'Unknown error')}")

    summary_lines.extend(
        [
            "",
            "See `MANUAL_REVIEW.md` for the full list of images flagged for manual verification.",
        ]
    )
    (labels_root / "SUMMARY_REPORT.md").write_text("\n".join(summary_lines) + "\n", encoding="utf-8")

    review_lines = [
        "# Images Flagged for Manual Review",
        "",
        f"**Updated:** {ts}  ",
        f"**Total Flagged:** {len(manual_review_items)} of {len(labeled_items)} labeled images",
        "",
    ]
    if not manual_review_items:
        review_lines.append("No labeled images are currently flagged for manual review.")
    else:
        review_lines.append("| Image | Consistency Status | Label File | Review Reason |")
        review_lines.append("|---|---|---|---|")
        for m in manual_review_items:
            reason = m["reason"].replace("|", "\\|")
            review_lines.append(
                f"| `{m['rel_id']}` | {m['consistency_status']} | `{m['label_path']}` | {reason} |"
            )
    (labels_root / "MANUAL_REVIEW.md").write_text("\n".join(review_lines) + "\n", encoding="utf-8")


async def run_antigravity_workflow() -> None:
    """Execute automated vision labeling inside Antigravity `run_workflow`."""
    workspace = Path(WORKSPACES[0])  # noqa: F821
    corpus_root = workspace / "Student_Activity_Corpus"
    labels_root = workspace / "labels"
    log_path = labels_root / "processing_log.jsonl"

    run_args = args if "args" in globals() and isinstance(args, dict) else {}  # noqa: F821
    target_images = set(run_args.get("target_images") or [])
    max_images = run_args.get("max_images")
    concurrency = max(1, int(run_args.get("concurrency") or 4))
    overwrite = bool(run_args.get("overwrite", False))

    phase("Scan Corpus")  # noqa: F821
    all_items = scan_corpus(corpus_root, labels_root)
    log(f"Found {len(all_items)} total images across {len(CLASSES)} classes.")  # noqa: F821

    if target_images:
        selected = [x for x in all_items if x["rel_id"] in target_images]
        missing_targets = target_images - {x["rel_id"] for x in selected}
        if missing_targets:
            raise ValueError(f"Requested target_images not found: {sorted(missing_targets)}")
    else:
        selected = all_items

    run_entries: list[dict] = []
    to_process: list[dict] = []
    for item in selected:
        if item["has_label"] and not overwrite:
            run_entries.append(
                {
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                    "rel_id": item["rel_id"],
                    "class": item["cls"],
                    "status": "skipped_existing",
                    "label_path": str(item["label_path"]),
                }
            )
        else:
            to_process.append(item)

    if max_images is not None:
        to_process = to_process[: int(max_images)]

    log(f"Queued {len(to_process)} unlabeled image(s); skipped {len(run_entries)} existing label(s).")  # noqa: F821

    phase("Inspect Images With Vision Model")  # noqa: F821

    async def label_one(item: dict) -> dict:
        prompt = build_prompt(item["image_path"], item["cls"])
        last_exc: Exception | None = None
        for attempt in range(2):
            try:
                result = await agent(  # noqa: F821
                    prompt,
                    schema=LABEL_SCHEMA,
                    role=f"Vision Label {item['rel_id']}",
                    type_name="self",
                    workspace="inherit",
                    model="inherit",
                )
                if not result.get("image_read_confirmed"):
                    raise RuntimeError("Model returned image_read_confirmed=False; refusing unverified label.")

                if result["class_consistency_status"] in ("Weak Evidence", "Contradictory / Ambiguous"):
                    result["needs_manual_review"] = True
                    if not result["manual_review_reason"].strip():
                        result["manual_review_reason"] = result["class_consistency_assessment"].strip()

                result["image_filename"] = item["image_path"].name
                result["assigned_class"] = item["cls"]
                item["label_path"].parent.mkdir(parents=True, exist_ok=True)
                item["label_path"].write_text(format_label_text(result), encoding="utf-8")

                entry = {
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                    "rel_id": item["rel_id"],
                    "class": item["cls"],
                    "status": "labeled",
                    "label_path": str(item["label_path"]),
                    "class_consistency_status": result["class_consistency_status"],
                    "class_consistency_assessment": result["class_consistency_assessment"],
                    "needs_manual_review": bool(result["needs_manual_review"]),
                    "manual_review_reason": result["manual_review_reason"],
                }
                log(
                    f"[OK] {item['rel_id']} -> {item['label_path'].name} "
                    f"(consistency={entry['class_consistency_status']}, review={entry['needs_manual_review']})"
                )  # noqa: F821
                return entry
            except Exception as exc:
                last_exc = exc
                if attempt == 0:
                    log(f"[RETRY] {item['rel_id']} attempt 1 failed ({exc}); retrying once...")  # noqa: F821

        entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "rel_id": item["rel_id"],
            "class": item["cls"],
            "status": "failed",
            "error": str(last_exc),
        }
        log(f"[FAIL] {item['rel_id']}: {last_exc}")  # noqa: F821
        return entry

    for start in range(0, len(to_process), concurrency):
        batch = to_process[start : start + concurrency]
        batch_results = await parallel(batch, label_one)  # noqa: F821
        run_entries.extend(batch_results)

    phase("Write Logs & Reports")  # noqa: F821
    append_log_entries(log_path, run_entries)
    refreshed_items = scan_corpus(corpus_root, labels_root)
    write_reports(labels_root, refreshed_items, run_entries, log_path)

    labeled_count = sum(1 for e in run_entries if e["status"] == "labeled")
    failed_count = sum(1 for e in run_entries if e["status"] == "failed")
    print(f"Done: labeled={labeled_count}, skipped={len(run_entries) - labeled_count - failed_count}, failed={failed_count}")


await run_antigravity_workflow()  # noqa: F821
