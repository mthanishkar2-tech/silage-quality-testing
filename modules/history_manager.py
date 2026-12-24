"""
Local Scan History & Comparison Engine
Persists scan records and thumbnails to local storage.
Supports filtering, sorting, deletion, and visual scan progression comparisons.
"""

import os
import json
from datetime import datetime
from PIL import Image

HISTORY_FILE = "scan_history.json"
IMAGES_DIR = "images"

def _ensure_storage(storage_dir):
    os.makedirs(storage_dir, exist_ok=True)
    img_dir = os.path.join(storage_dir, IMAGES_DIR)
    os.makedirs(img_dir, exist_ok=True)
    json_path = os.path.join(storage_dir, HISTORY_FILE)
    if not os.path.exists(json_path):
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump([], f, indent=2, ensure_ascii=False)
    return json_path, img_dir


def save_scan_record(pil_image, gradcam_pil, scan_results, storage_dir="storage"):
    """
    Saves a completed scan session locally.
    """
    json_path, img_dir = _ensure_storage(storage_dir)

    with open(json_path, "r", encoding="utf-8") as f:
        try:
            records = json.load(f)
        except Exception:
            records = []

    now = datetime.now()
    scan_idx = len(records) + 1
    scan_id = f"SIL-{scan_idx:03d}"

    img_filename = f"{scan_id}_orig.jpg"
    gradcam_filename = f"{scan_id}_gradcam.jpg"

    orig_path = os.path.join(img_dir, img_filename)
    gradcam_path = os.path.join(img_dir, gradcam_filename)

    pil_image.convert("RGB").save(orig_path, "JPEG", quality=85)
    if gradcam_pil is not None:
        gradcam_pil.convert("RGB").save(gradcam_path, "JPEG", quality=85)
    else:
        gradcam_filename = None

    entry = {
        "scan_id": scan_id,
        "batch_id": scan_results.get("batch_id", None),
        "view_label": scan_results.get("view_label", "Standard View"),
        "timestamp": now.isoformat(),
        "date_str": now.strftime("%d %b %Y"),
        "time_str": now.strftime("%I:%M %p"),
        "feed_type": scan_results.get("feed_type", "Silage"),
        "quality_grade": scan_results.get("quality_grade", "Average"),
        "confidence_pct": scan_results.get("confidence_pct", 0.0),
        "probabilities": scan_results.get("probabilities", {}),
        "mold_proxy_score": scan_results.get("mold_proxy_score", 1.0),
        "visual_indicators": scan_results.get("visual_indicators", {}),
        "adulteration": scan_results.get("adulteration", "None"),
        "advisory_summary": scan_results.get("advisory_summary", ""),
        "orig_image_file": img_filename,
        "gradcam_image_file": gradcam_filename
    }

    records.append(entry)
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(records, f, indent=2, ensure_ascii=False)

    return scan_id


def get_scan_history(filter_grade=None, sort_order="Newest First", batch_id=None, storage_dir="storage"):
    """
    Retrieves and filters history records.
    """
    json_path, _ = _ensure_storage(storage_dir)
    with open(json_path, "r", encoding="utf-8") as f:
        try:
            records = json.load(f)
        except Exception:
            records = []

    if batch_id:
        records = [r for r in records if r.get("batch_id") == batch_id]

    if filter_grade and filter_grade.lower() != "all":
        records = [r for r in records if r.get("quality_grade", "").lower() == filter_grade.lower()]

    if "newest" in sort_order.lower():
        records = sorted(records, key=lambda x: x.get("timestamp", ""), reverse=True)
    else:
        records = sorted(records, key=lambda x: x.get("timestamp", ""))

    return records


def get_scan_by_id(scan_id, storage_dir="storage"):
    json_path, _ = _ensure_storage(storage_dir)
    with open(json_path, "r", encoding="utf-8") as f:
        try:
            records = json.load(f)
        except Exception:
            records = []
    for r in records:
        if r.get("scan_id") == scan_id:
            return r
    return None


