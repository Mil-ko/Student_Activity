"""Real-world webcam dataset collection, validation, deduplication, and storage.

All newly captured images and annotations are saved strictly under `Real_World_Corpus/`,
never modifying original `Student_Activity_Corpus/` images, `labels/*.txt`, `metadata.csv`,
or manually corrected `student_activity_dataset.csv`.
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import re
import threading
import uuid
from collections import OrderedDict
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image

BASE_CLASSES = [
    "Attending",
    "Looking_Back",
    "Side_Talking",
    "Using_Mobile_Phone",
    "Sleeping",
]
COLLECTION_CLASSES = BASE_CLASSES + ["Empty"]

DATASET_FIELDS = [
    "image_id",
    "image_filename",
    "image_path",
    "activity_class",
    "image_width",
    "image_height",
    "image_format",
    "source_type",
    "session_id",
    "number_of_visible_students",
    "number_of_students_showing_target_activity",
    "camera_angle",
    "subject_distance",
    "lighting_conditions",
    "review_status",
    "md5_hash",
    "captured_at_utc",
    "annotation_file",
    "notes",
]

METADATA_FIELDS = [
    "image_filename",
    "activity_class",
    "image_width",
    "image_height",
    "image_format",
    "source",
    "session_id",
    "review_status",
    "number_of_visible_students",
    "number_of_students_showing_target_activity",
]

MIN_SAMPLES_PER_CLASS = 5
TARGET_SAMPLES_PER_CLASS = 10
MIN_SOLO_ATTENDING = 3
MIN_EMPTY_SAMPLES = 5
MIN_SESSIONS_PER_CLASS = 2
IDEAL_SESSIONS_PER_CLASS = 3
_SAFE_LABEL_RE = re.compile(r"[^a-zA-Z0-9_-]+")


class RealWorldCollectionManager:
    """Thread-safe manager for staging, reviewing, validating, and persisting webcam captures."""

    def __init__(self, repo_root: Path, corpus_dir: Path | None = None, max_staged: int = 8) -> None:
        self.repo_root = repo_root
        self.corpus_dir = corpus_dir or (repo_root / "Real_World_Corpus")
        self.orig_corpus_dir = repo_root / "Student_Activity_Corpus"
        self.max_staged = max_staged

        self._lock = threading.Lock()
        self._staged: OrderedDict[str, dict] = OrderedDict()
        self._orig_hashes_cache: set[str] | None = None
        self._session_id = self._generate_unique_session_id()

    @property
    def dataset_csv_path(self) -> Path:
        return self.corpus_dir / "real_world_dataset.csv"

    @property
    def metadata_csv_path(self) -> Path:
        return self.corpus_dir / "metadata.csv"

    @property
    def sessions_json_path(self) -> Path:
        return self.corpus_dir / "sessions.json"

    def _load_sessions_ledger(self) -> list[dict]:
        if not self.sessions_json_path.is_file():
            return []
        try:
            data = json.loads(self.sessions_json_path.read_text(encoding="utf-8"))
            if isinstance(data, dict) and isinstance(data.get("sessions"), list):
                return data["sessions"]
        except Exception:
            pass
        return []

    def _record_session_ledger(self, session_id: str, label: str = "") -> None:
        self.corpus_dir.mkdir(parents=True, exist_ok=True)
        ledger = self._load_sessions_ledger()
        if any(s.get("session_id") == session_id for s in ledger):
            return
        ledger.append({
            "session_id": session_id,
            "label": (label or "").strip(),
            "created_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        })
        self.sessions_json_path.write_text(
            json.dumps({"sessions": ledger}, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )

    def _known_session_ids(self) -> set[str]:
        known = {r["session_id"] for r in self._read_dataset_rows() if r.get("session_id")}
        for s in self._load_sessions_ledger():
            if s.get("session_id"):
                known.add(str(s["session_id"]))
        return known

    def _generate_unique_session_id(self, label: str = "") -> str:
        known = self._known_session_ids()
        clean_lbl = _SAFE_LABEL_RE.sub("_", (label or "").strip()).strip("_")[:24]
        while True:
            ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
            suffix = uuid.uuid4().hex[:4]
            candidate = f"webcam_{ts}_{clean_lbl}_{suffix}" if clean_lbl else f"webcam_{ts}_{suffix}"
            if candidate not in known:
                return candidate

    def start_new_session(self, label: str = "") -> dict:
        """Rotate to a brand-new unique session ID for independent real-world collection."""
        with self._lock:
            self._session_id = self._generate_unique_session_id(label=label)
            rows = self._read_dataset_rows()
            summary = self._summarize_rows(rows)
            return {
                "status": "new_session_started",
                "current_session_id": self._session_id,
                "summary": summary,
            }

    def ensure_dirs(self) -> None:
        for cls in COLLECTION_CLASSES:
            (self.corpus_dir / cls).mkdir(parents=True, exist_ok=True)
            (self.corpus_dir / "labels" / cls).mkdir(parents=True, exist_ok=True)

    def _get_original_hashes(self) -> set[str]:
        if self._orig_hashes_cache is None:
            hashes: set[str] = set()
            if self.orig_corpus_dir.is_dir():
                for cls in BASE_CLASSES:
                    cdir = self.orig_corpus_dir / cls
                    if cdir.is_dir():
                        for p in cdir.iterdir():
                            if p.is_file():
                                hashes.add(hashlib.md5(p.read_bytes()).hexdigest())
            self._orig_hashes_cache = hashes
        return self._orig_hashes_cache

    def _read_dataset_rows(self) -> list[dict]:
        if not self.dataset_csv_path.is_file():
            return []
        with open(self.dataset_csv_path, newline="", encoding="utf-8") as f:
            return list(csv.DictReader(f))

    def _write_csvs(self, rows: list[dict]) -> None:
        self.corpus_dir.mkdir(parents=True, exist_ok=True)
        with open(self.dataset_csv_path, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=DATASET_FIELDS, lineterminator="\n")
            w.writeheader()
            w.writerows(rows)

        meta_rows = [
            {
                "image_filename": r["image_filename"],
                "activity_class": r["activity_class"],
                "image_width": r["image_width"],
                "image_height": r["image_height"],
                "image_format": r["image_format"],
                "source": r["source_type"],
                "session_id": r["session_id"],
                "review_status": r["review_status"],
                "number_of_visible_students": r["number_of_visible_students"],
                "number_of_students_showing_target_activity": r["number_of_students_showing_target_activity"],
            }
            for r in rows
        ]
        with open(self.metadata_csv_path, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=METADATA_FIELDS, lineterminator="\n")
            w.writeheader()
            w.writerows(meta_rows)

    def _known_hashes(self, rows: list[dict]) -> set[str]:
        hashes = set(self._get_original_hashes())
        for r in rows:
            cls = r.get("activity_class", "")
            fname = r.get("image_filename", "")
            if r.get("md5_hash") and cls and fname and (self.corpus_dir / cls / fname).is_file():
                hashes.add(r["md5_hash"])
        return hashes

    def _next_filename(self, cls: str, rows: list[dict]) -> tuple[str, str]:
        prefix = f"real_{cls.lower()}_"
        max_idx = 0
        for r in rows:
            iid = r.get("image_id", "")
            if iid.startswith(prefix):
                tail = iid[len(prefix):]
                if tail.isdigit():
                    max_idx = max(max_idx, int(tail))
        cls_dir = self.corpus_dir / cls
        lbl_dir = self.corpus_dir / "labels" / cls
        for scan_dir in (cls_dir, lbl_dir):
            if scan_dir.is_dir():
                for p in scan_dir.iterdir():
                    if p.stem.startswith(prefix):
                        tail = p.stem[len(prefix):]
                        if tail.isdigit():
                            max_idx = max(max_idx, int(tail))
        while True:
            max_idx += 1
            stem = f"{prefix}{max_idx:04d}"
            fname = f"{stem}.jpg"
            if not (cls_dir / fname).exists() and not (lbl_dir / f"{stem}.txt").exists():
                return stem, fname

    @staticmethod
    def _format_annotation_txt(row: dict) -> str:
        lines = [
            f"Image Filename: {row['image_filename']}",
            f"Assigned Class: {row['activity_class']}",
            "",
            "Collection Source:",
            f"{row['source_type']} (Session: {row['session_id']}, Captured UTC: {row['captured_at_utc']})",
            "",
            "Number of Visible Students (Reviewer Verified):",
            str(row["number_of_visible_students"]),
            "",
            "Number of Students Showing Target Activity (Reviewer Verified):",
            str(row["number_of_students_showing_target_activity"]),
            "",
            "Camera Angle & Framing:",
            row["camera_angle"],
            "",
            "Subject Distance:",
            row["subject_distance"],
            "",
            "Lighting Conditions:",
            row["lighting_conditions"],
            "",
            "Human Reviewer Notes:",
            row["notes"] or "None",
            "",
            f"Review Status: {row['review_status']}",
            "",
        ]
        return "\n".join(lines)

    def stage_rgb_frame(
        self,
        rgb_frame,
        suggested_class: str = "Attending",
        camera_source: str | None = None,
        model_snapshot: dict | None = None,
    ) -> dict:
        """Encode clean RGB frame to JPEG in bounded memory cache for human preview/review."""
        if suggested_class not in COLLECTION_CLASSES:
            raise ValueError(f"Unsupported activity_class '{suggested_class}'")

        pil_img = Image.fromarray(rgb_frame).convert("RGB")
        buf = io.BytesIO()
        pil_img.save(buf, format="JPEG", quality=95)
        jpeg_bytes = buf.getvalue()
        md5_hash = hashlib.md5(jpeg_bytes).hexdigest()
        w, h = pil_img.size

        with self._lock:
            rows = self._read_dataset_rows()
            is_dup = md5_hash in self._known_hashes(rows)
            staged_id = uuid.uuid4().hex[:12]
            while len(self._staged) >= self.max_staged:
                self._staged.popitem(last=False)
            self._staged[staged_id] = {
                "staged_id": staged_id,
                "jpeg_bytes": jpeg_bytes,
                "width": w,
                "height": h,
                "md5_hash": md5_hash,
                "suggested_class": suggested_class,
                "camera_source": camera_source or "unknown",
                "captured_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "is_duplicate": is_dup,
                "model_guess": (model_snapshot or {}).get("predicted_class"),
                "model_conf": (model_snapshot or {}).get("confidence"),
            }
            item = dict(self._staged[staged_id])
            item.pop("jpeg_bytes", None)
            item["preview_url"] = f"/api/collect/staged/{staged_id}/image"
            return item

    def get_staged_jpeg(self, staged_id: str) -> bytes | None:
        with self._lock:
            item = self._staged.get(staged_id)
            return item["jpeg_bytes"] if item else None

    def reject_staged(self, staged_id: str) -> dict:
        with self._lock:
            removed = self._staged.pop(staged_id, None)
            return {"status": "rejected", "staged_id": staged_id, "found": removed is not None}

    def accept_staged(
        self,
        staged_id: str,
        activity_class: str,
        visible_students: int,
        target_students: int,
        camera_angle: str,
        subject_distance: str,
        lighting_conditions: str,
        notes: str = "",
        session_id: str = "",
        allow_duplicate: bool = False,
    ) -> dict:
        """Validate owner review inputs and save image + .txt annotation + CSV entries."""
        if activity_class not in COLLECTION_CLASSES:
            raise ValueError(f"Invalid activity_class '{activity_class}'. Allowed: {COLLECTION_CLASSES}")

        vis = int(visible_students)
        tgt = int(target_students)
        if activity_class == "Empty":
            if vis != 0 or tgt != 0:
                raise ValueError("Empty class requires visible_students=0 and target_students=0.")
        else:
            if vis < 1:
                raise ValueError("Non-Empty activity classes require visible_students >= 1.")
            if tgt < 1 or tgt > vis:
                raise ValueError("target_students must satisfy 1 <= target_students <= visible_students.")

        angle = (camera_angle or "").strip()
        dist = (subject_distance or "").strip()
        light = (lighting_conditions or "").strip()
        if not angle or not dist or not light:
            raise ValueError("camera_angle, subject_distance, and lighting_conditions are required.")

        with self._lock:
            staged = self._staged.get(staged_id)
            if staged is None:
                raise KeyError(f"Staged capture '{staged_id}' not found or already processed.")

            self.ensure_dirs()
            rows = self._read_dataset_rows()
            md5_hash = staged["md5_hash"]
            if not allow_duplicate and md5_hash in self._known_hashes(rows):
                raise ValueError("Duplicate frame detected (matching MD5 exists in corpus); capture a new pose/frame.")

            stem, fname = self._next_filename(activity_class, rows)
            sess_val = (session_id or "").strip() or self._session_id

            img_abs = self.corpus_dir / activity_class / fname
            lbl_abs = self.corpus_dir / "labels" / activity_class / f"{stem}.txt"
            try:
                img_rel = str(img_abs.relative_to(self.repo_root))
                lbl_rel = str(lbl_abs.relative_to(self.repo_root))
            except ValueError:
                img_rel = f"{self.corpus_dir.name}/{activity_class}/{fname}"
                lbl_rel = f"{self.corpus_dir.name}/labels/{activity_class}/{stem}.txt"
            img_abs.write_bytes(staged["jpeg_bytes"])

            row = {
                "image_id": stem,
                "image_filename": fname,
                "image_path": img_rel,
                "activity_class": activity_class,
                "image_width": str(staged["width"]),
                "image_height": str(staged["height"]),
                "image_format": "JPG",
                "source_type": f"Real photograph (Webcam capture: {staged['camera_source']})",
                "session_id": sess_val,
                "number_of_visible_students": str(vis),
                "number_of_students_showing_target_activity": str(tgt),
                "camera_angle": angle,
                "subject_distance": dist,
                "lighting_conditions": light,
                "review_status": "approved",
                "md5_hash": md5_hash,
                "captured_at_utc": staged["captured_at_utc"],
                "annotation_file": lbl_rel,
                "notes": (notes or "").strip(),
            }
            lbl_abs.write_text(self._format_annotation_txt(row), encoding="utf-8")
            rows.append(row)
            self._write_csvs(rows)
            self._record_session_ledger(sess_val)
            self._staged.pop(staged_id, None)
            return {"status": "saved", "record": row, "summary": self._summarize_rows(rows)}

    def delete_collected(self, image_id: str) -> dict:
        """Delete an item strictly from Real_World_Corpus/ only."""
        with self._lock:
            rows = self._read_dataset_rows()
            kept = []
            removed = None
            for r in rows:
                if r["image_id"] == image_id and removed is None:
                    removed = r
                else:
                    kept.append(r)
            if removed is None:
                raise KeyError(f"Collected record '{image_id}' not found")

            img_abs = (self.corpus_dir / removed["activity_class"] / removed["image_filename"]).resolve()
            lbl_abs = (self.corpus_dir / "labels" / removed["activity_class"] / f"{removed['image_id']}.txt").resolve()
            corpus_root = self.corpus_dir.resolve()
            for p in (img_abs, lbl_abs):
                if corpus_root in p.parents and p.is_file():
                    p.unlink()
            self._write_csvs(kept)
            return {"status": "deleted", "image_id": image_id, "summary": self._summarize_rows(kept)}

    def _summarize_rows(self, rows: list[dict]) -> dict:
        valid_rows: list[dict] = []
        orphaned_records: list[dict] = []
        decorated_rows: list[dict] = []

        for r in rows:
            cls = r.get("activity_class", "")
            fname = r.get("image_filename", "")
            iid = r.get("image_id", "")
            img_exists = bool(cls in COLLECTION_CLASSES and fname and (self.corpus_dir / cls / fname).is_file())
            lbl_exists = bool(cls in COLLECTION_CLASSES and iid and (self.corpus_dir / "labels" / cls / f"{iid}.txt").is_file())
            vis_i = int(r.get("number_of_visible_students") or 0)
            tgt_i = int(r.get("number_of_students_showing_target_activity") or 0)
            counts_valid = (vis_i == 0 and tgt_i == 0) if cls == "Empty" else (vis_i >= 1 and 1 <= tgt_i <= vis_i)
            is_complete = img_exists and lbl_exists and counts_valid and (r.get("review_status") == "approved")

            dec = dict(r)
            dec["image_exists"] = img_exists
            dec["label_exists"] = lbl_exists
            dec["counts_valid"] = counts_valid
            dec["record_complete"] = is_complete
            decorated_rows.append(dec)

            if is_complete:
                valid_rows.append(dec)
            else:
                orphaned_records.append({
                    "image_id": iid,
                    "activity_class": cls,
                    "image_path": r.get("image_path", ""),
                    "annotation_file": r.get("annotation_file", ""),
                    "image_exists": img_exists,
                    "label_exists": lbl_exists,
                    "counts_valid": counts_valid,
                    "expected_md5": r.get("md5_hash", ""),
                })

        per_class = {}
        all_sessions: set[str] = set()
        for cls in COLLECTION_CLASSES:
            sub = [r for r in valid_rows if r["activity_class"] == cls]
            solo_n = sum(1 for r in sub if int(r["number_of_visible_students"]) == 1)
            small_n = sum(1 for r in sub if int(r["number_of_visible_students"]) <= 2)
            sess_set = {str(r.get("session_id") or "").strip() for r in sub if r.get("session_id")}
            all_sessions.update(sess_set)
            orph_cls = sum(1 for o in orphaned_records if o["activity_class"] == cls)
            per_class[cls] = {
                "count": len(sub),
                "target_min": MIN_SAMPLES_PER_CLASS,
                "target": TARGET_SAMPLES_PER_CLASS,
                "solo_vis_eq_1": solo_n,
                "solo_target": MIN_SOLO_ATTENDING if cls == "Attending" else 0,
                "closeup_vis_le_2": small_n,
                "session_count": len(sess_set),
                "session_target_min": MIN_SESSIONS_PER_CLASS,
                "session_target_ideal": IDEAL_SESSIONS_PER_CLASS,
                "sessions": sorted(sess_set),
                "orphaned_count": orph_cls,
            }

        att_solo = per_class["Attending"]["solo_vis_eq_1"]
        empty_cnt = per_class["Empty"]["count"]
        min_5_met = all(per_class[c]["count"] >= MIN_SAMPLES_PER_CLASS for c in COLLECTION_CLASSES)
        classes_with_5 = sum(1 for c in COLLECTION_CLASSES if per_class[c]["count"] >= MIN_SAMPLES_PER_CLASS)
        classes_with_2_sess = sum(1 for c in COLLECTION_CLASSES if per_class[c]["session_count"] >= MIN_SESSIONS_PER_CLASS)
        classes_with_3_sess = sum(1 for c in COLLECTION_CLASSES if per_class[c]["session_count"] >= IDEAL_SESSIONS_PER_CLASS)
        sessions_min_met = classes_with_2_sess == len(COLLECTION_CLASSES)

        integrity_warnings: list[str] = []
        for orph in orphaned_records:
            missing_parts = []
            if not orph["image_exists"]:
                missing_parts.append(f"image '{orph['image_path']}'")
            if not orph["label_exists"]:
                missing_parts.append(f"label '{orph['annotation_file']}'")
            if not orph["counts_valid"]:
                missing_parts.append("invalid counts")
            integrity_warnings.append(
                f"Orphaned/incomplete record '{orph['image_id']}' ({orph['activity_class']}): missing/invalid "
                + ", ".join(missing_parts)
                + " — restore file or click Delete."
            )

        priority_gaps: list[str] = []
        if integrity_warnings:
            priority_gaps.append(
                f"Integrity issue: {len(orphaned_records)} record(s) missing image/annotation on disk (excluded from usable counts)"
            )
        if att_solo < MIN_SOLO_ATTENDING:
            priority_gaps.append(
                f"Solo Attending (vis=1): {att_solo}/{MIN_SOLO_ATTENDING}+ needed (close-up upright webcam)"
            )
        if empty_cnt < MIN_EMPTY_SAMPLES:
            priority_gaps.append(
                f"Empty scenes (vis=0, tgt=0): {empty_cnt}/{MIN_EMPTY_SAMPLES}+ needed for 6th Empty class"
            )
        for cls in COLLECTION_CLASSES:
            info = per_class[cls]
            if info["count"] < MIN_SAMPLES_PER_CLASS:
                priority_gaps.append(f"{cls}: {info['count']}/{MIN_SAMPLES_PER_CLASS} min samples")
            if info["session_count"] < MIN_SESSIONS_PER_CLASS:
                priority_gaps.append(
                    f"{cls} sessions: {info['session_count']}/{MIN_SESSIONS_PER_CLASS}–{IDEAL_SESSIONS_PER_CLASS} independent sessions needed"
                )

        requirements_checklist = [
            {
                "id": "min_5_per_class",
                "label": "At least 5 valid samples per class (all 6 classes)",
                "met": min_5_met,
                "progress": f"{classes_with_5}/6 classes >= 5",
            },
            {
                "id": "solo_attending_3",
                "label": "At least 3 solo Attending samples with visible=1",
                "met": att_solo >= MIN_SOLO_ATTENDING,
                "progress": f"{att_solo}/{MIN_SOLO_ATTENDING}",
            },
            {
                "id": "empty_5",
                "label": "At least 5 Empty samples with visible=0 and target=0",
                "met": empty_cnt >= MIN_EMPTY_SAMPLES,
                "progress": f"{empty_cnt}/{MIN_EMPTY_SAMPLES}",
            },
            {
                "id": "sessions_per_class",
                "label": "At least 2–3 independent collection sessions per class",
                "met": sessions_min_met,
                "progress": f"{classes_with_2_sess}/6 classes >= 2 sessions ({classes_with_3_sess}/6 >= 3)",
            },
            {
                "id": "integrity_clean",
                "label": "No orphaned or missing image/annotation files",
                "met": len(orphaned_records) == 0,
                "progress": f"{len(orphaned_records)} orphaned record(s)" if orphaned_records else "All files verified",
            },
        ]

        ready = all(req["met"] for req in requirements_checklist)

        try:
            corpus_label = str(self.corpus_dir.relative_to(self.repo_root))
        except ValueError:
            corpus_label = str(self.corpus_dir)

        return {
            "total_collected": len(valid_rows),
            "total_csv_records": len(rows),
            "orphaned_records": orphaned_records,
            "integrity_warnings": integrity_warnings,
            "current_session_id": self._session_id,
            "distinct_sessions_count": len(all_sessions),
            "known_sessions": sorted(all_sessions),
            "per_class": per_class,
            "priority_gaps": priority_gaps,
            "requirements_checklist": requirements_checklist,
            "ready_for_real_world_retrain": ready,
            "recent_items": list(reversed(decorated_rows[-24:])),
            "corpus_dir": corpus_label,
        }

    def get_summary(self) -> dict:
        with self._lock:
            return self._summarize_rows(self._read_dataset_rows())
