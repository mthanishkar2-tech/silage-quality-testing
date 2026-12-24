"""
Unit Tests for Multi-Language Farmer Advisory Engine.
"""

import pytest
from modules.advisory_engine import get_farmer_advisory, ADVISORY_DATA

LANGUAGES = ["en", "ta", "hi", "te"]
GRADES = ["Good", "Average", "Poor", "UNABLE_TO_ASSESS"]

def test_advisory_all_languages_and_grades():
    for lang in LANGUAGES:
        for grade in GRADES:
            adv = get_farmer_advisory(quality_grade=grade, lang_code=lang)
            assert isinstance(adv, dict)
            assert "summary" in adv and len(adv["summary"]) > 0
            assert "feeding" in adv and len(adv["feeding"]) > 0
            assert "storage" in adv and len(adv["storage"]) > 0
            assert "health" in adv and len(adv["health"]) > 0
            assert "adulteration" in adv

def test_urea_positive_advisory_warning():
    for lang in LANGUAGES:
        adv = get_farmer_advisory(quality_grade="Good", lang_code=lang, urea_status="Positive")
        assert "ðŸš¨" in adv["adulteration"]

def test_excessive_sand_warning():
    for lang in LANGUAGES:
        adv = get_farmer_advisory(quality_grade="Good", lang_code=lang, sand_mm=5.5)
        assert "âš ï¸" in adv["adulteration"]

def test_fallback_for_unknown_lang():
    adv = get_farmer_advisory(quality_grade="Good", lang_code="unknown_lang")
    assert "summary" in adv
    assert len(adv["summary"]) > 0
