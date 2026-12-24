"""
Smart Silage â€” Performance Benchmark
Measures end-to-end inference latency with stage-wise breakdown.

Usage:  python scripts/run_benchmark.py
Output: results/benchmark_results.json
"""
import os, sys, json, time, platform
import numpy as np
from PIL import Image

BASE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, BASE)

N_RUNS = 50
N_WARMUP = 5
OUTPUT_PATH = os.path.join(BASE, "results", "benchmark_results.json")

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    from modules.image_validator import check_image_usability
    from modules.binary_detector import SilageBinaryDetector
    from modules.model_engine import SilageModelEngine
    from modules.gradcam_engine import GradCAMEngine

    # Find a real sample
    demo = os.path.join(BASE, "data", "demo_samples")
    ds = os.path.join(BASE, "silage_detector_dataset", "silage")
    img = None
    for d in [demo, ds]:
        if os.path.isdir(d):
            for fn in os.listdir(d):
                if fn.lower().endswith(('.png','.jpg','.jpeg')):
                    img = Image.open(os.path.join(d,fn)).convert("RGB")
                    break
        if img: break
    if img is None:
        rng = np.random.RandomState(42)
        arr = rng.randint(60,180,(224,224,3),dtype=np.uint8)
        img = Image.fromarray(arr)

    print(f"Benchmark image: {img.size}")

    det = SilageBinaryDetector(model_dir=os.path.join(BASE,"models"))
    eng = SilageModelEngine(model_dir=os.path.join(BASE,"models"))
    gcam = GradCAMEngine(eng.pytorch_model)

    # Warmup
    for _ in range(N_WARMUP):
        check_image_usability(img)
        det.predict(img)
        eng.predict(img)
        gcam.generate_heatmap(img)

    s0, s1, s2, sg = [],[],[],[]
    for i in range(N_RUNS):
        t0 = time.perf_counter()
        check_image_usability(img)
        t1 = time.perf_counter()
        det.predict(img)
        t2 = time.perf_counter()
        eng.predict(img)
        t3 = time.perf_counter()
        gcam.generate_heatmap(img)
        t4 = time.perf_counter()
        s0.append((t1-t0)*1000)
        s1.append((t2-t1)*1000)
        s2.append((t3-t2)*1000)
        sg.append((t4-t3)*1000)

    totals = [a+b+c+d for a,b,c,d in zip(s0,s1,s2,sg)]

    def stats(arr):
        a = np.array(arr)
        return {"mean":round(float(np.mean(a)),2),"median":round(float(np.median(a)),2),
                "std":round(float(np.std(a)),2),"min":round(float(np.min(a)),2),"max":round(float(np.max(a)),2)}

    result = {
        "hardware": platform.processor() or platform.machine(),
        "os": f"{platform.system()} {platform.release()}",
        "python": platform.python_version(),
        "n_runs": N_RUNS,
        "n_warmup": N_WARMUP,
        "image_size": list(img.size),
        "stage0_usability_ms": stats(s0),
        "stage1_binary_ms": stats(s1),
        "stage2_dualhead_ms": stats(s2),
        "gradcam_ms": stats(sg),
        "total_e2e_ms": stats(totals),
    }

    print(f"\nBenchmark Results ({N_RUNS} runs, {N_WARMUP} warmup):")
    print(f"  Stage 0 (Usability):  {result['stage0_usability_ms']['mean']:.2f} ms")
    print(f"  Stage 1 (Binary):     {result['stage1_binary_ms']['mean']:.2f} ms")
    print(f"  Stage 2 (Quality):    {result['stage2_dualhead_ms']['mean']:.2f} ms")
    print(f"  Grad-CAM:             {result['gradcam_ms']['mean']:.2f} ms")
    print(f"  Total E2E:            {result['total_e2e_ms']['mean']:.2f} +/- {result['total_e2e_ms']['std']:.2f} ms")
    print(f"  Total E2E Median:     {result['total_e2e_ms']['median']:.2f} ms")

    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    with open(OUTPUT_PATH,"w",encoding="utf-8") as fout:
        json.dump(result,fout,indent=2)
    print(f"\nSaved: {OUTPUT_PATH}")

if __name__=="__main__":
    main()
