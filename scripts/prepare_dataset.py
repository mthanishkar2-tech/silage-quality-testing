"""
Smart Silage â€” Dataset Preparation with Stratified Parent-Grouped Split
Ensures zero data leakage: all crops from the same parent image go into ONE split only.
Stratifies silage parent groups across Good, Average, and Poor grades so all 3 quality
classes are balanced in test (20/20/20) and validation (20/20/20).

Usage:  python scripts/prepare_dataset.py
Output: data/splits/train.txt, val.txt, test.txt, dataset_report.json
"""
import os, re, json, csv, random, sys
from collections import defaultdict, Counter

BASE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DATASET_DIR = os.path.join(BASE, "silage_detector_dataset")
CSV_PATH    = os.path.join(BASE, "data", "silage_image_nutritional_dataset.csv")
OUTPUT_DIR  = os.path.join(BASE, "data", "splits")
SEED = 42

GRADE_MAP = {
    "good silage": "good silage",
    "average silage": "average silage",
    "poor silage": "poor silage",
    "good": "good silage",
    "average": "average silage",
    "poor": "poor silage"
}

def extract_parent_group(filename, class_name):
    if class_name == "silage":
        m = re.match(r'^([0-9a-fA-F-]+)_crop', filename)
        if m: return m.group(1)
    else:
        m = re.match(r'^([a-z_]+)_\d+', filename)
        if m: return f"ns_{m.group(1)}"
    return f"ungrouped_{filename}"

