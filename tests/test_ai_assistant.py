"""
Unit and Integration Tests for Conversational AI Assistant Layer
===============================================================
"""

import os
os.environ["OFFLINE_LLM_ENABLED"] = "false"
import pytest
from modules.ai_assistant import (
    SmartSilageAIAssistant,
    DeterministicLocalProvider,
    LocalLLMProvider,
    GUARDRAIL_PROHIBITED_TERMS
)

@pytest.fixture
def mock_scan_context():
    return {
        "scan_id": "SIL-TEST-001",
        "feed_type": "Corn / Maize Silage",
        "quality_grade": "Good",
        "confidence_pct": 91.5,
        "mold_proxy_score": 1.2,
        "visual_indicators": {
            "leaf_tissue_pct": 34.0,
            "grain_kernel_pct": 16.0,
            "browning_decay_pct": 3.5,
            "mold_surface_pct": 0.2
        },
        "advisory": {
            "feeding": "Safe for high-producing dairy cows. Normal ration.",
            "storage": "Keep bunker sealed and face cleanly packed."
        },
        "advisory_summary": "High optical quality; minimal visual spoilage detected.",
        "stage1_silage_conf": 0.99
    }

@pytest.fixture
def mock_poor_scan_context():
    return {
        "scan_id": "SIL-POOR-002",
        "feed_type": "Corn / Maize Silage",
        "quality_grade": "Poor",
        "confidence_pct": 88.0,
        "mold_proxy_score": 4.2,
        "visual_indicators": {
            "leaf_tissue_pct": 8.0,
            "grain_kernel_pct": 5.0,
            "browning_decay_pct": 42.0,
            "mold_surface_pct": 18.5
        },
        "advisory": {
            "feeding": "DO NOT feed to pregnant or lactating animals. Discard top layer.",
            "storage": "Inspect for aerobic deterioration and seal breaches."
        },
        "advisory_summary": "High visual spoilage detected; avoid feeding.",
        "stage1_silage_conf": 0.96
    }

def test_deterministic_provider_all_languages(mock_scan_context):
    provider = DeterministicLocalProvider()

    for lang in ["en", "ta", "hi", "te"]:
        res_safe = provider.generate("Is this silage safe to feed?", mock_scan_context, lang_code=lang)
        assert res_safe["success"] is True
        assert len(res_safe["text"]) > 20
        assert res_safe["provider"] == "DeterministicLocalProvider"
        assert "Stage2_MobileNetV2" in res_safe["provenance"]

        res_why = provider.generate("Why did the AI say Good?", mock_scan_context, lang_code=lang)
        assert res_why["success"] is True
        assert "Good" in res_why["text"] or lang != "en"

def test_deterministic_provider_poor_silage(mock_poor_scan_context):
    provider = DeterministicLocalProvider()
    res = provider.generate("Can I feed this?", mock_poor_scan_context, lang_code="en")
    assert res["success"] is True
    assert "Poor" in res["text"] or "spoilage" in res["text"].lower() or "not recommended" in res["text"].lower()

def test_deterministic_provider_no_context():
    provider = DeterministicLocalProvider()
    res = provider.generate("What is good silage?", context=None, lang_code="en")
    assert res["success"] is True
    assert "optical" in res["text"].lower() or "screening" in res["text"].lower() or "silage" in res["text"].lower()

def test_context_builder_source_provenance(mock_scan_context):
    assistant = SmartSilageAIAssistant()
    ctx_str = assistant.build_context_prompt(mock_scan_context, lang_code="en")

    assert "Stage2_MobileNetV2" in ctx_str
    assert "OpticalIndicatorEngine" in ctx_str
    assert "RuleBasedAdvisoryEngine" in ctx_str
    assert "Corn / Maize Silage" in ctx_str
    assert "91.5" in ctx_str

def test_guardrails_filter_hallucinations():
    assistant = SmartSilageAIAssistant()

    # Text with hallucinated pH and aflatoxin ppb
    hallucinated_text = "The silage pH is 3.8 and aflatoxin level is 15 ppb, making it 100% completely safe."
    guarded = assistant.validate_and_guard_response(hallucinated_text, lang_code="en")

    # Should replace hallucinated content with safe deterministic fallback
    assert "3.8" not in guarded
    assert "15 ppb" not in guarded
    assert "100% safe" not in guarded

