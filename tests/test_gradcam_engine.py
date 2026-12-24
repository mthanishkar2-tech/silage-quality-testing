"""
Unit Tests for Grad-CAM Explainability Engine.
"""

import pytest
import numpy as np
from PIL import Image
from modules.model_engine import SilageModelEngine
from modules.gradcam_engine import GradCAMEngine

@pytest.fixture(scope="module")
def gradcam():
    engine = SilageModelEngine(model_dir="models")
    return GradCAMEngine(engine.pytorch_model)

def test_gradcam_initialization(gradcam):
    assert gradcam is not None

def test_gradcam_heatmap_generation(gradcam, sample_silage_image):
    heatmap_pil, overlay_pil = gradcam.generate_heatmap(sample_silage_image)
    assert isinstance(heatmap_rgb := heatmap_pil, Image.Image)
    assert isinstance(overlay_rgb := overlay_pil, Image.Image)
    assert heatmap_pil.size == (224, 224)
    assert overlay_pil.size == (224, 224)
    assert heatmap_pil.mode == "RGB"
    assert overlay_pil.mode == "RGB"

def test_gradcam_fallback_with_none_model(sample_silage_image):
    gradcam_none = GradCAMEngine(None)
    heatmap_pil, overlay_pil = gradcam_none.generate_heatmap(sample_silage_image)
    assert isinstance(heatmap_pil, Image.Image)
    assert isinstance(overlay_pil, Image.Image)
