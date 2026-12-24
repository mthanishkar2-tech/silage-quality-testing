"""
Pytest configuration and shared fixtures for Smart Silage Quality Testing System.
"""

import pytest
import os
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

# Ensure root directory is on python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

@pytest.fixture
def sample_silage_image():
    """Provides a real sample silage test image from verified data samples."""
    demo_dir = "data/demo_samples"
    if os.path.exists(demo_dir):
        files = [f for f in os.listdir(demo_dir) if f.endswith(('.png', '.jpg', '.jpeg'))]
        if files:
            return Image.open(os.path.join(demo_dir, files[0])).convert("RGB")

    dataset_silage = "silage_detector_dataset/silage"
    if os.path.exists(dataset_silage):
        files = [f for f in os.listdir(dataset_silage) if f.endswith(('.png', '.jpg', '.jpeg'))]
        if files:
            return Image.open(os.path.join(dataset_silage, files[0])).convert("RGB")

    # Synthetic fallback with high frequency texture
    np_rnd = np.random.RandomState(42)
    base = np.zeros((224, 224, 3), dtype=np.uint8)
    base[:, :, 0] = np_rnd.randint(80, 140, (224, 224))
    base[:, :, 1] = np_rnd.randint(100, 160, (224, 224))
    base[:, :, 2] = np_rnd.randint(30, 80, (224, 224))
    return Image.fromarray(base)

@pytest.fixture
def sample_high_contrast_image():
    """Provides a high-contrast patterned image that passes usability checks."""
    img = Image.new("RGB", (224, 224), color=(128, 128, 128))
    draw = ImageDraw.Draw(img)
    for i in range(0, 224, 16):
        draw.line([(i, 0), (i, 224)], fill=(240, 240, 240) if (i // 16) % 2 == 0 else (20, 20, 20), width=8)
    return img

@pytest.fixture
def sample_blurry_image(sample_high_contrast_image):
    """Provides a high-contrast image degraded by heavy Gaussian blur."""
    return sample_high_contrast_image.filter(ImageFilter.GaussianBlur(radius=15))

@pytest.fixture
def sample_dark_image():
    """Provides an extremely dark underexposed image."""
    return Image.new("RGB", (224, 224), color=(10, 12, 10))

@pytest.fixture
def sample_overexposed_image():
    """Provides an overexposed washed out image."""
    return Image.new("RGB", (224, 224), color=(250, 250, 252))

@pytest.fixture
def sample_non_silage_image():
    """Provides a real or structured non-silage image (high contrast blue/geometric distractor)."""
    dataset_neg = "silage_detector_dataset/not_silage"
    if os.path.exists(dataset_neg):
        files = [f for f in os.listdir(dataset_neg) if f.endswith(('.png', '.jpg', '.jpeg'))]
        if files:
            return Image.open(os.path.join(dataset_neg, files[0])).convert("RGB")

    img = Image.new("RGB", (224, 224), color=(30, 144, 255))
    draw = ImageDraw.Draw(img)
    for i in range(0, 224, 20):
        draw.line([(0, i), (224, i)], fill=(0, 0, 200), width=6)
    return img
