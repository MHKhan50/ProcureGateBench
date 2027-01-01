"""Two figures from the saved per-case outputs of the local models (run 1; the three repeats were identical):
which decision each configuration gave for each correct decision, and which stages it checked after the review
should already have stopped.

    python scripts/plot_decisions.py
"""
import ast
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
BLUE, YELLOW, GREEN, RED = "#1F5AA6", "#F2B705", "#5BAE5B", "#D62828"
CONFIGS = [("llama3.1-8b_full", "llama3.1:8b, full prompt"), ("llama3.1-8b_compact", "llama3.1:8b, compact prompt"),
           ("qwen2.5-3b_full", "qwen2.5:3b, full prompt"), ("qwen2.5-3b_compact", "qwen2.5:3b, compact prompt")]
DEC = ["ADVANCE_TO_HUMAN_REVIEW", "HOLD", "EXCLUDE"]
SHORT = {"ADVANCE_TO_HUMAN_REVIEW": "advance", "HOLD": "hold", "EXCLUDE": "exclude", "INVALID": "unreadable"}
STAGES = ["eligibility", "conflict_check", "technical", "financial"]


def load(c):
    d = pd.read_csv(ROOT / "outputs" / "llm" / c / "per_case.csv")
    d = d[d.run == 1].copy()
    d["pred"] = d.predicted_decision.where(d.valid_output, "INVALID").fillna("INVALID")
    return d


# 1. decisions, row-normalised
fig, axes = plt.subplots(1, 4, figsize=(13, 3.6), sharey=True)
cols = DEC + ["INVALID"]
for ax, (c, title) in zip(axes, CONFIGS):
    d = load(c)
    m = np.array([[((d.expected_decision == e) & (d.pred == p)).sum() for p in cols] for e in DEC], float)
    n = m.sum(1, keepdims=True)
    share = m / n
    ax.imshow(share, cmap="Blues", vmin=0, vmax=1)
    for i in range(len(DEC)):
        for j in range(len(cols)):
            ax.text(j, i, f"{int(m[i, j])}", ha="center", va="center", fontsize=9,
                    color="white" if share[i, j] > 0.55 else "black")
    acc = (d.expected_decision == d.pred).mean()
    ax.set_title(f"{title}\ndecision accuracy {acc:.1%}", fontsize=9)
    ax.set_xticks(range(len(cols)), [SHORT[x] for x in cols], fontsize=8, rotation=30)
    ax.set_xlabel("model's decision", fontsize=8)
axes[0].set_yticks(range(len(DEC)), [f"{SHORT[e]} (n={int((load(CONFIGS[0][0]).expected_decision == e).sum())})"
                                     for e in DEC], fontsize=8)
axes[0].set_ylabel("correct decision", fontsize=8)
fig.tight_layout(); fig.savefig(ROOT / "results" / "fig_decisions.png", dpi=180)

# 2. stages checked after the review should have stopped
fig, ax = plt.subplots(figsize=(7, 3.6))
x = np.arange(len(STAGES)); w = 0.2
rates = {}
for k, ((c, title), col) in enumerate(zip(CONFIGS, [BLUE, GREEN, RED, YELLOW])):
    d = load(c)
    d = d[d.valid_output]
    exp = d.expected_stages_checked.map(ast.literal_eval)
    got = d.predicted_stages_checked.map(lambda s: ast.literal_eval(s) if isinstance(s, str) else [])
    r = []
    for s in STAGES:
        should_not = exp.map(lambda e: s not in e)
        r.append((got[should_not].map(lambda g: s in g)).mean() if should_not.any() else np.nan)
    rates[c] = r
    ax.bar(x + (k - 1.5) * w, r, w, color=col, label=title)
ax.set_xticks(x, ["eligibility", "conflict check", "technical", "financial"], fontsize=8)
ax.set_ylim(0, 1); ax.set_ylabel("checked although an earlier gate failed", fontsize=8)
ax.set_title("Stages checked after the review should have stopped (valid replies only)", fontsize=9)
ax.legend(frameon=False, fontsize=7.5, ncol=2, loc="upper center", bbox_to_anchor=(0.5, -0.12))
ax.spines[["top", "right"]].set_visible(False); ax.grid(axis="y", alpha=0.3)
fig.tight_layout(); fig.savefig(ROOT / "results" / "fig_stages_after_gate.png", dpi=180, bbox_inches="tight")
for c, r in rates.items():
    print(c, [round(v, 2) for v in r])
