"""Automated dataset quality assessment, duplicate detection, and distribution reporting.

Reads the canonical corpus (Student_Activity_Corpus/), labels (labels/*.txt),
and leakage-safe split manifest (splits/split_manifest.csv) read-only, computes
objective image quality and perceptual similarity metrics, and outputs
machine-readable CSV/JSON reports under quality_assessment/ and splits/.
"""

from __future__ import annotations

import csv
import hashlib
import json
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
CORPUS_DIR = ROOT / "Student_Activity_Corpus"
DATASET_CSV = CORPUS_DIR / "student_activity_dataset.csv"
METADATA_CSV = CORPUS_DIR / "metadata.csv"
MANIFEST_CSV = ROOT / "splits" / "split_manifest.csv"
QA_DIR = ROOT / "quality_assessment"
SPLITS_DIR = ROOT / "splits"

CLASSES = [
    "Attending",
    "Looking_Back",
    "Side_Talking",
    "Using_Mobile_Phone",
    "Sleeping",
]
RTES_TARGET_PER_CLASS = 100
GENERAL_MIN_PER_CLASS = 10


def _compute_dhash_bits(gray_img: np.ndarray) -> np.ndarray:
    small = cv2.resize(gray_img, (9, 8), interpolation=cv2.INTER_AREA)
    return (small[:, 1:] > small[:, :-1]).flatten()


def _dhash_hex(bits: np.ndarray) -> str:
    val = 0
    for b in bits:
        val = (val << 1) | int(bool(b))
    return f"{val:016x}"


def _parse_label_fields(label_path: Path) -> dict[str, str]:
    """Extract key narrative sections from a 12-field .txt label file."""
    text = label_path.read_text(encoding="utf-8")
    sections: dict[str, str] = {}
    headers = [
        "Number of Visible Students:",
        "Camera Perspective and Angle:",
        "Lighting Conditions:",
        "Image-Specific Characteristics:",
        "Ambiguities or Limitations:",
    ]
    lines = text.splitlines()
    current_key: str | None = None
    buf: list[str] = []

    def _flush() -> None:
        if current_key is not None:
            sections[current_key] = " ".join(s.strip() for s in buf if s.strip())

    for line in lines:
        stripped = line.strip()
        if stripped in headers:
            _flush()
            current_key = stripped.rstrip(":")
            buf = []
        elif stripped.startswith(("Class-Consistency Assessment:", "Manual Review Required:", "Image Filename:", "Assigned Class:")):
            _flush()
            current_key = None
            buf = []
        elif current_key is not None:
            buf.append(stripped)
    _flush()
    return sections


