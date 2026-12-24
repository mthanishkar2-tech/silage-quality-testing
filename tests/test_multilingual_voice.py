"""
Unit and Integration Tests for Multilingual & Voice Subsystem
============================================================
"""

import pytest
import os
import shutil
from modules.translations import TRANSLATIONS, get_translation
from modules.voice_assistant import OfflineSTT, OfflineTTS, OfflineVoiceAssistant
from modules.report_generator import generate_single_scan_html_report, generate_batch_html_report

TEST_DIR = "test_multilingual_reports_dir"

@pytest.fixture(autouse=True)
def clean_test_reports():
    os.makedirs(TEST_DIR, exist_ok=True)
    yield
    if os.path.exists(TEST_DIR):
        shutil.rmtree(TEST_DIR)

def test_translations_dictionary_parity():
    en_keys = set(TRANSLATIONS["English"].keys())
    ta_keys = set(TRANSLATIONS["à®¤à®®à®¿à®´à¯ (Tamil)"].keys())
    hi_keys = set(TRANSLATIONS["à¤¹à¤¿à¤¨à¥à¤¦à¥€ (Hindi)"].keys())
    te_keys = set(TRANSLATIONS["à°¤à±†à°²à±à°—à± (Telugu)"].keys())

    # Parity check
    assert en_keys == ta_keys, f"Tamil missing: {en_keys - ta_keys}"
    assert en_keys == hi_keys, f"Hindi missing: {en_keys - hi_keys}"
    assert en_keys == te_keys, f"Telugu missing: {en_keys - te_keys}"
    assert len(en_keys) == 248, f"Expected exactly 248 keys, found {len(en_keys)}"

def test_get_translation_helper():
    assert "Silage" in get_translation("app_title", "en") or "Scanner" in get_translation("app_title", "en")
    assert "à®¤à®°" in get_translation("app_title", "ta") or "à®šà¯ˆà®²à¯‡à®œà¯" in get_translation("app_title", "ta")
    assert "à¤—à¥à¤£à¤µà¤¤à¥à¤¤à¤¾" in get_translation("app_title", "hi") or "à¤¸à¤¾à¤‡à¤²à¥‡à¤œ" in get_translation("app_title", "hi")
    assert "à°¨à°¾à°£à±à°¯à°¤" in get_translation("app_title", "te") or "à°¸à±ˆà°²à±‡à°œà±" in get_translation("app_title", "te")

    # Fallback to English for unknown key
    assert get_translation("non_existent_key", "ta") == "non_existent_key"

def test_offline_stt_initialization():
    stt = OfflineSTT()
    status = stt.get_status()
    assert "available" in status
    assert "engine" in status

def test_offline_tts_language_support_reporting():
    tts = OfflineTTS()
    en_status = tts.get_status("en")
    assert "available" in en_status
    assert en_status["language"] == "en"

    ta_status = tts.get_status("ta")
    assert "available" in ta_status
    assert ta_status["language"] == "ta"

def test_multilingual_single_scan_report_generation():
    mock_scan = {
        "scan_id": "SIL-MULTI-01",
        "date_str": "17 Sep 2026",
        "feed_type": "Corn / Maize Silage",
        "quality_grade": "Good",
        "confidence_pct": 92.5,
        "mold_proxy_score": 1.1,
        "visual_indicators": {
            "leaf_tissue_pct": 35.0,
            "grain_kernel_pct": 15.0,
            "browning_decay_pct": 3.0,
            "mold_surface_pct": 0.1
        },
        "advisory_summary": "Optimal quality silage.",
        "ai_summary": "Visual surface indicates well-fermented crop."
    }

    for lang in ["en", "ta", "hi", "te"]:
        out_path = os.path.join(TEST_DIR, f"report_{lang}.html")
        html = generate_single_scan_html_report(mock_scan, output_path=out_path, lang_code=lang)
        assert os.path.exists(out_path)
        assert "SIL-MULTI-01" in html
        assert "SCIENTIFIC LIMITATIONS & USAGE NOTICE" in html

