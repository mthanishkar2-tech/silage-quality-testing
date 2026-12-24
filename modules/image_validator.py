"""
Image Usability & Silage Relevance Validation Engine
Performs pre-inference checks:
1. Usability (blur, illumination, contrast, resolution, decompression bomb bounds)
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
    if isinstance(pil_image, np.ndarray):
        pil_image = Image.fromarray(pil_image.astype('uint8'), 'RGB')
    elif not isinstance(pil_image, Image.Image):
        return False, "invalid_format", {"error": "Input must be PIL Image or NumPy array"}

    w, h = pil_image.size

    # Defensive size bounding against decompression bomb or massive allocations
    if w > 4096 or h > 4096:
        pil_image = pil_image.resize((min(w, 2048), min(h, 2048)))
        w, h = pil_image.size

    if h < 100 or w < 100:
        return False, "too_small", {"height": h, "width": w, "mean_brightness": 0.0, "std_contrast": 0.0, "blur_score": 0.0}

    img_np = np.array(pil_image.convert("RGB"))
    gray = cv2.cvtColor(img_np, cv2.COLOR_RGB2GRAY)

    # 1. Illumination check
    mean_brightness = float(np.mean(gray))

    # 2. Contrast check
    std_contrast = float(np.std(gray))

    # 3. Blur / Sharpness check using Laplacian variance
    std_img = cv2.resize(gray, (300, 300))
    laplacian = cv2.Laplacian(std_img, cv2.CV_64F)
    blur_score = float(laplacian.var())

    metrics = {
        "mean_brightness": round(mean_brightness, 2),
        "std_contrast": round(std_contrast, 2),
        "blur_score": round(blur_score, 2),
        "height": h,
        "width": w
    }

    if mean_brightness < 28.0:
        return False, "too_dark", metrics
    if mean_brightness > 238.0:
        return False, "overexposed", metrics
    if std_contrast < 14.0:
        return False, "low_contrast", metrics
    if blur_score < 45.0:
        return False, "blurry", metrics

    return True, None, metrics


def get_detailed_image_quality(pil_image):
    """
    Evaluates detailed 4-dimension image quality and provides structured retake guidance.
    Returns:
        quality_report (dict):
            - is_usable (bool)
            - overall_status (str): 'Good', 'Acceptable', 'Poor'
            - issue_type (str or None)
            - dimensions (dict): status & values for resolution, focus, brightness, contrast
            - retake_guidance (list[str]): tailored tips
            - raw_metrics (dict)
    """
    if isinstance(pil_image, np.ndarray):
        pil_image = Image.fromarray(pil_image.astype('uint8'), 'RGB')
    elif not isinstance(pil_image, Image.Image):
        return {
            "is_usable": False,
            "overall_status": "Poor",
            "issue_type": "invalid_format",
            "dimensions": {},
            "retake_guidance": ["Provide a valid image format (JPEG or PNG)."],
            "raw_metrics": {}
        }

    w, h = pil_image.size
    if w > 4096 or h > 4096:
        pil_image = pil_image.resize((min(w, 2048), min(h, 2048)))
        w, h = pil_image.size

    img_np = np.array(pil_image.convert("RGB"))
    gray = cv2.cvtColor(img_np, cv2.COLOR_RGB2GRAY)

    mean_brightness = float(np.mean(gray))
    std_contrast = float(np.std(gray))
    std_img = cv2.resize(gray, (300, 300))
    laplacian = cv2.Laplacian(std_img, cv2.CV_64F)
    blur_score = float(laplacian.var())

    raw_metrics = {
        "width": w,
        "height": h,
        "blur_score": round(blur_score, 2),
        "mean_brightness": round(mean_brightness, 2),
        "std_contrast": round(std_contrast, 2)
    }

    # Dimension 1: Resolution
    if w < 100 or h < 100:
        res_status = "Poor"
        res_pass = False
    elif w < 224 or h < 224:
        res_status = "Acceptable"
        res_pass = True
    else:
        res_status = "Good"
        res_pass = True

    # Dimension 2: Focus / Sharpness
    if blur_score < 45.0:
        focus_status = "Poor"
        focus_pass = False
    elif blur_score < 80.0:
        focus_status = "Acceptable"
        focus_pass = True
    else:
        focus_status = "Good"
        focus_pass = True

    # Dimension 3: Brightness
    if mean_brightness < 28.0 or mean_brightness > 238.0:
        bright_status = "Poor"
        bright_pass = False
    elif mean_brightness < 55.0 or mean_brightness > 210.0:
        bright_status = "Acceptable"
        bright_pass = True
    else:
        bright_status = "Good"
        bright_pass = True

    # Dimension 4: Contrast
    if std_contrast < 14.0:
        contrast_status = "Poor"
        contrast_pass = False
    elif std_contrast < 22.0:
        contrast_status = "Acceptable"
        contrast_pass = True
    else:
        contrast_status = "Good"
        contrast_pass = True

    dimensions = {
        "resolution": {
            "label": "Resolution",
            "status": res_status,
            "pass": res_pass,
            "value": f"{w} Ã— {h} px"
        },
        "focus": {
            "label": "Focus / Sharpness",
            "status": focus_status,
            "pass": focus_pass,
            "value": f"{blur_score:.1f} (Laplacian)"
        },
        "brightness": {
            "label": "Brightness",
            "status": bright_status,
            "pass": bright_pass,
            "value": f"{mean_brightness:.1f} / 255"
        },
        "contrast": {
            "label": "Contrast",
            "status": contrast_status,
            "pass": contrast_pass,
            "value": f"{std_contrast:.1f} (StdDev)"
        }
    }

    # Determine overall usability and issue
    is_usable = res_pass and focus_pass and bright_pass and contrast_pass

    guidance = []
    issue_type = None

    if not res_pass:
        issue_type = "too_small"
        guidance.append("Move closer to the silage sample so it fills the frame (min 100Ã—100 px).")
    if not bright_pass:
        if issue_type is None:
            issue_type = "too_dark" if mean_brightness < 28.0 else "overexposed"
        if mean_brightness < 28.0:
            guidance.append("The sample is too dark. Use natural daylight or turn on camera flash.")
        else:
            guidance.append("Avoid direct harsh sunlight or extreme glare. Shield the sample lightly or adjust angle.")
    if not focus_pass:
        if issue_type is None:
            issue_type = "blurry"
        guidance.append("Hold the phone steady or rest your hands on a stable surface to avoid motion blur.")
        guidance.append("Tap the screen to refocus directly on the silage surface texture.")
    if not contrast_pass:
        if issue_type is None:
            issue_type = "low_contrast"
        guidance.append("Ensure distinct lighting between the silage forage layers to capture surface details.")

    if is_usable:
        if all(d["status"] == "Good" for d in dimensions.values()):
            overall_status = "Good"
        else:
            overall_status = "Acceptable"
        if not guidance:
            guidance.append("Image visual quality is optimal for reliable screening.")
    else:
        overall_status = "Poor"

    return {
        "is_usable": is_usable,
        "overall_status": overall_status,
        "issue_type": issue_type,
        "dimensions": dimensions,
        "retake_guidance": guidance,
        "raw_metrics": raw_metrics
    }


def validate_silage_relevance(pil_image):
    """
    Validates whether the image contains genuine silage / cattle feed samples
    rather than non-silage inputs (human faces, cows, buildings, sky, water, random objects, screenshots).

    Returns:
        status (str): 'VALID', 'INVALID', 'UNCERTAIN', 'LOW_QUALITY'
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
    skin_mask = ((H <= 18) | (H >= 168)) & (S >= 25) & (S <= 175) & (V >= 50) & (V <= 250)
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

    # Direct disqualification checks for obvious non-silage
    # Check A: Smooth human skin / selfie (smooth texture + low gradient + non-silage tone)
    # Note: Silage is highly fibrous (mean_gradient > 12); smooth skin has high flat_ratio and low gradient
    if skin_ratio > 0.45 and flat_ratio > 0.70 and mean_gradient < 12.0 and silage_chromatic_sum < 0.35:
        return "INVALID", 0.0, "human_or_face_detected", {
            "relevance_score": 0.0, "skin_ratio": round(skin_ratio, 3), "reason": "Smooth human skin/face detected"
        }

    # Check B: Flat artificial surfaces (plain wall, shirt, paper, screen)
    if flat_ratio > 0.85 and mean_gradient < 8.0 and silage_chromatic_sum < 0.20:
        return "INVALID", 0.0, "artificial_flat_surface", {
            "relevance_score": 0.0, "flat_ratio": round(flat_ratio, 3), "reason": "Uniform non-fibrous surface detected"
        }

    # Check C: Overwhelming blue sky / water
    if blue_ratio > 0.45 and silage_chromatic_sum < 0.15:
        return "INVALID", 0.0, "sky_or_water_detected", {
            "relevance_score": 0.0, "blue_ratio": round(blue_ratio, 3), "reason": "Blue sky/water detected"
        }

    score = 0.50

    if silage_chromatic_sum > 0.30:
        score += min(0.35, silage_chromatic_sum * 0.4)
    elif silage_chromatic_sum < 0.15:
        score -= 0.30

    if mean_gradient > 18.0 and std_gradient > 15.0:
        score += 0.15
    elif mean_gradient < 10.0 or flat_ratio > 0.75:
        score -= 0.35

    if blue_ratio > 0.15:
        score -= (blue_ratio * 1.5)
    if magenta_ratio > 0.10:
        score -= (magenta_ratio * 1.5)

    score = max(0.0, min(1.0, float(score)))

    diagnostics = {
        "relevance_score": round(score, 3),
        "silage_chromatic_sum": round(silage_chromatic_sum, 3),
        "green_ratio": round(green_ratio, 3),
        "grain_ratio": round(grain_ratio, 3),
        "brown_ratio": round(brown_ratio, 3),
        "mold_ratio": round(mold_ratio, 3),
        "blue_ratio": round(blue_ratio, 3),
        "skin_ratio": round(skin_ratio, 3),
        "flat_ratio": round(flat_ratio, 3),
        "mean_gradient": round(mean_gradient, 2)
    }

    if score >= 0.50:
        return "VALID", score, "silage_confirmed", diagnostics
    elif score < 0.30:
        return "INVALID", score, "non_silage_detected", diagnostics
    else:
        return "UNCERTAIN", score, "uncertain_sample", diagnostics
