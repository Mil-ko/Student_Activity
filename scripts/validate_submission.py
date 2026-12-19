"""Comprehensive dataset, metadata, split, report, and submission package validator."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import xml.etree.ElementTree as ET
import zipfile
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
CORPUS = ROOT / "Student_Activity_Corpus"
ZIP_PATH = ROOT / "submission.zip"
VAL_OUT = ROOT / "validation" / "validation_results.txt"

CLASSES = [
    "Attending",
    "Looking_Back",
    "Side_Talking",
    "Using_Mobile_Phone",
    "Sleeping",
]
EXPECTED_DATASET_CSV_SHA256 = "dd89c8e74f30f449f5911ce1245f63e023b1604e60132bf9da8ee615100f8331"


def validate_all(check_zip: bool = True) -> list[str]:
    lines: list[str] = []
    ok_checks = 0
    warn_checks = 0

    def log_pass(msg: str) -> None:
        nonlocal ok_checks
        ok_checks += 1
        lines.append(f"[PASS] {msg}")

    def log_warn(msg: str) -> None:
        nonlocal warn_checks
        warn_checks += 1
        lines.append(f"[WARN] {msg}")

    lines.append("CLASSROOM STUDENT ACTIVITY MONITORING — SUBMISSION VALIDATION LOG")
    lines.append(f"Timestamp (UTC): {datetime.now(timezone.utc).isoformat(timespec='seconds')}")
    lines.append(f"Repository Root: {ROOT}")
    lines.append("-" * 72)

    # 1. Verify class folders, filenames, image readability, and MD5 uniqueness
    disk_images: list[Path] = []
    class_counts: dict[str, int] = {}
    for cls in CLASSES:
        cdir = CORPUS / cls
        assert cdir.is_dir(), f"Missing class folder: {cdir}"
        imgs = sorted(p for p in cdir.iterdir() if p.is_file())
        class_counts[cls] = len(imgs)
        disk_images.extend(imgs)

    assert len(disk_images) == 50, f"Expected 50 corpus images, found {len(disk_images)}"
    assert len({p.name for p in disk_images}) == 50, "Duplicate filenames detected!"
    md5_set = set()
    img_info: dict[str, tuple[int, int, str]] = {}
    for p in disk_images:
        md5_set.add(hashlib.md5(p.read_bytes()).hexdigest())
        with Image.open(p) as im:
            im.verify()
        with Image.open(p) as im:
            fmt = "JPG" if (im.format or "").upper() in ("JPEG", "JPG") else (im.format or "").upper()
            img_info[p.name] = (im.size[0], im.size[1], fmt)
    assert len(md5_set) == 50, "Duplicate MD5 hashes detected!"
    log_pass(f"Five class folders verified: {class_counts} (total={len(disk_images)}, 50/50 readable, 50/50 unique filenames & MD5).")
    log_warn("RTES Page-1 target is 500 images (100/class); actual count is 50 (10/class, meeting Page-3 general minimum; shortfall=450).")

    # 2. Verify authoritative owner-corrected student_activity_dataset.csv integrity
    ds_csv = CORPUS / "student_activity_dataset.csv"
    actual_sha = hashlib.sha256(ds_csv.read_bytes()).hexdigest()
    assert actual_sha == EXPECTED_DATASET_CSV_SHA256, f"Authoritative CSV SHA mismatch: {actual_sha}"
    with open(ds_csv, newline="", encoding="utf-8") as f:
        ds_rows = list(csv.DictReader(f))
    assert len(ds_rows) == 50
    vis_sum = sum(int(r["number_of_visible_students"]) for r in ds_rows)
    tgt_sum = sum(int(r["number_of_students_showing_target_activity"]) for r in ds_rows)
    assert vis_sum == 628 and tgt_sum == 193
    log_pass(f"Authoritative owner CSV preserved unchanged (SHA-256={actual_sha[:16]}..., visible={vis_sum}, target={tgt_sum}).")

    # 3. Validate metadata.csv, metadata.xlsx, and annotations.json against images & authoritative counts
    with open(CORPUS / "metadata.csv", newline="", encoding="utf-8") as f:
        md_rows = list(csv.DictReader(f))
    assert len(md_rows) == 50
    req_md_cols = {
        "image_filename", "activity_class", "number_of_visible_students",
        "number_of_students_showing_target_activity", "image_width", "image_height",
        "image_format", "source", "session_id", "review_status",
    }
    assert req_md_cols.issubset(md_rows[0].keys())

    ds_by_fname = {r["image_filename"]: r for r in ds_rows}
    for mr in md_rows:
        fn = mr["image_filename"]
        w, h, fmt = img_info[fn]
        dr = ds_by_fname[fn]
        assert int(mr["image_width"]) == w and int(mr["image_height"]) == h
        assert mr["image_format"] == fmt
        assert mr["activity_class"] == dr["activity_class"]
        assert mr["number_of_visible_students"] == dr["number_of_visible_students"]
        assert mr["number_of_students_showing_target_activity"] == dr["number_of_students_showing_target_activity"]

    with zipfile.ZipFile(CORPUS / "metadata.xlsx", "r") as z:
        root_xml = ET.fromstring(z.read("xl/worksheets/sheet1.xml"))
        xlsx_rows = root_xml.findall(".//{http://schemas.openxmlformats.org/spreadsheetml/2006/main}row")
        assert len(xlsx_rows) == 51

    ann_json = json.loads((CORPUS / "annotations.json").read_text(encoding="utf-8"))
    assert len(ann_json) == 50
    for aj in ann_json:
        dr = ds_by_fname[aj["image_filename"]]
        assert aj["number_of_visible_students"] == dr["number_of_visible_students"]
        assert aj["number_of_students_showing_target_activity"] == dr["number_of_students_showing_target_activity"]
    log_pass("metadata.csv, metadata.xlsx (51 rows), and annotations.json match disk images and authoritative counts 50/50.")

    # 4. Verify labels/*.txt and annotations/student_annotations.csv
    with open(ROOT / "annotations" / "student_annotations.csv", newline="", encoding="utf-8") as f:
        sa_rows = list(csv.DictReader(f))
    assert len(sa_rows) == 50
    for sr in sa_rows:
        assert (ROOT / sr["annotation_file"]).is_file()
        assert sr["bbox_annotation_status"] == "unannotated_whole_image_only"
    log_pass("50/50 labels/*.txt resolve and annotations/student_annotations.csv is consistent (0 fabricated bounding boxes).")

    # 5. Verify split integrity & leakage grouping
    with open(ROOT / "splits" / "split_manifest.csv", newline="", encoding="utf-8") as f:
        sp_rows = list(csv.DictReader(f))
    assert len(sp_rows) == 50
    sp_counts = Counter((r["split"], r["activity_class"]) for r in sp_rows)
    for sp_name, exp in (("train", 6), ("val", 2), ("test", 2)):
        for cls in CLASSES:
            assert sp_counts[(sp_name, cls)] == exp
    grp_splits: dict[str, set[str]] = {}
    grp_folds: dict[str, set[str]] = {}
    for r in sp_rows:
        grp_splits.setdefault(r["leakage_group"], set()).add(r["split"])
        grp_folds.setdefault(r["leakage_group"], set()).add(r["cv_val_fold"])
    assert all(len(v) == 1 for v in grp_splits.values())
    assert all(len(v) == 1 for v in grp_folds.values())
    log_pass(f"splits/split_manifest.csv verified: 30 train / 10 val / 10 test (6/2/2 per class) across {len(grp_splits)} leakage groups (0 leaks).")

    # 6. Verify PDF reports, quality artifacts, and architecture diagrams
    required_files = [
        CORPUS / "Dataset_Report.pdf",
        ROOT / "reports" / "Final_Assignment_Report.pdf",
        ROOT / "quality_assessment" / "quality_report.pdf",
        ROOT / "quality_assessment" / "duplicate_report.csv",
        ROOT / "quality_assessment" / "class_distribution.csv",
        ROOT / "quality_assessment" / "quality_assessment_results.csv",
        ROOT / "quality_assessment" / "quality_assessment.json",
        ROOT / "quality_assessment" / "invalid_or_suspicious_annotations.csv",
        ROOT / "docs" / "diagrams" / "system_architecture.dot",
        ROOT / "docs" / "diagrams" / "system_architecture.png",
        ROOT / "docs" / "diagrams" / "system_architecture.svg",
        ROOT / "docs" / "DATASET_METHODOLOGY.md",
        ROOT / "docs" / "EMBEDDED_SYSTEM_CONSIDERATIONS.md",
        ROOT / "docs" / "PRIVACY_AND_DATA_GOVERNANCE.md",
    ]
    for rf in required_files:
        assert rf.is_file() and rf.stat().st_size > 0, f"Missing/empty required file: {rf}"
        if rf.suffix == ".pdf":
            assert rf.read_bytes()[:4] == b"%PDF", f"Invalid PDF header: {rf}"
    with Image.open(ROOT / "docs" / "diagrams" / "system_architecture.png") as diag_im:
        assert diag_im.size[0] >= 1200 and diag_im.size[1] >= 500
    log_pass("All PDFs (%PDF header verified), quality CSV/JSON reports, docs, and architecture diagrams exist and are readable.")

    # 7. Verify submission.zip archive
    if check_zip:
        assert ZIP_PATH.is_file(), f"Missing {ZIP_PATH}"
        with zipfile.ZipFile(ZIP_PATH, "r") as zf:
            assert zf.testzip() is None
            names = set(zf.namelist())
            assert len(names) >= 124
            for cls in CLASSES:
                cls_entries = [n for n in names if n.startswith(f"Student_Activity_Submission/Student_Activity_Corpus/{cls}/")]
                assert len(cls_entries) == 10, f"Zip class count mismatch for {cls}: {len(cls_entries)}"
            for req_arc in (
                "Student_Activity_Submission/Student_Activity_Corpus/metadata.csv",
                "Student_Activity_Submission/Student_Activity_Corpus/metadata.xlsx",
                "Student_Activity_Submission/Student_Activity_Corpus/Dataset_Report.pdf",
                "Student_Activity_Submission/annotations/student_annotations.csv",
                "Student_Activity_Submission/splits/split_manifest.csv",
                "Student_Activity_Submission/quality_assessment/quality_report.pdf",
                "Student_Activity_Submission/quality_assessment/duplicate_report.csv",
                "Student_Activity_Submission/quality_assessment/class_distribution.csv",
                "Student_Activity_Submission/architecture/architecture_diagram.png",
                "Student_Activity_Submission/architecture/architecture_diagram.svg",
                "Student_Activity_Submission/reports/Final_Assignment_Report.pdf",
                "Student_Activity_Submission/documentation/LABELING_GUIDE.md",
                "Student_Activity_Submission/documentation/DATASET_METHODOLOGY.md",
                "Student_Activity_Submission/documentation/EMBEDDED_SYSTEM_CONSIDERATIONS.md",
                "Student_Activity_Submission/validation/validation_results.txt",
            ):
                assert req_arc in names, f"Missing from submission.zip: {req_arc}"
        log_pass(f"submission.zip verified ({ZIP_PATH.stat().st_size:,} bytes, {len(names)} entries, CRC testzip=OK).")

    lines.append("-" * 72)
    lines.append(f"SUMMARY: {ok_checks} PASS, {warn_checks} WARNING(S), 0 FAILURES")
    VAL_OUT.parent.mkdir(parents=True, exist_ok=True)
    VAL_OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return lines


def main() -> None:
    ap = argparse.ArgumentParser(description="Validate Student Activity Monitoring assignment deliverables.")
    ap.add_argument("--skip-zip", action="store_true", help="Validate repository deliverables prior to packaging submission.zip.")
    args = ap.parse_args()
    out_lines = validate_all(check_zip=not args.skip_zip)
    print("\n".join(out_lines))


if __name__ == "__main__":
    main()
