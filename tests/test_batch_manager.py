"""
Unit tests for Silage Batch & Multi-View Monitoring Manager.
"""
import pytest
import os
import shutil
from modules.batch_manager import (
    create_batch, get_all_batches, get_batch_by_id,
    add_scan_to_batch, delete_batch, aggregate_multiview_scans
)

TEST_STORAGE = "test_batch_storage"

@pytest.fixture(autouse=True)
def clean_test_storage():
    os.makedirs(TEST_STORAGE, exist_ok=True)
    yield
    if os.path.exists(TEST_STORAGE):
        shutil.rmtree(TEST_STORAGE)

def test_batch_lifecycle():
    b_id = create_batch("North Bunker Pit 1", notes="First harvest corn", location="Sector A", storage_dir=TEST_STORAGE)
    assert b_id.startswith("BATCH-")

    batches = get_all_batches(storage_dir=TEST_STORAGE)
    assert len(batches) == 1
    assert batches[0]["name"] == "North Bunker Pit 1"
    assert batches[0]["location"] == "Sector A"
    assert batches[0]["scan_count"] == 0

    batch_obj = get_batch_by_id(b_id, storage_dir=TEST_STORAGE)
    assert batch_obj is not None
    assert batch_obj["batch_id"] == b_id

    mock_scan = {
        "scan_id": "SIL-001",
        "quality_grade": "Good",
        "mold_proxy_score": 1.4,
        "visual_indicators": {"leaf_tissue_pct": 25.0, "browning_decay_pct": 4.0}
    }
    success = add_scan_to_batch(b_id, mock_scan, storage_dir=TEST_STORAGE)
    assert success is True

    updated_batch = get_batch_by_id(b_id, storage_dir=TEST_STORAGE)
    assert len(updated_batch["scans"]) == 1

    delete_batch(b_id, storage_dir=TEST_STORAGE)
    assert get_batch_by_id(b_id, storage_dir=TEST_STORAGE) is None

def test_aggregation_consistent_good():
    scans = [
        {"quality_grade": "Good", "mold_proxy_score": 1.2, "visual_indicators": {"leaf_tissue_pct": 28.0, "browning_decay_pct": 5.0}},
        {"quality_grade": "Good", "mold_proxy_score": 1.4, "visual_indicators": {"leaf_tissue_pct": 24.0, "browning_decay_pct": 6.0}},
        {"quality_grade": "Good", "mold_proxy_score": 1.1, "visual_indicators": {"leaf_tissue_pct": 30.0, "browning_decay_pct": 3.0}}
    ]
    agg = aggregate_multiview_scans(scans)
    assert agg["total_views"] == 3
    assert agg["low_concern_count"] == 3
    assert agg["high_concern_count"] == 0
    assert agg["overall_grade"] == "Good"
    assert agg["status_icon"] == "ðŸŸ¢"
    assert agg["is_heterogeneous"] is False
    assert "Multiple visible surface regions" in agg["scientific_framing"]

def test_aggregation_heterogeneous_mixed():
    scans = [
        {"quality_grade": "Good", "mold_proxy_score": 1.2, "visual_indicators": {"leaf_tissue_pct": 26.0, "browning_decay_pct": 4.0}},
        {"quality_grade": "Good", "mold_proxy_score": 1.5, "visual_indicators": {"leaf_tissue_pct": 22.0, "browning_decay_pct": 5.0}},
        {"quality_grade": "Poor", "mold_proxy_score": 4.2, "visual_indicators": {"leaf_tissue_pct": 5.0, "browning_decay_pct": 40.0}},
        {"quality_grade": "Average", "mold_proxy_score": 2.5, "visual_indicators": {"leaf_tissue_pct": 14.0, "browning_decay_pct": 18.0}}
    ]
    agg = aggregate_multiview_scans(scans)
    assert agg["total_views"] == 4
    assert agg["low_concern_count"] == 2
    assert agg["high_concern_count"] == 1
    assert agg["is_heterogeneous"] is True
    assert agg["overall_grade"] == "Poor"
    assert "Localized spoilage detected" in agg["summary_narrative"]

def test_aggregation_all_unable_to_assess():
    scans = [
        {"quality_grade": "UNABLE_TO_ASSESS", "mold_proxy_score": 1.0, "visual_indicators": {}},
        {"quality_grade": "UNABLE_TO_ASSESS", "mold_proxy_score": 1.0, "visual_indicators": {}}
    ]
    agg = aggregate_multiview_scans(scans)
    assert agg["total_views"] == 2
    assert agg["unable_count"] == 2
    assert agg["overall_grade"] == "UNABLE_TO_ASSESS"
    assert "Insufficient Reliable Views" in agg["overall_status_label"]

def test_add_scan_with_pil_image_sanitization():
    from PIL import Image
    b_id = create_batch("Test Batch Image Payload", storage_dir=TEST_STORAGE)
    mock_scan_with_pil = {
        "scan_id": "SIL-999",
        "quality_grade": "Good",
        "confidence_pct": 95.0,
        "mold_proxy_score": 1.1,
        "overlay_pil": Image.new("RGB", (50, 50), color="green"),
        "visual_indicators": {"leaf_tissue_pct": 30.0}
    }
    # Should not raise TypeError: Object of type Image is not JSON serializable
    success = add_scan_to_batch(b_id, mock_scan_with_pil, storage_dir=TEST_STORAGE)
    assert success is True

    b_obj = get_batch_by_id(b_id, storage_dir=TEST_STORAGE)
    assert len(b_obj["scans"]) == 1
    assert "overlay_pil" not in b_obj["scans"][0]
    assert b_obj["scans"][0]["scan_id"] == "SIL-999"
