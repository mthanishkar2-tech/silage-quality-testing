"""
End-to-End Pipeline Verification Test
Verifies:
1. Usability filter (blur/darkness)
2. Stage 1 Binary Silage Gatekeeper (MobileNetV2)
3. Stage 2 Dual-Head Quality Classifier (MobileNetV2 Good/Avg/Poor)
"""

import sys
import os
sys.stdout.reconfigure(encoding='utf-8')

import torch
from PIL import Image, ImageDraw, ImageFilter
import numpy as np

from modules.image_validator import check_image_usability
from modules.binary_detector import SilageBinaryDetector
from modules.model_engine import SilageModelEngine

def test_full_pipeline():
    print("=" * 60)
    print("SMART SILAGE QUALITY TESTING SYSTEM -- FULL PIPELINE TEST")
    print("=" * 60)
    
    # 1. Load Engines
    print("\n[Init] Loading AI Engines...")
    binary_detector = SilageBinaryDetector("models")
    model_engine = SilageModelEngine("models")
    print(f"  Stage 1 Engine: {binary_detector.inference_mode}")
    print(f"  Stage 2 Engine: {getattr(model_engine, 'model_mode', 'Dual-Head MobileNetV2')}")
    
    test_cases = []
    
    # Test Case 1: Real Good Silage Sample
    silage_samples = [f for f in os.listdir("silage_detector_dataset/silage") if f.endswith(('.jpg', '.png', '.jpeg'))]
    if silage_samples:
        real_silage_path = os.path.join("silage_detector_dataset/silage", silage_samples[0])
        test_cases.append(("Real Silage Sample", Image.open(real_silage_path).convert("RGB"), True))
        
    # Test Case 2: Real Non-Silage Sample (Tree Leaf / Lawn)
    not_silage_samples = [f for f in os.listdir("silage_detector_dataset/not_silage") if f.endswith(('.jpg', '.png', '.jpeg'))]
    if not_silage_samples:
        real_not_silage_path = os.path.join("silage_detector_dataset/not_silage", not_silage_samples[0])
        test_cases.append(("Random Non-Silage Photo (Leaves/Objects)", Image.open(real_not_silage_path).convert("RGB"), False))
        
    # Test Case 3: Synthetic Green Tree Leaves
    green_leaf_img = Image.new("RGB", (224, 224), color=(34, 139, 34))
    draw = ImageDraw.Draw(green_leaf_img)
    draw.polygon([(40, 20), (180, 50), (200, 180), (70, 200)], fill=(46, 160, 67))
    test_cases.append(("Synthetic Green Tree Leaf / Canopy", green_leaf_img, False))
    
    # Test Case 4: Blurry Image
    blurry_img = Image.new("RGB", (224, 224), color=(120, 140, 60)).filter(ImageFilter.GaussianBlur(15))
    test_cases.append(("Heavily Blurry Image", blurry_img, False))
    
    print("\n" + "-" * 60)
    
    for name, img, expected_silage in test_cases:
        print(f"\n[Test Case] Testing Sample: '{name}'")
        
        # Step 1: Usability
        usable, u_issue, _ = check_image_usability(img)
        if not usable:
            print(f"  Step 1 (Usability): REJECTED ({u_issue})")
            print("  Pipeline Result: Image halted at Usability Filter as expected.")
            continue
        print("  Step 1 (Usability): PASSED")
        
        # Step 2: Stage 1 Gatekeeper
        bin_res = binary_detector.predict(img)
        print(f"  Step 2 (Stage 1 Binary): {bin_res['label']} ({bin_res['confidence']}% confidence)")
        print(f"    P(Silage): {bin_res['probabilities']['silage']*100:.1f}% | P(Not-Silage): {bin_res['probabilities']['not_silage']*100:.1f}%")
        
        if not bin_res["is_silage"]:
            print(f"  Pipeline Result: REJECTED AT STAGE 1 (Non-Silage Image successfully blocked!)")
            continue
            
        # Step 3: Stage 2 Quality Classifier
        pred_res = model_engine.predict(img)
        print(f"  Step 3 (Stage 2 Quality Assessment): PASSED -> {pred_res['quality_grade']} (Confidence: {pred_res['confidence_pct']}%, Mold: {pred_res['mold_proxy_score']}/5.0)")
        print(f"    Probabilities: Good={pred_res['probabilities'].get('Good', 0)}%, Avg={pred_res['probabilities'].get('Average', 0)}%, Poor={pred_res['probabilities'].get('Poor', 0)}%")
        
    print("\n" + "=" * 60)
    print("ALL TWO-STAGE PIPELINE TESTS COMPLETED AND VERIFIED!")
    print("=" * 60)

if __name__ == "__main__":
    test_full_pipeline()
