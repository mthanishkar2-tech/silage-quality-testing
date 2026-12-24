"""
Tests for centralized config.py values.
Verifies that config values are consistent and valid.
"""
import pytest
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from config import (
    IMAGE_QUALITY_CONFIG,
    STAGE1_CONFIG,
    STAGE2_CONFIG,
    MULTIVIEW_CONFIG,
    SCIENTIFIC_FRAMING,
)


class TestImageQualityConfig:
    def test_blur_threshold_positive(self):
        assert IMAGE_QUALITY_CONFIG["blur_threshold"] > 0

    def test_brightness_range_valid(self):
        assert IMAGE_QUALITY_CONFIG["brightness_min"] < IMAGE_QUALITY_CONFIG["brightness_max"]
        assert IMAGE_QUALITY_CONFIG["brightness_min"] >= 0
        assert IMAGE_QUALITY_CONFIG["brightness_max"] <= 255

    def test_contrast_threshold_positive(self):
        assert IMAGE_QUALITY_CONFIG["contrast_min"] > 0

    def test_min_resolution_positive(self):
        assert IMAGE_QUALITY_CONFIG["min_resolution"] > 0

    def test_max_dimension_larger_than_min(self):
        assert IMAGE_QUALITY_CONFIG["max_dimension"] > IMAGE_QUALITY_CONFIG["min_resolution"]


class TestStage1Config:
    def test_silage_threshold_in_range(self):
        assert 0.0 < STAGE1_CONFIG["silage_threshold"] < 1.0

    def test_ambiguity_range_valid(self):
        assert STAGE1_CONFIG["ambiguity_low"] < STAGE1_CONFIG["ambiguity_high"]
        assert STAGE1_CONFIG["ambiguity_low"] > 0
        assert STAGE1_CONFIG["ambiguity_high"] < 1.0

    def test_architecture_is_mobilenetv2(self):
        """Verify architecture is correctly documented as MobileNetV2."""
        assert "MobileNetV2" in STAGE1_CONFIG["architecture"]

    def test_two_classes(self):
        assert len(STAGE1_CONFIG["classes"]) == 2
        assert "silage" in STAGE1_CONFIG["classes"]
        assert "not_silage" in STAGE1_CONFIG["classes"]


class TestStage2Config:
    def test_ambiguity_thresholds_valid(self):
        assert 0.0 < STAGE2_CONFIG["ambiguity_top_prob"] < 1.0
        assert 0.0 < STAGE2_CONFIG["ambiguity_margin_prob"] < 1.0
        assert 0.0 < STAGE2_CONFIG["ambiguity_margin_gap"] < 1.0

    def test_three_grade_names(self):
        assert len(STAGE2_CONFIG["grade_names"]) == 3
        assert "Good" in STAGE2_CONFIG["grade_names"]
        assert "Average" in STAGE2_CONFIG["grade_names"]
        assert "Poor" in STAGE2_CONFIG["grade_names"]

    def test_mold_proxy_range_valid(self):
        assert STAGE2_CONFIG["mold_proxy_min"] < STAGE2_CONFIG["mold_proxy_max"]


class TestScientificFraming:
    def test_disclaimer_exists(self):
        assert len(SCIENTIFIC_FRAMING["disclaimer"]) > 50

    def test_no_lab_replacement_claims(self):
        d = SCIENTIFIC_FRAMING["disclaimer"].lower()
        assert "not" in d or "should not" in d
        assert "laboratory" in d or "lab" in d

    def test_system_description_is_screening(self):
        assert "screening" in SCIENTIFIC_FRAMING["system_description"].lower()