def load_visual_grades():
    grades = {}
    if os.path.exists(CSV_PATH):
        with open(CSV_PATH, "r", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                fn = row.get("Image_Filename","").strip()
                gr = row.get("Visual_Grade","").strip().lower()
                if fn and gr:
                    grades[fn] = GRADE_MAP.get(gr, gr)
    return grades

def build_grouped_inventory():
    inv = {"silage": defaultdict(list), "not_silage": defaultdict(list)}
    for cls in ["silage", "not_silage"]:
        d = os.path.join(DATASET_DIR, cls)
        if not os.path.isdir(d):
            print(f"WARNING: {d} not found")
            continue
        for fn in sorted(os.listdir(d)):
            if not fn.lower().endswith(('.png', '.jpg', '.jpeg')):
                continue
            parent = extract_parent_group(fn, cls)
            inv[cls][parent].append(fn)
    return inv

def stratified_parent_split(inv, grades, seed=42):
    rng = random.Random(seed)

    # 1. Silage: Stratify parents by quality grade
    sil_parents_by_grade = defaultdict(list)
    for pid, files in inv["silage"].items():
        pgrade = Counter(grades.get(f, "unknown") for f in files).most_common(1)[0][0]
        sil_parents_by_grade[pgrade].append(pid)

    sil_splits = {"train": [], "val": [], "test": []}
    for grade in sorted(sil_parents_by_grade.keys()):
        pids = sorted(sil_parents_by_grade[grade])
        rng.shuffle(pids)
        # 1 parent to test (20 crops), 1 to val (20 crops), rest to train
        test_p = [pids[0]]
        val_p = [pids[1]]
        train_p = pids[2:]

        for p in train_p:
            sil_splits["train"].extend([f"silage/{f}" for f in inv["silage"][p]])
        for p in val_p:
            sil_splits["val"].extend([f"silage/{f}" for f in inv["silage"][p]])
        for p in test_p:
            sil_splits["test"].extend([f"silage/{f}" for f in inv["silage"][p]])

    # 2. Not-silage: Category-level grouped split (4 train, 1 val, 1 test)
    ns_splits = {"train": [], "val": [], "test": []}
    gids = sorted(inv["not_silage"].keys())
    rng.shuffle(gids)
    tg, vg, sg = gids[:4], gids[4:5], gids[5:]
    for g in tg: ns_splits["train"].extend([f"not_silage/{f}" for f in inv["not_silage"][g]])
    for g in vg: ns_splits["val"].extend([f"not_silage/{f}" for f in inv["not_silage"][g]])
    for g in sg: ns_splits["test"].extend([f"not_silage/{f}" for f in inv["not_silage"][g]])

    all_splits = {
        "train": sorted(sil_splits["train"] + ns_splits["train"]),
        "val": sorted(sil_splits["val"] + ns_splits["val"]),
        "test": sorted(sil_splits["test"] + ns_splits["test"])
    }
    return all_splits

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    print("="*70)
    print("Smart Silage Dataset Preparation (Stratified Parent-Grouped Split)")
    print("="*70)
    inv = build_grouped_inventory()
    vg = load_visual_grades()

    all_sp = stratified_parent_split(inv, vg, seed=SEED)

    # Verify no leakage
    def parents_in(entries):
        s = set()
        for e in entries:
            c, fn = e.split("/", 1)
            s.add(extract_parent_group(fn, c))
        return s

    tp = parents_in(all_sp["train"])
    vp = parents_in(all_sp["val"])
    sp2 = parents_in(all_sp["test"])

    # Check for silage parent leakage
    sil_tp = {p for p in tp if not p.startswith("ns_")}
    sil_vp = {p for p in vp if not p.startswith("ns_")}
    sil_sp = {p for p in sp2 if not p.startswith("ns_")}

    l_tv = sil_tp & sil_vp
    l_tt = sil_tp & sil_sp
    l_vt = sil_vp & sil_sp

    print(f"\n{'='*70}\nSPLIT RESULTS\n{'='*70}")
    for sn in ["train", "val", "test"]:
        print(f"{sn:5s}: {len(all_sp[sn]):4d} images")
    print(f"Total: {sum(len(v) for v in all_sp.values())} images")

    ok = not(l_tv or l_tt or l_vt)
    print(f"\nSilage Parent Leakage train-val: {len(l_tv)} {'CLEAN' if not l_tv else 'LEAKAGE!'}")
    print(f"Silage Parent Leakage train-test: {len(l_tt)} {'CLEAN' if not l_tt else 'LEAKAGE!'}")
    print(f"Silage Parent Leakage val-test: {len(l_vt)} {'CLEAN' if not l_vt else 'LEAKAGE!'}")

    for sn in ["train", "val", "test"]:
        cc = Counter(e.split("/")[0] for e in all_sp[sn])
        gc = Counter()
        for e in all_sp[sn]:
            c, fn = e.split("/", 1)
            if c == "silage":
                gc[vg.get(fn, "unknown")] += 1
        print(f"\n{sn.upper()} classes: {dict(cc)}")
        if gc:
            print(f"  Silage Grades: {dict(gc)}")

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    for sn in ["train", "val", "test"]:
        p = os.path.join(OUTPUT_DIR, f"{sn}.txt")
        with open(p, "w", encoding="utf-8") as f:
            for e in sorted(all_sp[sn]):
                f.write(e + "\n")
        print(f"Saved: {p}")

    report = {
        "seed": SEED,
        "split_method": "Stratified Parent-grouped split (zero crop leakage across splits, balanced 1:1:1 grades in test and val)",
        "total_images": sum(len(v) for v in all_sp.values()),
        "splits": {
            sn: {
                "count": len(fs),
                "class_distribution": dict(Counter(e.split("/")[0] for e in fs)),
                "silage_grades": dict(Counter(vg.get(e.split("/")[1], "unknown") for e in fs if e.startswith("silage/")))
            }
            for sn, fs in all_sp.items()
        },
        "silage_parent_groups": {
            "total_parents": len(inv["silage"]),
            "train_parents": len(sil_tp),
            "val_parents": len(sil_vp),
            "test_parents": len(sil_sp)
        },
        "leakage_check": {
            "train_val_silage_leakage": len(l_tv),
            "train_test_silage_leakage": len(l_tt),
            "val_test_silage_leakage": len(l_vt),
            "status": "CLEAN" if ok else "LEAKAGE"
        },
        "visual_grade_labels": {
            "source": "silage_image_nutritional_dataset.csv",
            "label_origin": "Project-team visual annotation (NOT laboratory-validated)",
            "distribution": dict(Counter(vg.values()))
        },
        "scientific_disclaimer": "Smart Silage performs optical visual screening of surface condition and mold indicators. Chemical parameters (pH, crude protein, moisture, mycotoxins) require physical laboratory testing."
    }
    rp = os.path.join(OUTPUT_DIR, "dataset_report.json")
    with open(rp, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    print(f"Saved: {rp}")
    print(f"\n{'='*70}\nDATASET PREPARATION COMPLETE\n{'='*70}")

if __name__ == "__main__":
    main()