def test_multilingual_batch_report_generation():
    mock_batch = {
        "batch_id": "BATCH-MULTI-01",
        "name": "West Trench Bunker",
        "location": "Sector 4",
        "notes": "Fall Harvest",
        "date_str": "17 Sep 2026",
        "scans": [
            {
                "scan_id": "SIL-01",
                "view_label": "Left",
                "quality_grade": "Good",
                "confidence_pct": 90.0,
                "mold_proxy_score": 1.0,
                "visual_indicators": {"leaf_tissue_pct": 30.0, "browning_decay_pct": 4.0}
            },
            {
                "scan_id": "SIL-02",
                "view_label": "Center",
                "quality_grade": "Average",
                "confidence_pct": 75.0,
                "mold_proxy_score": 2.5,
                "visual_indicators": {"leaf_tissue_pct": 18.0, "browning_decay_pct": 15.0}
            }
        ],
        "ai_summary": "Batch shows mostly sound fermentation with localized attention needed at center."
    }

    for lang in ["en", "ta", "hi", "te"]:
        out_path = os.path.join(TEST_DIR, f"batch_{lang}.html")
        html = generate_batch_html_report(mock_batch, output_path=out_path, lang_code=lang)
        assert os.path.exists(out_path)
        assert "BATCH-MULTI-01" in html
        assert "West Trench Bunker" in html

def test_multilingual_dynamic_templates():
    for lang in ["en", "ta", "hi", "te"]:
        mold_str = get_translation("result_mold_summary", lang).format("2.3")
        conf_str = get_translation("result_confidence_summary", lang).format("88.5")
        assert "2.3" in mold_str
        assert "88.5" in conf_str

        # Test quality summaries exist
        assert len(get_translation("result_quality_summary_good", lang)) > 5
        assert len(get_translation("result_quality_summary_avg", lang)) > 5
        assert len(get_translation("result_quality_summary_poor", lang)) > 5
        assert len(get_translation("result_quality_summary_unable", lang)) > 5

def test_offline_voice_assistant_facade():
    assistant = OfflineVoiceAssistant()
    status = assistant.get_system_status("en")
    assert "stt" in status
    assert "tts" in status
    assert "llm" in status

def test_clean_text_for_speech_strips_symbols_and_markdown():
    from modules.voice_assistant import clean_text_for_speech
    raw_text = "ðŸŒ¾ 1. **SCIENTIFIC FRAMING**: (e.g., visual screening) â€¢ Mold proxy is 2.5/5.0 with 15% browning."
    cleaned_en = clean_text_for_speech(raw_text, lang_code="en")
    assert "**" not in cleaned_en
    assert "ðŸŒ¾" not in cleaned_en
    assert "â€¢" not in cleaned_en
    assert "1." not in cleaned_en
    assert "percent" in cleaned_en or "%" not in cleaned_en
    assert "(" not in cleaned_en and ")" not in cleaned_en

    # Tamil symbol and percent handling
    raw_ta = "ðŸŒ¾ 1. **à®¤à®°à®ªà¯ à®ªà®°à®¿à®šà¯‹à®¤à®©à¯ˆ**: à®ªà¯‚à®žà¯à®šà¯ˆ à®•à¯à®±à®¿à®¯à¯€à®Ÿà¯ 2.5/5.0 à®®à®±à¯à®±à¯à®®à¯ 15% à®…à®´à¯à®•à®²à¯."
    cleaned_ta = clean_text_for_speech(raw_ta, lang_code="ta")
    assert "**" not in cleaned_ta
    assert "ðŸŒ¾" not in cleaned_ta
    assert "à®šà®¤à®µà¯€à®¤à®®à¯" in cleaned_ta
    assert "%" not in cleaned_ta
