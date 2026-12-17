"""Create leakage-safe train/val/test and grouped 5-fold CV split manifests.

Enforces scene/style group constraints identified during dataset quality audits so
paired synthetic scenes (e.g., attending_003 + attending_005 from opposite corners)
never span across train and validation/test splits.
"""

from __future__ import annotations

import csv
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATASET_CSV = ROOT / "Student_Activity_Corpus" / "student_activity_dataset.csv"
SPLITS_DIR = ROOT / "splits"

# Explicit 6/2/2 static split (30 train / 10 val / 10 test) respecting scene-leakage clusters
# and prioritizing real-world photographs in val/test wherever available.
STATIC_SPLIT_MAP: dict[str, str] = {
    # Attending (cluster: 003+005 same room; 001+007 similar dim seminar; real: 008, 009, 010)
    "attending_001": "train",
    "attending_002": "train",
    "attending_003": "train",
    "attending_004": "train",
    "attending_005": "train",
    "attending_007": "train",
    "attending_006": "val",
    "attending_009": "val",
    "attending_008": "test",
    "attending_010": "test",
    # Looking_Back (cluster: 002+004 beige-sweater model; 006+008 tiered hall)
    "looking_back_001": "train",
    "looking_back_002": "train",
    "looking_back_004": "train",
    "looking_back_006": "train",
    "looking_back_007": "train",
    "looking_back_008": "train",
    "looking_back_005": "val",
    "looking_back_009": "val",
    "looking_back_003": "test",
    "looking_back_010": "test",
    # Side_Talking (cluster: 006+009 Gemini room; 001+008+010 Gemini; real: 003,004,005,007)
    "side_talking_001": "train",
    "side_talking_002": "train",
    "side_talking_004": "train",
    "side_talking_006": "train",
    "side_talking_008": "train",
    "side_talking_009": "train",
    "side_talking_007": "val",
    "side_talking_010": "val",
    "side_talking_003": "test",
    "side_talking_005": "test",
    # Using_Mobile_Phone (cluster: 001+010 similar window room & male student)
    "using_mobile_phone_001": "train",
    "using_mobile_phone_002": "train",
    "using_mobile_phone_003": "train",
    "using_mobile_phone_006": "train",
    "using_mobile_phone_008": "train",
    "using_mobile_phone_010": "train",
    "using_mobile_phone_004": "val",
    "using_mobile_phone_009": "val",
    "using_mobile_phone_005": "test",
    "using_mobile_phone_007": "test",
    # Sleeping (AI: 001,002,003; Real: 004..010)
    "sleeping_001": "train",
    "sleeping_002": "train",
    "sleeping_003": "train",
    "sleeping_006": "train",
    "sleeping_007": "train",
    "sleeping_009": "train",
    "sleeping_005": "val",
    "sleeping_008": "val",
    "sleeping_004": "test",
    "sleeping_010": "test",
}

LEAKAGE_GROUPS: dict[str, str] = {
    "attending_003": "grp_att_room_a",
    "attending_005": "grp_att_room_a",
    "attending_001": "grp_att_dim_b",
    "attending_007": "grp_att_dim_b",
    "looking_back_002": "grp_lb_model_a",
    "looking_back_004": "grp_lb_model_a",
    "looking_back_006": "grp_lb_hall_b",
    "looking_back_008": "grp_lb_hall_b",
    "side_talking_006": "grp_st_gem_a",
    "side_talking_009": "grp_st_gem_a",
    "using_mobile_phone_001": "grp_ump_room_a",
    "using_mobile_phone_010": "grp_ump_room_a",
}