def _assess_single_image(row: dict) -> tuple[dict, np.ndarray]:
    """Measure pixel readability, resolution, brightness, contrast, sharpness, and dHash."""
    img_path = ROOT / row["image_path"]
    raw_bytes = img_path.read_bytes()
    md5_hex = hashlib.md5(raw_bytes).hexdigest()

    with Image.open(img_path) as im:
        im.verify()
    with Image.open(img_path) as im:
        actual_w, actual_h = im.size
        pil_fmt = (im.format or "").upper()
        rgb = np.asarray(ImageOps.exif_transpose(im).convert("RGB"))

    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    h, w = gray.shape
    std_h = max(1, int(round(h * 640.0 / max(1, w))))
    gray_640 = cv2.resize(gray, (640, std_h), interpolation=cv2.INTER_AREA)

    mean_luma = float(np.mean(gray))
    std_luma = float(np.std(gray))
    lap_native = float(cv2.Laplacian(gray, cv2.CV_64F).var())
    lap_640 = float(cv2.Laplacian(gray_640, cv2.CV_64F).var())
    edge_density = float(np.mean(cv2.Canny(gray_640, 50, 150) > 0))

    dhash_bits = _compute_dhash_bits(gray)
    lbl_sections = _parse_label_fields(ROOT / row["annotation_file"])
    ambiguity_txt = lbl_sections.get("Ambiguities or Limitations", "")
    chars_txt = lbl_sections.get("Image-Specific Characteristics", "")
    has_occlusion_note = any(
        kw in (ambiguity_txt + " " + chars_txt + " " + row["detailed_description"]).lower()
        for kw in ("occlud", "overlap", "cropped", "blur", "backlit", "shadow")
    )

    record = {
        "image_id": row["image_id"],
        "image_filename": row["image_filename"],
        "activity_class": row["activity_class"],
        "image_path": row["image_path"],
        "file_bytes": len(raw_bytes),
        "actual_width": actual_w,
        "actual_height": actual_h,
        "megapixels": round((actual_w * actual_h) / 1_000_000.0, 3),
        "aspect_ratio": round(actual_w / max(1, actual_h), 3),
        "pil_format": pil_fmt,
        "csv_format": row["image_format"],
        "md5_hash": md5_hex,
        "dhash_64": _dhash_hex(dhash_bits),
        "mean_luma": round(mean_luma, 1),
        "luma_std": round(std_luma, 1),
        "laplacian_var_native": round(lap_native, 1),
        "laplacian_var_640px": round(lap_640, 1),
        "edge_density_640px": round(edge_density, 4),
        "low_resolution_flag": str(min(actual_w, actual_h) < 480).lower(),
        "source_type": row["source_type"],
        "session_id": row["session_id"],
        "license_code": row["license_code"],
        "review_status": row["review_status"],
        "class_consistency": row["class_consistency"],
        "number_of_visible_students": int(row["number_of_visible_students"]),
        "number_of_students_showing_target_activity": int(row["number_of_students_showing_target_activity"]),
        "occlusion_or_overlap_noted": str(has_occlusion_note).lower(),
        "txt_ambiguities": ambiguity_txt,
        "txt_visible_count_note": lbl_sections.get("Number of Visible Students", ""),
    }
    return record, dhash_bits


