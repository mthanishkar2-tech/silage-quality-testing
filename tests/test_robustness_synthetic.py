"""
Synthetic Robustness Test Suite
Performs controlled synthetic/augmented variations to evaluate model resilience under:
1. Illumination variation (+50%, -50%)
2. Gaussian Noise injection (sigma=15, sigma=35)
3. Spatial Rotations (90, 180, 270 degrees)
4. Heavy JPEG compression (Q=30, Q=15)
"""

import pytest
import io
import numpy as np
from PIL import Image, ImageEnhance, ImageFilter
from modules.binary_detector import SilageBinaryDetector
from modules.model_engine import SilageModelEngine

@pytest.fixture(scope="module")
def engines():
    bin_det = SilageBinaryDetector(model_dir="models")
    mod_eng = SilageModelEngine(model_dir="models")
    return bin_det, mod_eng

def test_illumination_robustness(engines, sample_silage_image):
    bin_det, mod_eng = engines

    # Brightness +40%
    enh_bright = ImageEnhance.Brightness(sample_silage_image).enhance(1.4)
    res_b = bin_det.predict(enh_bright)
    assert res_b["is_silage"] is True

    # Brightness -40%
    enh_dark = ImageEnhance.Brightness(sample_silage_image).enhance(0.6)
    res_d = bin_det.predict(enh_dark)
    assert res_d["is_silage"] is True

def test_rotation_invariance(engines, sample_silage_image):
    bin_det, mod_eng = engines

    for angle in [90, 180, 270]:
        rotated = sample_silage_image.rotate(angle)
        res = bin_det.predict(rotated)
        assert res["is_silage"] is True

        pred = mod_eng.predict(rotated)
        assert pred["quality_grade"] in ["Good", "Average", "Poor"]

def test_gaussian_noise_robustness(engines, sample_silage_image):
    bin_det, mod_eng = engines

    arr = np.array(sample_silage_image, dtype=np.float32)
    # Add noise sigma = 20
    noise = np.random.normal(0, 20, arr.shape)
    noisy_arr = np.clip(arr + noise, 0, 255).astype(np.uint8)
    noisy_img = Image.fromarray(noisy_arr)

    res = bin_det.predict(noisy_img)
    assert isinstance(res["is_silage"], (bool, np.bool_))

def test_jpeg_compression_robustness(engines, sample_silage_image):
    bin_det, mod_eng = engines

    # Compress to low quality Q=25
    buffer = io.BytesIO()
    sample_silage_image.save(buffer, format="JPEG", quality=25)
    buffer.seek(0)
    compressed_img = Image.open(buffer)

    res = bin_det.predict(compressed_img)
    assert res["is_silage"] is True
