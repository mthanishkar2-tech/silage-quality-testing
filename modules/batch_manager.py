"""
Silage Batch & Multi-View Monitoring Manager
Handles local batch lifecycle, multi-view scanning, and transparent aggregation.
Strictly offline, persistent local storage in JSON format.
"""

import os
import json
import re
from datetime import datetime
from modules.dashboard import determine_risk_level

BATCH_FILE = "batches.json"

def _ensure_batch_storage(storage_dir="storage"):
    os.makedirs(storage_dir, exist_ok=True)
    json_path = os.path.join(storage_dir, BATCH_FILE)
    if not os.path.exists(json_path):
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump([], f, indent=2, ensure_ascii=False)
    return json_path


def create_batch(name, notes="", location="", storage_dir="storage"):
    """
    Creates a new silage batch monitoring record.
    """
    json_path = _ensure_batch_storage(storage_dir)
    with open(json_path, "r", encoding="utf-8") as f:
        try:
            batches = json.load(f)
        except Exception:
            batches = []

    # Sanitize name
    safe_name = re.sub(r'[^a-zA-Z0-9_\-\s]', '', str(name)).strip() or "Unnamed Batch"

    batch_idx = len(batches) + 1
    batch_id = f"BATCH-{batch_idx:03d}"
    now = datetime.now()

    entry = {
        "batch_id": batch_id,
        "name": safe_name,
        "location": str(location).strip(),
        "notes": str(notes).strip(),
        "created_at": now.isoformat(),
        "date_str": now.strftime("%d %b %Y"),
        "time_str": now.strftime("%I:%M %p"),
        "scans": []
    }

    batches.append(entry)
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(batches, f, indent=2, ensure_ascii=False)

    return batch_id


def get_all_batches(storage_dir="storage"):
    """
    Retrieves all batches with quick summary statistics.
    """
    json_path = _ensure_batch_storage(storage_dir)
    with open(json_path, "r", encoding="utf-8") as f:
        try:
            batches = json.load(f)
        except Exception:
            batches = []

    summary_list = []
    for b in batches:
        scans = b.get("scans", [])
        scan_count = len(scans)
        if scan_count > 0:
            agg = aggregate_multiview_scans(scans)
            latest_status = agg["overall_status_label"]
            latest_icon = agg["status_icon"]
        else:
            latest_status = "No Scans Recorded"
            latest_icon = "âšª"

        summary_list.append({
            "batch_id": b["batch_id"],
            "name": b["name"],
            "location": b.get("location", ""),
            "notes": b.get("notes", ""),
            "created_at": b.get("created_at", ""),
            "date_str": b.get("date_str", ""),
            "scan_count": scan_count,
            "latest_status": latest_status,
            "latest_icon": latest_icon,
            "scans": scans
        })

    return sorted(summary_list, key=lambda x: x.get("created_at", ""), reverse=True)


def get_batch_by_id(batch_id, storage_dir="storage"):
    """
    Retrieves a single batch record by ID.
    """
    json_path = _ensure_batch_storage(storage_dir)
    with open(json_path, "r", encoding="utf-8") as f:
        try:
            batches = json.load(f)
        except Exception:
            batches = []

    for b in batches:
        if b.get("batch_id") == batch_id:
            return b
    return None


def _sanitize_for_json(obj):
    if isinstance(obj, dict):
        return {k: _sanitize_for_json(v) for k, v in obj.items() if not hasattr(v, 'save') and not str(type(v)).startswith("<class 'PIL.")}
    elif isinstance(obj, list):
        return [_sanitize_for_json(v) for v in obj if not hasattr(v, 'save') and not str(type(v)).startswith("<class 'PIL.")]
    elif hasattr(obj, 'save') or str(type(obj)).startswith("<class 'PIL."):
        return None
    return obj


def add_scan_to_batch(batch_id, scan_entry, storage_dir="storage"):
    """
    Appends a completed scan record to a batch.
    """
    json_path = _ensure_batch_storage(storage_dir)
    with open(json_path, "r", encoding="utf-8") as f:
        try:
            batches = json.load(f)
        except Exception:
            batches = []

    clean_entry = _sanitize_for_json(scan_entry)
    found = False
    for b in batches:
        if b.get("batch_id") == batch_id:
            b["scans"].append(clean_entry)
            found = True
            break

    if found:
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(batches, f, indent=2, ensure_ascii=False)
        return True
    return False


def delete_batch(batch_id, storage_dir="storage"):
    """
    Safely deletes a batch from local storage.
    """
    json_path = _ensure_batch_storage(storage_dir)
    with open(json_path, "r", encoding="utf-8") as f:
        try:
            batches = json.load(f)
        except Exception:
            batches = []

    new_batches = [b for b in batches if b.get("batch_id") != batch_id]
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(new_batches, f, indent=2, ensure_ascii=False)
    return True


