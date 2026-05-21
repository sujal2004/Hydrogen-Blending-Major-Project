"""
Batch Runner - H2/NG Mixing CFD Thesis
=======================================
Runs all 4 simulation cases sequentially with progress tracking.
Reference: Liu et al. (2025), Int. J. Hydrogen Energy, 151817
"""

import subprocess
import sys
import time
import os

CASES = [
    ("case1_5pct_H2.py",  "Case 1: 5% H2"),
    ("case2_10pct_H2.py", "Case 2: 10% H2"),
    ("case3_20pct_H2.py", "Case 3: 20% H2"),
    ("case4_30pct_H2.py", "Case 4: 30% H2"),
]

def run_case(script, label, case_num, total_cases):
    print(f"\n{'='*70}")
    print(f"  RUNNING {label} ({case_num}/{total_cases})")
    print(f"{'='*70}")
    start = time.time()
    try:
        result = subprocess.run(
            [sys.executable, script],
            check=True,
            text=True,
            capture_output=False   # let output stream to console
        )
        elapsed = time.time() - start
        print(f"\n  [{label}] Completed in {elapsed:.1f} s")
        return True, elapsed
    except subprocess.CalledProcessError as e:
        elapsed = time.time() - start
        print(f"\n  [ERROR] {label} failed after {elapsed:.1f} s")
        print(f"  Return code: {e.returncode}")
        return False, elapsed

def main():
    os.makedirs("results", exist_ok=True)

    print("=" * 70)
    print("  BTech CFD Thesis — H2/NG Mixing in Coaxial Swirl Static Mixer")
    print("  Batch Runner: 4 Cases")
    print("  Reference: Liu et al. (2025), Int. J. Hydrogen Energy, 151817")
    print("=" * 70)
    print(f"\n  Total cases to run: {len(CASES)}")
    print(f"  Estimated total runtime: 15-25 minutes")
    print(f"\n  Starting at: {time.strftime('%H:%M:%S')}")

    overall_start = time.time()
    results = []

    for i, (script, label) in enumerate(CASES, 1):
        if not os.path.exists(script):
            print(f"\n  [ERROR] Script not found: {script}")
            results.append((label, False, 0.0))
            continue
        success, elapsed = run_case(script, label, i, len(CASES))
        results.append((label, success, elapsed))

        # ETA estimation
        completed = i
        remaining = len(CASES) - completed
        avg_time = sum(r[2] for r in results) / completed
        eta = avg_time * remaining
        print(f"\n  Progress: {completed}/{len(CASES)} cases done | "
              f"ETA: {eta:.0f} s (~{eta/60:.1f} min)")

    total_elapsed = time.time() - overall_start

    print(f"\n{'='*70}")
    print(f"  BATCH RUN COMPLETE")
    print(f"{'='*70}")
    print(f"  Total runtime: {total_elapsed:.1f} s ({total_elapsed/60:.1f} min)")
    print(f"\n  Results Summary:")
    print(f"  {'Case':<25} {'Status':<12} {'Runtime (s)':<12}")
    print(f"  {'-'*50}")
    all_ok = True
    for label, success, elapsed in results:
        status = "SUCCESS" if success else "FAILED"
        if not success:
            all_ok = False
        print(f"  {label:<25} {status:<12} {elapsed:.1f}")

    print(f"\n  {'ALL CASES SUCCESSFUL' if all_ok else 'SOME CASES FAILED'}")
    print(f"\n  Next steps:")
    print(f"    python generate_comparison_plots.py  # ~1 min")
    print(f"    python generate_summary_table.py     # ~10 sec")
    print(f"    python validate_vs_liu.py            # ~30 sec")
    print(f"{'='*70}\n")

if __name__ == "__main__":
    main()
