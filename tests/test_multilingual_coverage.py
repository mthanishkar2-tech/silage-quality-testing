"""
Unit tests for Multilingual Translation Dictionary coverage.
"""
import pytest
from modules.translations import TRANSLATIONS

REQUIRED_LANGUAGES = ["English", "à®¤à®®à®¿à®´à¯ (Tamil)", "à¤¹à¤¿à¤¨à¥à¤¦à¥€ (Hindi)", "à°¤à±†à°²à±à°—à± (Telugu)"]

CRITICAL_KEYS = [
    "nav_scan", "nav_multiview", "nav_history", "nav_reports", "nav_field_tests",
    "quality_breakdown_title", "retake_guidance_title",
    "risk_dashboard_title", "grade_good", "grade_avg", "grade_poor", "grade_unable",
    "why_ai_title", "why_observations_title", "why_attention_title", "why_disclaimer_title",
    "batch_title", "batch_create_title", "btn_create_batch", "btn_add_to_batch",
    "reports_title", "btn_generate_report", "scientific_disclaimer"
]

def test_all_languages_present():
    for lang in REQUIRED_LANGUAGES:
        assert lang in TRANSLATIONS, f"Language {lang} missing from TRANSLATIONS"

def test_critical_keys_present_in_all_languages():
    for lang in REQUIRED_LANGUAGES:
        dict_lang = TRANSLATIONS[lang]
        for key in CRITICAL_KEYS:
            assert key in dict_lang, f"Key '{key}' missing in {lang}"
            assert len(str(dict_lang[key])) > 0, f"Key '{key}' is empty in {lang}"

def test_key_parity_across_languages():
    en_keys = set(TRANSLATIONS["English"].keys())
    for lang in REQUIRED_LANGUAGES[1:]:
        lang_keys = set(TRANSLATIONS[lang].keys())
        missing = en_keys - lang_keys
        assert len(missing) == 0, f"{lang} is missing keys: {missing}"
