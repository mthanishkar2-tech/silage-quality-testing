"""
Smart Silage â€” Centralized Configuration
All operational thresholds in one place for auditability.
"""

# ============================================================
# Stage 0: Image Quality Gating Thresholds
# ============================================================
IMAGE_QUALITY_CONFIG = {
    "min_resolution": 100,           # Minimum width/height in pixels
    "blur_threshold": 45.0,          # Laplacian variance below this = blurry
    "brightness_min": 28.0,          # Mean grayscale below this = too dark
    "brightness_max": 238.0,         # Mean grayscale above this = overexposed
    "contrast_min": 14.0,            # StdDev grayscale below this = low contrast
    "max_dimension": 4096,           # Max input dimension before downscale
    "downscale_target": 2048,        # Target dimension after downscale
    "blur_acceptable": 80.0,         # Blur score above this = "Good" quality
    "brightness_acceptable_min": 55.0,  # Acceptable brightness range low
    "brightness_acceptable_max": 210.0, # Acceptable brightness range high
    "contrast_acceptable": 22.0,     # Contrast above this = "Good"
}

# ============================================================
# Stage 1: Silage / Non-Silage Domain Gate
# ============================================================
STAGE1_CONFIG = {
    "silage_threshold": 0.55,        # P(silage) >= this = classified as silage
    "ambiguity_low": 0.46,           # P(silage) in [low, high] = ambiguous
    "ambiguity_high": 0.54,
    "architecture": "MobileNetV2",   # Actual architecture (NOT V3-Small)
    "input_size": 224,
    "classes": ["not_silage", "silage"],
}

# ============================================================
# Stage 2: Quality Classification & Abstention
# ============================================================
STAGE2_CONFIG = {
    "ambiguity_top_prob": 0.45,      # top_prob < this = unable to assess
    "ambiguity_margin_prob": 0.52,   # top_prob < this AND margin < gap = unable
    "ambiguity_margin_gap": 0.05,    # margin threshold for close predictions
    "low_confidence_pct": 55.0,      # Below this = flagged as low confidence
    "grade_names": ["Good", "Average", "Poor"],
    "mold_proxy_min": 1.0,
    "mold_proxy_max": 5.0,
    "architecture": "MobileNetV2 Dual-Head",
    "input_size": 224,
}

# ============================================================
# Multi-View Aggregation
# ============================================================
MULTIVIEW_CONFIG = {
    "default_views": 6,
    "min_views_for_early_finish": 1,
    "view_names": [
        "Left Side",
        "Center Area",
        "Right Side",
        "Alternate Surface",
        "Upper Exposed Surface",
        "Suspected / Discolored Area"
    ],
    "aggregation_method": "conservative_worst_case",
    "attention_threshold_ratio": 0.5,  # >= 50% average views = overall attention
}

# ============================================================
# Scientific Framing
# ============================================================
SCIENTIFIC_FRAMING = {
    "system_description": "Rapid visual screening and risk-triage tool",
    "system_scope": "Surface visual indicators only; does not replace laboratory testing",
    "confidence_label": "Prediction Score",
    "mold_label": "Visual Spoilage-Risk Indicator",
    "stage1_label": "Silage / Non-Silage Domain Gate",
    "disclaimer": (
        "This tool provides visual surface screening results and should not be "
        "treated as a laboratory test. It does not measure pH, dry matter, "
        "mycotoxins, or nutritional composition. Consult a qualified livestock "
        "specialist for definitive feed quality assessment."
    ),
}
