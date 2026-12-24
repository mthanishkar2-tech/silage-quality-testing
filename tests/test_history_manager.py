"""
Unit Tests for Scan History Manager & Comparison Engine.
"""

import pytest
import os
import shutil
from PIL import Image
from modules.history_manager import (
    save_scan_record, get_scan_history, get_scan_by_id,
    delete_scan_record, clear_all_history_records, compare_two_scans
)

TEST_STORAGE_DIR = "storage_test_temp"

@pytest.fixture(autouse=True)
def cleanup_temp_storage():
    if os.path.exists(TEST_STORAGE_DIR):
        shutil.rmtree(TEST_STORAGE_DIR, ignore_errors=True)
    yield
    if os.path.exists(TEST_STORAGE_DIR):
        shutil.rmtree(TEST_STORAGE_DIR, ignore_errors=True)

def test_save_and_retrieve_scan_record(sample_silage_image):
    results = {
        "feed_type": "Corn Silage",
        "quality_grade": "Good",
        "confidence_pct": 89.5,
        "probabilities": {"Good": 89.5, "Average": 8.5, "Poor": 2.0},
        "mold_proxy_score": 1.4,
        "visual_indicators": {"leaf_tissue_pct": 60.0},
        "adulteration": "None",
        "advisory_summary": "Test advisory"
    }
    scan_id = save_scan_record(sample_silage_image, None, results, storage_dir=TEST_STORAGE_DIR)
    assert scan_id is not None
    assert scan_id.startswith("SIL-")

    history = get_scan_history(storage_dir=TEST_STORAGE_DIR)
    assert len(history) == 1
    assert history[0]["scan_id"] == scan_id
    assert history[0]["quality_grade"] == "Good"

    rec = get_scan_by_id(scan_id, storage_dir=TEST_STORAGE_DIR)
    assert rec is not None
    assert rec["feed_type"] == "Corn Silage"

def test_delete_and_clear_records(sample_silage_image):
    results = {"quality_grade": "Average", "confidence_pct": 75.0}
    id1 = save_scan_record(sample_silage_image, None, results, storage_dir=TEST_STORAGE_DIR)
    id2 = save_scan_record(sample_silage_image, None, results, storage_dir=TEST_STORAGE_DIR)

    assert len(get_scan_history(storage_dir=TEST_STORAGE_DIR)) == 2
    delete_scan_record(id1, storage_dir=TEST_STORAGE_DIR)
    assert len(get_scan_history(storage_dir=TEST_STORAGE_DIR)) == 1

    clear_all_history_records(storage_dir=TEST_STORAGE_DIR)
    assert len(get_scan_history(storage_dir=TEST_STORAGE_DIR)) == 0

def test_compare_two_scans():
    scan_a = {"quality_grade": "Poor", "mold_proxy_score": 4.2, "visual_indicators": {"leaf_tissue_pct": 20.0}}
    scan_b = {"quality_grade": "Good", "mold_proxy_score": 1.2, "visual_indicators": {"leaf_tissue_pct": 65.0}}
    comp = compare_two_scans(scan_a, scan_b)
    assert comp["trend"] == "IMPROVED"
    assert comp["mold_diff"] < 0
