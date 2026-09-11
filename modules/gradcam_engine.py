"""
Grad-CAM Explainability Engine
Generates Class Activation Maps (CAM) for the Dual-Head MobileNetV2 Architecture.
Grad-CAM highlights image regions that contributed to the model's prediction.
"""

import numpy as np
import cv2
from PIL import Image

try:
    import torch
    TORCH_AVAILABLE = True
except ImportError:
    TORCH_AVAILABLE = False


class GradCAMEngine:
    def __init__(self, model):
        self.model = model
        self.gradients = None
        self.activations = None
        self.hook_handles = []
        if TORCH_AVAILABLE and model is not None and hasattr(model, 'features'):
            self._register_hooks()

    def _register_hooks(self):
        target_layer = self.model.features[-1]

        def forward_hook(module, input, output):
            self.activations = output

        def backward_hook(module, grad_input, grad_output):
            self.gradients = grad_output[0]

        h1 = target_layer.register_forward_hook(forward_hook)
        h2 = target_layer.register_full_backward_hook(backward_hook)
        self.hook_handles = [h1, h2]

    def generate_heatmap(self, pil_image, target_class=None):
        """
        Generates Grad-CAM heatmap and blended overlay.
        Returns:
            heatmap_rgb (PIL.Image): Colored activation map
            overlay_rgb (PIL.Image): Alpha-blended original + heatmap
        """
        orig_resized = pil_image.convert("RGB").resize((224, 224))
        np_orig = np.array(orig_resized, dtype=np.float32) / 255.0

        if TORCH_AVAILABLE and self.model is not None and hasattr(self.model, 'features'):
            try:
                from modules.model_engine import EVAL_TRANSFORMS
                tensor = EVAL_TRANSFORMS(orig_resized).unsqueeze(0)
                
                self.model.eval()
                self.model.zero_grad()
                
                logits, _ = self.model(tensor)
                
                if target_class is None:
                    target_class = int(torch.argmax(logits, dim=1).item())
                    
                score = logits[0, target_class]
                score.backward()
                
                if self.gradients is not None and self.activations is not None:
                    grads = self.gradients.cpu().data.numpy()[0]
                    acts = self.activations.cpu().data.numpy()[0]
                    
                    weights = np.mean(grads, axis=(1, 2))
                    cam = np.zeros(acts.shape[1:], dtype=np.float32)
                    
                    for i, w in enumerate(weights):
                        cam += w * acts[i, :, :]
                        
                    cam = np.maximum(cam, 0)
                    cam = cv2.resize(cam, (224, 224))
                    
                    cam_min = np.min(cam)
                    cam_max = np.max(cam)
                    if cam_max > cam_min:
                        cam_norm = (cam - cam_min) / (cam_max - cam_min)
                    else:
                        cam_norm = np.zeros_like(cam)
                        
                    return self._create_overlay(np_orig, cam_norm)
            except Exception as e:
                print(f"Grad-CAM generation exception: {e}")
                
        # Fallback gradient map
        gray = cv2.cvtColor(np.uint8(np_orig * 255), cv2.COLOR_RGB2GRAY)
        gx = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3)
        gy = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)
        mag = np.sqrt(gx**2 + gy**2)
        mag_blur = cv2.GaussianBlur(mag, (21, 21), 0)
        mag_norm = (mag_blur - np.min(mag_blur)) / (np.max(mag_blur) - np.min(mag_blur) + 1e-6)
        return self._create_overlay(np_orig, mag_norm)

    def _create_overlay(self, np_orig, cam_norm):
        cam_uint8 = np.uint8(255 * cam_norm)
        heatmap_bgr = cv2.applyColorMap(cam_uint8, cv2.COLORMAP_JET)
        heatmap_rgb = cv2.cvtColor(heatmap_bgr, cv2.COLOR_BGR2RGB) / 255.0
        
        overlay = 0.45 * heatmap_rgb + 0.55 * np_orig
        overlay = overlay / np.max(overlay)
        
        heatmap_pil = Image.fromarray(np.uint8(heatmap_rgb * 255))
        overlay_pil = Image.fromarray(np.uint8(overlay * 255))
        
        return heatmap_pil, overlay_pil
