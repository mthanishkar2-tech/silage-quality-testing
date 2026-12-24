"""
End-to-End Pipeline Integration Tests.
"""

import pytest
from PIL import Image
from modules.image_validator import check_image_usability
from modules.binary_detector import SilageBinaryDetector
from modules.model_engine import SilageModelEngine
from modules.gradcam_engine import GradCAMEngine
from modules.advisory_engine import get_farmer_advisory
from modules.history_manager import save_scan_record, get_scan_by_id

@pytest.fixture(scope="module")
def full_pipeline():
    bin_det = SilageBinaryDetector(model_dir="models")
    mod_eng = SilageModelEngine(model_dir="models")
    grad_cam = GradCAMEngine(mod_eng.pytorch_model)
    return bin_det, mod_eng, grad_cam

def test_full_pipeline_happy_path(full_pipeline, sample_silage_image):
    bin_det, mod_eng, grad_cam = full_pipeline

    # 1. Usability
    usable, issue, _ = check_image_usability(sample_silage_image)
    assert usable is True

    # 2. Stage 1 Binary Gatekeeper
    bin_res = bin_det.predict(sample_silage_image)
    assert bin_res["is_silage"] is True

    # 3. Stage 2 Dual-Head Inference
    pred_res = mod_eng.predict(sample_silage_image)
    assert pred_res["quality_grade"] in ["Good", "Average", "Poor"]
    assert 1.0 <= pred_res["mold_proxy_score"] <= 5.0

    # 4. Grad-CAM Generation
    heatmap, overlay = grad_cam.generate_heatmap(sample_silage_image)
    assert heatmap is not None and overlay is not None

    # 5. Advisory Generation
    adv = get_farmer_advisory(pred_res["quality_grade"], lang_code="en")
    assert len(adv["summary"]) > 0

    # 6. History Saving
    scan_id = save_scan_record(sample_silage_image, overlay, pred_res, storage_dir="storage_test_temp")
    assert scan_id.startswith("SIL-")

def test_full_pipeline_blur_rejection(full_pipeline, sample_blurry_image):
    usable, issue, _ = check_image_usability(sample_blurry_image)
    assert usable is False
    assert issue in ["blurry", "low_contrast"]

def test_full_pipeline_non_silage_rejection(full_pipeline, sample_non_silage_image):
    bin_det, _, _ = full_pipeline
    bin_res = bin_det.predict(sample_non_silage_image)
    assert bin_res["is_silage"] is False
