"""
Unit Tests for Image Usability and Domain Relevance Validator.
"""

import pytest
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from modules.image_validator import check_image_usability, validate_silage_relevance

def test_valid_image_usability(sample_silage_image):
    usable, issue, metrics = check_image_usability(sample_silage_image)
    assert usable is True
    assert issue is None
    assert "mean_brightness" in metrics
    assert "std_contrast" in metrics
    assert "blur_score" in metrics
    assert metrics["mean_brightness"] >= 28.0
    assert metrics["mean_brightness"] <= 238.0

def test_too_small_image():
    small_img = Image.new("RGB", (80, 80), color=(100, 100, 100))
    usable, issue, metrics = check_image_usability(small_img)
    assert usable is False
    assert issue == "too_small"
    assert metrics["height"] == 80
    assert metrics["width"] == 80

def test_dark_image_rejection(sample_dark_image):
    usable, issue, metrics = check_image_usability(sample_dark_image)
    assert usable is False
    assert issue == "too_dark"
    assert metrics["mean_brightness"] < 28.0

def test_overexposed_image_rejection(sample_overexposed_image):
    usable, issue, metrics = check_image_usability(sample_overexposed_image)
    assert usable is False
    assert issue == "overexposed"
    assert metrics["mean_brightness"] > 238.0

def test_blurry_image_rejection(sample_blurry_image):
    usable, issue, metrics = check_image_usability(sample_blurry_image)
    assert usable is False
    assert issue in ["blurry", "low_contrast"]
    if issue == "blurry":
        assert metrics["blur_score"] < 45.0
    elif issue == "low_contrast":
        assert metrics["std_contrast"] < 14.0

def test_grayscale_and_rgba_modes():
    gray_img = Image.new("L", (224, 224), color=120)
    draw = ImageDraw.Draw(gray_img)
    for i in range(0, 220, 20):
        draw.line([(i, 0), (i, 224)], fill=200 if i % 40 == 0 else 50, width=5)
    usable, _, _ = check_image_usability(gray_img)
    assert isinstance(usable, bool)

    rgba_img = Image.new("RGBA", (224, 224), color=(100, 120, 50, 255))
    usable_rgba, _, _ = check_image_usability(rgba_img)
    assert isinstance(usable_rgba, bool)

def test_silage_relevance_non_silage(sample_non_silage_image):
    status, score, reason, diagnostics = validate_silage_relevance(sample_non_silage_image)
    assert status in ["INVALID", "UNCERTAIN", "LOW_QUALITY"]
    assert score < 0.58 or status == "LOW_QUALITY"
