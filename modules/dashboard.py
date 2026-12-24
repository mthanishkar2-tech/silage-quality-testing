"""
Visual Risk Dashboard & Explainability Engine
Structures screening summaries into clean risk categories:
- Separates Model Outputs from Heuristic Visual Proxies
- Generates "Why Did the AI Say This?" observational explanations
- Enforces mandatory Grad-CAM explainability disclaimers
"""

def determine_risk_level(quality_grade, mold_proxy_score, is_usable=True):
    """
    Categorizes the overall visual risk status into 4 distinct tiers:
    - LOW_CONCERN (ðŸŸ¢ Good quality, low mold)
    - ATTENTION_REQUIRED (ðŸŸ¡ Average quality or moderate mold)
    - HIGH_CONCERN (ðŸ”´ Poor quality or high mold >= 3.5)
    - UNABLE_TO_ASSESS (âš ï¸ Ambiguous or low-quality image)
    """
    if not is_usable or quality_grade == "UNABLE_TO_ASSESS":
        return {
            "level": "UNABLE_TO_ASSESS",
            "icon": "âš ï¸",
            "color": "#94a3b8",
            "title": "Unable to Assess Reliably",
            "summary": "Visual features are ambiguous or image quality is insufficient for a reliable assessment."
        }

    mold_val = float(mold_proxy_score)
    if quality_grade == "Good" and mold_val < 2.5:
        return {
            "level": "LOW_CONCERN",
            "icon": "ðŸŸ¢",
            "color": "#22c55e",
            "title": "Low Visual Concern",
            "summary": "Sample displays favorable green/yellow coloration with minimal surface spoilage indicators."
        }
    elif quality_grade == "Poor" or mold_val >= 3.5:
        return {
            "level": "HIGH_CONCERN",
            "icon": "ðŸ”´",
            "color": "#ef4444",
            "title": "High Visual Concern",
            "summary": "Sample shows significant surface darkening, discoloration, or elevated mold proxy indicators."
        }
    else:
        return {
            "level": "ATTENTION_REQUIRED",
            "icon": "ðŸŸ¡",
            "color": "#eab308",
            "title": "Attention Required",
            "summary": "Sample displays moderate weathering, browning, or intermediate surface spoilage proxies."
        }


def build_visual_risk_dashboard(scan_result, quality_report=None):
    """
    Constructs a complete structured Visual Risk Dashboard payload.
    """
    is_usable = quality_report.get("is_usable", True) if quality_report else True
    grade = scan_result.get("quality_grade", "Average")
    mold_score = float(scan_result.get("mold_proxy_score", 1.0))
    conf = float(scan_result.get("confidence_pct", 0.0))

    risk_info = determine_risk_level(grade, mold_score, is_usable)
    vis_ind = scan_result.get("visual_indicators", {})

    leaf_pct = float(vis_ind.get("leaf_tissue_pct", 0.0))
    grain_pct = float(vis_ind.get("grain_kernel_pct", 0.0))
    decay_pct = float(vis_ind.get("browning_decay_pct", 0.0))
    mold_pct = float(vis_ind.get("mold_surface_pct", 0.0))

    # Texture & Wetness qualitative classifications
    if decay_pct > 30.0 or mold_pct > 10.0:
        texture_status = "Irregular / Disturbed Surface"
    elif leaf_pct > 25.0:
        texture_status = "Uniform Fibrous Leaf Structure"
    else:
        texture_status = "Moderate Granular Texture"

    wetness_status = "Elevated Surface Specular Reflection" if mold_pct > 15.0 else "Normal Surface Reflection"

    image_reliability = quality_report.get("overall_status", "Good") if quality_report else "Good"

    return {
        "risk_level": risk_info["level"],
        "risk_icon": risk_info["icon"],
        "risk_color": risk_info["color"],
        "risk_title": risk_info["title"],
        "risk_summary": risk_info["summary"],
        "model_outputs": {
            "quality_tier": grade,
            "confidence_pct": conf,
            "mold_proxy_score": mold_score,
            "stage1_silage_conf": scan_result.get("stage1_silage_conf", 99.0)
        },
        "heuristic_indicators": {
            "green_surface_pct": leaf_pct,
            "grain_kernel_pct": grain_pct,
            "browning_decay_pct": decay_pct,
            "mold_surface_pct": mold_pct,
            "surface_texture_status": texture_status,
            "surface_wetness_status": wetness_status
        },
        "image_reliability": image_reliability
    }


def generate_ai_explanation(scan_result, quality_report=None):
    """
    Generates structured observational reasoning for the 'Why Did the AI Say This?' panel.
    """
    grade = scan_result.get("quality_grade", "Average")
    mold_score = float(scan_result.get("mold_proxy_score", 1.0))
    vis_ind = scan_result.get("visual_indicators", {})

    leaf_pct = float(vis_ind.get("leaf_tissue_pct", 0.0))
    grain_pct = float(vis_ind.get("grain_kernel_pct", 0.0))
    decay_pct = float(vis_ind.get("browning_decay_pct", 0.0))
    mold_pct = float(vis_ind.get("mold_surface_pct", 0.0))

    observations = []

    if grade == "UNABLE_TO_ASSESS":
        observations.append("Model classification probabilities were diffuse, indicating high prediction uncertainty.")
        observations.append("Sample visual traits do not clearly align with single-class developmental patterns.")
    else:
        if leaf_pct >= 20.0:
            observations.append(f"Significant green forage surface fraction observed ({leaf_pct}%).")
        elif leaf_pct < 8.0:
            observations.append(f"Low green surface fraction ({leaf_pct}%), indicating extended fermentation or weathering.")

        if grain_pct >= 10.0:
            observations.append(f"Visible grain / kernel particles detected ({grain_pct}% surface coverage).")

        if decay_pct >= 20.0:
            observations.append(f"Elevated dark browning / decay discoloration detected ({decay_pct}% surface area).")
        else:
            observations.append(f"Minimal browning discoloration detected ({decay_pct}% surface area).")

        if mold_pct >= 5.0 or mold_score >= 3.0:
            observations.append(f"Elevated surface mold proxy index ({mold_score}/5.0) with {mold_pct}% pale sporulation regions.")
        else:
            observations.append(f"Low mold proxy score ({mold_score}/5.0) with clean surface appearance.")

    attention_summary = (
        "The Grad-CAM heatmap computes gradient activations on the final convolutional feature layer, "
        "highlighting the specific spatial image patches that most strongly influenced the neural network prediction."
    )

    disclaimer = (
        "IMPORTANT: Grad-CAM indicates model visual attention. It does NOT prove that the highlighted "
        "region is the biological cause of spoilage or replace certified wet-chemistry laboratory analysis."
    )

    return {
        "model_assessment": f"{grade} Visual Quality (Mold Proxy: {mold_score}/5.0)",
        "observations": observations,
        "attention_summary": attention_summary,
        "disclaimer": disclaimer
    }
