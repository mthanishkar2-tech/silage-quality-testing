# Smart AI-Enabled Rapid Feed & Silage Quality Screening System

**SIH 2026 Problem Statement ID:** 26111
**Team:** CropCoders

## Overview

A mobile-responsive, 100% offline edge visual screening system for rapid silage and cattle feed quality assessment. The system uses on-device deep learning, Explainable AI (Grad-CAM), and local RAG-grounded conversational AI (Qwen2.5-0.5B-Instruct) to provide visual risk triage, helping dairy farmers identify potentially spoiled silage before feeding livestock.

> **Important Scientific Boundary:** This tool provides rapid non-destructive optical screening of visible silage condition and mold/spoilage indicators. Chemical parameters such as pH, crude protein, moisture, and mycotoxins require appropriate physical measurements or laboratory analysis. Results should be used to prioritize samples for professional testing.

## System Deployment
- **Current Deployment:** Local edge-deployed web application accessible from mobile browsers over Wi-Fi/hotspot, with a future pathway to ONNX/mobile deployment.
- **Offline Guarantee:** Zero internet or cloud API dependencies. All vision models, local LLM weights, TF-IDF RAG retrieval, and SAPI5 speech synthesis run 100% locally on host hardware.

## Architecture

| Component | Technology | Purpose |
|-----------|-----------|---------|
| Stage 0 | OpenCV-based validators | Image quality gating (blur, brightness, contrast, resolution) |
| Stage 1 | MobileNetV2 (2-class head) | Silage vs. non-silage domain gate |
| Stage 2 | MobileNetV2 (dual-head) | Visual quality grading (Good/Average/Poor) + Mold proxy (1.0-5.0) |
| Explainability | Grad-CAM | Visual attention heatmaps showing model focus regions |
| Optical Indicators | RGB pixel analysis | Leaf tissue, grain, browning, mold surface percentages |
| Conversational AI | Qwen2.5-0.5B-Instruct + TF-IDF RAG | 100% offline local multilingual agricultural advisor (EN, TA, HI, TE) |
| Multi-View Logic | Safety-Floor Aggregation | Conservative worst-case safety-floor aggregation across multiple spatial scans |
| Frontend | Streamlit | Mobile-responsive web interface with camera access |

## Empirical Performance Benchmarks (Standard CPU)

| Pipeline Stage | Mean Latency | Median Latency |
| :--- | :--- | :--- |
| Stage 0 (Image Usability) | 1.77 ms | 1.59 ms |
| Stage 1 (MobileNetV2 Gate) | 29.57 ms | 17.82 ms |
| Stage 2 (Dual-Head CNN) | 28.81 ms | 19.52 ms |
| Grad-CAM XAI Heatmap | 87.85 ms | 84.84 ms |
| **Total Computer Vision Pipeline** | **147.99 ms** | **~125 ms** |
| **Offline Qwen LLM Inference** | **5,712.75 ms** | **~5.7 s** |
| **Offline Spoken TTS (SAPI5)** | **157.89 ms** | **~144 ms** |
| **Full End-to-End Turn (Vision + LLM + TTS)** | **6,018.65 ms** | **~6.0 s** |

*The computer-vision screening pipeline runs at approximately 125 ms median latency on the benchmark CPU, while the fully offline LLM advisory adds approximately 5.7 seconds.*

## Evaluation Results (Stratified Held-Out Test Split)

### Stage 1: Binary Silage Detection
- **Test Set (n=120: 60 silage, 60 not-silage):** 100.0% Accuracy, 100.0% Precision, 100.0% Recall, 100.0% F1.

### Stage 2: Quality Classification & Mold Proxy
- **Test Set (n=60 silage, Stratified 1:1:1):** 61.7% classification accuracy on a held-out, parent-grouped test set of 60 image patches from previously unseen parent photographs. The dataset currently contains only 20 independent parent silage photographs, so broader field validation is still required.
- **Poor Silage Detection:** On the held-out test set, the model correctly identified all 20 Poor samples and produced no false-Poor predictions among the 40 non-Poor samples.
- **Good vs. Average Boundary:** Good (Precision=45.0%, Recall=45.0%, F1=0.4500) and Average (Precision=47.1%, Recall=40.0%, F1=0.4324) exhibit confusion due to subtle, overlapping green/yellow visual chop characteristics.
- **Overall Test Accuracy:** **61.67%** (37/60 raw, **64.91%** excluding 3 ambiguous abstentions).
- **Macro F1 Score:** **0.6275** | **Weighted F1:** **0.6275**.
- **Visual Mold Proxy Index (1.0â€“5.0 Scale):**
  - **Held-out Test MAE:** **0.8000** | **Test RMSE:** **0.9695**
  - *Definition:* Optical surface discoloration and fungal spread severity index evaluated against project-team visual annotations. Not equivalent to laboratory fungal load (CFU/g) or mycotoxin ppb/ppm.

