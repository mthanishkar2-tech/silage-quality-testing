"""
Silage vs Not-Silage Stage 1 Binary Classifier Engine
Loads TorchScript / PyTorch MobileNetV2 binary classifier to gatekeep non-silage inputs.
Includes defensive input bounds checking and ambiguous prediction detection.
"""

import os
import torch
import torch.nn as nn
import torchvision.transforms as transforms
from PIL import Image
import numpy as np

class SilageBinaryDetector:
    def __init__(self, model_dir="models"):
        self.device = torch.device("cpu")  # Efficient local CPU inference
        self.torchscript_path = os.path.join(model_dir, "silage_binary_detector.pt")
        self.state_dict_path = os.path.join(model_dir, "silage_binary_detector.pth")

        self.classes = ["not_silage", "silage"]
        self.class_to_idx = {"not_silage": 0, "silage": 1}
        self.model = None
        self.inference_mode = "None"

        self.transform = transforms.Compose([
            transforms.Resize((224, 224)),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
        ])

        self._load_model()

    def _build_mobilenet_v2(self):
        try:
            from torchvision.models import mobilenet_v2, MobileNet_V2_Weights
            model = mobilenet_v2(weights=None)
        except Exception:
            import torchvision.models as models
            model = models.mobilenet_v2(pretrained=False)

        num_ftrs = model.last_channel
        model.classifier = nn.Sequential(
            nn.Dropout(p=0.2),
            nn.Linear(num_ftrs, 128),
            nn.ReLU(),
            nn.Dropout(p=0.3),
            nn.Linear(128, 2)
        )
        return model

    def _load_model(self):
        # 1. Try TorchScript (fastest, standalone offline JIT)
        if os.path.exists(self.torchscript_path):
            try:
                self.model = torch.jit.load(self.torchscript_path, map_location=self.device)
                self.model.eval()
                self.inference_mode = "TorchScript MobileNetV2 (Offline Local)"
                return
            except Exception as e:
                print(f"[BinaryDetector] TorchScript load error: {e}")

        # 2. Try PyTorch state dict
        if os.path.exists(self.state_dict_path):
            try:
                try:
                    ckpt = torch.load(self.state_dict_path, map_location=self.device, weights_only=True)
                except TypeError:
                    ckpt = torch.load(self.state_dict_path, map_location=self.device)

                model = self._build_mobilenet_v2()
                if isinstance(ckpt, dict) and 'model_state_dict' in ckpt:
                    model.load_state_dict(ckpt['model_state_dict'])
                    if 'classes' in ckpt:
                        self.classes = ckpt['classes']
                    if 'class_to_idx' in ckpt:
                        self.class_to_idx = ckpt['class_to_idx']
                elif isinstance(ckpt, dict):
                    model.load_state_dict(ckpt)
                model.eval()
                self.model = model
                self.inference_mode = "PyTorch MobileNetV2 (Local)"
                return
            except Exception as e:
                print(f"[BinaryDetector] PyTorch state dict load error: {e}")

        # 3. Fallback heuristic if no weights trained yet
        self.model = None
        self.inference_mode = "Heuristic Texture/Color Fallback"

    def predict(self, image, silage_threshold=0.55):
        """
        Predict whether the image is Silage or Not-Silage.

        Parameters:
            image: PIL.Image or numpy.ndarray (RGB)
            silage_threshold: Probability threshold for silage (default 0.55)

        Returns:
            dict with prediction status, confidence, probabilities, and ambiguity flag.
        """
        if isinstance(image, np.ndarray):
            pil_img = Image.fromarray(image.astype('uint8'), 'RGB')
        elif isinstance(image, Image.Image):
            pil_img = image.convert('RGB')
        else:
            raise ValueError("Input must be a PIL Image or NumPy array")

        # Defensive memory size bounding
        w, h = pil_img.size
        if w > 4096 or h > 4096:
            pil_img = pil_img.resize((min(w, 2048), min(h, 2048)))

        if self.model is not None:
            tensor_in = self.transform(pil_img).unsqueeze(0).to(self.device)
            with torch.no_grad():
                logits = self.model(tensor_in)
                probs = torch.softmax(logits, dim=1)[0].cpu().numpy()

            silage_idx = self.class_to_idx.get("silage", 1)
            not_silage_idx = self.class_to_idx.get("not_silage", 0)

            p_silage = float(probs[silage_idx])
            p_not_silage = float(probs[not_silage_idx])

            is_silage = bool(p_silage >= silage_threshold)
            pred_label = "SILAGE" if is_silage else "NOT_SILAGE"
            confidence = (p_silage if is_silage else p_not_silage) * 100.0

            # Ambiguity detection around 0.50 boundary
            is_ambiguous = (0.46 <= p_silage <= 0.54)

            if is_ambiguous:
                status = "AMBIGUOUS"
                message = f"Sample classification is ambiguous (P(silage)={p_silage*100:.1f}%). Unable to assess reliably."
            elif is_silage:
                status = "PASS"
                message = f"Silage detected with {confidence:.1f}% confidence. Proceeding to Quality Assessment."
            else:
                status = "REJECT"
                message = f"This image does not appear to contain silage/forage feed ({confidence:.1f}% non-silage). Please upload a valid silage sample."

            return {
                "is_silage": is_silage,
                "label": pred_label,
                "confidence": round(confidence, 1),
                "probabilities": {
                    "silage": round(p_silage, 4),
                    "not_silage": round(p_not_silage, 4)
                },
                "status": status,
                "is_ambiguous": is_ambiguous,
                "message": message,
                "inference_mode": self.inference_mode
            }
        else:
            # Heuristic fallback if model weights are unavailable
            return self._heuristic_predict(pil_img)

    def _heuristic_predict(self, pil_img):
        np_img = np.array(pil_img)
        r, g, b = np_img[:, :, 0], np_img[:, :, 1], np_img[:, :, 2]
        mean_g = np.mean(g)
        mean_r = np.mean(r)
        mean_b = np.mean(b)

        # Silage typically has earthy green-yellow / brownish tones, not uniform bright pure leaf green or blue/gray sky
        is_blue_sky = (mean_b > mean_r + 25 and mean_b > mean_g + 15)
        is_pure_white_or_black = (mean_g < 20 or mean_g > 235)

        if is_blue_sky or is_pure_white_or_black:
            return {
                "is_silage": False,
                "label": "NOT_SILAGE",
                "confidence": 85.0,
                "probabilities": {"silage": 0.15, "not_silage": 0.85},
                "status": "REJECT",
                "is_ambiguous": False,
                "message": "Image failed silage relevance validation (Non-silage object / background).",
                "inference_mode": self.inference_mode
            }

        return {
            "is_silage": True,
            "label": "SILAGE",
            "confidence": 75.0,
            "probabilities": {"silage": 0.75, "not_silage": 0.25},
            "status": "PASS",
            "is_ambiguous": False,
            "message": "Silage detected (heuristic fallback mode).",
            "inference_mode": self.inference_mode
        }
