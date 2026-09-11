"""
🌾 Silage & Feed Quality Scanner
Clean, practical quality screening tool for farmers.
- Stage 1: Silage vs Not-Silage Gatekeeper (MobileNetV2)
- Stage 2: Good / Average / Poor Quality Assessment (Dual-Head MobileNetV2)
"""

import streamlit as st
from PIL import Image
import numpy as np
import os

# Local Modules
from modules.translations import TRANSLATIONS
from modules.image_validator import check_image_usability
from modules.binary_detector import SilageBinaryDetector
from modules.model_engine import SilageModelEngine
from modules.gradcam_engine import GradCAMEngine
from modules.advisory_engine import get_farmer_advisory
from modules.history_manager import (
    save_scan_record, get_scan_history, 
    clear_all_history_records, compare_two_scans
)

# ==========================================
# 1. PAGE CONFIG & STYLES
# ==========================================
st.set_page_config(
    page_title="Silage & Feed Quality Scanner",
    page_icon="🌾",
    layout="wide",
    initial_sidebar_state="expanded"
)

def load_css(css_path="assets/custom_styles.css"):
    if os.path.exists(css_path):
        with open(css_path, "r", encoding="utf-8") as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

load_css()

# ==========================================
# 2. STATE & MODEL INITIALIZATION
# ==========================================
if "current_scan" not in st.session_state:
    st.session_state.current_scan = None

@st.cache_resource
def load_ai_engines():
    binary_detector = SilageBinaryDetector(model_dir="models")
    model_engine = SilageModelEngine(model_dir="models")
    gradcam_engine = GradCAMEngine(model_engine.pytorch_model)
    return binary_detector, model_engine, gradcam_engine

binary_detector, model_engine, gradcam_engine = load_ai_engines()

# ==========================================
# 3. SIDEBAR NAVIGATION
# ==========================================
st.sidebar.markdown("""
<div style='padding: 0.2rem 0 0.6rem 0;'>
    <h2 style='color: #4ADE80; margin: 0; font-size: 1.4rem;'>🌾 Silage Scanner</h2>
</div>
""", unsafe_allow_html=True)

# Language Selector (English default)
lang_options = ["English", "தமிழ் (Tamil)", "हिन्दी (Hindi)", "తెలుగు (Telugu)"]
selected_lang = st.sidebar.selectbox("Language / மொழி", lang_options, index=0)
t = TRANSLATIONS.get(selected_lang, TRANSLATIONS["English"])
lang_code = t.get("lang_code", "en")

st.sidebar.markdown("---")

# 3 Core Navigation Tabs
nav_items = [
    t.get("nav_scan", "📷 Scan Feed"),
    t.get("nav_history", "📜 Scan History"),
    t.get("nav_field_tests", "🧪 Field Tests Guide")
]

nav_choice = st.sidebar.radio("Navigation", nav_items, label_visibility="collapsed")

st.sidebar.markdown("---")
st.sidebar.caption("Core image analysis runs locally on device.")

# ==========================================
# 4. MAIN PAGES
# ==========================================

