"""
Image Usability & Silage Relevance Validation Engine
Performs pre-inference checks:
1. Usability (blur, illumination, contrast, resolution)
2. Domain Relevance (distinguishes silage/cattle feed from faces, cattle, buildings, sky, screenshots, random objects)
"""

import numpy as np
import cv2
from PIL import Image

def check_image_usability(pil_image):
    """
    Checks if the photograph has sufficient visual quality for visual screening.
    Returns:
        is_usable (bool)
        issue_type (str or None): 'blurry', 'too_dark', 'overexposed', 'too_small', 'low_contrast'
        details (dict): numeric metrics
    """
    img_np = np.array(pil_image)
    h, w = img_np.shape[:2]
    
    if h < 100 or w < 100:
        return False, "too_small", {"height": h, "width": w}
    
    if len(img_np.shape) == 3 and img_np.shape[2] == 3:
        gray = cv2.cvtColor(img_np, cv2.COLOR_RGB2GRAY)
    else:
        gray = img_np
    
    # 1. Illumination check
    mean_brightness = float(np.mean(gray))
    if mean_brightness < 28.0:
        return False, "too_dark", {"mean_brightness": mean_brightness}
    if mean_brightness > 238.0:
        return False, "overexposed", {"mean_brightness": mean_brightness}
    
    # 2. Contrast check
    std_contrast = float(np.std(gray))
    if std_contrast < 14.0:
        return False, "low_contrast", {"std_contrast": std_contrast}
        
    # 3. Blur / Sharpness check using Laplacian variance
    std_img = cv2.resize(gray, (300, 300))
    laplacian = cv2.Laplacian(std_img, cv2.CV_64F)
    blur_score = float(laplacian.var())
    
    if blur_score < 45.0:
        return False, "blurry", {"blur_score": blur_score}
        
    return True, None, {
        "mean_brightness": mean_brightness,
        "std_contrast": std_contrast,
        "blur_score": blur_score,
        "height": h,
        "width": w
    }


def validate_silage_relevance(pil_image):
    """
    Validates whether the image contains genuine silage / cattle feed samples
    rather than non-silage inputs (human faces, cows, buildings, sky, water, random objects, screenshots).
    
    Returns:
        status (str): 'VALID', 'INVALID', 'UNCERTAIN'
        relevance_score (float): 0.0 to 1.0
        reason (str): diagnostic reason code
        diagnostics (dict): extracted biological & textural features
    """
    usable, issue, u_metrics = check_image_usability(pil_image)
    if not usable:
        return "LOW_QUALITY", 0.0, issue, u_metrics
        
    img_np = np.array(pil_image.convert("RGB"))
    
    img_std = cv2.resize(img_np, (224, 224))
    hsv = cv2.cvtColor(img_std, cv2.COLOR_RGB2HSV)
    gray = cv2.cvtColor(img_std, cv2.COLOR_RGB2GRAY)
    
    H = hsv[:, :, 0]
    S = hsv[:, :, 1]
    V = hsv[:, :, 2]
    
    total_pixels = 224 * 224
    
    # 1. Botanical / Silage Color Indices
    green_mask = (H >= 32) & (H <= 88) & (S >= 30) & (V >= 30)
    green_ratio = float(np.sum(green_mask)) / total_pixels
    
    grain_mask = (H >= 16) & (H < 32) & (S >= 45) & (V >= 70)
    grain_ratio = float(np.sum(grain_mask)) / total_pixels
    
    brown_mask = (H >= 8) & (H <= 28) & (S >= 20) & (V >= 25) & (V <= 175)
    brown_ratio = float(np.sum(brown_mask)) / total_pixels
    
    pale_mold_mask = (S <= 45) & (V >= 135)
    mold_ratio = float(np.sum(pale_mold_mask)) / total_pixels
    
    # 2. Non-Silage Chromatic Signatures
    blue_cyan_mask = (H >= 92) & (H <= 165) & (S >= 45) & (V >= 40)
    blue_ratio = float(np.sum(blue_cyan_mask)) / total_pixels
    
    magenta_mask = (H >= 140) & (H <= 175) & (S >= 60)
    magenta_ratio = float(np.sum(magenta_mask)) / total_pixels
    
    # 3. Human skin tone clustering check
    skin_mask = ((H <= 15) | (H >= 170)) & (S >= 35) & (S <= 175) & (V >= 60) & (V <= 245)
    skin_ratio = float(np.sum(skin_mask)) / total_pixels
    
    # 4. Texture & Spatial Fibrous Gradients
    gx = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3)
    gy = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)
    grad_mag = np.sqrt(gx**2 + gy**2)
    mean_gradient = float(np.mean(grad_mag))
    std_gradient = float(np.std(grad_mag))
    
    flat_mask = grad_mag < 12.0
    flat_ratio = float(np.sum(flat_mask)) / total_pixels
    
    # 5. Composite Botanical Silage Relevance Scoring
    silage_chromatic_sum = green_ratio + grain_ratio * 1.2 + brown_ratio * 0.9 + mold_ratio * 0.4
    
    score = 0.50
    
    if silage_chromatic_sum > 0.40:
        score += min(0.35, silage_chromatic_sum * 0.4)
    elif silage_chromatic_sum < 0.15:
        score -= 0.30
        
    if mean_gradient > 20.0 and std_gradient > 18.0:
        score += 0.15
    elif mean_gradient < 10.0 or flat_ratio > 0.70:
        score -= 0.35
        
    if blue_ratio > 0.12:
        score -= (blue_ratio * 1.5)
    if magenta_ratio > 0.08:
        score -= (magenta_ratio * 1.5)
        
    if skin_ratio > 0.35 and green_ratio < 0.05 and brown_ratio < 0.10:
        score -= 0.40
        
    score = max(0.0, min(1.0, float(score)))
    
    diagnostics = {
        "relevance_score": round(score, 3),
        "silage_chromatic_sum": round(silage_chromatic_sum, 3),
        "green_ratio": round(green_ratio, 3),
        "grain_ratio": round(grain_ratio, 3),
        "brown_ratio": round(brown_ratio, 3),
        "mold_ratio": round(mold_ratio, 3),
        "blue_ratio": round(blue_ratio, 3),
        "flat_ratio": round(flat_ratio, 3),
        "mean_gradient": round(mean_gradient, 2)
    }
    
    if score >= 0.58:
        return "VALID", score, "silage_confirmed", diagnostics
    elif score < 0.42:
        return "INVALID", score, "non_silage_detected", diagnostics
    else:
        return "UNCERTAIN", score, "uncertain_sample", diagnostics
