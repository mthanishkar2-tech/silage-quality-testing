"""
Unit tests for Offline Visual Screening Report Generator.
"""
import pytest
import os
import shutil
from modules.report_generator import generate_single_scan_html_report, generate_batch_html_report

TEST_DIR = "test_reports_dir"

@pytest.fixture(autouse=True)
def clean_test_reports():
    os.makedirs(TEST_DIR, exist_ok=True)
    yield
    if os.path.exists(TEST_DIR):
        shutil.rmtree(TEST_DIR)

def test_single_scan_html_report_content():
    mock_scan = {
        "scan_id": "SIL-042",
        "batch_id": "BATCH-001",
        "view_label": "Front View",
        "date_str": "14 Sep 2026",
        "time_str": "03:45 PM",
        "feed_type": "Corn Silage",
        "quality_grade": "Good",
        "confidence_pct": 91.2,
        "mold_proxy_score": 1.3,
        "visual_indicators": {
            "leaf_tissue_pct": 32.0,
            "grain_kernel_pct": 14.0,
            "browning_decay_pct": 4.0,
            "mold_surface_pct": 0.5
        },
        "advisory_summary": "Safe for lactating cows. Feed up to 20kg daily.",
        "adulteration": "None"
    }

    out_file = os.path.join(TEST_DIR, "test_scan_report.html")
    html = generate_single_scan_html_report(mock_scan, output_path=out_file)

    assert "Smart Silage Visual Screening Report" in html
    assert "SIL-042" in html
    assert "Good Quality" in html
    assert "32.0%" in html
    assert "SCIENTIFIC LIMITATIONS & USAGE NOTICE" in html
    assert "directly measure chemical pH" in html
    assert os.path.exists(out_file)

def test_batch_html_report_content():
    mock_batch = {
        "batch_id": "BATCH-007",
        "name": "East Silage Bunker",
        "location": "Barn 3",
        "notes": "Second cutting",
        "date_str": "14 Sep 2026",
        "scans": [
            {
                "scan_id": "SIL-001",
                "view_label": "Front Face",
                "quality_grade": "Good",
                "confidence_pct": 92.0,
                "mold_proxy_score": 1.2,
                "visual_indicators": {"leaf_tissue_pct": 28.0, "browning_decay_pct": 5.0}
            },
            {
                "scan_id": "SIL-002",
                "view_label": "North Edge",
                "quality_grade": "Average",
                "confidence_pct": 78.0,
                "mold_proxy_score": 2.6,
                "visual_indicators": {"leaf_tissue_pct": 14.0, "browning_decay_pct": 20.0}
            }
        ]
    }

    out_file = os.path.join(TEST_DIR, "test_batch_report.html")
    html = generate_batch_html_report(mock_batch, output_path=out_file)

    assert "Silage Batch Multi-View Screening Report" in html
    assert "East Silage Bunker" in html
    assert "BATCH-007" in html
    assert "SIL-001" in html
    assert "SIL-002" in html
    assert "SCIENTIFIC LIMITATIONS & USAGE NOTICE" in html
    assert os.path.exists(out_file)