# ─── PAGE 1: SCAN FEED ────────────────────────────────
if nav_choice == t.get("nav_scan", "📷 Scan Feed"):
    st.markdown(f"### {t.get('nav_scan', '📷 Scan Feed')}")
    st.caption(t.get("app_subtitle", "Fast local quality screening for livestock silage"))
    st.markdown("---")

    col_in, col_out = st.columns([1, 1], gap="large")

    with col_in:
        input_mode = st.radio(
            t.get("input_mode_label", "Input Mode"),
            [t.get("mode_camera", "📷 Camera"), t.get("mode_upload", "📁 Upload File")],
            horizontal=True
        )

        selected_image = None
        img_source_label = ""

        if input_mode == t.get("mode_camera", "📷 Camera"):
            cam_pic = st.camera_input(t.get("camera_prompt", "Capture feed sample"))
            if cam_pic is not None:
                selected_image = Image.open(cam_pic).convert("RGB")
                img_source_label = "Camera"

        elif input_mode == t.get("mode_upload", "📁 Upload File"):
            up_pic = st.file_uploader(t.get("upload_prompt", "Upload feed sample image"), type=["png", "jpg", "jpeg"])
            if up_pic is not None:
                selected_image = Image.open(up_pic).convert("RGB")
                img_source_label = up_pic.name

        feed_type = st.selectbox(
            t.get("feed_type_label", "Feed Type"), 
            ["Corn / Maize Silage", "Sorghum Silage", "Mixed Cattle Feed", "Green Forage Chop"]
        )

        # Optional Field Checks (Compact Expander)
        expander_title = t.get("field_checks_expander", "⚙️ Field Checks (Optional Adulteration)")
        with st.expander(expander_title, expanded=False):
            fc1, fc2 = st.columns(2)
            with fc1:
                urea_neg_str = t.get("urea_neg", "Negative (Clean)")
                urea_pos_str = t.get("urea_pos", "Positive (Urea Present)")
                urea_val = st.radio(t.get("urea_test_title", "Urea Strip Test"), [urea_neg_str, urea_pos_str], index=0)
                urea_is_pos = (urea_val == urea_pos_str)
            with fc2:
                sand_val = st.slider(t.get("sand_test_title", "Sand / Sediment Depth (mm)"), 0.0, 10.0, 1.0, step=0.1)

        if selected_image is not None:
            st.image(selected_image, caption=f"{t.get('preview_caption', 'Sample Preview')} ({img_source_label})", use_container_width=True)
            analyze_clicked = st.button(t.get("btn_analyze", "🔍 Analyze Quality"), type="primary", use_container_width=True)
        else:
            analyze_clicked = False
            st.info("Take a photo or upload an image to start quality analysis.")

    with col_out:
        if selected_image is not None and analyze_clicked:
            # Step 1: Usability Check (Blur, Darkness, Glare)
            with st.spinner("Checking image quality..."):
                usable, u_issue, u_metrics = check_image_usability(selected_image)

            if not usable:
                st.markdown(f"""
                <div class='alert-card-warning'>
                    <div class='alert-title'>⚠️ {t.get('alert_low_quality_title', 'Image Quality Issue')}</div>
                    <p>{t.get(f'alert_low_quality_{u_issue}', t.get('alert_low_quality_blur', 'Image quality is too low.'))}</p>
                </div>
                """, unsafe_allow_html=True)
                tips = t.get("alert_tips", ["Keep camera steady", "Avoid glare", "Fill the frame"])
                for tip in tips:
                    st.write(f"- {tip}")
                st.stop()

            # Step 2: Silage Detection Gatekeeper (Stage 1 Binary MobileNetV2)
            with st.spinner("Screening sample..."):
                binary_res = binary_detector.predict(selected_image)

            if not binary_res["is_silage"]:
                st.markdown(f"""
                <div class='alert-card-danger'>
                    <div class='alert-title'>❌ {t.get('alert_not_silage_title', 'Non-Silage Image Detected')}</div>
                    <p>{t.get('alert_not_silage_msg', 'The uploaded image does not appear to be silage.')}</p>
                    <p style='margin-top: 6px; font-size: 0.85rem; color: #7f1d1d;'>Confidence: {binary_res['confidence']}% Non-Silage</p>
                </div>
                """, unsafe_allow_html=True)
                st.stop()

            # Step 3: Stage 2 Quality Assessment (Dual-Head Model)
            with st.spinner("Analyzing quality & mold indicators..."):
                pred_res = model_engine.predict(selected_image)
                heatmap_pil, overlay_pil = gradcam_engine.generate_heatmap(selected_image)

            grade = pred_res["quality_grade"]
            conf = pred_res["confidence_pct"]
            mold_score = pred_res["mold_proxy_score"]
            probs = pred_res["probabilities"]
            vis_ind = pred_res["visual_indicators"]

            if grade == "Good":
                banner_class = "banner-good"
                grade_title = t.get("grade_good", "Good Quality")
                grade_sub = t.get("status_good_sub", "Healthy fermentation characteristics.")
                badge_icon = "🟢"
            elif grade == "Average":
                banner_class = "banner-avg"
                grade_title = t.get("grade_avg", "Average Quality")
                grade_sub = t.get("status_avg_sub", "Moderate weathering or partial color change.")
                badge_icon = "🟡"
            else:
                banner_class = "banner-poor"
                grade_title = t.get("grade_poor", "Poor / Spoiled")
                grade_sub = t.get("status_poor_sub", "Visible darkening or surface mold.")
                badge_icon = "🔴"

            # Grade Banner
            st.markdown(f"""
            <div class='result-banner {banner_class}'>
                <div class='banner-title'>{badge_icon} {grade_title}</div>
                <div class='banner-sub'>{grade_sub}</div>
            </div>
            """, unsafe_allow_html=True)

            if pred_res["is_low_confidence"]:
                st.warning(t.get("low_confidence_warning", "Low confidence (< 60%). Verify with another photo."))

            # Metric Cards
            m1, m2 = st.columns(2)
            with m1:
                st.markdown(f"""
                <div class='metric-card'>
                    <span class='metric-card-val'>{conf}%</span>
                    <span class='metric-card-lbl'>{t.get('confidence_label', 'Model Confidence')}</span>
                </div>
                """, unsafe_allow_html=True)
            with m2:
                st.markdown(f"""
                <div class='metric-card'>
                    <span class='metric-card-val'>{mold_score} / 5.0</span>
                    <span class='metric-card-lbl'>{t.get('mold_proxy_label', 'Mold Proxy Score')}</span>
                </div>
                """, unsafe_allow_html=True)

            # Class Probabilities
            st.markdown(f"**{t.get('prob_dist_title', 'Class Probabilities')}**")
            p_col1, p_col2, p_col3 = st.columns(3)
            with p_col1:
                st.write(f"Good: **{probs.get('Good', 0)}%**")
                st.progress(probs.get('Good', 0) / 100.0)
            with p_col2:
                st.write(f"Average: **{probs.get('Average', 0)}%**")
                st.progress(probs.get('Average', 0) / 100.0)
            with p_col3:
                st.write(f"Poor: **{probs.get('Poor', 0)}%**")
                st.progress(probs.get('Poor', 0) / 100.0)

            # Surface Indicators
            st.markdown(f"#### {t.get('visual_indicators_title', 'Surface Indicators')}")
            i1, i2, i3, i4 = st.columns(4)
            with i1:
                st.markdown(f"<div class='metric-card'><span class='metric-card-val'>{vis_ind['leaf_tissue_pct']}%</span><span class='metric-card-lbl'>{t.get('ind_leaf', '🌿 Green Material')}</span></div>", unsafe_allow_html=True)
            with i2:
                st.markdown(f"<div class='metric-card'><span class='metric-card-val'>{vis_ind['grain_kernel_pct']}%</span><span class='metric-card-lbl'>{t.get('ind_grain', '🌽 Grain / Corn')}</span></div>", unsafe_allow_html=True)
            with i3:
                st.markdown(f"<div class='metric-card'><span class='metric-card-val'>{vis_ind['browning_decay_pct']}%</span><span class='metric-card-lbl'>{t.get('ind_browning', '🟤 Browning / Decay')}</span></div>", unsafe_allow_html=True)
            with i4:
                st.markdown(f"<div class='metric-card'><span class='metric-card-val'>{vis_ind['mold_surface_pct']}%</span><span class='metric-card-lbl'>{t.get('ind_mold', '🍄 Mold Surface')}</span></div>", unsafe_allow_html=True)

            # Grad-CAM Explainability
            st.markdown(f"#### {t.get('gradcam_title', 'Model Attention (Grad-CAM)')}")
            gc1, gc2 = st.columns(2)
            with gc1:
                st.image(selected_image, caption=t.get("orig_image_label", "Original Photo"), use_container_width=True)
            with gc2:
                st.image(overlay_pil, caption=t.get("overlay_image_label", "Grad-CAM Heatmap"), use_container_width=True)

            # Simple Actionable Guidelines (Clean & Direct)
            urea_str = "Positive" if ('urea_is_pos' in locals() and urea_is_pos) else "Negative"
            sand_depth = sand_val if 'sand_val' in locals() else 1.0
            adv = get_farmer_advisory(grade, lang_code=lang_code, urea_status=urea_str, sand_mm=sand_depth)

            st.markdown(f"#### 📋 {t.get('guidelines_header', 'Farmer Handling Guidelines')}")
            st.info(f"{adv['feeding']}\n\n{adv['storage']}")
            st.caption(t.get("scientific_disclaimer", "Note: Visual screening tool."))

            # Auto-save scan
            scan_payload = {
                "feed_type": feed_type,
                "quality_grade": grade,
                "confidence_pct": conf,
                "probabilities": probs,
                "mold_proxy_score": mold_score,
                "visual_indicators": vis_ind,
                "adulteration": f"Urea: {urea_str} | Sand: {sand_depth}mm",
                "advisory_summary": adv["summary"],
                "stage1_silage_conf": binary_res["confidence"]
            }
            saved_id = save_scan_record(selected_image, overlay_pil, scan_payload)
            st.session_state.current_scan = scan_payload
            st.session_state.current_scan["scan_id"] = saved_id
            toast_tmpl = t.get("scan_saved_toast", "Saved scan #{}")
            st.toast(toast_tmpl.format(saved_id), icon="✅")


