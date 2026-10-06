"""Progress of the traceability Stage 2 run (read-only).

Usage: python3 code/check_traceability_progress.py
"""
import os
import pandas as pd

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")
N_PAIRS = len(pd.read_csv(os.path.join(DATA, "CM1_stratified_subset.csv")))

v = pd.read_csv(os.path.join(DATA, "seed_definitions_trace_with_linguistic_variation.csv"))
complete = v.Avg_Precision.notna() & (v.get("N_Pairs", pd.Series(index=v.index, dtype=float)) == N_PAIRS)
partial = v.Avg_Precision.notna() & ~complete   # evaluated on fewer pairs; only the missing pairs remain
print(f"Variants complete ({N_PAIRS} pairs): {complete.sum()} / {len(v)}  ({100 * complete.mean():.1f}%)")
print(f"Variants partially done (logged answers reused, only missing pairs queried): {partial.sum()}")
print(v.assign(complete=complete, partial=partial).groupby("LLM")[["complete", "partial"]].sum()
      .assign(total=v.groupby("LLM").size()).to_string())
print("ALL DONE" if complete.all() else "Not finished yet: run code/run_traceability_stage2.sh again to resume.")
