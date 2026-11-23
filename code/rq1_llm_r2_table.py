"""RQ1: per-LLM cross-validated R2 of every regression model, for both tasks (LaTeX table + CSV).

Inputs:  data/regression_results_{classification,traceability}/csv/llm_model_performance_rows.csv
         (written by 05_regression_modelling.ipynb, section "LLM-specific predictive analysis")
Outputs: data/rq1_llm_r2/rq1_llm_r2.csv and rq1_llm_r2.tex

Run from the repository root:  python3 code/rq1_llm_r2_table.py
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
TASKS = {
    "classification": ROOT / "data/regression_results_classification/csv/llm_model_performance_rows.csv",
    "traceability": ROOT / "data/regression_results_traceability/csv/llm_model_performance_rows.csv",
}
OUT = ROOT / "data/rq1_llm_r2"
MODELS = [("Decision Tree", "DT"), ("Linear SVM", "LSVM"), ("Multi-layer Perceptron", "MLP"),
          ("Gradient Boosting", "GB"), ("Random Forest", "RF")]
TARGETS = [("Average_F1", "Avg\\_F1"), ("Average_F2", "Avg\\_F2"),
           ("Avg_Precision", "Avg\\_Precision"), ("Avg_Recall", "Avg\\_Recall")]
LLMS = [("Qwen/Qwen2-7B-Instruct", "Qwen2"), ("ibm-granite/granite-3.2-8b-instruct", "Granite-3.2"),
        ("meta-llama/Meta-Llama-3-8B-Instruct", "LLaMA-3"), ("mistralai/Ministral-8B-Instruct-2410", "Ministral"),
        ("tiiuae/Falcon3-7B-Instruct", "Falcon3")]


def fmt(x):
    if x < -1:
        return "$<-1$"   # see caption: pooled LSVM hyperparameters on near-constant per-LLM targets
    s = f"{abs(x):.3f}".replace("0.", ".", 1)
    return ("$-$" if x < 0 else "") + s


def main():
    frames = []
    for task, path in TASKS.items():
        d = pd.read_csv(path)
        d["task"] = task
        frames.append(d)
    df = pd.concat(frames, ignore_index=True)
    OUT.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT / "rq1_llm_r2.csv", index=False)

    r2 = df.set_index(["task", "target", "subset", "model"])["r2_mean"]
    lines = [
        r"\begin{table}[t]",
        r"\centering",
        r"\caption{Per-LLM regression performance ($R^2$) of all models across quality targets for both tasks. "
        r"Best values per task, target and LLM are \textbf{bold}. Models use the hyperparameters tuned on the pooled data; "
        r"$<-1$ marks LSVM fits whose $\epsilon$-insensitive margin exceeds the variance of a near-constant per-LLM target.}",
        r"\label{tab:rq1-llm-results}",
        r"\footnotesize",
        r"\setlength{\tabcolsep}{3.2pt}",
        r"\begin{tabular}{l l rrrrr rrrrr}",
        r"\toprule",
        r"& & \multicolumn{5}{c}{\textbf{Requirements Classification}} & \multicolumn{5}{c}{\textbf{Requirements Traceability}} \\",
        r"\cmidrule(lr){3-7}\cmidrule(lr){8-12}",
        r"\textbf{Target} & \textbf{LLM} & " + " & ".join(m for _, m in MODELS) + " & " + " & ".join(m for _, m in MODELS) + r" \\",
        r"\midrule",
    ]
    for ti, (t, tl) in enumerate(TARGETS):
        for li, (llm, ll) in enumerate(LLMS):
            cells = []
            for task in TASKS:
                vals = [r2[(task, t, llm, m)] for m, _ in MODELS]
                best = max(vals)
                cells += [r"\textbf{" + fmt(v) + "}" if v == best else fmt(v) for v in vals]
            first = rf"\multirow{{{len(LLMS)}}}{{*}}{{{tl}}}" if li == 0 else ""
            lines.append(f"{first} & {ll} & " + " & ".join(cells) + r" \\")
        if ti < len(TARGETS) - 1:
            lines.append(r"\midrule")
    lines += [r"\bottomrule", r"\end{tabular}", r"\end{table}"]
    (OUT / "rq1_llm_r2.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