# ─── PAGE 2: SCAN HISTORY & COMPARISON ────────────────
elif nav_choice == t.get("nav_history", "📜 Scan History"):
    st.markdown(f"### {t.get('history_title', 'Scan History')}")
    st.markdown("---")

    col_h1, col_h2, col_h3 = st.columns([2, 2, 1])
    with col_h1:
        f_all = t.get("history_filter_all", "All")
        f_good = t.get("history_filter_good", "Good")
        f_avg = t.get("history_filter_avg", "Average")
        f_poor = t.get("history_filter_poor", "Poor")
        filter_choice = st.selectbox("Filter", [f_all, f_good, f_avg, f_poor])
    with col_h2:
        s_new = t.get("history_sort_newest", "Newest")
        s_old = t.get("history_sort_oldest", "Oldest")
        sort_choice = st.selectbox("Sort", [s_new, s_old])
    with col_h3:
        st.write("")
        st.write("")
        btn_clear_text = t.get("btn_clear_all", "Clear History")
        if st.button(btn_clear_text, type="secondary", use_container_width=True):
            clear_all_history_records()
            st.session_state.current_scan = None
            st.success("History cleared!")
            st.rerun()

    filter_key = None
    if filter_choice == f_good: filter_key = "Good"
    elif filter_choice == f_avg: filter_key = "Average"
    elif filter_choice == f_poor: filter_key = "Poor"

    history_list = get_scan_history(filter_grade=filter_key, sort_order=sort_choice)

    if not history_list:
        st.info(t.get("no_history_msg", "No past scans recorded."))
    else:
        # Comparison Section
        if len(history_list) >= 2:
            with st.expander(f"📊 {t.get('compare_title', 'Scan Comparison')}", expanded=False):
                scan_options = [f"{s['scan_id']} ({s['date_str']} - {s['quality_grade']})" for s in history_list]
                c_sel1, c_sel2 = st.columns(2)
                with c_sel1:
                    sel_a_idx = st.selectbox(t.get("compare_select_a", "Baseline Scan"), range(len(scan_options)), index=1 if len(scan_options)>1 else 0, format_func=lambda i: scan_options[i])
                with c_sel2:
                    sel_b_idx = st.selectbox(t.get("compare_select_b", "Recent Scan"), range(len(scan_options)), index=0, format_func=lambda i: scan_options[i])

                scan_a = history_list[sel_a_idx]
                scan_b = history_list[sel_b_idx]
                comp = compare_two_scans(scan_a, scan_b)

                if comp["trend"] == "IMPROVED":
                    st.success(t.get("compare_trend_improved", "Quality improved."))
                elif comp["trend"] == "DETERIORATED":
                    st.error(t.get("compare_trend_deteriorated", "Quality deteriorated."))
                else:
                    st.warning(t.get("compare_trend_stable", "Quality stable."))

                g_diff = comp.get("grade_diff", "N/A")
                m_diff = comp.get("mold_diff", 0.0)
                l_diff = comp.get("leaf_diff", 0.0)
                st.markdown(f"**Difference Summary:** {g_diff} | Mold Score: {m_diff:+.1f} | Green Surface: {l_diff:+.1f}%")

        # History Cards Table
        for scan in history_list:
            s_id = scan.get("scan_id", "")
            s_grade = scan.get("quality_grade", "Good")
            s_conf = scan.get("confidence_pct", 0)
            s_mold = scan.get("mold_proxy_score", 1.0)
            s_date = scan.get("date_str", "")
            s_type = scan.get("feed_type", "Corn Silage")

            badge_color = "#22c55e" if s_grade == "Good" else "#eab308" if s_grade == "Average" else "#ef4444"

            with st.container():
                st.markdown(f"""
                <div style='background: #ffffff; border: 1px solid #e2e8f0; border-radius: 8px; padding: 0.9rem 1.2rem; margin-bottom: 0.7rem; box-shadow: 0 1px 2px rgba(0,0,0,0.04);'>
                    <div style='display: flex; justify-content: space-between; align-items: center;'>
                        <div>
                            <span style='background: {badge_color}; color: white; padding: 2px 8px; border-radius: 4px; font-weight: 600; font-size: 0.85rem;'>{s_grade}</span>
                            <strong style='margin-left: 8px; font-size: 0.95rem; color: #1e293b;'>{s_type}</strong>
                            <span style='color: #64748b; font-size: 0.85rem; margin-left: 8px;'>#{s_id}</span>
                        </div>
                        <div style='color: #64748b; font-size: 0.85rem;'>{s_date}</div>
                    </div>
                    <div style='margin-top: 6px; font-size: 0.88rem; color: #334155; display: flex; gap: 1.5rem;'>
                        <span>Confidence: <b>{s_conf}%</b></span>
                        <span>Mold Index: <b>{s_mold} / 5.0</b></span>
                    </div>
                </div>
                """, unsafe_allow_html=True)


