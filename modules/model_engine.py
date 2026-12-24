"""
Dual-Head Silage Model Inference Engine
Handles:
1. Local Edge Inference (silage_dualhead_mobile_offline.pt)
2. PyTorch State Dict Model Loading (silage_dualhead_model.pth) for Grad-CAM
3. Quality Classification & Softmax Model Confidence
4. Continuous Visual Mold/Spoilage Proxy Score (1.0 - 5.0)
5. Visual Surface Indicator Extraction
6. Defensive Input Bounding & Safe Ambiguity / Unable-to-Assess Fallback
"""

import os
import numpy as np
from PIL import Image

GRADE_NAMES = ["Good", "Average", "Poor"]

# PyTorch Imports with Graceful Fallback
TORCH_AVAILABLE = False
try:
    import torch
    import torch.nn as nn
    from torchvision import models, transforms
    TORCH_AVAILABLE = True
except ImportError:
    pass

if TORCH_AVAILABLE:
    class SilageDualHeadNet(nn.Module):
        """Dual-Head MobileNetV2 Architecture matching training configuration."""
        def __init__(self):
            super(SilageDualHeadNet, self).__init__()
            backbone = models.mobilenet_v2(weights=None)
            in_features = backbone.last_channel # 1280
            self.features = backbone.features
            self.pool = nn.AdaptiveAvgPool2d((1, 1))

            # Head 1: Quality Grade Category (3 classes: Good, Average, Poor)
            self.grade_head = nn.Sequential(
                nn.Linear(in_features, 128),
                nn.ReLU(),
                nn.Dropout(0.3),
                nn.Linear(128, 3)
            )

            # Head 2: Visual Mold / Spoilage Proxy (1-5 scale)
            self.mold_head = nn.Sequential(
                nn.Linear(in_features, 64),
                nn.ReLU(),
                nn.Dropout(0.2),
                nn.Linear(64, 1)
            )

        def forward(self, x):
            x = self.features(x)
            x = self.pool(x)
            feat = torch.flatten(x, 1)
            grade_logits = self.grade_head(feat)
            mold_pred = self.mold_head(feat).squeeze(-1)
            return grade_logits, mold_pred

    EVAL_TRANSFORMS = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
    ])
else:
    SilageDualHeadNet = None
    EVAL_TRANSFORMS = None


def extract_visual_surface_indicators(pil_image):
    """
    Extracts photometric & morphological surface indicators from image pixels:
    - Green Surface Indicator
    - Grain/Kernels Visual Indicator
    - Browning/Decay Visual Indicator
    - Mold-like Surface Indicator

    Note: These are pixel-based surface observations and do not measure chemical protein, starch, or energy values.
    """
    # Defensive size bounding
    small = pil_image.convert("RGB")
    if small.size != (224, 224):
        small = small.resize((224, 224))

    arr = np.array(small, dtype=np.float32)
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
    total_px = 224 * 224

    # Green surface indicator: green channel dominates red and blue
    green_mask = (g > r * 1.06) & (g > b * 1.15) & (g > 40)
    leaf_pct = round(float(np.sum(green_mask)) / total_px * 100.0, 1)

    # Grain/Kernels visual indicator: bright yellow/amber pixels
    grain_mask = (r > 125) & (g > 105) & (b < 85) & (r > b * 1.4)
    grain_pct = round(float(np.sum(grain_mask)) / total_px * 100.0, 1)

    # Browning / decay visual indicator
    decay_mask = (r < 80) & (g < 75) & (b < 65) & (r > 20)
    browning_pct = round(float(np.sum(decay_mask)) / total_px * 100.0, 1)

    # Mold-like surface indicator: high brightness with very low color saturation
    mean_val = (r + g + b) / 3.0
    color_diff = np.abs(r - g) + np.abs(g - b) + np.abs(r - b)
    mold_mask = (mean_val > 155) & (color_diff < 28)
    mold_pct = round(float(np.sum(mold_mask)) / total_px * 100.0, 1)

    return {
        "leaf_tissue_pct": leaf_pct,
        "grain_kernel_pct": grain_pct,
        "browning_decay_pct": browning_pct,
        "mold_surface_pct": mold_pct
    }


