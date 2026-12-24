"""
Offline LLM Downloader & Local Weight Cache Validator
======================================================
Downloads and stores instruction-tuned LLM weights locally into models/offline_llm/
so that inference can be executed 100% offline without any network access.
"""

import os
import sys
import time
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

DEFAULT_MODEL_ID = "Qwen/Qwen2.5-0.5B-Instruct"
LOCAL_MODEL_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "models", "offline_llm")

def download_and_cache_model(model_id: str = DEFAULT_MODEL_ID, target_dir: str = LOCAL_MODEL_DIR):
    os.makedirs(target_dir, exist_ok=True)
    print(f"[*] Target local directory: {target_dir}")
    print(f"[*] Downloading model weights & tokenizer for '{model_id}'...")

    t0 = time.perf_counter()

    # 1. Download & Save Tokenizer
    tokenizer = AutoTokenizer.from_pretrained(model_id)
    tokenizer.save_pretrained(target_dir)
    print("[+] Tokenizer saved successfully.")

    # 2. Download & Save Model in Float32 / Float16 for fast CPU execution
    model = AutoModelForCausalLM.from_pretrained(
        model_id,
        torch_dtype=torch.float32,
        low_cpu_mem_usage=True
    )
    model.save_pretrained(target_dir)
    print("[+] Model weights saved successfully.")

    elapsed = time.perf_counter() - t0
    print(f"[+] Download and local storage completed in {elapsed:.1f}s.")

    # 3. Offline Verification Test (local_files_only=True)
    print("[*] Running 100% OFFLINE verification test (local_files_only=True)...")
    offline_tok = AutoTokenizer.from_pretrained(target_dir, local_files_only=True)
    offline_mod = AutoModelForCausalLM.from_pretrained(target_dir, local_files_only=True, torch_dtype=torch.float32)
    print("[âœ“] SUCCESS: Model loaded strictly from local disk without internet!")
    return True

if __name__ == "__main__":
    download_and_cache_model()