# ─── PAGE 3: FIELD TESTS GUIDE ────────────────────────
elif nav_choice == t.get("nav_field_tests", "🧪 Field Tests Guide"):
    st.markdown(f"### {t.get('field_title', 'Field Adulteration Tests')}")
    st.markdown("---")

    u_label = t.get("urea_title", "Urea Chemical Strip Test")
    s_label = t.get("sand_title", "Sediment & Sand Test")
    tab_u, tab_s = st.tabs([f"🧪 {u_label}", f"🏖️ {s_label}"])

    with tab_u:
        st.markdown(f"#### {u_label}")
        st.markdown(f"**Principle:** {t.get('urea_principle', 'Detects synthetic urea.')}")
        st.markdown("**Procedure:**")
        u_steps = t.get("urea_steps", ["Mix sample", "Dip strip", "Observe"])
        for step in u_steps:
            st.markdown(f"- {step}")
        st.info(f"**Interpretation:** {t.get('urea_interp', 'Purple indicates positive.')}")

    with tab_s:
        st.markdown(f"#### {s_label}")
        st.markdown(f"**Principle:** {t.get('sand_principle', 'Measures soil contamination.')}")
        st.markdown("**Procedure:**")
        s_steps = t.get("sand_steps", ["Place in cylinder", "Shake", "Measure sediment"])
        for step in s_steps:
            st.markdown(f"- {step}")
        st.info(f"**Interpretation:** {t.get('sand_interp', 'Under 2mm is clean.')}")