class SilageModelEngine:
    def __init__(self, model_dir="models"):
        self.model_dir = model_dir
        self.offline_script_model = None
        self.pytorch_model = None
        self.model_loaded = False
        self.engine_mode = "Local MobileNetV2 Inference"
        self._load_models()

    def _load_models(self):
        if not TORCH_AVAILABLE:
            self.engine_mode = "Heuristic Photometric Fallback"
            return

        script_path = os.path.join(self.model_dir, "silage_dualhead_mobile_offline.pt")
        state_path = os.path.join(self.model_dir, "silage_dualhead_model.pth")

        # 1. Try loading TorchScript model for local edge inference
        if os.path.exists(script_path):
            try:
                self.offline_script_model = torch.jit.load(script_path, map_location=torch.device("cpu"))
                self.offline_script_model.eval()
                self.model_loaded = True
                self.engine_mode = "TorchScript MobileNetV2 (Local Inference)"
            except Exception as e:
                print(f"Failed loading TorchScript model: {e}")

        # 2. Try loading PyTorch state_dict for Grad-CAM
        if os.path.exists(state_path):
            try:
                net = SilageDualHeadNet()
                try:
                    ckpt = torch.load(state_path, map_location=torch.device("cpu"), weights_only=True)
                except TypeError:
                    ckpt = torch.load(state_path, map_location=torch.device("cpu"))
                net.load_state_dict(ckpt)
                net.eval()
                self.pytorch_model = net
                self.model_loaded = True
            except Exception as e:
                print(f"Failed loading PyTorch state dict: {e}")

    def predict(self, pil_image):
        """
        Executes rapid visual screening on a PIL image.
        Includes safe ambiguity detection & unable-to-assess handling.
        """
        if isinstance(pil_image, np.ndarray):
            pil_image = Image.fromarray(pil_image.astype('uint8'), 'RGB')
        elif not isinstance(pil_image, Image.Image):
            raise ValueError("Input must be a PIL Image or NumPy ndarray")

        # Defensive memory size bounding
        w, h = pil_image.size
        if w > 4096 or h > 4096:
            pil_image = pil_image.resize((min(w, 2048), min(h, 2048)))

        visual_indicators = extract_visual_surface_indicators(pil_image)

        if TORCH_AVAILABLE and (self.offline_script_model is not None or self.pytorch_model is not None):
            try:
                tensor = EVAL_TRANSFORMS(pil_image.convert("RGB")).unsqueeze(0)

                with torch.no_grad():
                    if self.offline_script_model is not None:
                        grade_logits, mold_raw = self.offline_script_model(tensor)
                    else:
                        grade_logits, mold_raw = self.pytorch_model(tensor)

                    probs = torch.softmax(grade_logits, dim=1).cpu().numpy()[0]
                    mold_val = float(mold_raw.cpu().numpy().item() if mold_raw.ndim == 0 else mold_raw.cpu().numpy()[0])

                mold_proxy = round(float(np.clip(mold_val, 1.0, 5.0)), 1)
                pred_idx = int(np.argmax(probs))
                confidence_pct = round(float(probs[pred_idx]) * 100.0, 1)

                prob_dict = {
                    "Good": round(float(probs[0]) * 100.0, 1),
                    "Average": round(float(probs[1]) * 100.0, 1),
                    "Poor": round(float(probs[2]) * 100.0, 1)
                }

                # Check for ambiguous / low confidence predictions
                sorted_p = np.sort(probs)
                top_prob = sorted_p[-1]
                runner_up_prob = sorted_p[-2]
                prob_margin = top_prob - runner_up_prob

                is_low_confidence = confidence_pct < 55.0
                is_ambiguous = (top_prob < 0.45) or (top_prob < 0.52 and prob_margin < 0.05)

                if is_ambiguous:
                    pred_grade = "UNABLE_TO_ASSESS"
                    grade_label = "Unable to Assess Reliably"
                    status_message = "Visual characteristics are ambiguous. Unable to assess reliably from this image."
                else:
                    pred_grade = GRADE_NAMES[pred_idx]
                    grade_label = pred_grade
                    status_message = f"Assessed as {pred_grade} with {confidence_pct}% prediction score."

                return {
                    "quality_grade": pred_grade,
                    "grade_label": grade_label,
                    "confidence_pct": confidence_pct,
                    "probabilities": prob_dict,
                    "mold_proxy_score": mold_proxy,
                    "visual_indicators": visual_indicators,
                    "is_low_confidence": is_low_confidence,
                    "is_ambiguous": is_ambiguous,
                    "status_message": status_message,
                    "engine_mode": self.engine_mode
                }
            except Exception as e:
                print(f"Model inference exception: {e}")

        # Heuristic fallback
        leaf = visual_indicators["leaf_tissue_pct"]
        grain = visual_indicators["grain_kernel_pct"]
        decay = visual_indicators["browning_decay_pct"]
        mold_px = visual_indicators["mold_surface_pct"]

        if mold_px > 12.0 or decay > 35.0:
            pred_grade = "Poor"
            conf = 88.0
            probs = {"Good": 3.0, "Average": 9.0, "Poor": 88.0}
            mold_score = min(5.0, 3.5 + mold_px * 0.08)
        elif leaf > 15.0 or grain > 12.0:
            pred_grade = "Good"
            conf = 86.0
            probs = {"Good": 86.0, "Average": 11.0, "Poor": 3.0}
            mold_score = 1.6
        else:
            pred_grade = "Average"
            conf = 78.0
            probs = {"Good": 14.0, "Average": 78.0, "Poor": 8.0}
            mold_score = 2.7

        return {
            "quality_grade": pred_grade,
            "grade_label": pred_grade,
            "confidence_pct": conf,
            "probabilities": probs,
            "mold_proxy_score": round(mold_score, 1),
            "visual_indicators": visual_indicators,
            "is_low_confidence": False,
            "is_ambiguous": False,
            "status_message": f"Assessed as {pred_grade} (heuristic mode).",
            "engine_mode": "Deterministic Fallback Engine"
        }