## Multi-View Spatial Aggregation Logic
The batch scanning system uses **conservative worst-case safety-floor aggregation**:
- If $\ge 1$ view is High Concern $\rightarrow$ overall batch is **Poor / High Concern**.
- If $\ge 50\%$ views are Attention Required $\rightarrow$ overall batch is **Average / Attention Required**.
- Otherwise $\rightarrow$ overall batch is **Good**.
- Batch Mold Index is the unweighted arithmetic mean: $\frac{1}{N}\sum M_i$.

*Rationale:* Field safety dictates that one severely spoiled or contaminated visual patch must not be hidden or diluted by clean surface views.

## Dataset

- **800 total images** (400 silage, 400 not-silage)
- Silage: 20 parent photographs, each producing 20 crops
- Not-silage: 6 categories (animal_hide, landscape_sky, lawn_grass, objects_clothing, structure_material, tree_leaf)
- **Grouped split** prevents data leakage: all crops from same parent go to one split only
- Split: Train (550) / Val (120) / Test (130)

> **Note:** The CSV nutritional metadata (pH, Crude Protein, Aflatoxin, etc.) contains computationally generated demonstration values, NOT laboratory measurements.

## Languages
English, Tamil, Hindi, Telugu (159+ translation keys at 100% parity)

## Installation

```bash
pip install -r requirements.txt
```

## Running

```bash
streamlit run app.py
```

For HTTPS camera access on mobile, generate a local self-signed certificate in `certs/` (`cert.pem` and `key.pem`, both excluded from Git):
```bash
openssl req -x509 -newkey rsa:2048 -keyout certs/key.pem -out certs/cert.pem -days 365 -nodes -subj "/CN=SmartSilage"
streamlit run app.py --server.sslCertFile=certs/cert.pem --server.sslKeyFile=certs/key.pem
```

## Testing

```bash
python -m pytest tests/ -v
```

**108 tests across 18 test files** covering:
- Image quality validation & farmer guidance
- Stage 1 binary silage detector & Stage 2 dual-head model engine
- Grad-CAM explainability & end-to-end pipeline
- Multi-view batch management, scan history & HTML report generation
- Risk dashboard & advisory engine
- Offline AI assistant, guardrails & multilingual voice/translation parity (EN, TA, HI, TE)
- Dataset split integrity, configuration consistency, synthetic robustness & security

## Project Structure