def test_conversation_memory_and_reset(mock_scan_context):
    assistant = SmartSilageAIAssistant()

    # First query
    r1 = assistant.answer_query("Is it safe?", context=mock_scan_context, lang_code="en")
    assert len(assistant.conversation_history) == 2

    # Second query
    r2 = assistant.answer_query("What about storage?", context=mock_scan_context, lang_code="en")
    assert len(assistant.conversation_history) == 4

    # Reset conversation
    assistant.reset_conversation()
    assert len(assistant.conversation_history) == 0

def test_local_llm_provider_offline_fallback():
    llm = LocalLLMProvider(base_url="http://127.0.0.1:59999/v1", timeout=0.1)
    res = llm.generate("Hello", context=None, lang_code="en")
    assert res["success"] is False
    assert "error" in res

def test_all_suggested_questions_direct_submit(mock_scan_context):
    assistant = SmartSilageAIAssistant()
    suggested_prompts = [
        "Is this silage safe to feed?",
        "Why was this quality grade assigned?",
        "What is the recommended feeding plan?",
        "What are the spoilage indicators?"
    ]
    for prompt in suggested_prompts:
        resp = assistant.answer_query(prompt, context=mock_scan_context, lang_code="en")
        assert resp["success"] is True
        assert len(resp["text"]) > 10
        assert "provenance" in resp
        assert "Stage2_MobileNetV2" in resp["provenance"]

def test_multiturn_conversational_retention(mock_scan_context):
    assistant = SmartSilageAIAssistant()
    r1 = assistant.answer_query("Is this silage safe to feed?", context=mock_scan_context, lang_code="en")
    assert r1["success"] is True
    assert len(assistant.conversation_history) == 2

    # Follow-up query
    r2 = assistant.answer_query("What feeding adjustments should I make?", context=mock_scan_context, lang_code="en")
    assert r2["success"] is True
    assert len(assistant.conversation_history) == 4
    assert assistant.conversation_history[0]["role"] == "user"
    assert assistant.conversation_history[1]["role"] == "assistant"
    assert assistant.conversation_history[2]["role"] == "user"
    assert assistant.conversation_history[3]["role"] == "assistant"


def test_user_scanning_option_query_relatable_answer(mock_scan_context):
    provider = DeterministicLocalProvider()
    # Exact user query from screenshot
    query = "no these are validated based on which scanning option"
    resp = provider.generate(query, context=mock_scan_context, lang_code="en")

    assert resp["success"] is True
    assert "Quick Scan" in resp["text"]
    assert "Multi-View" in resp["text"] or "Batch Scan" in resp["text"]
    assert "Stage 0" in resp["text"] or "Stage 1" in resp["text"] or "MobileNetV2" in resp["text"]


def test_scanning_option_all_languages(mock_scan_context):
    provider = DeterministicLocalProvider()
    queries = {
        "en": "which scanning option was used?",
        "ta": "à®Žà®¨à¯à®¤ à®¸à¯à®•à¯‡à®©à¯ à®®à¯à®±à¯ˆ à®ªà®¯à®©à¯à®ªà®Ÿà¯à®¤à¯à®¤à®ªà¯à®ªà®Ÿà¯à®Ÿà®¤à¯?",
        "hi": "à¤•à¥Œà¤¨ à¤¸à¤¾ à¤¸à¥à¤•à¥ˆà¤¨à¤¿à¤‚à¤— à¤µà¤¿à¤•à¤²à¥à¤ª à¤‰à¤ªà¤¯à¥‹à¤— à¤•à¤¿à¤¯à¤¾ à¤—à¤¯à¤¾?",
        "te": "à° à°¸à±à°•à°¾à°¨à°¿à°‚à°—à± à°µà°¿à°§à°¾à°¨à°‚ à°‰à°ªà°¯à±‹à°—à°¿à°‚à°šà°¾à°°à±?"
    }
    for lang, q in queries.items():
        resp = provider.generate(q, context=mock_scan_context, lang_code=lang)
        assert resp["success"] is True
        assert len(resp["text"]) > 30


def test_ai_architecture_query_all_languages(mock_scan_context):
    provider = DeterministicLocalProvider()
    queries = {
        "en": "which ai model is running?",
        "ta": "à®Žà®¨à¯à®¤ ai à®®à®¾à®Ÿà®²à¯ à®‡à®¯à®™à¯à®•à¯à®•à®¿à®±à®¤à¯?",
        "hi": "à¤•à¥Œà¤¨ à¤¸à¤¾ ai à¤®à¥‰à¤¡à¤² à¤•à¤¾à¤® à¤•à¤° à¤°à¤¹à¤¾ à¤¹à¥ˆ?",
        "te": "à° ai model à°ªà°¨à°¿à°šà±‡à°¸à±à°¤à±‹à°‚à°¦à°¿?"
    }
    for lang, q in queries.items():
        resp = provider.generate(q, context=mock_scan_context, lang_code=lang)
        assert resp["success"] is True
        assert "MobileNet" in resp["text"] or "Whisper" in resp["text"] or "Grad-CAM" in resp["text"] or "AI" in resp["text"]


