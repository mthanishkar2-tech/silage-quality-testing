"""
Unit Tests for Stage 2 Dual-Head MobileNetV2 Quality & Mold Proxy Engine.
"""

import pytest
import numpy as np
from PIL import Image
from modules.model_engine import SilageModelEngine, extract_visual_surface_indicators

@pytest.fixture(scope="module")
def engine():
    return SilageModelEngine(model_dir="models")

def test_model_engine_initialization(engine):
    assert engine.model_loaded is True
    assert engine.offline_script_model is not None or engine.pytorch_model is not None

def test_visual_surface_indicators():
    # Green image
    green_img = Image.new("RGB", (224, 224), color=(30, 180, 40))
    ind_green = extract_visual_surface_indicators(green_img)
    assert ind_green["leaf_tissue_pct"] > 50.0

    # Mold-like pale unsaturated image
    pale_img = Image.new("RGB", (224, 224), color=(200, 202, 198))
    ind_pale = extract_visual_surface_indicators(pale_img)
    assert ind_pale["mold_surface_pct"] > 50.0

    # Dark browning decay image
    dark_decay = Image.new("RGB", (224, 224), color=(50, 40, 30))
    ind_decay = extract_visual_surface_indicators(dark_decay)
    assert ind_decay["browning_decay_pct"] > 50.0

def test_predict_structure_and_constraints(engine, sample_silage_image):
    res = engine.predict(sample_silage_image)
    assert isinstance(res, dict)
    assert res["quality_grade"] in ["Good", "Average", "Poor", "UNABLE_TO_ASSESS"]
    assert 0.0 <= res["confidence_pct"] <= 100.0

    # Mold score must be strictly bounded between 1.0 and 5.0
    assert 1.0 <= res["mold_proxy_score"] <= 5.0

    # Probabilities must sum to approx 100%
    probs = res["probabilities"]
    assert "Good" in probs and "Average" in probs and "Poor" in probs
    total_prob = sum(probs.values())
    assert abs(total_prob - 100.0) < 1.0

def test_unable_to_assess_handling(engine):
    # Testing ambiguous / low confidence output structure
    res = engine.predict(Image.new("RGB", (224, 224), color=(128, 128, 128)))
    assert "is_ambiguous" in res
    assert "quality_grade" in res

def test_engine_fallback_behavior():
    # Create engine pointing to empty dir
    fallback_engine = SilageModelEngine(model_dir="non_existent_dir")
    img = Image.new("RGB", (224, 224), color=(100, 130, 40))
    res = fallback_engine.predict(img)
    assert res["quality_grade"] in ["Good", "Average", "Poor"]
    assert 1.0 <= res["mold_proxy_score"] <= 5.0
