#!/bin/bash
# Traceability (CM1): Stage 1 profiling post-processing, variability analysis and Stage 2 regression,
# i.e. notebooks 02b -> 03 -> 05 with the traceability files. Classification files are never written:
# every path below is traceability-specific, and the notebooks' defaults stay on the classification study.
#
# Needs the two Profiling-UD exports (tab-separated, as downloaded):
#   data/linguistic_profile_trace.csv       <- data/profiling_ud_upload/trace_variants.zip (9,000 variants)
#   data/seed_linguistic_profile_trace.csv  <- data/profiling_ud_upload/trace_seeds.zip    (100 seed definitions)
#
# Usage:        bash code/run_traceability_regression.sh
# Recommended:  tmux new -d -s trace_regression "bash code/run_traceability_regression.sh"
# 05 is CPU-only (scikit-learn, n_jobs=-1); it runs under nice so other users of the server keep priority.
set -eu
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DATA="$ROOT/data"
PYTHON="${PYTHON:-python3.10}"
VAR_DIR="$DATA/linguistic_variation_analysis_traceability"
REG_DIR="$DATA/regression_results_traceability"
LOG="$REG_DIR/run.log"

for f in linguistic_profile_trace.csv seed_linguistic_profile_trace.csv; do
  if [ ! -f "$DATA/$f" ]; then echo "ABORT: missing data/$f (Profiling-UD export)"; exit 1; fi
done
if [ -f "$REG_DIR/csv/_export_manifest.csv" ]; then
  echo "ABORT: $REG_DIR already holds a finished run; move it away to rerun"; exit 1
fi
mkdir -p "$VAR_DIR" "$REG_DIR"
cd "$ROOT/code"
pm() { nice -n 10 "$PYTHON" -m papermill "$@" --cwd "$ROOT/code" --log-output >> "$LOG" 2>&1; }

echo "[$(date)] 02b variants" | tee -a "$LOG"
pm 02b_process_linguistic_profiling_files.ipynb "$VAR_DIR/02b_variants_executed.ipynb" \
  -p input_file ../data/linguistic_profile_trace.csv \
  -p output_file ../data/linguistic_profile_trace_f.csv

echo "[$(date)] 02b seeds" | tee -a "$LOG"
pm 02b_process_linguistic_profiling_files.ipynb "$VAR_DIR/02b_seeds_executed.ipynb" \
  -p input_file ../data/seed_linguistic_profile_trace.csv \
  -p output_file ../data/seed_linguistic_profile_trace_f.csv

echo "[$(date)] 03 variability" | tee -a "$LOG"
pm 03_variability_analysis.ipynb "$VAR_DIR/03_executed.ipynb" \
  -p input_csv ../data/linguistic_profile_trace_f.csv \
  -p output_folder ../data/linguistic_variation_analysis_traceability \
  -p BASELINE_CSV ../data/seed_linguistic_profile_trace_f.csv

echo "[$(date)] 05 regression (long)" | tee -a "$LOG"
pm 05_regression_modelling.ipynb "$REG_DIR/05_executed.ipynb" \
  -p profiling_path ../data/linguistic_profile_trace_f.csv \
  -p metrics_path ../data/seed_definitions_trace_with_linguistic_variation.csv \
  -p feature_family_path ../data/group_features.json \
  -p output_dir ../data/regression_results_traceability

echo "[$(date)] done" | tee -a "$LOG"