```text
SMART SILAGE/
â”œâ”€â”€ app.py                        # Streamlit main application
â”œâ”€â”€ config.py                     # Centralized thresholds & scientific framing
â”œâ”€â”€ requirements.txt              # Runtime & test dependencies
â”œâ”€â”€ assets/
â”‚   â””â”€â”€ custom_styles.css         # Custom UI styling
â”œâ”€â”€ certs/                        # Local self-signed HTTPS certs (gitignored)
â”œâ”€â”€ data/
â”‚   â”œâ”€â”€ demo_samples/             # Sample images for quick testing
â”‚   â”œâ”€â”€ splits/                   # Leakage-free grouped train/val/test splits
â”‚   â””â”€â”€ silage_image_nutritional_dataset.csv
â”œâ”€â”€ models/
â”‚   â”œâ”€â”€ offline_llm/              # Local Qwen2.5-0.5B-Instruct weights (gitignored)
â”‚   â”œâ”€â”€ silage_binary_detector.{pt,pth}
â”‚   â”œâ”€â”€ silage_binary_detector_meta.json
â”‚   â”œâ”€â”€ silage_dualhead_mobile_offline.pt
â”‚   â””â”€â”€ silage_dualhead_model.pth
â”œâ”€â”€ modules/
â”‚   â”œâ”€â”€ advisory_engine.py        # Rule-based farmer advisory
â”‚   â”œâ”€â”€ ai_assistant.py           # Offline conversational AI & guardrails
â”‚   â”œâ”€â”€ batch_manager.py          # Multi-view batch aggregation
â”‚   â”œâ”€â”€ binary_detector.py        # Stage 1: Silage/Non-Silage gate
â”‚   â”œâ”€â”€ chatbot_engine.py         # Local RAG / LLM chat engine
â”‚   â”œâ”€â”€ dashboard.py              # Visual risk dashboard builder
â”‚   â”œâ”€â”€ gradcam_engine.py         # Grad-CAM heatmap explainability
â”‚   â”œâ”€â”€ history_manager.py        # Scan history persistence
â”‚   â”œâ”€â”€ image_validator.py        # Stage 0: Image usability checks
â”‚   â”œâ”€â”€ knowledge_base.py         # Offline agricultural knowledge base
â”‚   â”œâ”€â”€ model_engine.py           # Stage 2: Dual-head quality & mold proxy
â”‚   â”œâ”€â”€ report_generator.py       # Multilingual HTML report export
â”‚   â”œâ”€â”€ translations.py           # EN, TA, HI, TE translation strings
â”‚   â””â”€â”€ voice_assistant.py        # Offline TTS / STT voice assistant
â”œâ”€â”€ scripts/
â”‚   â”œâ”€â”€ download_offline_llm.py   # Download local Qwen2.5-0.5B-Instruct weights
â”‚   â”œâ”€â”€ evaluate_stage1.py        # Stage 1 evaluation script
â”‚   â”œâ”€â”€ evaluate_stage2.py        # Stage 2 evaluation script
â”‚   â”œâ”€â”€ prepare_dataset.py        # Grouped split generator
â”‚   â”œâ”€â”€ run_benchmark.py          # Pipeline latency benchmark
â”‚   â”œâ”€â”€ silage_binary_detector_colab.ipynb
â”‚   â”œâ”€â”€ train_binary_detector.py  # Stage 1 training script
â”‚   â”œâ”€â”€ train_stage2.py           # Stage 2 training script
â”‚   â””â”€â”€ verify_offline_llm.py     # Offline LLM verification helper
â”œâ”€â”€ silage_detector_dataset/      # Training image dataset (local, gitignored)
â”œâ”€â”€ storage/
â”‚   â”œâ”€â”€ batches.json              # Saved multi-view batches
â”‚   â”œâ”€â”€ scan_history.json         # Saved scan metadata
â”‚   â””â”€â”€ images/                   # Generated scan & Grad-CAM images (gitignored)
â””â”€â”€ tests/                        # Automated pytest suite (108 tests, 18 files)
```

## Disclaimers

1. This system provides **visual screening and risk triage only**
2. It does **not** replace certified laboratory testing
3. It does **not** measure pH, dry matter, mycotoxins, or nutritional composition
4. Visual grade labels are team annotations, not expert-validated
5. Always consult a qualified livestock nutrition specialist for definitive assessment

## License
Developed for SIH 2026 by Team CropCoders


---

## ðŸ’¬ Ask Smart Silage â€” Offline Multilingual AI Assistant

Smart Silage includes an **edge-deployable, 100% offline conversational assistant** designed to explain visual screening results in **English, Tamil (à®¤à®®à®¿à®´à¯), Hindi (à¤¹à¤¿à¤¨à¥à¤¦à¥€), and Telugu (à°¤à±†à°²à±à°—à±)**.

### Key Capabilities:
- **Zero Cloud / Network Calls**: Fully offline deterministic rule-based local fallback (< 1 ms latency) with optional local LLM engine support (`Qwen2.5-0.5B-Instruct`).
- **Structured Context & Provenance**: Exposes verified outputs from `Stage2_MobileNetV2`, `Stage2_MobileNetV2_MoldHead`, `OpticalIndicatorEngine`, and `RuleBasedAdvisoryEngine`.
- **Defensive Hallucination Guardrails**: Filters and rejects fabricated claims regarding wet-chemistry metrics (pH, dry matter %, crude protein %, mycotoxin ppb).
- **Single Central Language State**: Seamlessly synchronizes text and speech across UI, assistant, and report generator.
- **Multilingual HTML Reports**: Generates downloadable, printable single-scan and batch reports in all 4 supported languages.
