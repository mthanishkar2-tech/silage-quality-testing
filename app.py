"""
ðŸŒ¾ Smart Silage Quality Testing & Multi-View Monitoring System
SIH Round 2 - Farmer-First Camera-Driven UI + Multilingual Conversational AI & Voice Assistant
- 100% Offline Edge Execution
- Camera-First Home Screen with State Machine Workflow
- Guided Sequential Multi-View Batch Scanning (6 views)
- Automatic Quality Check & Farmer-Friendly Error Messages
- Ask Smart Silage: Offline Multilingual Conversational AI & Voice Assistant (EN, TA, HI, TE)
- Preserved: All AI models, Grad-CAM, history, reports, security
"""

import os
import textwrap
import streamlit as st
import streamlit.components.v1 as components
from PIL import Image
import numpy as np

# Local Modules
from modules.translations import TRANSLATIONS, get_translation
from modules.image_validator import check_image_usability, get_detailed_image_quality, validate_silage_relevance
from modules.binary_detector import SilageBinaryDetector
from modules.model_engine import SilageModelEngine
from modules.gradcam_engine import GradCAMEngine
from modules.advisory_engine import get_farmer_advisory
from modules.dashboard import build_visual_risk_dashboard, generate_ai_explanation
from modules.batch_manager import (
    create_batch, get_all_batches, get_batch_by_id,
    add_scan_to_batch, delete_batch, aggregate_multiview_scans
)
from modules.history_manager import (
    save_scan_record, get_scan_history,
    clear_all_history_records, compare_two_scans
)
from modules.report_generator import (
    generate_single_scan_html_report, generate_batch_html_report
)
from modules.ai_assistant import SmartSilageAIAssistant
from modules.voice_assistant import OfflineVoiceAssistant

# ==========================================
# HELPERS
# ==========================================
def render_html(html_str):
    """Safely renders HTML without markdown indentation bugs."""
    cleaned = "\n".join(line.strip() for line in str(html_str).splitlines() if line.strip())
    st.markdown(cleaned, unsafe_allow_html=True)


# ==========================================
# PAGE CONFIG
# ==========================================
st.set_page_config(
    page_title="Smart Silage Scanner",
    page_icon="ðŸŒ¾",
    layout="wide",
    initial_sidebar_state="expanded"
)

def load_css(css_path="assets/custom_styles.css"):
    if os.path.exists(css_path):
        with open(css_path, "r", encoding="utf-8") as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

load_css()