def aggregate_multiview_scans(scans):
    """
    Transparently aggregates multiple multi-view scans for a batch.

    Returns:
        dict:
            - total_views (int)
            - low_concern_count (int)
            - attention_count (int)
            - high_concern_count (int)
            - unable_count (int)
            - is_heterogeneous (bool): True if views strongly disagree
            - overall_grade (str): 'Good', 'Average', 'Poor', 'UNABLE_TO_ASSESS'
            - overall_status_label (str)
            - status_icon (str)
            - mean_mold_proxy (float)
            - mean_green_pct (float)
            - mean_decay_pct (float)
            - summary_narrative (str)
            - scientific_framing (str)
    """
    if not scans:
        return {
            "total_views": 0,
            "low_concern_count": 0,
            "attention_count": 0,
            "high_concern_count": 0,
            "unable_count": 0,
            "is_heterogeneous": False,
            "overall_grade": "UNABLE_TO_ASSESS",
            "overall_status_label": "No Scans Available",
            "status_icon": "âšª",
            "mean_mold_proxy": 0.0,
            "mean_green_pct": 0.0,
            "mean_decay_pct": 0.0,
            "summary_narrative": "No views have been scanned yet for this batch.",
            "scientific_framing": "Multiple visible surface regions must be captured."
        }

    total_views = len(scans)
    low_c = 0
    att_c = 0
    high_c = 0
    unab_c = 0

    mold_scores = []
    green_pcts = []
    decay_pcts = []

    for s in scans:
        grade = s.get("quality_grade", "Average")
        mold = float(s.get("mold_proxy_score", 1.0))
        r = determine_risk_level(grade, mold, is_usable=(grade != "UNABLE_TO_ASSESS"))

        if r["level"] == "LOW_CONCERN":
            low_c += 1
            mold_scores.append(mold)
        elif r["level"] == "ATTENTION_REQUIRED":
            att_c += 1
            mold_scores.append(mold)
        elif r["level"] == "HIGH_CONCERN":
            high_c += 1
            mold_scores.append(mold)
        else:
            unab_c += 1

        vis_ind = s.get("visual_indicators", {})
        if "leaf_tissue_pct" in vis_ind:
            green_pcts.append(float(vis_ind["leaf_tissue_pct"]))
        if "browning_decay_pct" in vis_ind:
            decay_pcts.append(float(vis_ind["browning_decay_pct"]))

    valid_views = total_views - unab_c
    if valid_views == 0:
        return {
            "total_views": total_views,
            "low_concern_count": 0,
            "attention_count": 0,
            "high_concern_count": 0,
            "unable_count": unab_c,
            "is_heterogeneous": False,
            "overall_grade": "UNABLE_TO_ASSESS",
            "overall_status_label": "Insufficient Reliable Views",
            "status_icon": "âš ï¸",
            "mean_mold_proxy": 0.0,
            "mean_green_pct": 0.0,
            "mean_decay_pct": 0.0,
            "summary_narrative": "All captured views were ambiguous or failed image quality checks.",
            "scientific_framing": "Multiple visible surface regions were screened."
        }

    mean_mold = round(sum(mold_scores) / len(mold_scores), 1) if mold_scores else 1.0
    mean_green = round(sum(green_pcts) / len(green_pcts), 1) if green_pcts else 0.0
    mean_decay = round(sum(decay_pcts) / len(decay_pcts), 1) if decay_pcts else 0.0

    # Heterogeneity detection (mixed surface results)
    is_heterogeneous = (low_c > 0 and high_c > 0) or (high_c > 0 and high_c < total_views)

    if high_c >= 1:
        overall_grade = "Poor"
        overall_status_label = f"High Visual Concern ({high_c}/{total_views} views affected)"
        status_icon = "ðŸ”´"
        if is_heterogeneous:
            summary_narrative = (
                f"Localized spoilage detected across {high_c} of {total_views} scanned surface views. "
                "Quarantine affected sections and avoid feeding dark or mouldy surface layers."
            )
        else:
            summary_narrative = "Consistent high visual concern observed across all scanned surface regions."
    elif att_c >= (valid_views / 2):
        overall_grade = "Average"
        overall_status_label = f"Attention Required ({att_c}/{total_views} views)"
        status_icon = "ðŸŸ¡"
        summary_narrative = (
            f"Moderate weathering or browning observed across {att_c} of {total_views} scanned views. "
            "Monitor compaction and check aeration along bunker edges."
        )
    else:
        overall_grade = "Good"
        overall_status_label = f"Low Visual Concern ({low_c}/{total_views} views favorable)"
        status_icon = "ðŸŸ¢"
        summary_narrative = (
            f"Healthy visual appearance across {low_c} of {total_views} scanned surface views. "
            "Surface maintains good green/amber color with minimal visual mold proxies."
        )

    scientific_framing = (
        "Multiple visible surface regions were screened. This indicates visible surface distribution "
        "and does not measure internal bunker core conditions or certified chemical values."
    )

    return {
        "total_views": total_views,
        "low_concern_count": low_c,
        "attention_count": att_c,
        "high_concern_count": high_c,
        "unable_count": unab_c,
        "is_heterogeneous": is_heterogeneous,
        "overall_grade": overall_grade,
        "overall_status_label": overall_status_label,
        "status_icon": status_icon,
        "mean_mold_proxy": mean_mold,
        "mean_green_pct": mean_green,
        "mean_decay_pct": mean_decay,
        "summary_narrative": summary_narrative,
        "scientific_framing": scientific_framing
    }
