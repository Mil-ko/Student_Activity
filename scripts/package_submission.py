"""Package the clean submission archive (submission.zip) from canonical repository deliverables."""

from __future__ import annotations

import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ZIP_PATH = ROOT / "submission.zip"
PREFIX = "Student_Activity_Submission"

CLASSES = [
    "Attending",
    "Looking_Back",
    "Side_Talking",
    "Using_Mobile_Phone",
    "Sleeping",
]


def collect_submission_entries() -> list[tuple[Path, str]]:
    """Map canonical repo files to the Section 10 Student_Activity_Submission/ hierarchy."""
    entries: list[tuple[Path, str]] = []

    # 1. Student_Activity_Corpus (images + CSV/Excel/JSON + Dataset_Report.pdf)
    corpus_root = ROOT / "Student_Activity_Corpus"
    for cls in CLASSES:
        for p in sorted((corpus_root / cls).iterdir()):
            if p.is_file():
                entries.append((p, f"{PREFIX}/Student_Activity_Corpus/{cls}/{p.name}"))
    for fname in ("metadata.csv", "metadata.xlsx", "student_activity_dataset.csv", "annotations.json", "Dataset_Report.pdf"):
        entries.append((corpus_root / fname, f"{PREFIX}/Student_Activity_Corpus/{fname}"))

    # 2. Annotations (student_annotations.csv + paired labels/*.txt)
    entries.append((ROOT / "annotations" / "student_annotations.csv", f"{PREFIX}/annotations/student_annotations.csv"))
    for cls in CLASSES:
        for p in sorted((ROOT / "labels" / cls).iterdir()):
            if p.is_file():
                entries.append((p, f"{PREFIX}/annotations/labels/{cls}/{p.name}"))

    # 3. Splits
    for fname in ("split_manifest.csv", "split_class_distribution.csv"):
        entries.append((ROOT / "splits" / fname, f"{PREFIX}/splits/{fname}"))

    # 4. Quality assessment
    for fname in (
        "quality_report.pdf",
        "duplicate_report.csv",
        "class_distribution.csv",
        "quality_assessment_results.csv",
        "quality_assessment.json",
        "invalid_or_suspicious_annotations.csv",
    ):
        entries.append((ROOT / "quality_assessment" / fname, f"{PREFIX}/quality_assessment/{fname}"))
    entries.append((ROOT / "quality_assurance" / "REVIEW_TRACKER.csv", f"{PREFIX}/quality_assessment/REVIEW_TRACKER.csv"))

    # 5. Architecture diagrams
    entries.append((ROOT / "docs" / "diagrams" / "system_architecture.dot", f"{PREFIX}/architecture/architecture_diagram.dot"))
    entries.append((ROOT / "docs" / "diagrams" / "system_architecture.png", f"{PREFIX}/architecture/architecture_diagram.png"))
    entries.append((ROOT / "docs" / "diagrams" / "system_architecture.svg", f"{PREFIX}/architecture/architecture_diagram.svg"))

    # 6. Reports
    entries.append((ROOT / "reports" / "Final_Assignment_Report.pdf", f"{PREFIX}/reports/Final_Assignment_Report.pdf"))

    # 7. Documentation
    entries.append((ROOT / "labels" / "LABELING_GUIDE.md", f"{PREFIX}/documentation/LABELING_GUIDE.md"))
    for fname in (
        "DATASET_METHODOLOGY.md",
        "EMBEDDED_SYSTEM_CONSIDERATIONS.md",
        "PRIVACY_AND_DATA_GOVERNANCE.md",
        "CLASS_DEFINITIONS.md",
        "DATA_COLLECTION_AND_PROVENANCE.md",
        "DATASET_LIMITATIONS.md",
    ):
        entries.append((ROOT / "docs" / fname, f"{PREFIX}/documentation/{fname}"))

    # 8. Validation summary (if already generated)
    val_txt = ROOT / "validation" / "validation_results.txt"
    if val_txt.is_file():
        entries.append((val_txt, f"{PREFIX}/validation/validation_results.txt"))

    return entries


def main() -> None:
    entries = collect_submission_entries()
    missing = [src for src, _ in entries if not src.is_file()]
    if missing:
        raise FileNotFoundError(f"Missing required submission files: {missing}")

    with zipfile.ZipFile(ZIP_PATH, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for src, arcname in entries:
            zf.write(src, arcname=arcname)

    with zipfile.ZipFile(ZIP_PATH, "r") as zf:
        bad = zf.testzip()
        assert bad is None, f"Corrupt zip member: {bad}"
        count = len(zf.namelist())
    print(f"Built {ZIP_PATH} ({ZIP_PATH.stat().st_size:,} bytes, {count} entries, CRC OK).")


if __name__ == "__main__":
    main()
