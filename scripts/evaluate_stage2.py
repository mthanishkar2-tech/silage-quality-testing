"""
Smart Silage â€” Stage 2 Quality Classifier & Mold Proxy Evaluation
Evaluates the dual-head model on held-out splits with ground-truth Visual_Grade
and Visual Mold Proxy Index (1.0-5.0).

Usage:  python scripts/evaluate_stage2.py
Output: results/stage2_evaluation/
"""
import os, sys, json, csv
import numpy as np
from PIL import Image
from collections import Counter

BASE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, BASE)

DATASET_DIR = os.path.join(BASE, "silage_detector_dataset", "silage")
SPLITS_DIR  = os.path.join(BASE, "data", "splits")
CSV_PATH    = os.path.join(BASE, "data", "silage_image_nutritional_dataset.csv")
OUTPUT_DIR  = os.path.join(BASE, "results", "stage2_evaluation")

GRADE_MAP = {
    "good silage": "Good",
    "average silage": "Average",
    "poor silage": "Poor",
    "good": "Good",
    "average": "Average",
    "poor": "Poor"
}

def load_ground_truth():
    gt = {}
    with open(CSV_PATH, "r", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            fn = row.get("Image_Filename", "").strip()
            gr = row.get("Visual_Grade", "").strip().lower()
            try:
                mp = float(row.get("Mold_Fungal_Contamination_Score_1to5", 1.0))
            except (ValueError, TypeError):
                mp = 1.0
            if fn and gr:
                gt[fn] = {"grade": GRADE_MAP.get(gr, gr), "mold_proxy": mp}
    return gt

def load_silage_from_split(split_name):
    p = os.path.join(SPLITS_DIR, f"{split_name}.txt")
    if not os.path.exists(p):
        print(f"ERROR: {p} not found. Run scripts/prepare_dataset.py first.")
        sys.exit(1)
    entries = []
    with open(p, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line.startswith("silage/"):
                entries.append(line.split("/", 1)[1])
    return entries

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    from modules.model_engine import SilageModelEngine
    engine = SilageModelEngine(model_dir=os.path.join(BASE, "models"))
    print(f"Loaded Stage-2 Engine: {engine.engine_mode}")

    gt = load_ground_truth()
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    classes = ["Good", "Average", "Poor"]

    for split_name in ["val", "test"]:
        print(f"\n{'='*70}")
        print(f"STAGE-2 EVALUATION ON {split_name.upper()} SPLIT (Held-Out Silage Only)")
        print(f"{'='*70}")

        fnames = load_silage_from_split(split_name)
        predictions = []
        cm = {c1: {c2: 0 for c2 in classes + ["UNABLE_TO_ASSESS"]} for c1 in classes}
        correct = 0
        total = 0
        unable = 0

        actual_molds = []
        pred_molds = []

        for fname in fnames:
            if fname not in gt:
                continue
            true_grade = gt[fname]["grade"]
            true_mold = gt[fname]["mold_proxy"]
            if true_grade not in classes:
                continue

            img_path = os.path.join(DATASET_DIR, fname)
            if not os.path.exists(img_path):
                continue

            img = Image.open(img_path).convert("RGB")
            result = engine.predict(img)
            pred_grade = result["quality_grade"]
            conf = result["confidence_pct"]
            pred_mold = result.get("mold_proxy_score", 1.0)

            total += 1
            if pred_grade == "UNABLE_TO_ASSESS":
                unable += 1
                cm[true_grade]["UNABLE_TO_ASSESS"] += 1
            else:
                if pred_grade in classes:
                    cm[true_grade][pred_grade] += 1
                if pred_grade == true_grade:
                    correct += 1

            actual_molds.append(true_mold)
            pred_molds.append(pred_mold)

            predictions.append({
                "filename": fname,
                "true_grade": true_grade,
                "pred_grade": pred_grade,
                "confidence_pct": conf,
                "correct": pred_grade == true_grade,
                "true_mold_proxy": true_mold,
                "pred_mold_proxy": round(float(pred_mold), 3),
                "mold_abs_error": round(float(abs(pred_mold - true_mold)), 3),
                "probabilities": result.get("probabilities", {})
            })

        accuracy = correct / total if total > 0 else 0
        assessed = total - unable
        assessed_acc = correct / assessed if assessed > 0 else 0

        # Per-class metrics
        per_class = {}
        weighted_f1_sum = 0.0
        for c in classes:
            tp = cm[c][c]
            fp = sum(cm[other][c] for other in classes if other != c)
            fn = sum(cm[c][other] for other in classes if other != c) + cm[c]["UNABLE_TO_ASSESS"]
            prec = tp / (tp + fp) if (tp + fp) > 0 else 0.0
            rec = tp / (tp + fn) if (tp + fn) > 0 else 0.0
            f1v = 2 * prec * rec / (prec + rec) if (prec + rec) > 0 else 0.0
            support = sum(cm[c].values())
            per_class[c] = {
                "precision": round(float(prec), 4),
                "recall": round(float(rec), 4),
                "f1": round(float(f1v), 4),
                "support": support
            }
            weighted_f1_sum += f1v * support

        macro_f1 = float(np.mean([v["f1"] for v in per_class.values()]))
        weighted_f1 = float(weighted_f1_sum / total) if total > 0 else 0.0

        # Mold Proxy Regression Metrics
        actual_arr = np.array(actual_molds, dtype=np.float32)
        pred_arr = np.array(pred_molds, dtype=np.float32)
        mold_mae = float(np.mean(np.abs(pred_arr - actual_arr))) if len(actual_arr) > 0 else 0.0
        mold_rmse = float(np.sqrt(np.mean((pred_arr - actual_arr) ** 2))) if len(actual_arr) > 0 else 0.0

        metrics = {
            "split": split_name,
            "sample_counts": {
                "total_samples": total,
                "assessed_samples": assessed,
                "unable_to_assess": unable,
                "abstention_rate_pct": round(float(unable / total * 100), 2) if total > 0 else 0.0
            },
            "classification_metrics": {
                "overall_accuracy_pct": round(float(accuracy * 100), 2),
                "assessed_accuracy_pct": round(float(assessed_acc * 100), 2),
                "macro_f1": round(macro_f1, 4),
                "weighted_f1": round(weighted_f1, 4),
                "per_class": per_class,
                "confusion_matrix": cm
            },
            "mold_proxy_regression": {
                "metric_name": "Visual Mold Proxy Index (1.0 to 5.0)",
                "mae": round(mold_mae, 4),
                "rmse": round(mold_rmse, 4),
                "sample_count": len(actual_arr),
                "actual_range": [float(np.min(actual_arr)), float(np.max(actual_arr))] if len(actual_arr) > 0 else [],
                "predicted_range": [float(np.min(pred_arr)), float(np.max(pred_arr))] if len(pred_arr) > 0 else [],
                "scientific_definition": "Optical surface fungal-spread score (1.0 = clean, 5.0 = severe visible mold) evaluated against project-team visual annotations. NOT equivalent to laboratory fungal CFU/g, aflatoxin ppb, or biochemical assays."
            },
            "scientific_disclaimer": "Smart Silage performs non-destructive optical visual screening. It does NOT measure chemical pH, crude protein, moisture %, or mycotoxin ppm."
        }

        print(f"--- 1. CLASSIFICATION METRICS ({split_name.upper()}) ---")
        print(f"  Total Samples: {total} | Assessed: {assessed} | Unable: {unable}")
        print(f"  Overall Accuracy: {accuracy*100:.2f}%")
        print(f"  Assessed Accuracy: {assessed_acc*100:.2f}%")
        print(f"  Macro F1: {macro_f1:.4f} | Weighted F1: {weighted_f1:.4f}")
        for c in classes:
            pc = per_class[c]
            print(f"    - {c:7s}: Precision={pc['precision']*100:5.1f}% | Recall={pc['recall']*100:5.1f}% | F1={pc['f1']:.4f} | Support={pc['support']}")

        print(f"\n  Confusion Matrix ({split_name.upper()}):")
        header = "    True\\Pred  " + "  ".join(f"{c:>8s}" for c in classes + ["UNABLE"])
        print(header)
        for c in classes:
            row = f"    {c:9s}" + "  ".join(f"{cm[c].get(c2, 0):>8d}" for c2 in classes + ["UNABLE_TO_ASSESS"])
            print(row)

        print(f"\n--- 2. MOLD PROXY REGRESSION ({split_name.upper()}) ---")
        print(f"  Index Name: Visual Mold Proxy Index (1.0 - 5.0 Scale)")
        print(f"  Test Samples: {len(actual_arr)}")
        print(f"  MAE (Mean Absolute Error): {mold_mae:.4f}")
        print(f"  RMSE (Root Mean Square):   {mold_rmse:.4f}")
        if len(actual_arr) > 0:
            print(f"  Actual Mold Range:    [{np.min(actual_arr):.2f}, {np.max(actual_arr):.2f}]")
            print(f"  Predicted Mold Range: [{np.min(pred_arr):.2f}, {np.max(pred_arr):.2f}]")
        print(f"  Note: Visual indicator score from RGB pixels, not wet-chemistry lab assays.")

        mp = os.path.join(OUTPUT_DIR, f"stage2_{split_name}_metrics.json")
        with open(mp, "w", encoding="utf-8") as fout:
            json.dump(metrics, fout, indent=2)
        print(f"  Saved Metrics JSON: {mp}")

        cp = os.path.join(OUTPUT_DIR, f"stage2_{split_name}_predictions.csv")
        with open(cp, "w", encoding="utf-8", newline="") as fout:
            w = csv.DictWriter(fout, fieldnames=["filename", "true_grade", "pred_grade", "confidence_pct", "correct", "true_mold_proxy", "pred_mold_proxy", "mold_abs_error"])
            w.writeheader()
            for p in predictions:
                w.writerow({k: p[k] for k in ["filename", "true_grade", "pred_grade", "confidence_pct", "correct", "true_mold_proxy", "pred_mold_proxy", "mold_abs_error"]})
        print(f"  Saved Predictions CSV: {cp}")

    print("\n" + "="*70)
    print("STAGE-2 EVALUATION COMPLETE")
    print("="*70)

if __name__ == "__main__":
    main()