def _write_csv(path: Path, fieldnames: list[str], rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def main() -> None:
    QA_DIR.mkdir(parents=True, exist_ok=True)
    SPLITS_DIR.mkdir(parents=True, exist_ok=True)

    with open(DATASET_CSV, newline="", encoding="utf-8") as f:
        ds_rows = list(csv.DictReader(f))
    with open(MANIFEST_CSV, newline="", encoding="utf-8") as f:
        sp_rows = {r["image_id"]: r for r in csv.DictReader(f)}

    qa_records: list[dict] = []
    dhashes: dict[str, np.ndarray] = {}
    for r in ds_rows:
        rec, bits = _assess_single_image(r)
        sp = sp_rows.get(r["image_id"], {})
        rec["leakage_group"] = sp.get("leakage_group", r["image_id"])
        rec["split"] = sp.get("split", "unknown")
        rec["cv_val_fold"] = sp.get("cv_val_fold", "")
        qa_records.append(rec)
        dhashes[r["image_id"]] = bits

    # 1. Per-image quality assessment CSV
    qa_fields = list(qa_records[0].keys())
    _write_csv(QA_DIR / "quality_assessment_results.csv", qa_fields, qa_records)

    # 2. Duplicate & near-duplicate report CSV (exact MD5 + perceptual dHash + semantic leakage groups)
    md5_groups: dict[str, list[str]] = defaultdict(list)
    leak_groups: dict[str, list[str]] = defaultdict(list)
    for rec in qa_records:
        md5_groups[rec["md5_hash"]].append(rec["image_id"])
        leak_groups[rec["leakage_group"]].append(rec["image_id"])

    pair_dists: list[tuple[int, str, str]] = []
    ids = [r["image_id"] for r in qa_records]
    for i in range(len(ids)):
        for j in range(i + 1, len(ids)):
            dist = int(np.sum(dhashes[ids[i]] != dhashes[ids[j]]))
            pair_dists.append((dist, ids[i], ids[j]))
    pair_dists.sort()

    dup_rows: list[dict] = []
    for rec in qa_records:
        same_md5 = [x for x in md5_groups[rec["md5_hash"]] if x != rec["image_id"]]
        same_grp = [x for x in leak_groups[rec["leakage_group"]] if x != rec["image_id"]]
        # Closest dhash neighbor for this image
        best_dist, best_other = min(
            (int(np.sum(dhashes[rec["image_id"]] != dhashes[other])), other)
            for other in ids
            if other != rec["image_id"]
        )
        dup_rows.append({
            "image_id": rec["image_id"],
            "activity_class": rec["activity_class"],
            "md5_hash": rec["md5_hash"],
            "exact_md5_duplicate_count": len(same_md5),
            "exact_md5_duplicates": ";".join(same_md5) if same_md5 else "None",
            "dhash_64": rec["dhash_64"],
            "closest_dhash_neighbor": best_other,
            "closest_dhash_hamming_dist": best_dist,
            "perceptual_near_duplicate_le_10": str(best_dist <= 10).lower(),
            "semantic_leakage_group": rec["leakage_group"],
            "shared_scene_group_peers": ";".join(same_grp) if same_grp else "None",
            "disposition": "Unique pixel content; grouped safely in split_manifest.csv" if same_grp else "Unique",
        })
    _write_csv(QA_DIR / "duplicate_report.csv", list(dup_rows[0].keys()), dup_rows)

    # 3. Class distribution report CSV (including RTES 100/class target & shortfall)
    cls_dist_rows: list[dict] = []
    for cls in CLASSES:
        sub = [r for r in qa_records if r["activity_class"] == cls]
        ai_n = sum(1 for r in sub if r["source_type"].startswith("AI"))
        web_n = sum(1 for r in sub if r["source_type"] == "Real photograph (Public web)")
        vid_n = sum(1 for r in sub if "video frame" in r["source_type"].lower())
        unk_lic = sum(1 for r in sub if r["license_code"] == "unknown")
        vis_sum = sum(r["number_of_visible_students"] for r in sub)
        tgt_sum = sum(r["number_of_students_showing_target_activity"] for r in sub)
        tr_n = sum(1 for r in sub if r["split"] == "train")
        va_n = sum(1 for r in sub if r["split"] == "val")
        te_n = sum(1 for r in sub if r["split"] == "test")
        cls_dist_rows.append({
            "activity_class": cls,
            "actual_count": len(sub),
            "general_min_target": GENERAL_MIN_PER_CLASS,
            "rtes_target_count": RTES_TARGET_PER_CLASS,
            "rtes_shortfall": max(0, RTES_TARGET_PER_CLASS - len(sub)),
            "share_pct": round(100.0 * len(sub) / len(qa_records), 1),
            "ai_generated_count": ai_n,
            "public_web_real_count": web_n,
            "user_video_frame_count": vid_n,
            "verified_cc_or_ai_license_count": len(sub) - unk_lic,
            "unknown_license_count": unk_lic,
            "total_visible_students": vis_sum,
            "total_target_students": tgt_sum,
            "train_count": tr_n,
            "val_count": va_n,
            "test_count": te_n,
        })
    cls_dist_rows.append({
        "activity_class": "TOTAL",
        "actual_count": len(qa_records),
        "general_min_target": GENERAL_MIN_PER_CLASS * len(CLASSES),
        "rtes_target_count": RTES_TARGET_PER_CLASS * len(CLASSES),
        "rtes_shortfall": max(0, RTES_TARGET_PER_CLASS * len(CLASSES) - len(qa_records)),
        "share_pct": 100.0,
        "ai_generated_count": sum(r["ai_generated_count"] for r in cls_dist_rows),
        "public_web_real_count": sum(r["public_web_real_count"] for r in cls_dist_rows),
        "user_video_frame_count": sum(r["user_video_frame_count"] for r in cls_dist_rows),
        "verified_cc_or_ai_license_count": sum(r["verified_cc_or_ai_license_count"] for r in cls_dist_rows),
        "unknown_license_count": sum(r["unknown_license_count"] for r in cls_dist_rows),
        "total_visible_students": sum(r["total_visible_students"] for r in cls_dist_rows),
        "total_target_students": sum(r["total_target_students"] for r in cls_dist_rows),
        "train_count": sum(r["train_count"] for r in cls_dist_rows),
        "val_count": sum(r["val_count"] for r in cls_dist_rows),
        "test_count": sum(r["test_count"] for r in cls_dist_rows),
    })
    _write_csv(QA_DIR / "class_distribution.csv", list(cls_dist_rows[0].keys()), cls_dist_rows)

    # 4. Split & Fold class distribution CSV
    split_dist_rows: list[dict] = []
    for sp_name in ("train", "val", "test"):
        for cls in CLASSES:
            sub = [r for r in qa_records if r["split"] == sp_name and r["activity_class"] == cls]
            split_dist_rows.append({
                "partition_scheme": "static_6_2_2",
                "partition_name": sp_name,
                "activity_class": cls,
                "image_count": len(sub),
                "ai_count": sum(1 for r in sub if r["source_type"].startswith("AI")),
                "real_count": sum(1 for r in sub if not r["source_type"].startswith("AI")),
                "visible_students_sum": sum(r["number_of_visible_students"] for r in sub),
                "target_students_sum": sum(r["number_of_students_showing_target_activity"] for r in sub),
            })
    for fold_idx in range(5):
        for cls in CLASSES:
            sub = [r for r in qa_records if r["cv_val_fold"] == str(fold_idx) and r["activity_class"] == cls]
            split_dist_rows.append({
                "partition_scheme": "grouped_5fold_cv_val",
                "partition_name": f"fold_{fold_idx}",
                "activity_class": cls,
                "image_count": len(sub),
                "ai_count": sum(1 for r in sub if r["source_type"].startswith("AI")),
                "real_count": sum(1 for r in sub if not r["source_type"].startswith("AI")),
                "visible_students_sum": sum(r["number_of_visible_students"] for r in sub),
                "target_students_sum": sum(r["number_of_students_showing_target_activity"] for r in sub),
            })
    _write_csv(SPLITS_DIR / "split_class_distribution.csv", list(split_dist_rows[0].keys()), split_dist_rows)

    # 5. Invalid / suspicious / cautionary annotations report CSV
    susp_rows: list[dict] = []
    for rec in qa_records:
        flags: list[str] = []
        severity = "Info"
        disposition = "Retained and documented"

        if rec["class_consistency"] == "Weak Evidence":
            flags.append("Weak class consistency in .txt (closed mouth, shared downward notebook gaze; background peers Attending)")
            severity = "Medium"
            disposition = "Retained after owner visual approval (2026-12-17); foreground pair clearly breaks lecture orientation"
        if rec["class_consistency"] == "Not recorded (pre-update label)":
            flags.append("Legacy pre-update .txt format (missing Class-Consistency Assessment block)")
            severity = "Low"
            disposition = "Retained intact per label-preservation rule; visually verified approved"
        if rec["license_code"] == "unknown":
            if "video frame" in rec["source_type"].lower():
                flags.append("User video frame lacks explicit source URL, creator, license, and consent record")
                severity = "High"
                disposition = "Restricted to academic evaluation; replace with consented capture before external sharing"
            else:
                flags.append("Public web image lacks verified CC subtype and legal creator attribution")
                severity = "Medium"
                disposition = "Restricted to coursework evaluation pending host-page license verification"
        if rec["low_resolution_flag"] == "true":
            flags.append(f"Low native resolution ({rec['actual_width']}x{rec['actual_height']} px < 480px min side)")
            if severity == "Info":
                severity = "Low"
        if rec["source_type"].startswith("AI") and rec["activity_class"] == "Looking_Back":
            flags.append("100% synthetic AI class (Looking_Back has 0 real photos; domain-shortcut risk)")
            if severity == "Info":
                severity = "Medium"
        if rec["txt_visible_count_note"] and str(rec["number_of_visible_students"]) not in rec["txt_visible_count_note"]:
            flags.append("Qualitative/uncertain count note in preserved .txt differs from owner-corrected integer CSV count")
            if severity == "Info":
                severity = "Low"
            disposition = "Authoritative owner CSV integer count preserved; legacy .txt preserved untouched"

        if flags:
            susp_rows.append({
                "image_id": rec["image_id"],
                "image_filename": rec["image_filename"],
                "activity_class": rec["activity_class"],
                "severity": severity,
                "flags": " | ".join(flags),
                "csv_visible_students": rec["number_of_visible_students"],
                "csv_target_students": rec["number_of_students_showing_target_activity"],
                "license_code": rec["license_code"],
                "disposition": disposition,
            })
    _write_csv(QA_DIR / "invalid_or_suspicious_annotations.csv", list(susp_rows[0].keys()), susp_rows)

    # 6. Summary JSON report
    summary = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "corpus_summary": {
            "total_images": len(qa_records),
            "classes": len(CLASSES),
            "images_per_class": dict(Counter(r["activity_class"] for r in qa_records)),
            "general_min_target_total": GENERAL_MIN_PER_CLASS * len(CLASSES),
            "rtes_strict_target_total": RTES_TARGET_PER_CLASS * len(CLASSES),
            "rtes_shortfall_total": max(0, RTES_TARGET_PER_CLASS * len(CLASSES) - len(qa_records)),
            "total_bytes": sum(r["file_bytes"] for r in qa_records),
            "total_mb": round(sum(r["file_bytes"] for r in qa_records) / (1024 * 1024), 2),
            "formats": dict(Counter(r["csv_format"] for r in qa_records)),
            "width_range": [min(r["actual_width"] for r in qa_records), max(r["actual_width"] for r in qa_records)],
            "height_range": [min(r["actual_height"] for r in qa_records), max(r["actual_height"] for r in qa_records)],
        },
        "duplicate_analysis": {
            "unique_md5_count": len(md5_groups),
            "exact_md5_duplicates": len(qa_records) - len(md5_groups),
            "min_dhash_hamming_distance_64bit": pair_dists[0][0],
            "closest_dhash_pair": [pair_dists[0][1], pair_dists[0][2]],
            "perceptual_near_duplicates_le_10": sum(1 for d, _, _ in pair_dists if d <= 10),
            "semantic_leakage_groups_total": len(leak_groups),
            "multi_image_leakage_groups": {k: v for k, v in leak_groups.items() if len(v) > 1},
        },
        "clarity_and_lighting": {
            "mean_luma_range": [round(min(r["mean_luma"] for r in qa_records), 1), round(max(r["mean_luma"] for r in qa_records), 1)],
            "laplacian_var_640px_range": [round(min(r["laplacian_var_640px"] for r in qa_records), 1), round(max(r["laplacian_var_640px"] for r in qa_records), 1)],
            "low_resolution_lt_480px_count": sum(1 for r in qa_records if r["low_resolution_flag"] == "true"),
            "occlusion_or_overlap_noted_count": sum(1 for r in qa_records if r["occlusion_or_overlap_noted"] == "true"),
        },
        "diversity_and_provenance": {
            "source_types": dict(Counter(r["source_type"] for r in qa_records)),
            "sessions": dict(Counter(r["session_id"] for r in qa_records)),
            "licenses": dict(Counter(r["license_code"] for r in qa_records)),
        },
        "owner_counts_and_annotations": {
            "visible_students_total": sum(r["number_of_visible_students"] for r in qa_records),
            "target_students_total": sum(r["number_of_students_showing_target_activity"] for r in qa_records),
            "suspicious_or_cautionary_records": len(susp_rows),
            "bounding_box_status": "not_annotated_whole_image_stage1",
        },
        "records": qa_records,
    }
    (QA_DIR / "quality_assessment.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Generated quality assessment outputs in {QA_DIR} and {SPLITS_DIR}: {len(qa_records)} records, {len(susp_rows)} cautionary/suspicious rows.")


if __name__ == "__main__":
    main()
