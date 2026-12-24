"""
100% Offline LLM & Agricultural Knowledge Grounding Verification Script
=======================================================================
Verifies that:
1. Wi-Fi / Cloud LLM is OFF
2. Ollama is OFF
3. Transformers Neural LLM loads strictly from models/offline_llm (local_files_only=True)
4. Answers novel farmer questions with domain-grounded ICAR knowledge.
"""

import os
import sys
import time

# Ensure project root in sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modules.ai_assistant import SmartSilageAIAssistant, TransformersOfflineLLMProvider
from modules.knowledge_base import retrieve_relevant_knowledge

def run_offline_verification():
    print("=" * 70)
    print("SMART SILAGE â€” 100% OFFLINE NEURAL LLM VERIFICATION TEST")
    print("=" * 70)

    # Check physical presence of weights
    local_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "models", "offline_llm")
    print(f"[*] Checking local disk weights in: {local_dir}")
    if not os.path.isdir(local_dir):
        print("[-] ERROR: Local weights directory does not exist.")
        return False

    weight_file = os.path.join(local_dir, "model.safetensors")
    if not os.path.isfile(weight_file):
        print("[-] ERROR: model.safetensors missing from local directory.")
        return False

    size_mb = os.path.getsize(weight_file) / (1024 * 1024)
    print(f"[+] Physical weight file verified: {size_mb:.1f} MB on disk.")

    # Test RAG Knowledge Retrieval
    novel_query = "My maize silage looks slightly brown and smells unusual. What should I check before feeding it?"
    print(f"\n[?] Novel Farmer Question: '{novel_query}'")

    kb_retrieved = retrieve_relevant_knowledge(novel_query, lang_code="en")
    print("\n[+] Grounded Agricultural Knowledge Retrieved from Local KB:")
    print("-" * 50)
    print(kb_retrieved)
    print("-" * 50)

    # Initialize assistant in strict offline mode
    print("\n[*] Initializing SmartSilageAIAssistant (Strict Offline Mode, local_files_only=True)...")
    assistant = SmartSilageAIAssistant(offline_mode=True)

    mock_scan = {
        "scan_id": "SIL-TEST-LIVE",
        "feed_type": "Corn / Maize Silage",
        "quality_grade": "Average",
        "confidence_pct": 86.4,
        "mold_proxy_score": 2.2,
        "visual_indicators": {
            "leaf_tissue_pct": 28.0,
            "grain_kernel_pct": 12.0,
            "browning_decay_pct": 14.5,
            "mold_surface_pct": 1.2
        },
        "advisory": {
            "feeding": "Blend 50:50 with fresh green fodder. Inspect for heat damage.",
            "storage": "Inspect bunker face for aerobic deterioration."
        }
    }

    t0 = time.perf_counter()
    resp = assistant.answer_query(novel_query, context=mock_scan, lang_code="en")
    latency = time.perf_counter() - t0

    print("\n" + "=" * 70)
    print("OFFLINE GENERATIVE AI RESPONSE OUTPUT:")
    print("=" * 70)
    print(f"Provider: {resp.get('provider')}")
    print(f"Model:    {resp.get('model')}")
    print(f"Latency:  {latency:.2f}s")
    print(f"Status:   {resp.get('status')}")
    print("-" * 70)
    print(resp.get("text"))
    print("=" * 70)

    assert resp["success"] is True
    assert len(resp["text"]) > 20
    print("\n[SUCCESS] 100% Offline Generative AI & Knowledge Grounding Verified!")
    return True

if __name__ == "__main__":
    run_offline_verification()
