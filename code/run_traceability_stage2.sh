#!/bin/bash
# Stage 2 (traceability): run 04_traceability_classification.ipynb on the CM1 subset
# (all 44 links + 601 stratified No-links, weighted; see data/CM1_stratified_subset.csv).
#
# Resumable: results are saved after every prompt variant. Variants already evaluated on all
# 645 pairs are skipped; variants evaluated on fewer pairs reuse their logged answers and only
# query the missing pairs. If the run stops or crashes, just run this script again.
#
# Usage (from anywhere):  bash code/run_traceability_stage2.sh
# Recommended:            tmux new -d -s trace_stage2 "bash code/run_traceability_stage2.sh"
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DATA="$ROOT/data"
LOGS="$DATA/trace_stage2_logs"
PRED="$DATA/trace_predictions_per_pair.csv"
PYTHON="${PYTHON:-python3}"
mkdir -p "$LOGS"

# 1) GPU must be free (one 7-8B model in fp16 + a batch of 16 needs ~20 GB)
if command -v nvidia-smi >/dev/null; then
  free=$(nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits | head -1)
  if [ "$free" -lt 20000 ]; then
    echo "ABORT: only ${free} MiB free on the GPU (need ~20 GB). Current GPU processes:"
    nvidia-smi --query-compute-apps=pid,used_memory --format=csv
    exit 1
  fi
fi

# 2) Per-pair answers logged so far (shipped compressed); unpack once
if [ ! -f "$PRED" ] && [ -f "$PRED.gz" ]; then
  echo "Unpacking $PRED.gz"
  gunzip -k "$PRED.gz"
fi

# 3) One-time backup of the variants file before results are written into it
BACKUP="$LOGS/seed_definitions_trace_with_linguistic_variation.BEFORE_RUN.csv"
[ -f "$BACKUP" ] || cp "$DATA/seed_definitions_trace_with_linguistic_variation.csv" "$BACKUP"

# 4) Run (papermill executes the notebook; parameters override its PARAMETERS cell)
echo "started $(date)" >> "$LOGS/history.txt"
cd "$ROOT/code"
"$PYTHON" -m papermill 04_traceability_classification.ipynb "$LOGS/04_traceability_executed.ipynb" \
  --cwd "$ROOT/code" \
  -p PREDICTIONS_CSV ../data/trace_predictions_per_pair.csv \
  -p PAIRS_SUBSET_CSV ../data/CM1_stratified_subset.csv \
  --log-output >> "$LOGS/stage2.log" 2>&1
rc=$?
echo "finished rc=$rc $(date)" >> "$LOGS/history.txt"
"$PYTHON" "$ROOT/code/check_traceability_progress.py"
exit $rc
