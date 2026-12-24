"""
Unit Tests for Stage 1 Silage vs Non-Silage Binary Gatekeeper.
"""

import pytest
import numpy as np
from PIL import Image
from modules.binary_detector import SilageBinaryDetector

@pytest.fixture(scope="module")
def detector():
    return SilageBinaryDetector(model_dir="models")

def test_binary_detector_initialization(detector):
    assert detector is not None
    assert detector.model is not None
    assert "MobileNetV2" in detector.inference_mode

def test_binary_detector_prediction_structure(detector, sample_silage_image):
    res = detector.predict(sample_silage_image, silage_threshold=0.55)
    assert isinstance(res, dict)
    assert "is_silage" in res
    assert "label" in res
    assert "confidence" in res
    assert "probabilities" in res
    assert "status" in res
    assert "message" in res
    assert "silage" in res["probabilities"]
    assert "not_silage" in res["probabilities"]

    # Probabilities should sum to approximately 1.0 (or 100%)
    total_p = res["probabilities"]["silage"] + res["probabilities"]["not_silage"]
    assert abs(total_p - 1.0) < 1e-3

def test_non_silage_rejection(detector, sample_non_silage_image):
    res = detector.predict(sample_non_silage_image, silage_threshold=0.55)
    assert res["is_silage"] is False
    assert res["label"] == "NOT_SILAGE"
    assert res["status"] == "REJECT"

def test_threshold_boundary_behavior(detector, sample_silage_image):
    # Testing strict threshold = 0.999 vs permissive threshold = 0.001
    res_high = detector.predict(sample_silage_image, silage_threshold=0.999)
    res_low = detector.predict(sample_silage_image, silage_threshold=0.001)
    assert res_low["is_silage"] is True
    assert isinstance(res_high["is_silage"], (bool, np.bool_))

def test_numpy_array_input(detector):
    np_img = np.full((224, 224, 3), 120, dtype=np.uint8)
    res = detector.predict(np_img)
    assert "is_silage" in res
