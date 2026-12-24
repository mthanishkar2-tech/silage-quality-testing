"""
Smart Silage â€” Stage 1 Binary Detector Evaluation on Grouped Test Split
Evaluates the EXISTING model (no retraining) on the leakage-free test set.

Usage:  python scripts/evaluate_stage1.py
Output: results/stage1_evaluation/
"""
import os, sys, json, csv
import numpy as np
from PIL import Image
from collections import Counter

BASE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, BASE)

DATASET_DIR = os.path.join(BASE, "silage_detector_dataset")
SPLITS_DIR  = os.path.join(BASE, "data", "splits")
OUTPUT_DIR  = os.path.join(BASE, "results", "stage1_evaluation")

def load_split(split_name):
    p = os.path.join(SPLITS_DIR, f"{split_name}.txt")
    if not os.path.exists(p):
        print(f"ERROR: {p} not found. Run scripts/prepare_dataset.py first.")
        sys.exit(1)
    entries = []
    with open(p,"r",encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line: entries.append(line)
    return entries

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    from modules.binary_detector import SilageBinaryDetector
    detector = SilageBinaryDetector(model_dir=os.path.join(BASE,"models"))
    print(f"Loaded: {detector.inference_mode}")

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    for split_name in ["val", "test"]:
        print(f"\n{'='*60}")
        print(f"Evaluating Stage 1 on {split_name.upper()} split")
        print(f"{'='*60}")

        entries = load_split(split_name)
        predictions = []
        tp=fp=tn=fn=0

        for entry in entries:
            cls, fname = entry.split("/", 1)
            true_label = 1 if cls == "silage" else 0
            img_path = os.path.join(DATASET_DIR, cls, fname)
            if not os.path.exists(img_path):
                print(f"  SKIP (missing): {img_path}")
                continue
            img = Image.open(img_path).convert("RGB")
            result = detector.predict(img)
            pred_silage = result["is_silage"]
            pred_label = 1 if pred_silage else 0
            score = result["probabilities"]["silage"]
            correct = pred_label == true_label

            if true_label==1 and pred_label==1: tp+=1
            elif true_label==0 and pred_label==1: fp+=1
            elif true_label==0 and pred_label==0: tn+=1
            elif true_label==1 and pred_label==0: fn+=1

            predictions.append({
                "sample": entry,
                "true_label": cls,
                "pred_label": "silage" if pred_silage else "not_silage",
                "silage_score": round(score, 4),
                "correct": correct
            })

        total = tp+fp+tn+fn
        accuracy = (tp+tn)/total if total>0 else 0
        precision = tp/(tp+fp) if (tp+fp)>0 else 0
        recall = tp/(tp+fn) if (tp+fn)>0 else 0
        f1 = 2*precision*recall/(precision+recall) if (precision+recall)>0 else 0
        specificity = tn/(tn+fp) if (tn+fp)>0 else 0

        metrics = {
            "split": split_name,
            "total_samples": total,
            "confusion_matrix": {"tp":tp,"fp":fp,"tn":tn,"fn":fn},
            "accuracy": round(accuracy, 4),
            "precision": round(precision, 4),
            "recall": round(recall, 4),
            "f1": round(f1, 4),
            "specificity": round(specificity, 4),
            "correct": tp+tn,
            "incorrect": fp+fn,
            "class_support": {"silage":tp+fn, "not_silage":tn+fp}
        }

        print(f"  Samples: {total}")
        print(f"  TP={tp}  FP={fp}  TN={tn}  FN={fn}")
        print(f"  Accuracy:    {accuracy*100:.1f}%")
        print(f"  Precision:   {precision*100:.1f}%")
        print(f"  Recall:      {recall*100:.1f}%")
        print(f"  F1:          {f1*100:.1f}%")
        print(f"  Specificity: {specificity*100:.1f}%")

        # Save metrics
        mp = os.path.join(OUTPUT_DIR, f"stage1_{split_name}_metrics.json")
        with open(mp,"w",encoding="utf-8") as fout:
            json.dump(metrics, fout, indent=2)
        print(f"  Saved: {mp}")

        # Save prediction CSV
        cp = os.path.join(OUTPUT_DIR, f"stage1_{split_name}_predictions.csv")
        with open(cp,"w",encoding="utf-8",newline="") as fout:
            w = csv.DictWriter(fout, fieldnames=["sample","true_label","pred_label","silage_score","correct"])
            w.writeheader()
            w.writerows(predictions)
        print(f"  Saved: {cp}")

    # Threshold sweep on val set
    print(f"\n{'='*60}")
    print("Threshold Sweep on VAL split")
    print(f"{'='*60}")
    val_entries = load_split("val")
    val_scores = []
    for entry in val_entries:
        cls, fname = entry.split("/",1)
        true_label = 1 if cls=="silage" else 0
        img_path = os.path.join(DATASET_DIR, cls, fname)
        if not os.path.exists(img_path): continue
        img = Image.open(img_path).convert("RGB")
        result = detector.predict(img)
        val_scores.append((true_label, result["probabilities"]["silage"]))

    sweep = []
    for thresh in [0.30,0.35,0.40,0.45,0.50,0.55,0.60,0.65,0.70,0.75,0.80]:
        tp=fp=tn=fn=0
        for tl, sc in val_scores:
            pl = 1 if sc >= thresh else 0
            if tl==1 and pl==1: tp+=1
            elif tl==0 and pl==1: fp+=1
            elif tl==0 and pl==0: tn+=1
            else: fn+=1
        tot = tp+fp+tn+fn
        acc = (tp+tn)/tot if tot>0 else 0
        prec = tp/(tp+fp) if (tp+fp)>0 else 0
        rec = tp/(tp+fn) if (tp+fn)>0 else 0
        f1v = 2*prec*rec/(prec+rec) if (prec+rec)>0 else 0
        sweep.append({"threshold":thresh,"accuracy":round(acc,4),"precision":round(prec,4),
                       "recall":round(rec,4),"f1":round(f1v,4),"tp":tp,"fp":fp,"tn":tn,"fn":fn})
        print(f"  t={thresh:.2f}  Acc={acc*100:.1f}%  P={prec*100:.1f}%  R={rec*100:.1f}%  F1={f1v*100:.1f}%")

    sp = os.path.join(OUTPUT_DIR, "stage1_threshold_sweep.json")
    with open(sp,"w",encoding="utf-8") as fout:
        json.dump(sweep,fout,indent=2)
    print(f"  Saved: {sp}")
    print("\nStage 1 evaluation complete.")

if __name__=="__main__":
    main()