# ==========================================
# STATE MACHINE INITIALIZATION
# ==========================================
defaults = {
    "scan_mode": "home",
    "qs_state": "capture",
    "qs_result": None,
    "qs_image": None,
    "mv_phase": "setup",
    "mv_batch_id": None,
    "mv_batch_name": "",
    "mv_current_view": 1,
    "mv_total_views": 6,
    "mv_results": [],
    "mv_feed_type": "Corn / Maize Silage",
    "current_scan": None,
    "active_batch_id": None,
    "multiview_views": [],
    "ai_chat_history": [],
    "selected_language": "English",
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

t = TRANSLATIONS.get(st.session_state.selected_language, TRANSLATIONS["English"])
lang_code = t.get("lang_code", "en")

# ==========================================
# AI ENGINE & CONVERSATIONAL ASSISTANT (cached)
# ==========================================
@st.cache_resource
def load_ai_engines():
    binary_detector = SilageBinaryDetector(model_dir="models")
    model_engine = SilageModelEngine(model_dir="models")
    gradcam_engine = GradCAMEngine(model_engine.pytorch_model)
    return binary_detector, model_engine, gradcam_engine

@st.cache_resource
def load_ai_assistant_engines():
    assistant = SmartSilageAIAssistant()
    voice_assistant = OfflineVoiceAssistant(ai_assistant=assistant)
    return assistant, voice_assistant

binary_detector, model_engine, gradcam_engine = load_ai_engines()
ai_assistant, voice_assistant = load_ai_assistant_engines()

# ==========================================
# SIDEBAR
# ==========================================
with st.sidebar:
    render_html("""
    <div style='padding:0.2rem 0 0.8rem 0;'>
    <h2 style='color:#4ADE80;margin:0;font-size:1.35rem;'>ðŸŒ¾ Smart Silage</h2>
    </div>
    """)

    lang_options = ["English", "à®¤à®®à®¿à®´à¯ (Tamil)", "à¤¹à¤¿à¤¨à¥à¤¦à¥€ (Hindi)", "à°¤à±†à°²à±à°—à± (Telugu)"]
    current_lang_idx = lang_options.index(st.session_state.selected_language) if st.session_state.selected_language in lang_options else 0
    selected_lang = st.selectbox(t.get("sidebar_language_label", "ðŸŒ Language"), lang_options, index=current_lang_idx, key="sidebar_lang_select")
    if selected_lang != st.session_state.selected_language:
        st.session_state.selected_language = selected_lang
        st.rerun()
    t = TRANSLATIONS.get(selected_lang, TRANSLATIONS["English"])
    lang_code = t.get("lang_code", "en")

    st.markdown("---")

    if st.button(t.get("btn_quick_scan", "ðŸ“· Quick Scan"), use_container_width=True, type="primary"):
        st.session_state.scan_mode = "quick_scan"
        st.session_state.qs_state = "capture"
        st.session_state.qs_result = None
        st.session_state.qs_image = None
        st.rerun()

    if st.button(t.get("btn_multiview_scan", "ðŸ“¸ Multi-View Scan"), use_container_width=True):
        st.session_state.scan_mode = "multi_view"
        st.session_state.mv_phase = "setup"
        st.session_state.mv_results = []
        st.session_state.mv_current_view = 1
        st.session_state.mv_batch_id = None
        st.rerun()

    if st.button("ðŸ’¬ " + t.get("ai_assistant_nav", "Ask Smart Silage"), use_container_width=True):
        st.session_state.scan_mode = "ai_assistant"
        st.rerun()

    st.markdown("---")

    if st.button("ðŸ“Š " + t.get("history_title", "Batches & History"), use_container_width=True):
        st.session_state.scan_mode = "history"
        st.rerun()

    if st.button("ðŸ“„ " + t.get("reports_title", "Reports"), use_container_width=True):
        st.session_state.scan_mode = "reports"
        st.rerun()

    if st.button("ðŸ§ª " + t.get("field_title", "Field Tests Guide"), use_container_width=True):
        st.session_state.scan_mode = "field_guide"
        st.rerun()

    st.markdown("---")
    _offline_label = t.get("offline_badge", "ðŸ”’ Works Offline")
    render_html(f"<div class='offline-badge'>{_offline_label}</div>")


# ==========================================
# SHARED PIPELINE FUNCTION (unchanged)
# ==========================================
def run_full_inference_pipeline(image_pil, feed_type="Corn Silage", view_label="Standard View",
                                 batch_id=None, urea_str="Negative", sand_depth=1.0):
    """Executes Stages 0->1->2->Grad-CAM->Dashboard->Advisory->Save"""
    q_report = get_detailed_image_quality(image_pil)
    if not q_report["is_usable"]:
        return False, "LOW_QUALITY", {"quality_report": q_report}

    # Stage 1: Dual-Domain Validation (MobileNetV2 Binary Gate + Optical Relevance Check)
    binary_res = binary_detector.predict(image_pil)
    rel_status, rel_score, rel_reason, rel_diag = validate_silage_relevance(image_pil)

    if (not binary_res["is_silage"]) or (rel_status == "INVALID"):
        return False, "NOT_SILAGE", {
            "binary_res": binary_res,
            "quality_report": q_report,
            "relevance_report": {"status": rel_status, "score": rel_score, "reason": rel_reason, "diagnostics": rel_diag}
        }

    pred_res = model_engine.predict(image_pil)
    heatmap_pil, overlay_pil = gradcam_engine.generate_heatmap(image_pil)

    grade = pred_res["quality_grade"]
    conf = pred_res["confidence_pct"]
    mold_score = pred_res["mold_proxy_score"]
    probs = pred_res["probabilities"]
    vis_ind = pred_res["visual_indicators"]

    dash_payload = {
        "quality_grade": grade, "confidence_pct": conf,
        "mold_proxy_score": mold_score, "visual_indicators": vis_ind,
        "stage1_silage_conf": binary_res["confidence"],
        "batch_id": batch_id, "view_label": view_label
    }
    dashboard = build_visual_risk_dashboard(dash_payload, q_report)
    explanation = generate_ai_explanation(dash_payload, q_report)
    adv = get_farmer_advisory(grade, lang_code=lang_code, urea_status=urea_str, sand_mm=sand_depth)

    scan_payload = {
        "feed_type": feed_type, "batch_id": batch_id, "view_label": view_label,
        "quality_grade": grade, "confidence_pct": conf, "probabilities": probs,
        "mold_proxy_score": mold_score, "visual_indicators": vis_ind,
        "adulteration": f"Urea: {urea_str} | Sand: {sand_depth}mm",
        "advisory_summary": adv["summary"],
        "stage1_silage_conf": binary_res["confidence"]
    }

    saved_id = save_scan_record(image_pil, overlay_pil, scan_payload)
    scan_payload["scan_id"] = saved_id

    if batch_id:
        add_scan_to_batch(batch_id, scan_payload)

    scan_payload["overlay_pil"] = overlay_pil
    scan_payload["quality_report"] = q_report
    scan_payload["dashboard"] = dashboard
    scan_payload["explanation"] = explanation
    scan_payload["advisory"] = adv

    # Reset conversational memory when new scan completes
    if ai_assistant:
        ai_assistant.reset_conversation()

    return True, None, scan_payload


# ==========================================
# SHARED RESULT DISPLAY
# ==========================================
def render_screening_results_view(res, selected_image):
    dash = res["dashboard"]
    exp = res["explanation"]
    adv = res["advisory"]
    grade = res["quality_grade"]
    conf = res["confidence_pct"]
    mold_score = res["mold_proxy_score"]
    probs = res["probabilities"]
    vis_ind = res["visual_indicators"]
    overlay_pil = res.get("overlay_pil", None)

    if grade == "Good":
        banner_bg = "linear-gradient(135deg,#0A2617 0%,#0E3821 100%)"
        banner_border = "#22C55E"
        grade_icon = "âœ…"
        grade_label_key = "grade_good"
        result_msg_key = "qs_result_good"
        advice_key = "qs_result_good_advice"
    elif grade == "Average":
        banner_bg = "linear-gradient(135deg,#2D1E05 0%,#3D2908 100%)"
        banner_border = "#F59E0B"
        grade_icon = "âš ï¸"
        grade_label_key = "grade_avg"
        result_msg_key = "qs_result_avg"
        advice_key = "qs_result_avg_advice"
    elif grade == "Poor":
        banner_bg = "linear-gradient(135deg,#2D0B0B 0%,#3D1010 100%)"
        banner_border = "#EF4444"
        grade_icon = "âŒ"
        grade_label_key = "grade_poor"
        result_msg_key = "qs_result_poor"
        advice_key = "qs_result_poor_advice"
    else:
        banner_bg = "linear-gradient(135deg,#1A1A2E 0%,#232340 100%)"
        banner_border = "#6B7280"
        grade_icon = "â“"
        grade_label_key = "grade_unable"
        result_msg_key = "qs_unable"
        advice_key = "qs_unable_advice"

    grade_label = t.get(grade_label_key, grade)
    result_msg = t.get(result_msg_key, "")
    advice_msg = t.get(advice_key, "")

    render_html(f"""
    <div style='background:{banner_bg};border:2px solid {banner_border};border-radius:20px;padding:2rem 1.8rem;text-align:center;margin-bottom:1.2rem;box-shadow:0 8px 24px rgba(0,0,0,0.4);'>
    <span style='font-size:3rem;display:block;margin-bottom:0.3rem;'>{grade_icon}</span>
    <span style='font-size:1.8rem;font-weight:900;color:#FFFFFF;display:block;margin-bottom:0.2rem;'>{grade_label}</span>
    <span style='font-size:1rem;color:rgba(255,255,255,0.8);display:block;margin-bottom:0.8rem;'>{result_msg}</span>
    <span style='font-size:0.9rem;color:rgba(255,255,255,0.65);font-style:italic;display:block;'>{advice_msg}</span>
    </div>
    """)

    # Retake / Uncertainty Safety Mechanism (Low-Confidence Visual Result)
    if grade == "UNABLE_TO_ASSESS" or conf < 60.0:
        st.warning(
            "âš ï¸ **" + t.get("low_confidence_warning", "Low-confidence visual result â€” capture another image with better lighting and a closer view of the silage face.") + "**"
        )

    m1, m2, m3 = st.columns(3)
    with m1:
        render_html(f"""
        <div class='metric-card'>
        <span class='metric-card-val'>{conf}%</span>
        <span class='metric-card-lbl'>{t.get("model_score_label","Model Score")} (Screening Confidence)</span>
        </div>""")
    with m2:
        render_html(f"""
        <div class='metric-card'>
        <span class='metric-card-val'>{mold_score} / 5.0</span>
        <span class='metric-card-lbl'>{t.get("visual_spoilage_proxy_label","Visual Spoilage Proxy")} (1-5 Scale)</span>
        </div>""")
    with m3:
        render_html(f"""
        <div class='metric-card'>
        <span class='metric-card-val'>{dash["image_reliability"]}</span>
        <span class='metric-card-lbl'>{t.get("image_reliability_label","Image Reliability")}</span>
        </div>""")

    st.markdown(f"**{t.get('prob_dist_title','Quality Class Probabilities')}**")
    p1, p2, p3 = st.columns(3)
    with p1:
        st.write(f"{t.get('grade_good', 'Good')}: **{probs.get('Good', 0)}%**")
        st.progress(probs.get('Good', 0) / 100.0)
    with p2:
        st.write(f"{t.get('grade_avg', 'Average')}: **{probs.get('Average', 0)}%**")
        st.progress(probs.get('Average', 0) / 100.0)
    with p3:
        st.write(f"{t.get('grade_poor', 'Poor')}: **{probs.get('Poor', 0)}%**")
        st.progress(probs.get('Poor', 0) / 100.0)

    st.markdown(f"#### {t.get('heuristic_indicators_title','Surface Visual Indicators (Optical)')}")
    i1, i2, i3, i4 = st.columns(4)
    _lbl_leaf = t.get('ind_leaf', 'ðŸŒ¿ Green Material')
    _lbl_grain = t.get('ind_grain', 'ðŸŒ½ Grain / Corn')
    _lbl_brown = t.get('ind_browning', 'ðŸŸ¤ Browning / Decay')
    _lbl_mold = t.get('ind_mold', 'ðŸ„ Mold Surface')
    with i1:
        render_html(f"<div class='metric-card'><span class='metric-card-val'>{vis_ind['leaf_tissue_pct']}%</span><span class='metric-card-lbl'>{_lbl_leaf}</span></div>")
    with i2:
        render_html(f"<div class='metric-card'><span class='metric-card-val'>{vis_ind['grain_kernel_pct']}%</span><span class='metric-card-lbl'>{_lbl_grain}</span></div>")
    with i3:
        render_html(f"<div class='metric-card'><span class='metric-card-val'>{vis_ind['browning_decay_pct']}%</span><span class='metric-card-lbl'>{_lbl_brown}</span></div>")
    with i4:
        render_html(f"<div class='metric-card'><span class='metric-card-val'>{vis_ind['mold_surface_pct']}%</span><span class='metric-card-lbl'>{_lbl_mold}</span></div>")

    st.markdown(f"#### {t.get('gradcam_title','Model Attention (Grad-CAM)')}")
    gc1, gc2 = st.columns(2)
    with gc1:
        st.image(selected_image, caption=t.get("orig_image_label","Original Photo"), use_container_width=True)
    with gc2:
        if overlay_pil is not None:
            st.image(overlay_pil, caption=t.get("overlay_image_label","Grad-CAM Heatmap"), use_container_width=True)

    with st.expander(f"ðŸ’¡ {t.get('why_ai_title','Why Did the AI Say This?')}", expanded=True):
        st.markdown(f"### Visual Evidence Breakdown")
        st.markdown(f"- **Predicted Quality:** `{grade}` ({conf}% model screening confidence)")
        st.markdown(f"- **Visual Mold Proxy Index:** `{mold_score} / 5.0` (Optical surface index evaluated against visual annotations, not wet-chemistry mycotoxin assays)")
        st.markdown(f"- **Detected Visible Surface Indicators:**")
        st.markdown(f"  - ðŸŸ¤ Browning / Decay Surface Area: **{vis_ind['browning_decay_pct']}%**")
        st.markdown(f"  - ðŸ„ Visible Mold-like Surface Area: **{vis_ind['mold_surface_pct']}%**")
        st.markdown(f"  - ðŸŒ¿ Green Leaf Tissue Coverage: **{vis_ind['leaf_tissue_pct']}%**")
        st.markdown(f"  - ðŸŒ½ Grain / Kernel Particle Presence: **{vis_ind['grain_kernel_pct']}%**")
        st.markdown(f"- **Key Observations:**")
        for obs in exp.get("observations", []):
            st.markdown(f"  - {obs}")
        st.caption(f"â„¹ï¸ {exp.get('attention_summary', '')}")
        render_html(f"""
        <div class='disclaimer-card'>
        <b>âš ï¸ Important Scientific Disclaimer:</b><br>
        Smart Silage provides rapid non-destructive optical screening of visible silage condition and mold/spoilage indicators. Chemical parameters such as pH, crude protein, moisture, and mycotoxins require appropriate physical measurements or laboratory analysis.
        </div>""")

    st.markdown(f"#### ðŸ“‹ {t.get('guidelines_header','Farmer Handling Guidelines')}")
    feeding_txt = adv.get('feeding', '')
    storage_txt = adv.get('storage', '')
    st.info(str(feeding_txt) + "\n\n" + str(storage_txt))
    st.caption("Note: Non-destructive optical screening tool. Chemical parameters require physical laboratory testing.")

    # Contextual Ask AI Button
    st.markdown("---")
    if st.button("ðŸ’¬ " + t.get("btn_ask_ai_scan", "Ask AI About This Result"), type="primary", use_container_width=True, key="res_ask_ai"):
        st.session_state.current_scan = res
        st.session_state.scan_mode = "ai_assistant"
        st.rerun()


# ==========================================
# HELPER: Retake message from quality report
# ==========================================
def get_farmer_retake_msg(q_report):
    issue = q_report.get("issue_type", "")
    if issue == "blur":
        return t.get("retake_blur_msg", "Image is too blurry. Please hold the phone steady.")
    elif issue == "dark":
        return t.get("retake_dark_msg", "Too dark. Move to a brighter area.")
    elif issue == "overexp":
        return t.get("retake_overexp_msg", "Too bright. Avoid direct sunlight on the sample.")
    elif issue == "small":
        return t.get("retake_small_msg", "Move the camera closer to the silage.")
    return t.get("retake_generic_msg", "Please capture a clearer image of the silage.")


# ==========================================
# STATE MACHINE: PAGE ROUTING
# ==========================================
mode = st.session_state.scan_mode


# ==================================================
# HOME SCREEN
# ==================================================
if mode == "home":
    render_html(f"""
    <div class='home-hero'>
    <div style='font-size:3.5rem;margin-bottom:0.5rem;'>ðŸŒ¾</div>
    <div class='home-hero-title'>Smart Silage</div>
    <div class='home-hero-sub'>{t.get("home_tagline","Check your silage visually")}</div>
    </div>
    """)

    col_qs, col_mv = st.columns(2, gap="large")

    with col_qs:
        render_html(f"""
        <div class='cta-btn-primary'>
        <span class='cta-btn-icon'>ðŸ“·</span>
        <span class='cta-btn-label'>{t.get("btn_quick_scan","Quick Scan")}</span>
        <span class='cta-btn-desc'>{t.get("btn_quick_scan_desc","Scan one image for instant results")}</span>
        </div>
        """)
        if st.button(t.get("btn_quick_scan", "ðŸ“· Quick Scan"), key="home_qs",
                     type="primary", use_container_width=True):
            st.session_state.scan_mode = "quick_scan"
            st.session_state.qs_state = "capture"
            st.session_state.qs_result = None
            st.session_state.qs_image = None
            st.rerun()

    with col_mv:
        render_html(f"""
        <div class='cta-btn-secondary'>
        <span class='cta-btn-icon'>ðŸ“¸</span>
        <span class='cta-btn-label'>{t.get("btn_multiview_scan","Multi-View Scan")}</span>
        <span class='cta-btn-desc'>{t.get("btn_multiview_scan_desc","Capture multiple views for better coverage")}</span>
        </div>
        """)
        if st.button(t.get("btn_multiview_scan", "ðŸ“¸ Multi-View Scan"), key="home_mv",
                     use_container_width=True):
            st.session_state.scan_mode = "multi_view"
            st.session_state.mv_phase = "setup"
            st.session_state.mv_results = []
            st.session_state.mv_current_view = 1
            st.session_state.mv_batch_id = None
            st.rerun()

    st.markdown("")
    h_c1, h_c2, h_c3, h_c4 = st.columns(4)
    with h_c1:
        if st.button("ðŸ’¬ " + t.get("ai_assistant_nav", "Ask Smart Silage"), use_container_width=True):
            st.session_state.scan_mode = "ai_assistant"
            st.rerun()
    with h_c2:
        if st.button("ðŸ“Š " + t.get("history_title","Batches & History"), use_container_width=True):
            st.session_state.scan_mode = "history"
            st.rerun()
    with h_c3:
        if st.button("ðŸ“„ " + t.get("reports_title","Reports"), use_container_width=True):
            st.session_state.scan_mode = "reports"
            st.rerun()
    with h_c4:
        if st.button("ðŸ§ª " + t.get("field_title","Field Tests Guide"), use_container_width=True):
            st.session_state.scan_mode = "field_guide"
            st.rerun()


# ==================================================
# QUICK SCAN WORKFLOW
# ==================================================
elif mode == "quick_scan":
    if st.button(t.get("home_back_btn", "â† Home"), key="qs_back"):
        st.session_state.scan_mode = "home"
        st.session_state.qs_state = "capture"
        st.session_state.qs_result = None
        st.rerun()

    st.markdown(f"### {t.get('btn_quick_scan','ðŸ“· Quick Scan')}")
    st.markdown("---")

    qs_state = st.session_state.qs_state

    if qs_state == "capture":
        col_cam, col_tip = st.columns([2, 1])
        with col_cam:
            raw_feed_types = ["Corn / Maize Silage", "Sorghum Silage", "Mixed Cattle Feed", "Green Forage Chop"]
            localized_feed_types = t.get("feed_types", raw_feed_types)
            sel_feed_idx = st.selectbox(
                t.get("feed_type_label", "Feed Type"),
                range(len(raw_feed_types)),
                format_func=lambda i: localized_feed_types[i] if i < len(localized_feed_types) else raw_feed_types[i]
            )
            feed_type = raw_feed_types[sel_feed_idx]

            input_mode = st.radio(
                t.get("input_mode_label","Input Mode"),
                [t.get("mode_camera","ðŸ“· Camera"), t.get("mode_upload","ðŸ“ Upload File")],
                horizontal=True
            )

            selected_image = None

            if input_mode == t.get("mode_camera","ðŸ“· Camera"):
                cam_pic = st.camera_input(t.get("camera_prompt","Capture feed sample"), key="qs_cam")
                st.caption(t.get("cam_http_hint", "ðŸ’¡ If camera stream is blocked over network/Wi-Fi, switch to 'ðŸ“ Upload File' to use your device camera directly."))
                if cam_pic is not None:
                    selected_image = Image.open(cam_pic).convert("RGB")
            else:
                up_pic = st.file_uploader(t.get("upload_prompt","Upload feed sample image"),
                                          type=["png","jpg","jpeg"], key="qs_upload")
                if up_pic is not None:
                    selected_image = Image.open(up_pic).convert("RGB")

            if selected_image is not None:
                st.image(selected_image, caption=t.get("preview_caption","Sample Preview"),
                         use_container_width=True)

                q_prev = get_detailed_image_quality(selected_image)
                if not q_prev["is_usable"]:
                    retake_msg = get_farmer_retake_msg(q_prev)
                    render_html(f"""
                    <div class='retake-card'>
                    <span class='retake-icon'>ðŸ“¸</span>
                    <div class='retake-title'>âš ï¸ {t.get("alert_low_quality_title","Image Quality Issue")}</div>
                    <div class='retake-msg'>{retake_msg}</div>
                    </div>""")
                else:
                    if st.button(t.get("btn_analyze","ðŸ” Analyze Quality"),
                                 type="primary", use_container_width=True, key="qs_analyze"):
                        with st.spinner(t.get("qs_processing_title","Analyzing image...")):
                            success, err_type, res_data = run_full_inference_pipeline(
                                selected_image, feed_type=feed_type, view_label="Quick Scan"
                            )

                        if not success:
                            if err_type == "LOW_QUALITY":
                                q_rep = res_data["quality_report"]
                                render_html(f"""
                                <div class='retake-card'>
                                <span class='retake-icon'>ðŸ“¸</span>
                                <div class='retake-title'>âš ï¸ {t.get("alert_low_quality_title","Image Quality Issue")}</div>
                                <div class='retake-msg'>{get_farmer_retake_msg(q_rep)}</div>
                                </div>""")
                            elif err_type == "NOT_SILAGE":
                                render_html(f"""
                                <div class='notsilage-card'>
                                <div class='notsilage-title'>ðŸ” {t.get("alert_not_silage_title","Non-Silage Image")}</div>
                                <div class='notsilage-msg'>{t.get("not_silage_farmer_msg","This does not look like silage.")}</div>
                                </div>""")
                        else:
                            st.session_state.qs_result = res_data
                            st.session_state.qs_image = selected_image
                            st.session_state.qs_state = "result"
                            st.session_state.current_scan = res_data
                            st.session_state.ai_chat_history = []
                            if ai_assistant:
                                ai_assistant.reset_conversation()
                            toast_tmpl = t.get("scan_saved_toast","Saved scan #{}")
                            st.toast(toast_tmpl.format(res_data["scan_id"]), icon="âœ…")
                            st.rerun()
            else:
                render_html(f"""
                <div class='camera-guide-box'>
                ðŸ“·<br>
                <b>{t.get("camera_guide_text","Point camera at silage surface")}</b><br>
                <span style='font-size:0.82rem;opacity:0.75;'>{t.get("camera_guide_subtext","Fill the frame with silage")}</span>
                </div>
                """)

        with col_tip:
            tips_items = t.get("tips_list", [
                "â€¢ Hold phone 15-20 cm from silage",
                "â€¢ Fill the frame with silage",
                "â€¢ Use natural or indoor light",
                "â€¢ Avoid direct sunlight or shadows"
            ])
            tips_html = "<br>".join(tips_items)
            render_html(f"""
            <div class='metric-card' style='margin-top:1rem;'>
            <div style='font-size:1.1rem;margin-bottom:0.6rem;font-weight:700;color:#FFFFFF;'>{t.get("tips_title", "ðŸ“‹ Tips")}</div>
            <div style='font-size:0.85rem;color:#D1D5DB;line-height:1.8;'>
            {tips_html}
            </div>
            </div>""")

    elif qs_state == "result":
        res = st.session_state.qs_result
        img = st.session_state.qs_image

        if res is not None and img is not None:
            render_screening_results_view(res, img)

            st.markdown("---")
            btn_c1, btn_c2 = st.columns(2)
            with btn_c1:
                if st.button(t.get("btn_scan_again","ðŸ”„ Scan Again"),
                             type="primary", use_container_width=True, key="qs_scan_again"):
                    st.session_state.qs_state = "capture"
                    st.session_state.qs_result = None
                    st.session_state.qs_image = None
                    st.rerun()
            with btn_c2:
                if st.button(t.get("btn_done","âœ… Done"),
                             use_container_width=True, key="qs_done"):
                    st.session_state.scan_mode = "home"
                    st.session_state.qs_state = "capture"
                    st.session_state.qs_result = None
                    st.session_state.qs_image = None
                    st.rerun()


# ==================================================
# MULTI-VIEW SCAN WORKFLOW
# ==================================================
elif mode == "multi_view":
    if st.button(t.get("home_back_btn", "â† Home"), key="mv_back"):
        st.session_state.scan_mode = "home"
        st.rerun()

    st.markdown(f"### {t.get('btn_multiview_scan','ðŸ“¸ Multi-View Scan')}")
    st.markdown("---")

    mv_phase = st.session_state.mv_phase
    TOTAL_VIEWS = st.session_state.mv_total_views

    # SETUP PHASE
    if mv_phase == "setup":
        st.markdown(f"#### {t.get('mv_setup_title','Name this silage batch')}")
        setup_col, info_col = st.columns([2, 1])

        with setup_col:
            batch_name = st.text_input(
                t.get("batch_name_label","Batch / Pit Name"),
                placeholder=t.get("mv_batch_name_ph","e.g. North Bunker"),
                key="mv_name_input"
            )
            batch_loc = st.text_input(
                t.get("batch_loc_label","Location"),
                placeholder=t.get("mv_location_ph","e.g. Barn A"),
                key="mv_loc_input"
            )
            batch_notes = ""
            with st.expander("ðŸ“ Notes (optional)", expanded=False):
                batch_notes = st.text_area(
                    t.get("batch_notes_label","Notes"),
                    placeholder="e.g. 2nd cutting corn silage, harvested Sep 2026",
                    key="mv_notes_input"
                )

            raw_feed_types_mv = ["Corn / Maize Silage", "Sorghum Silage", "Mixed Cattle Feed", "Green Forage Chop"]
            localized_feed_types_mv = t.get("feed_types", raw_feed_types_mv)
            sel_feed_mv_idx = st.selectbox(
                t.get("feed_type_label", "Feed Type"),
                range(len(raw_feed_types_mv)),
                format_func=lambda i: localized_feed_types_mv[i] if i < len(localized_feed_types_mv) else raw_feed_types_mv[i],
                key="mv_feed_type"
            )
            feed_type_mv = raw_feed_types_mv[sel_feed_mv_idx]

            if st.button(t.get("btn_start_scan","ðŸ“¸ Start Scanning"),
                         type="primary", use_container_width=True, key="mv_start"):
                if not batch_name.strip():
                    st.error("Please enter a batch name to continue.")
                else:
                    new_id = create_batch(batch_name, notes=batch_notes, location=batch_loc)
                    st.session_state.mv_batch_id = new_id
                    st.session_state.mv_batch_name = batch_name.strip()
                    st.session_state.mv_current_view = 1
                    st.session_state.mv_results = []
                    st.session_state.mv_phase = "capturing"
                    st.rerun()

        with info_col:
            render_html(f"""
            <div class='metric-card'>
            <div style='font-size:1rem;font-weight:700;color:#FFFFFF;margin-bottom:0.8rem;'>We will capture {TOTAL_VIEWS} views:</div>
            <div style='font-size:0.85rem;color:#D1D5DB;line-height:2;'>
            1. Left side<br>2. Center<br>3. Right side<br>4. Another area<br>5. Upper surface<br>6. Any suspected spot
            </div>
            <div style='margin-top:0.8rem;font-size:0.78rem;color:#6B7280;'>{t.get("surface_coverage_note","Multiple views improve visible surface coverage.")}</div>
            </div>""")

    # CAPTURING PHASE
    elif mv_phase == "capturing":
        current_view = st.session_state.mv_current_view
        total_views = TOTAL_VIEWS
        batch_name = st.session_state.mv_batch_name
        batch_id = st.session_state.mv_batch_id
        feed_type_mv = st.session_state.mv_feed_type

        view_instructions = t.get("mv_view_instructions", [
            "Capture the left side of the silage.",
            "Capture the center area.",
            "Capture the right side.",
            "Capture another visible surface area.",
            "Capture the upper exposed surface.",
            "Capture any suspected or discolored area."
        ])
        current_instruction = view_instructions[min(current_view - 1, len(view_instructions) - 1)]
        view_of_tmpl = t.get("mv_view_of","View {} of {}")
        view_label_str = f"View {current_view} - {current_instruction.rstrip('.')}"

        render_html(f"""
        <div class='risk-summary-card'>
        <div style='display:flex;justify-content:space-between;align-items:center;margin-bottom:0.8rem;'>
        <span style='font-size:1.2rem;font-weight:800;color:#FFFFFF;'>ðŸ“¸ {view_of_tmpl.format(current_view,total_views)}</span>
        <span style='background:#1D4ED8;color:#FFFFFF;padding:3px 12px;border-radius:9999px;font-size:0.85rem;font-weight:700;'>{batch_name}</span>
        </div>
        <p style='color:#D1D5DB;font-size:0.95rem;margin:0;'>{current_instruction}</p>
        </div>""")

        # Progress dots
        dots_html = "<div class='mv-view-tracker'>"
        for i in range(1, total_views + 1):
            if i < current_view:
                dots_html += "<div class='mv-dot mv-dot-done'>âœ“</div>"
            elif i == current_view:
                dots_html += f"<div class='mv-dot mv-dot-active'>{i}</div>"
            else:
                dots_html += f"<div class='mv-dot mv-dot-pending'>{i}</div>"
        dots_html += "</div>"

        progress_pct = int(((current_view - 1) / total_views) * 100)
        render_html(f"""
        {dots_html}
        <div class='mv-progress-bar-outer'>
        <div class='mv-progress-bar-inner' style='width:{progress_pct}%;'></div>
        </div>""")

        prev_results = st.session_state.mv_results
        if prev_results:
            st.markdown("**Captured so far:**")
            for i, r in enumerate(prev_results):
                grade_i = r.get("quality_grade","?")
                badge = "âœ…" if grade_i == "Good" else "âš ï¸" if grade_i == "Average" else "âŒ" if grade_i == "Poor" else "â“"
                st.caption(f"{badge} View {i+1}: {grade_i}")

        cam_col, tip_col = st.columns([2, 1])
        with cam_col:
            render_html(f"""
            <div class='camera-guide-box'>
            ðŸ“·<br>
            <b>{current_instruction}</b><br>
            <span style='font-size:0.8rem;opacity:0.7;'>{t.get("camera_guide_subtext","Fill the frame with silage")}</span>
            </div>""")

            input_mode_mv = st.radio(
                t.get("input_mode_label","Input Mode"),
                [t.get("mode_camera","ðŸ“· Camera"), t.get("mode_upload","ðŸ“ Upload File")],
                horizontal=True, key=f"mv_input_mode_{current_view}"
            )

            mv_selected_image = None
            if input_mode_mv == t.get("mode_camera","ðŸ“· Camera"):
                mv_cam = st.camera_input(
                    f"{view_of_tmpl.format(current_view,total_views)}",
                    key=f"mv_cam_{current_view}"
                )
                st.caption(t.get("cam_http_hint", "ðŸ’¡ If camera stream is blocked over network/Wi-Fi, switch to 'ðŸ“ Upload File' to use your device camera directly."))
                if mv_cam is not None:
                    mv_selected_image = Image.open(mv_cam).convert("RGB")
            else:
                mv_up = st.file_uploader(
                    t.get("upload_prompt","Upload feed sample image"),
                    type=["png","jpg","jpeg"], key=f"mv_upload_{current_view}"
                )
                if mv_up is not None:
                    mv_selected_image = Image.open(mv_up).convert("RGB")

            if mv_selected_image is not None:
                st.image(mv_selected_image, caption=view_label_str, use_container_width=True)

                q_prev = get_detailed_image_quality(mv_selected_image)
                if not q_prev["is_usable"]:
                    retake_msg = get_farmer_retake_msg(q_prev)
                    render_html(f"""
                    <div class='retake-card'>
                    <span class='retake-icon'>ðŸ“¸</span>
                    <div class='retake-title'>âš ï¸ {t.get("alert_low_quality_title","Image Quality Issue")}</div>
                    <div class='retake-msg'>{retake_msg}</div>
                    </div>""")
                else:
                    btn_label = t.get("btn_next_view","ðŸ“¸ Capture Next View") if current_view < total_views else t.get("btn_finish_batch","âœ… Finish & See Results")
                    if st.button(btn_label, type="primary", use_container_width=True,
                                 key=f"mv_save_{current_view}"):
                        with st.spinner(f"Analyzing View {current_view}..."):
                            ok, err_type, res_data = run_full_inference_pipeline(
                                mv_selected_image, feed_type=feed_type_mv,
                                view_label=view_label_str, batch_id=batch_id
                            )
                        if not ok:
                            if err_type == "NOT_SILAGE":
                                render_html(f"""
                                <div class='notsilage-card'>
                                <div class='notsilage-title'>ðŸ” {t.get("alert_not_silage_title","Non-Silage Image")}</div>
                                <div class='notsilage-msg'>{t.get("not_silage_farmer_msg","This does not look like silage.")}</div>
                                </div>""")
                            else:
                                render_html(f"""
                                <div class='retake-card'>
                                <span class='retake-icon'>ðŸ“¸</span>
                                <div class='retake-title'>âš ï¸ {t.get("alert_low_quality_title","Image Quality Issue")}</div>
                                <div class='retake-msg'>{get_farmer_retake_msg(res_data.get("quality_report",{}))}</div>
                                </div>""")
                        else:
                            mv_results = st.session_state.mv_results
                            mv_results.append(res_data)
                            st.session_state.mv_results = mv_results
                            st.toast(t.get("mv_saved_toast","View {} saved âœ“").format(current_view), icon="âœ…")
                            if current_view < total_views:
                                st.session_state.mv_current_view = current_view + 1
                            else:
                                st.session_state.mv_phase = "complete"
                            st.rerun()

        with tip_col:
            render_html(f"""
            <div class='metric-card' style='margin-top:1rem;'>
            <div style='font-size:1rem;font-weight:700;color:#FFFFFF;margin-bottom:0.5rem;'>{view_of_tmpl.format(current_view,total_views)}</div>
            <div style='font-size:0.82rem;color:#D1D5DB;line-height:1.7;'>{current_instruction}</div>
            </div>""")

        if current_view > 1:
            st.markdown("---")
            if st.button(t.get("btn_finish_batch","âœ… Finish & See Results") + f" ({current_view-1} views done)",
                         key="mv_finish_early"):
                st.session_state.mv_phase = "complete"
                st.rerun()

    # COMPLETE PHASE
    elif mv_phase == "complete":
        mv_results = st.session_state.mv_results
        batch_id = st.session_state.mv_batch_id
        batch_name = st.session_state.mv_batch_name

        scans_for_agg = []
        for r in mv_results:
            scans_for_agg.append({
                "quality_grade": r.get("quality_grade","UNABLE_TO_ASSESS"),
                "mold_proxy_score": r.get("mold_proxy_score",1.0),
                "confidence_pct": r.get("confidence_pct",0),
                "visual_indicators": r.get("visual_indicators",{}),
            })

        agg = aggregate_multiview_scans(scans_for_agg)
        num_views = len(mv_results)
        views_analyzed_str = t.get("mv_views_analyzed","{} views analyzed").format(num_views)

        status_icon = agg.get("status_icon","ðŸŸ¡")
        overall_label = agg.get("overall_status_label","Attention")

        if agg.get("high_concern_count",0) > 0:
            summary_color = "#EF4444"
            summary_bg = "linear-gradient(135deg,#2D0B0B 0%,#3D1010 100%)"
            summary_note = t.get("mv_flagged_note","One or more visible areas require closer inspection.")
        elif agg.get("attention_count",0) > 0:
            summary_color = "#F59E0B"
            summary_bg = "linear-gradient(135deg,#2D1E05 0%,#3D2908 100%)"
            summary_note = t.get("mv_flagged_note","One or more visible areas require closer inspection.")
        else:
            summary_color = "#22C55E"
            summary_bg = "linear-gradient(135deg,#0A2617 0%,#0E3821 100%)"
            summary_note = t.get("mv_no_concern_note","All visible areas look acceptable.")

        render_html(f"""
        <div style='background:{summary_bg};border:2px solid {summary_color};border-radius:20px;padding:2rem 1.8rem;text-align:center;margin-bottom:1.4rem;box-shadow:0 8px 24px rgba(0,0,0,0.4);'>
        <div style='font-size:0.9rem;color:rgba(255,255,255,0.65);margin-bottom:0.4rem;'>{t.get("mv_batch_complete_title","Batch Screening Complete")}</div>
        <div style='font-size:2rem;font-weight:900;color:#FFFFFF;margin-bottom:0.2rem;'>{status_icon} {overall_label}</div>
        <div style='font-size:0.9rem;color:rgba(255,255,255,0.75);margin-bottom:0.6rem;'>{views_analyzed_str}</div>
        <div style='font-size:0.95rem;color:rgba(255,255,255,0.85);'>{summary_note}</div>
        </div>""")

        s1, s2, s3, s4 = st.columns(4)
        with s1:
            render_html(f"<div class='metric-card'><span class='metric-card-val'>{num_views}</span><span class='metric-card-lbl'>Total Views</span></div>")
        with s2:
            render_html(f"<div class='metric-card'><span class='metric-card-val' style='color:#22C55E;'>{agg.get('low_concern_count',0)}</span><span class='metric-card-lbl'>âœ… Good</span></div>")
        with s3:
            render_html(f"<div class='metric-card'><span class='metric-card-val' style='color:#F59E0B;'>{agg.get('attention_count',0)}</span><span class='metric-card-lbl'>âš ï¸ Attention</span></div>")
        with s4:
            render_html(f"<div class='metric-card'><span class='metric-card-val' style='color:#EF4444;'>{agg.get('high_concern_count',0)}</span><span class='metric-card-lbl'>âŒ High Concern</span></div>")

        max_mold = max((r.get("mold_proxy_score",1.0) for r in mv_results), default=1.0)
        render_html(f"""
        <div class='metric-card' style='margin-top:0.6rem;'>
        <span class='metric-card-val'>{max_mold} / 5.0</span>
        <span class='metric-card-lbl'>Highest {t.get("visual_spoilage_proxy_label","Visual Spoilage Proxy")}</span>
        </div>""")

        st.caption(f"â„¹ï¸ {t.get('surface_coverage_note','Multiple views improve visible surface coverage.')}")

        st.markdown("---")
        st.markdown("#### ðŸ” Individual View Results")
        view_instructions = t.get("mv_view_instructions",[
            "Left side","Center","Right side","Another area","Upper surface","Suspected area"
        ])
        for i, r in enumerate(mv_results):
            grade_i = r.get("quality_grade","UNABLE_TO_ASSESS")
            conf_i = r.get("confidence_pct",0)
            mold_i = r.get("mold_proxy_score",1.0)
            instr_i = view_instructions[min(i,len(view_instructions)-1)]

            if grade_i == "Good":
                g_icon = "âœ…"; g_color = "#22C55E"
            elif grade_i == "Average":
                g_icon = "âš ï¸"; g_color = "#F59E0B"
            elif grade_i == "Poor":
                g_icon = "âŒ"; g_color = "#EF4444"
            else:
                g_icon = "â“"; g_color = "#6B7280"

            render_html(f"""
            <div class='view-detail-card'>
            <div class='view-detail-num'>View {i+1}</div>
            <div class='view-detail-status' style='color:{g_color};'>{g_icon} {grade_i}</div>
            <div class='view-detail-score'>{t.get("model_score_label","Score")}: {conf_i}% | {t.get("visual_spoilage_proxy_label","Proxy")}: {mold_i}/5</div>
            </div>""")

            with st.expander(f"View {i+1} Detail - {instr_i}", expanded=False):
                exp_d = r.get("explanation",{})
                if exp_d:
                    st.markdown(f"**Assessment:** {exp_d.get('model_assessment','')}")
                    for obs in exp_d.get("observations",[]):
                        st.markdown(f"- {obs}")
                adv_d = r.get("advisory",{})
                if adv_d:
                    st.info(str(adv_d.get("feeding","")) + "\n\n" + str(adv_d.get("storage","")))
                render_html(f"""
                <div class='disclaimer-card'>
                <b>âš ï¸ Scientific Disclaimer:</b><br>
                {exp_d.get("disclaimer",t.get("scientific_disclaimer","Non-destructive visual screening only."))}
                </div>""")

        st.markdown("---")
        act1, act2, act3 = st.columns(3)
        with act1:
            if st.button(t.get("btn_scan_again","ðŸ”„ Scan Again"),
                         use_container_width=True, key="mv_again"):
                st.session_state.mv_phase = "setup"
                st.session_state.mv_results = []
                st.session_state.mv_current_view = 1
                st.session_state.mv_batch_id = None
                st.rerun()
        with act2:
            if batch_id:
                full_batch = get_batch_by_id(batch_id)
                if full_batch:
                    html_report = generate_batch_html_report(full_batch, lang_code=lang_code)
                    st.download_button(
                        label="ðŸ“¥ Download Report",
                        data=html_report,
                        file_name=f"Silage_Batch_{batch_id}.html",
                        mime="text/html", use_container_width=True,
                        key="mv_dl_report"
                    )
        with act3:
            if st.button(t.get("btn_done","âœ… Done"), type="primary",
                         use_container_width=True, key="mv_done"):
                st.session_state.scan_mode = "home"
                st.rerun()


# ==================================================
# ASK SMART SILAGE â€” OFFLINE MULTILINGUAL CONVERSATIONAL AI & VOICE ASSISTANT
# ==================================================
elif mode == "ai_assistant":
    if st.button(t.get("home_back_btn", "â† Home"), key="ai_back"):
        st.session_state.scan_mode = "home"
        st.rerun()

    title_main = t.get("ai_assistant_title", "Ask Smart Silage")
    subtitle_main = t.get("ai_assistant_subtitle", "Offline Multilingual AI Assistant")

    render_html(f"""
    <div style='background:linear-gradient(135deg,#0F2027 0%,#203A43 50%,#2C5364 100%);padding:1.8rem 2rem;border-radius:16px;margin-bottom:1.2rem;border:1px solid #38BDF8;'>
    <div style='font-size:2rem;font-weight:900;color:#FFFFFF;margin-bottom:0.2rem;'>ðŸ’¬ {title_main}</div>
    <div style='font-size:0.95rem;color:#BAE6FD;'>{subtitle_main} â€¢ 100% Offline Edge Assistant</div>
    </div>
    """)

    # Subsystem Status Bar
    voice_status = voice_assistant.get_system_status(lang_code=lang_code) if voice_assistant else {}
    stt_ok = voice_status.get("stt", {}).get("available", False)
    tts_ok = voice_status.get("tts", {}).get("available", False)
    llm_info = ai_assistant.get_status() if ai_assistant else {}

    s_col1, s_col2, s_col3, s_col4 = st.columns(4)
    with s_col1:
        stt_label = "âœ… Whisper-tiny (Offline)" if stt_ok else "âš ï¸ Text Input Mode"
        render_html(f"<div class='metric-card'><span class='metric-card-val' style='font-size:0.9rem;'>{stt_label}</span><span class='metric-card-lbl'>STT Engine</span></div>")
    with s_col2:
        active_prov = llm_info.get("provider", "DeterministicLocalProvider")
        if active_prov == "LocalLLMProvider":
            llm_label = "ðŸ¤– Local LLM (Ollama)"
        elif active_prov == "TransformersOfflineLLMProvider":
            llm_label = "ðŸ¤– PyTorch Neural LLM"
        elif active_prov == "OptionalCloudLLMProvider":
            llm_label = "â˜ï¸ Gemini 1.5 Flash"
        else:
            llm_label = "âš¡ Edge AI Engine"
        render_html(f"<div class='metric-card'><span class='metric-card-val' style='font-size:0.9rem;color:#38BDF8;'>{llm_label}</span><span class='metric-card-lbl'>AI Assistant Layer</span></div>")
    with s_col3:
        tts_label = "ðŸ”Š Multilingual Voice" if tts_ok else "ðŸ“ Text Only"
        render_html(f"<div class='metric-card'><span class='metric-card-val' style='font-size:0.9rem;'>{tts_label}</span><span class='metric-card-lbl'>Voice Synthesis</span></div>")
    with s_col4:
        render_html(f"<div class='metric-card'><span class='metric-card-val' style='font-size:0.9rem;color:#4ADE80;'>{selected_lang}</span><span class='metric-card-lbl'>Active Language</span></div>")

    # Current Scan Context Banner
    active_scan = st.session_state.get("current_scan")
    c_banner_col1, c_banner_col2 = st.columns([3, 1])
    with c_banner_col1:
        if active_scan:
            s_grade = active_scan.get("quality_grade", "Average")
            s_mold = active_scan.get("mold_proxy_score", 1.0)
            s_conf = active_scan.get("confidence_pct", 0)
            s_vis = active_scan.get("visual_indicators", {})
            st.info(f"ðŸŒ¾ **Active Scan Context:** #{active_scan.get('scan_id','SIL-000')} | Grade: **{s_grade}** ({s_conf}%) | Mold Index: **{s_mold}/5.0** | Green: **{s_vis.get('leaf_tissue_pct',0)}%**")
        else:
            st.info(t.get("no_scan_context_warning", "No scan active. Assistant is in general silage advisory mode. Perform a scan for specific triage explanations."))
    with c_banner_col2:
        if st.button("ðŸ—‘ï¸ " + t.get("btn_reset_chat", "Reset Chat"), use_container_width=True, key="reset_chat_btn"):
            if ai_assistant:
                ai_assistant.reset_conversation()
            st.session_state.ai_chat_history = []
            st.toast("Conversation cleared", icon="ðŸ§¹")
            st.rerun()

    st.markdown("---")

    # Helper for submitting messages directly to the Conversational AI
    def send_ai_message(query_text: str):
        if not query_text or not str(query_text).strip():
            return
        clean_text = str(query_text).strip()
        history = st.session_state.get("ai_chat_history", [])
        history.append({"role": "user", "content": clean_text})

        with st.spinner(t.get("ai_thinking_msg", "Analyzing screening context...")):
            resp = ai_assistant.answer_query(clean_text, context=active_scan, lang_code=lang_code)

            # Generate speech if TTS is available for this language
            audio_path = None
            if voice_assistant and hasattr(voice_assistant, "tts") and voice_assistant.tts:
                audio_text = resp.get("audio_text", resp["text"])
                audio_res = voice_assistant.tts.synthesize_to_file(audio_text, lang_code=lang_code)
                if audio_res.get("success"):
                    audio_path = audio_res.get("audio_path")

            history.append({
                "role": "assistant",
                "content": resp["text"],
                "provenance": resp.get("provenance", {}),
                "provider": resp.get("provider", "Deterministic Rule-Based Local Fallback"),
                "audio_path": audio_path
            })
            st.session_state.ai_chat_history = history

    # Prompt Suggestions (1-Click Instant Submit)
    st.markdown(f"**{t.get('quick_questions_title', 'Suggested Questions')}:**")
    q_c1, q_c2, q_c3, q_c4 = st.columns(4)
    with q_c1:
        if st.button("ðŸ›¡ï¸ " + t.get("is_it_safe_prompt", "Is this silage safe to feed?"), use_container_width=True, key="q1_btn"):
            send_ai_message(t.get("is_it_safe_prompt", "Is this silage safe to feed?"))
            st.rerun()
    with q_c2:
        if st.button("ðŸ” " + t.get("why_grade_prompt", "Why was this quality grade assigned?"), use_container_width=True, key="q2_btn"):
            send_ai_message(t.get("why_grade_prompt", "Why was this quality grade assigned?"))
            st.rerun()
    with q_c3:
        if st.button("ðŸ„ " + t.get("feeding_advice_prompt", "What is the recommended feeding plan?"), use_container_width=True, key="q3_btn"):
            send_ai_message(t.get("feeding_advice_prompt", "What is the recommended feeding plan?"))
            st.rerun()
    with q_c4:
        if st.button("ðŸ„ " + t.get("spoilage_risk_prompt", "What are the spoilage indicators?"), use_container_width=True, key="q4_btn"):
            send_ai_message(t.get("spoilage_risk_prompt", "What are the spoilage indicators?"))
            st.rerun()

    # Conversation History Display
    chat_history = st.session_state.get("ai_chat_history", [])
    if chat_history:
        for idx, msg in enumerate(chat_history):
            role = msg.get("role", "user")
            content = msg.get("content", "")
            prov = msg.get("provenance", {})
            provider = msg.get("provider", "")
            audio_path = msg.get("audio_path", None)

            if role == "user":
                render_html(f"""
                <div style='background:#1E293B;padding:12px 16px;border-radius:12px 12px 0 12px;margin:8px 0 8px 20%;border-left:4px solid #38BDF8;color:#F1F5F9;'>
                <b>ðŸ§‘â€ðŸŒ¾ Farmer:</b><br>{content}
                </div>
                """)
            else:
                prov_badges = ""
                if prov:
                    prov_badges = "<div style='font-size:0.75rem;color:#94A3B8;margin-top:8px;'>Provenance: " + " â€¢ ".join([f"{k}: {v}" for k, v in prov.items() if v]) + f" | Engine: {provider}</div>"
                render_html(f"""
                <div style='background:#064E3B;padding:14px 18px;border-radius:12px 12px 12px 0;margin:8px 20% 8px 0;border-left:4px solid #10B981;color:#ECFDF5;'>
                <b>ðŸŒ¾ Smart Silage Assistant:</b><br>{content}
                {prov_badges}
                </div>
                """)
                if audio_path and os.path.exists(audio_path):
                    st.caption("ðŸ”Š " + t.get("ai_tts_play", "Speak Answer"))
                    st.audio(audio_path, autoplay=(idx == len(chat_history) - 1))
    else:
        render_html(f"""
        <div style='text-align:center;padding:2rem;color:#94A3B8;border:2px dashed #334155;border-radius:12px;margin:1rem 0;'>
        ðŸ’¬ <b>{t.get("empty_chat_prompt", "No questions asked yet. Click a suggested question above, tap the microphone to speak, or type below.")}</b>
        </div>
        """)

    # Input Section: Push-to-Talk Microphone & Text Chat Input
    st.markdown("---")

    # Audio Push-to-Talk Component
    mic_col1, mic_col2 = st.columns([1, 1])
    with mic_col1:
        st.markdown(f"**ðŸŽ™ï¸ {t.get('tap_to_speak_title', 'Push-to-Talk Voice Input')}**")
        mic_idx = st.session_state.get("mic_widget_counter", 0)
        audio_mic = st.audio_input(t.get("tap_to_speak_label", "Tap to Record & Speak"), key=f"live_audio_mic_{mic_idx}")
        if audio_mic is not None:
            import hashlib
            audio_bytes = audio_mic.getvalue()
            audio_hash = hashlib.md5(audio_bytes).hexdigest()
            if st.session_state.get("last_processed_audio_hash") != audio_hash:
                st.session_state["last_processed_audio_hash"] = audio_hash
                with st.spinner(t.get("ai_transcribing_msg", "Transcribing speech offline...")):
                    voice_res = voice_assistant.process_voice_query(
                        audio_mic, context=active_scan, lang_code=lang_code
                    )
                    if voice_res.get("success"):
                        history = st.session_state.get("ai_chat_history", [])
                        history.append({"role": "user", "content": voice_res["query_text"]})
                        history.append({
                            "role": "assistant",
                            "content": voice_res["response_text"],
                            "provenance": voice_res.get("provenance", {}),
                            "provider": voice_res.get("provider", "Deterministic Rule-Based Local Fallback"),
                            "audio_path": voice_res.get("audio_path")
                        })
                        st.session_state.ai_chat_history = history
                        st.session_state["mic_widget_counter"] = mic_idx + 1
                        st.rerun()
                    else:
                        st.warning(voice_res.get("error", "Offline speech recognition is unavailable on this system. Please type your question below."))

    with mic_col2:
        st.markdown(f"**â„¹ï¸ {t.get('voice_status_heading', 'Conversational AI Status')}**")
        tts_info = voice_assistant.tts.get_status(lang_code) if voice_assistant and hasattr(voice_assistant, "tts") else {}
        tts_desc = tts_info.get("engine", "Ready") if tts_info.get("available") else "Text Only (No synthesis for this language)"
        st.caption(f"â€¢ **LLM Engine**: {llm_info.get('provider', 'DeterministicLocalProvider')}\nâ€¢ **STT**: {'Whisper-tiny Ready' if stt_ok else 'Unavailable (Fallback to Text)'}\nâ€¢ **TTS**: {tts_desc}\nâ€¢ **Context**: {'Loaded from Scan #' + active_scan.get('scan_id','') if active_scan else 'General Silage Guidelines'}")

    # Text Chat Input
    chat_prompt = st.chat_input(t.get("input_query_placeholder", "Ask a question about this silage scan or feeding guidelines..."))
    if chat_prompt:
        send_ai_message(chat_prompt)
        st.rerun()


# ==================================================
# HISTORY PAGE
# ==================================================
elif mode == "history":
    if st.button(t.get("home_back_btn", "â† Home"), key="hist_back"):
        st.session_state.scan_mode = "home"
        st.rerun()

    st.markdown(f"### ðŸ“Š {t.get('history_title','Batches & History')}")
    st.markdown("---")

    col_h1, col_h2, col_h3 = st.columns([2,2,1])
    with col_h1:
        f_all = t.get("history_filter_all","All")
        f_good = t.get("history_filter_good","Good")
        f_avg = t.get("history_filter_avg","Average")
        f_poor = t.get("history_filter_poor","Poor")
        f_unable = t.get("history_filter_unable","Unable to Assess")
        filter_choice = st.selectbox("Filter",[f_all,f_good,f_avg,f_poor,f_unable])
    with col_h2:
        s_new = t.get("history_sort_newest","Newest First")
        s_old = t.get("history_sort_oldest","Oldest First")
        sort_choice = st.selectbox("Sort",[s_new,s_old])
    with col_h3:
        st.write("")
        st.write("")
        if st.button(t.get("btn_clear_all","Clear History"), type="secondary", use_container_width=True):
            clear_all_history_records()
            st.session_state.current_scan = None
            st.success("History cleared!")
            st.rerun()

    filter_key = None
    if filter_choice == f_good: filter_key = "Good"
    elif filter_choice == f_avg: filter_key = "Average"
    elif filter_choice == f_poor: filter_key = "Poor"
    elif filter_choice == f_unable: filter_key = "UNABLE_TO_ASSESS"

    history_list = get_scan_history(filter_grade=filter_key, sort_order=sort_choice)

    if not history_list:
        st.info(t.get("no_history_msg","No past scans recorded."))
    else:
        if len(history_list) >= 2:
            with st.expander(f"ðŸ“Š {t.get('compare_title','Scan Comparison')}", expanded=False):
                scan_options = [f"{s['scan_id']} ({s['date_str']} - {s['quality_grade']})" for s in history_list]
                c_sel1, c_sel2 = st.columns(2)
                with c_sel1:
                    sel_a_idx = st.selectbox(t.get("compare_select_a","Baseline Scan"),
                                             range(len(scan_options)),
                                             index=1 if len(scan_options)>1 else 0,
                                             format_func=lambda i: scan_options[i])
                with c_sel2:
                    sel_b_idx = st.selectbox(t.get("compare_select_b","Recent Scan"),
                                             range(len(scan_options)), index=0,
                                             format_func=lambda i: scan_options[i])
                scan_a = history_list[sel_a_idx]
                scan_b = history_list[sel_b_idx]
                comp = compare_two_scans(scan_a, scan_b)
                if comp["trend"] == "IMPROVED":
                    st.success(t.get("compare_trend_improved","Quality improved."))
                elif comp["trend"] == "DETERIORATED":
                    st.error(t.get("compare_trend_deteriorated","Quality deteriorated."))
                else:
                    st.warning(t.get("compare_trend_stable","Quality stable."))
                g_diff = comp.get("grade_diff","N/A")
                m_diff = comp.get("mold_diff",0.0)
                l_diff = comp.get("leaf_diff",0.0)
                st.markdown(f"**{t.get('diff_summary_label', 'Difference Summary')}:** {g_diff} | {t.get('mold_score_label', 'Mold Score')}: {m_diff:+.1f} | {t.get('green_surface_label', 'Green Surface')}: {l_diff:+.1f}%")
                st.caption(f"â„¹ï¸ {comp['disclaimer']}")

        for scan in history_list:
            s_id = scan.get("scan_id","")
            s_grade = scan.get("quality_grade","Good")
            s_conf = scan.get("confidence_pct",0)
            s_mold = scan.get("mold_proxy_score",1.0)
            s_date = scan.get("date_str","")
            s_type = scan.get("feed_type","Corn Silage")
            s_batch = scan.get("batch_id","")
            s_view = scan.get("view_label","Standard View")
            badge_color = "#22C55E" if s_grade=="Good" else "#EAB308" if s_grade=="Average" else "#EF4444" if s_grade=="Poor" else "#94A3B8"
            batch_tag = f"<span style='color:#60A5FA;font-size:0.82rem;margin-left:6px;'>[{s_batch} - {s_view}]</span>" if s_batch else ""
            render_html(f"""
            <div class='history-card'>
            <div style='display:flex;justify-content:space-between;align-items:center;'>
            <div>
            <span style='background:{badge_color};color:#FFFFFF;padding:2px 8px;border-radius:4px;font-weight:600;font-size:0.85rem;'>{s_grade}</span>
            <strong style='margin-left:8px;font-size:0.95rem;color:#FFFFFF;'>{s_type}</strong>
            <span style='color:#9CA3AF;font-size:0.85rem;margin-left:8px;'>#{s_id}</span>
            {batch_tag}
            </div>
            <div style='color:#9CA3AF;font-size:0.85rem;'>{s_date}</div>
            </div>
            <div style='margin-top:8px;font-size:0.88rem;color:#D1D5DB;display:flex;gap:1.5rem;'>
            <span>{t.get("model_score_label","Score")}: <b style='color:#FFFFFF;'>{s_conf}%</b></span>
            <span>{t.get("visual_spoilage_proxy_label","Mold Proxy")}: <b style='color:#FFFFFF;'>{s_mold} / 5.0</b></span>
            </div>
            </div>""")


# ==================================================
# REPORTS PAGE
# ==================================================
elif mode == "reports":
    if st.button(t.get("home_back_btn", "â† Home"), key="rep_back"):
        st.session_state.scan_mode = "home"
        st.rerun()

    st.markdown(f"### ðŸ“„ {t.get('reports_title','Offline Visual Screening Reports')}")
    st.caption("Generate, view, and print self-contained offline reports.")
    st.markdown("---")

    rep_mode = st.radio("Report Type",[
        t.get("report_type_scan","Single Scan Report"),
        t.get("report_type_batch","Multi-View Batch Report")
    ], horizontal=True)

    if rep_mode == t.get("report_type_scan","Single Scan Report"):
        history_list = get_scan_history()
        if not history_list:
            st.info(t.get("no_scans_available", "No scans available. Please perform a scan first."))
        else:
            scan_options = [f"{s['scan_id']} - {s['quality_grade']} ({s['date_str']})" for s in history_list]
            sel_scan_idx = st.selectbox(t.get("select_scan_label", "Select Scan"), range(len(scan_options)),
                                        format_func=lambda i: scan_options[i])
            selected_scan_record = history_list[sel_scan_idx]
            html_report = generate_single_scan_html_report(selected_scan_record, lang_code=lang_code)
            st.download_button(
                label=t.get("btn_download_html_report", "ðŸ“¥ Download HTML Report (Print to PDF)"),
                data=html_report,
                file_name=f"Smart_Silage_Report_{selected_scan_record['scan_id']}.html",
                mime="text/html", type="primary"
            )
            st.markdown(f"#### {t.get('live_report_preview_title', 'Live Report Preview:')}")
            components.html(html_report, height=750, scrolling=True)
    else:
        batches = get_all_batches()
        if not batches:
            st.info(t.get("no_batches_available", "No batches available. Create a batch in Multi-View Scanning first."))
        else:
            batch_options = [f"{b['name']} ({b['batch_id']}) - {b['scan_count']} views" for b in batches]
            sel_b_idx = st.selectbox(t.get("select_batch_label", "Select Batch"), range(len(batch_options)),
                                     format_func=lambda i: batch_options[i])
            selected_batch_record = get_batch_by_id(batches[sel_b_idx]["batch_id"])
            html_batch_report = generate_batch_html_report(selected_batch_record, lang_code=lang_code)
            st.download_button(
                label=t.get("btn_download_batch_html_report", "ðŸ“¥ Download Batch HTML Report"),
                data=html_batch_report,
                file_name=f"Smart_Silage_Batch_{selected_batch_record['batch_id']}.html",
                mime="text/html", type="primary"
            )
            st.markdown(f"#### {t.get('live_batch_report_preview_title', 'Live Batch Report Preview:')}")
            components.html(html_batch_report, height=750, scrolling=True)


# ==================================================
# FIELD TESTS GUIDE
# ==================================================
elif mode == "field_guide":
    if st.button(t.get("home_back_btn", "â† Home"), key="fg_back"):
        st.session_state.scan_mode = "home"
        st.rerun()

    st.markdown(f"### ðŸ§ª {t.get('field_title','Field Adulteration Tests')}")
    st.markdown("---")

    u_label = t.get("urea_title","Urea Chemical Strip Test")
    s_label = t.get("sand_title","Sediment & Sand Test")
    tab_u, tab_s = st.tabs([f"ðŸ§ª {u_label}", f"ðŸ–ï¸ {s_label}"])

    with tab_u:
        st.markdown(f"#### {u_label}")
        st.markdown(f"**{t.get('field_guide_principle_title', 'Principle:')}** {t.get('urea_principle','Detects synthetic urea.')}")
        st.markdown(f"**{t.get('field_guide_procedure_title', 'Procedure:')}**")
        for step in t.get("urea_steps",["Mix sample","Dip strip","Observe"]):
            st.markdown(f"- {step}")
        st.info(f"**{t.get('field_guide_interpretation_title', 'Interpretation:')}** {t.get('urea_interp','Purple indicates positive.')}")

    with tab_s:
        st.markdown(f"#### {s_label}")
        st.markdown(f"**{t.get('field_guide_principle_title', 'Principle:')}** {t.get('sand_principle','Measures soil contamination.')}")
        st.markdown(f"**{t.get('field_guide_procedure_title', 'Procedure:')}**")
        for step in t.get("sand_steps",["Place in cylinder","Shake","Measure sediment"]):
            st.markdown(f"- {step}")
        st.info(f"**{t.get('field_guide_interpretation_title', 'Interpretation:')}** {t.get('sand_interp','Under 2mm is clean.')}")
