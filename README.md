# Anonymous replication package

Replication materials for the study **“Predicting LLM Performance from Prompt Linguistic Features: An Empirical Study in Requirements Engineering”** (anonymous submission).

The package supports reproduction of the two-stage methodology: **(Stage 1)** controlled linguistic paraphrasing and variability validation, and **(Stage 2)** LLM evaluation, regression-based prediction, and feature-importance analysis for binary requirements classification on PROMISE-NFR.

## Study at a glance

| Item | Description |
|------|-------------|
| **Task** | Binary requirements classification (Functional vs. Non-functional) |
| **Benchmark** | PROMISE-NFR (`data/PROMISE.txt`, 625 requirements) |
| **Seed prompts** | 100 few-shot definition pairs (`data/seed_definitions.csv`) |
| **Controlled variants** | 9,000 paraphrases (100 seeds × 30 linguistic metrics × 3 targets: minimize / equal / maximize) |
| **Linguistic features** | 124 Profiling-UD descriptors per prompt |
| **Evaluated LLMs** | Qwen2-7B, Falcon3-7B, Granite-3.2-8B, Ministral-8B, Llama-3-8B (Stage 2 classification) |
| **Targets (RQ1)** | `Avg_Precision`, `Avg_Recall`, `Average_F1`, `Average_F2` |
| **Models (RQ1)** | Decision Tree, Linear SVM, Random Forest, Gradient Boosting, MLP |
| **Analysis** | 10-fold stratified CV; permutation test on \(R^2\); permutation (and MLP SHAP) feature importance |

## Repository layout

```
.
├── README.md
├── LICENSE.txt
├── code/
│   ├── 01_linguistic_variation.ipynb      # Stage 1: controlled paraphrasing (Ollama)
│   ├── 02_linguistic_profiling.ipynb      # Stage 1: export texts for Profiling-UD
│   ├── 02b_process_linguistic_profiling_files.ipynb  # Post-process Profiling-UD output
│   ├── 03_variability_analysis.ipynb      # Stage 1: variability boxplots & summary
│   ├── 04_requirements_classification.ipynb  # Stage 2: LLM classification on PROMISE
│   ├── 05_regression_modelling.ipynb      # Stage 2: regression & importance (RQ1–RQ2)
│   └── prompts.py                         # Classification prompt templates
└── data/
    ├── seed_definitions.csv               # 100 seed definition pairs (semicolon-separated)
    ├── seed_definitions_with_linguistic_variation.csv  # 9,000 variants + correctness columns
    ├── PROMISE.txt                        # Classification benchmark
    ├── group_features.json                # Full Profiling-UD feature families
    ├── group_features_raw_tree_verb_sub.json  # 30 metrics used for controlled paraphrasing
    ├── profiling-legend.txt               # Metric descriptions for paraphrasing prompts
    ├── seed_linguistic_profile.csv        # Baseline linguistic profiles (100 seeds, tab-separated)
    ├── seed_linguistic_profile_f.csv      # Filtered baseline profiles (comma-separated)
    ├── linguistic_profile.csv             # Raw Profiling-UD export (tab-separated)
    ├── linguistic_profile_f.csv           # Merged profiles for all variants (9,000 rows)
    ├── seed_definitions/                  # Per-variant `.txt` files for Profiling-UD (regenerate with `02`)
    └── linguistic_variation_analysis/     # Stage 1 figures and `summary_statistics.csv`
```

Paper figures under `figures/` are not bundled here; notebook `03` regenerates variability plots into `data/linguistic_variation_analysis/`.

## Software requirements

