"""
Unit tests for Visual Risk Dashboard & AI Explanation Engine.
"""
import pytest
from modules.dashboard import determine_risk_level, build_visual_risk_dashboard, generate_ai_explanation

def test_risk_level_categories():
    r_good = determine_risk_level("Good", 1.2, is_usable=True)
    assert r_good["level"] == "LOW_CONCERN"
    assert r_good["icon"] == "ðŸŸ¢"

    r_avg = determine_risk_level("Average", 2.4, is_usable=True)
    assert r_avg["level"] == "ATTENTION_REQUIRED"
    assert r_avg["icon"] == "ðŸŸ¡"

    r_poor = determine_risk_level("Poor", 4.1, is_usable=True)
    assert r_poor["level"] == "HIGH_CONCERN"
    assert r_poor["icon"] == "ðŸ”´"

    r_unable = determine_risk_level("UNABLE_TO_ASSESS", 1.0, is_usable=True)
    assert r_unable["level"] == "UNABLE_TO_ASSESS"
    assert r_unable["icon"] == "âš ï¸"

    r_unusable_img = determine_risk_level("Good", 1.0, is_usable=False)
    assert r_unusable_img["level"] == "UNABLE_TO_ASSESS"

def test_build_visual_risk_dashboard_structure():
    mock_scan = {
        "quality_grade": "Average",
        "confidence_pct": 74.5,
        "mold_proxy_score": 2.2,
        "stage1_silage_conf": 98.2,
        "visual_indicators": {
            "leaf_tissue_pct": 18.0,
            "grain_kernel_pct": 12.5,
            "browning_decay_pct": 22.0,
            "mold_surface_pct": 3.0
        }
    }
    mock_quality = {"is_usable": True, "overall_status": "Good"}

    dashboard = build_visual_risk_dashboard(mock_scan, mock_quality)
    assert dashboard["risk_level"] == "ATTENTION_REQUIRED"
    assert "model_outputs" in dashboard
    assert dashboard["model_outputs"]["quality_tier"] == "Average"
    assert dashboard["model_outputs"]["mold_proxy_score"] == 2.2
    assert "heuristic_indicators" in dashboard
    assert dashboard["heuristic_indicators"]["green_surface_pct"] == 18.0
    assert "surface_texture_status" in dashboard["heuristic_indicators"]
    assert dashboard["image_reliability"] == "Good"

def test_generate_ai_explanation_and_disclaimer():
    mock_scan = {
        "quality_grade": "Poor",
        "mold_proxy_score": 4.2,
        "visual_indicators": {
            "leaf_tissue_pct": 4.0,
            "grain_kernel_pct": 2.0,
            "browning_decay_pct": 45.0,
            "mold_surface_pct": 18.0
        }
    }
    explanation = generate_ai_explanation(mock_scan)
    assert "model_assessment" in explanation
    assert len(explanation["observations"]) > 0
    assert "disclaimer" in explanation
    assert "Grad-CAM indicates model visual attention" in explanation["disclaimer"]
    assert "biological cause" in explanation["disclaimer"]