def test_adulteration_field_tests(mock_scan_context):
    provider = DeterministicLocalProvider()
    resp = provider.generate("How to do urea strip test and check sand?", context=mock_scan_context, lang_code="en")
    assert resp["success"] is True
    assert "Urea" in resp["text"]
    assert "Sand" in resp["text"] or "Sediment" in resp["text"]


def test_photo_guidance_query(mock_scan_context):
    provider = DeterministicLocalProvider()
    resp = provider.generate("How to take a clear photo of silage?", context=mock_scan_context, lang_code="en")
    assert resp["success"] is True
    assert "15â€“20 cm" in resp["text"] or "Distance" in resp["text"]
    assert "Lighting" in resp["text"] or "Illumination" in resp["text"]


def test_livestock_ration_query(mock_scan_context, mock_poor_scan_context):
    provider = DeterministicLocalProvider()
    # Good quality ration
    resp_good = provider.generate("How much should I feed my lactating dairy cows?", context=mock_scan_context, lang_code="en")
    assert resp_good["success"] is True
    assert "15â€“20 kg" in resp_good["text"] or "kg" in resp_good["text"]

    # Poor quality ration
    resp_poor = provider.generate("How much should I feed pregnant cattle?", context=mock_poor_scan_context, lang_code="en")
    assert resp_poor["success"] is True
    assert "0 kg" in resp_poor["text"] or "DO NOT FEED" in resp_poor["text"] or "Warning" in resp_poor["text"]


def test_guardrails_filter_crude_protein_and_mycotoxins():
    assistant = SmartSilageAIAssistant()
    hallucinated_cp = "The silage contains exactly 14.5% crude protein and 25 ppm vomitoxin."
    guarded = assistant.validate_and_guard_response(hallucinated_cp, lang_code="en")
    assert "14.5% crude protein" not in guarded
    assert "25 ppm" not in guarded


def test_guardrails_filter_fabricated_browning_percentage(mock_scan_context):
    assistant = SmartSilageAIAssistant()
    # mock_scan_context has browning_decay_pct = 3.5
    fake_browning_text = "The sample displays 45.0% browning decay which means it is heavily rotten."
    guarded = assistant.validate_and_guard_response(fake_browning_text, scan_context=mock_scan_context, lang_code="en")
    assert "45.0%" not in guarded


def test_offline_llm_local_weights_verification():
    from modules.ai_assistant import TransformersOfflineLLMProvider
    provider = TransformersOfflineLLMProvider()
    info = provider.get_provider_info()

    # Assert model weights are physically stored on local drive
    assert info["is_offline"] is True
    assert info["weights_stored_locally"] is True
    local_dir = info["local_path"]
    assert os.path.isdir(local_dir)
    assert os.path.isfile(os.path.join(local_dir, "model.safetensors"))
    assert os.path.isfile(os.path.join(local_dir, "tokenizer.json"))
    assert os.path.isfile(os.path.join(local_dir, "config.json"))


def test_guardrails_filter_system_prompt_leak(mock_scan_context):
    assistant = SmartSilageAIAssistant()
    leaked_text = "Always remember that lab claims should never be used. 3. **SCIENTIFIC FRAMING**: We frame our suggestions. 4. **NO RESULT MODIFICATION**: We do not modify."
    guarded = assistant.validate_and_guard_response(leaked_text, scan_context=mock_scan_context, lang_code="ta")
    assert "**SCIENTIFIC FRAMING**" not in guarded
    assert "**NO RESULT MODIFICATION**" not in guarded
    # Should fall back to Tamil text
    assert "à®šà¯ˆà®²à¯‡à®œà¯" in guarded or "à®¤à®°à®®à¯" in guarded


def test_guardrails_enforce_indic_script(mock_scan_context):
    assistant = SmartSilageAIAssistant()
    # LLM outputs English when Tamil was requested
    english_output = "The silage is good quality and you can feed it to cows."
    guarded = assistant.validate_and_guard_response(english_output, scan_context=mock_scan_context, lang_code="ta")
    # Must be intercepted and converted to Tamil
    assert any('\u0B80' <= c <= '\u0BFF' for c in guarded)