def delete_scan_record(scan_id, storage_dir="storage"):
    json_path, img_dir = _ensure_storage(storage_dir)
    with open(json_path, "r", encoding="utf-8") as f:
        try:
            records = json.load(f)
        except Exception:
            records = []

    new_records = []
    for r in records:
        if r.get("scan_id") == scan_id:
            if r.get("orig_image_file"):
                p1 = os.path.join(img_dir, r["orig_image_file"])
                if os.path.exists(p1): os.remove(p1)
            if r.get("gradcam_image_file"):
                p2 = os.path.join(img_dir, r["gradcam_image_file"])
                if os.path.exists(p2): os.remove(p2)
        else:
            new_records.append(r)

    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(new_records, f, indent=2, ensure_ascii=False)
    return True


def clear_all_history_records(storage_dir="storage"):
    json_path, img_dir = _ensure_storage(storage_dir)
    if os.path.exists(img_dir):
        for f in os.listdir(img_dir):
            fp = os.path.join(img_dir, f)
            if os.path.isfile(fp):
                try: os.remove(fp)
                except Exception: pass
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump([], f, indent=2, ensure_ascii=False)
    return True


def compare_two_scans(scan_a, scan_b):
    """
    Compares baseline scan_a with recent scan_b.
    """
    grade_order = {"Poor": 1, "Average": 2, "Good": 3}
    grade_a = scan_a.get("quality_grade", "Average")
    grade_b = scan_b.get("quality_grade", "Average")
    g_a = grade_order.get(grade_a, 2)
    g_b = grade_order.get(grade_b, 2)

    mold_a = float(scan_a.get("mold_proxy_score", 1.0))
    mold_b = float(scan_b.get("mold_proxy_score", 1.0))
    mold_diff = round(mold_b - mold_a, 1)

    vis_a = scan_a.get("visual_indicators", {})
    vis_b = scan_b.get("visual_indicators", {})

    leaf_a = float(vis_a.get("leaf_tissue_pct", 50.0))
    leaf_b = float(vis_b.get("leaf_tissue_pct", 50.0))
    leaf_diff = round(leaf_b - leaf_a, 1)

    decay_a = float(vis_a.get("browning_decay_pct", 10.0))
    decay_b = float(vis_b.get("browning_decay_pct", 10.0))
    decay_diff = round(decay_b - decay_a, 1)

    if g_b > g_a or (g_b == g_a and mold_diff < -0.3):
        trend = "IMPROVED"
        trend_label = "Visual Screening Trend: Improved"
    elif g_b < g_a or (g_b == g_a and mold_diff > 0.3):
        trend = "DETERIORATED"
        trend_label = "Visual Screening Trend: Deteriorated"
    else:
        trend = "STABLE"
        trend_label = "Visual Screening Trend: Stable"

    grade_diff_str = f"{grade_a} âž” {grade_b}" if grade_a != grade_b else f"Maintained {grade_a}"

    return {
        "trend": trend,
        "trend_label": trend_label,
        "grade_a": grade_a,
        "grade_b": grade_b,
        "grade_diff": grade_diff_str,
        "mold_a": mold_a,
        "mold_b": mold_b,
        "mold_diff": mold_diff,
        "leaf_a": leaf_a,
        "leaf_b": leaf_b,
        "leaf_diff": leaf_diff,
        "decay_a": decay_a,
        "decay_b": decay_b,
        "decay_diff": decay_diff,
        "conf_a": scan_a.get("confidence_pct", 0.0),
        "conf_b": scan_b.get("confidence_pct", 0.0),
        "date_a": scan_a.get("date_str", "Baseline"),
        "date_b": scan_b.get("date_str", "Recent"),
        "disclaimer": "Visual screening trend across recorded observations. Does not prove internal chemical or microbiological deterioration."
    }