CV_VAL_FOLDS: dict[str, int] = {
    # Attending
    "attending_003": 0, "attending_005": 0,
    "attending_001": 1, "attending_007": 1,
    "attending_002": 2, "attending_009": 2,
    "attending_004": 3, "attending_008": 3,
    "attending_006": 4, "attending_010": 4,
    # Looking_Back
    "looking_back_002": 0, "looking_back_004": 0,
    "looking_back_006": 1, "looking_back_008": 1,
    "looking_back_001": 2, "looking_back_003": 2,
    "looking_back_005": 3, "looking_back_007": 3,
    "looking_back_009": 4, "looking_back_010": 4,
    # Side_Talking
    "side_talking_006": 0, "side_talking_009": 0,
    "side_talking_001": 1, "side_talking_003": 1,
    "side_talking_002": 2, "side_talking_005": 2,
    "side_talking_004": 3, "side_talking_008": 3,
    "side_talking_007": 4, "side_talking_010": 4,
    # Using_Mobile_Phone
    "using_mobile_phone_001": 0, "using_mobile_phone_010": 0,
    "using_mobile_phone_002": 1, "using_mobile_phone_004": 1,
    "using_mobile_phone_003": 2, "using_mobile_phone_005": 2,
    "using_mobile_phone_006": 3, "using_mobile_phone_007": 3,
    "using_mobile_phone_008": 4, "using_mobile_phone_009": 4,
    # Sleeping
    "sleeping_001": 0, "sleeping_004": 0,
    "sleeping_002": 1, "sleeping_005": 1,
    "sleeping_003": 2, "sleeping_008": 2,
    "sleeping_006": 3, "sleeping_007": 3,
    "sleeping_009": 4, "sleeping_010": 4,
}


def main() -> None:
    SPLITS_DIR.mkdir(parents=True, exist_ok=True)
    with open(DATASET_CSV, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    assert len(rows) == 50
    assert set(STATIC_SPLIT_MAP) == {r["image_id"] for r in rows}
    assert set(CV_VAL_FOLDS) == {r["image_id"] for r in rows}

    split_rows = []
    for r in rows:
        iid = r["image_id"]
        vis_n = int(r["number_of_visible_students"])
        tgt_n = int(r["number_of_students_showing_target_activity"])
        assert 1 <= tgt_n <= vis_n, f"Invalid owner-verified counts in {iid}: vis={vis_n}, tgt={tgt_n}"
        split_rows.append({
            "image_id": iid,
            "image_filename": r["image_filename"],
            "activity_class": r["activity_class"],
            "image_path": r["image_path"],
            "source_type": r["source_type"],
            "number_of_visible_students": vis_n,
            "number_of_students_showing_target_activity": tgt_n,
            "leakage_group": LEAKAGE_GROUPS.get(iid, iid),
            "split": STATIC_SPLIT_MAP[iid],
            "cv_val_fold": CV_VAL_FOLDS[iid],
        })

    split_fields = [
        "image_id", "image_filename", "activity_class", "image_path",
        "source_type", "number_of_visible_students",
        "number_of_students_showing_target_activity",
        "leakage_group", "split", "cv_val_fold",
    ]
    with open(SPLITS_DIR / "split_manifest.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=split_fields, lineterminator="\n")
        w.writeheader()
        w.writerows(split_rows)

    by_split_cls = Counter((r["split"], r["activity_class"]) for r in split_rows)
    for sp, expected in [("train", 6), ("val", 2), ("test", 2)]:
        for cls in ["Attending", "Looking_Back", "Side_Talking", "Using_Mobile_Phone", "Sleeping"]:
            assert by_split_cls[(sp, cls)] == expected, f"Balance mismatch {(sp, cls)}"

    grp_splits: dict[str, set[str]] = {}
    grp_folds: dict[str, set[int]] = {}
    for r in split_rows:
        grp_splits.setdefault(r["leakage_group"], set()).add(r["split"])
        grp_folds.setdefault(r["leakage_group"], set()).add(r["cv_val_fold"])
    assert all(len(v) == 1 for v in grp_splits.values()), "Leakage group crossed static split!"
    assert all(len(v) == 1 for v in grp_folds.values()), "Leakage group crossed CV folds!"

    print("Created splits/split_manifest.csv (30 train / 10 val / 10 test, 0 group leakage).")


if __name__ == "__main__":
    main()