- **Python** 3.10+
- **Jupyter** (run notebooks from `code/` so relative paths resolve)
- **Stage 1 generation:** [Ollama](https://ollama.com/) with `qwen3:32b` (or adjust `model` in `01_linguistic_variation.ipynb`)
- **Linguistic profiling:** [Profiling-UD](http://linguistic-profiling.italianlp.it/) (web upload; not automated in-repo)
- **Stage 2 classification:** Hugging Face `transformers`, `torch`, GPU recommended (`04_requirements_classification.ipynb`)
- **Stage 2 regression:** `scikit-learn`, `shap`, `matplotlib`, `seaborn` (`05_regression_modelling.ipynb`)

Install core dependencies (see also the first cells of each notebook):

```bash
pip install pandas numpy scikit-learn tqdm matplotlib seaborn shap
pip install transformers torch accelerate   # only for notebook 04
```

## Processing pipeline

Run notebooks **in order** from the `code/` directory. Each notebook’s parameter cell lists input/output paths.

| Step | Notebook | Paper section | Role |
|------|----------|---------------|------|
| 1 | `01_linguistic_variation.ipynb` | Stage 1 – Controlled prompt generation | Paraphrase seed definitions with Ollama; writes `data/seed_definitions_with_linguistic_variation.csv` |
| 2 | `02_linguistic_profiling.ipynb` | Stage 1 – Linguistic feature extraction (prep) | One `.txt` per variant under `data/seed_definitions/` |
| — | *Profiling-UD (external)* | Stage 1 | Upload zipped texts; download profile → save as `data/linguistic_profile.csv` |
| 2b | `02b_process_linguistic_profiling_files.ipynb` | Stage 1 | Filter/join profiles → `data/linguistic_profile_f.csv` |
| 3 | `03_variability_analysis.ipynb` | Results – Linguistic variability | Boxplots vs. baseline; quantitative controllability summary |
| 4 | `04_requirements_classification.ipynb` | Stage 2 – LLM evaluation | Classify all PROMISE requirements per variant; fills correctness columns in the variations CSV |
| 5 | `05_regression_modelling.ipynb` | Stage 2 – Regression & RQ1/RQ2 | Merge profiles + metrics; CV, permutation tests, feature importance |

### Stage 1 details

- **Controlled paraphrasing** (`01`): Varies 30 metrics in `group_features_raw_tree_verb_sub.json` across `minimize`, `equal`, `maximize`. Definitions use the `functional_def || non_functional_def` format.
- **Profiling** (`02` → Profiling-UD → `02b`): Produces one linguistic feature vector per variant. `linguistic_profile_f.csv` is the main input for downstream analysis (9,000 rows when the full run is complete).
- **Variability** (`03`): Compares distributions of the 30 targeted metrics against `seed_linguistic_profile_f.csv`. Outputs plots in `data/linguistic_variation_analysis/` and effectiveness statistics (paper: directional success rates, IQR gain).

### Stage 2 details

- **Classification** (`04`): Uses prompts in `prompts.py` (adapted from Zadenoori et al.). Each row of `seed_definitions_with_linguistic_variation.csv` supplies class definitions; the notebook scores all PROMISE items and writes precision/recall/F1/F2 columns incrementally.
- **Regression** (`05`): Merges on `Variation_Metric`/`Metric`, `Variation_Range`/`Metric_Range`, `LLM`, `Run`, `Iteration`. Trains regressors with features \(X \in \mathbb{R}^{124}\) and targets \(y \in \{\text{F1}, \text{F2}, P, R\}\). Produces cross-validated \(R^2\), MAE, RMSE, permutation significance, family-subset analysis, and importance rankings for RQ2.

**Note:** Some cells in `05` reference absolute paths from the authors’ machine for saved tuning parameters and figure exports. Update `SAVED_TUNING_PARAMS_PATH` and `out_dir` if you re-run those optional cells.

## Reproducing without re-running heavy steps

The package includes **precomputed artifacts** for analysis-focused replication:

| Artifact | Rows (full study) | Used by |
|----------|-------------------|---------|
| `seed_definitions_with_linguistic_variation.csv` | 9,000 | `03`, `04`, `05` |
| `linguistic_profile_f.csv` | 9,000 | `03`, `05` |
| `linguistic_variation_analysis/` | — | Paper Fig. linguistic variability |

To **reproduce RQ1/RQ2 analyses only**, run `05_regression_modelling.ipynb` after verifying the two CSV files above are present (skip `01`, `02`, Profiling-UD, and `04` if correctness columns are already filled).

To **reproduce variability results only**, run `03_variability_analysis.ipynb` (requires `linguistic_profile_f.csv` and `seed_linguistic_profile_f.csv`).

To **regenerate paraphrases**, run `01` (requires Ollama). To **recompute correctness metrics**, run `04` (requires GPU time for five LLMs × 9,000 prompts × 625 requirements — very costly).

## Key configuration knobs

| Notebook | Parameter | Default / note |
|----------|-----------|----------------|
| `01` | `input_excel`, `output_csv` | `seed_definitions.csv` → `seed_definitions_with_linguistic_variation.csv` |
| `01` | `model` | `qwen3:32b` via Ollama |
| `01` | `n_variations_per_metric` | Paper: 1 per range (3 per metric); increase for robustness |
| `02` | `input_file` | `seed_definitions_with_linguistic_variation.csv` |
| `03` | `input_csv` | `linguistic_profile_f.csv` |
| `04` | `INPUT_CSV` | Same variations file; updates correctness columns in place |
| `05` | `profiling_path`, `metrics_path` | `linguistic_profile_f.csv`, `seed_definitions_with_linguistic_variation.csv` |

CSV encodings: `seed_definitions.csv` is **semicolon-separated, Windows-1252**; most other CSVs are **UTF-8, comma-separated**. Notebook `02` includes `load_input_csv()` to handle both.

## Research questions mapped to outputs

- **RQ1 (predictive feasibility):** `05` — CV \(R^2\), MAE, RMSE per model and target; permutation \(q\)-values; family-subset \(R^2\) (paper Table family contribution).
- **RQ2 (predictor relevance):** `05` — permutation importance rankings; optional cross-LLM and group-level plots. `03` — metric-level controllability table for the generation stage.

## Data formats

- **`seed_definitions_with_linguistic_variation.csv`:** One row per variant; columns include `Description` (two definitions separated by `||`), `Variation_Metric`, `Variation_Range`, correctness metrics (after `04`), and optional efficiency columns.
- **`linguistic_profile_f.csv`:** Profiling-UD features plus keys `Metric`, `Metric_Range`, `LLM`, `Run`, `Iteration`, `Filename`.
- **`PROMISE.txt`:** Two columns — label (`F` / `NF`) and requirement text (comma-separated; clean with notebook `04`).

## License

See `LICENSE.txt` (GNU GPL v3).

## Citation

If you use this package, please cite the paper (citation to be added upon publication).
