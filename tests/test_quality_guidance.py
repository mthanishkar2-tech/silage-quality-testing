"""
Unit tests for Detailed Image Quality and Retake Guidance (Stage 0 Extension).
"""
import pytest
import numpy as np
from PIL import Image, ImageFilter
from modules.image_validator import get_detailed_image_quality

def test_quality_guidance_good_image(sample_silage_image):
    report = get_detailed_image_quality(sample_silage_image)
    assert report["is_usable"] is True
    assert report["overall_status"] in ["Good", "Acceptable"]
    assert "resolution" in report["dimensions"]
    assert "focus" in report["dimensions"]
    assert "brightness" in report["dimensions"]
    assert "contrast" in report["dimensions"]
    assert report["dimensions"]["resolution"]["pass"] is True
    assert len(report["retake_guidance"]) > 0

def test_quality_guidance_blurry_image(sample_blurry_image):
    report = get_detailed_image_quality(sample_blurry_image)
    assert report["is_usable"] is False
    assert report["overall_status"] == "Poor"
    assert report["issue_type"] == "blurry"
    assert report["dimensions"]["focus"]["pass"] is False
    assert any("steady" in tip.lower() or "focus" in tip.lower() for tip in report["retake_guidance"])

def test_quality_guidance_dark_image(sample_dark_image):
    report = get_detailed_image_quality(sample_dark_image)
    assert report["is_usable"] is False
    assert report["overall_status"] == "Poor"
    assert report["issue_type"] == "too_dark"
    assert report["dimensions"]["brightness"]["pass"] is False
    assert any("dark" in tip.lower() or "daylight" in tip.lower() for tip in report["retake_guidance"])

def test_quality_guidance_overexposed_image(sample_overexposed_image):
    report = get_detailed_image_quality(sample_overexposed_image)
    assert report["is_usable"] is False
    assert report["overall_status"] == "Poor"
    assert report["issue_type"] == "overexposed"
    assert report["dimensions"]["brightness"]["pass"] is False
    assert any("glare" in tip.lower() or "sunlight" in tip.lower() for tip in report["retake_guidance"])

def test_quality_guidance_small_image():
    small_img = Image.new("RGB", (40, 40), color=(100, 150, 80))
    report = get_detailed_image_quality(small_img)
    assert report["is_usable"] is False
    assert report["overall_status"] == "Poor"
    assert report["issue_type"] == "too_small"
    assert report["dimensions"]["resolution"]["pass"] is False
    assert any("closer" in tip.lower() or "100" in tip.lower() for tip in report["retake_guidance"])

def test_quality_guidance_invalid_input():
    report = get_detailed_image_quality(None)
    assert report["is_usable"] is False
    assert report["issue_type"] == "invalid_format"
