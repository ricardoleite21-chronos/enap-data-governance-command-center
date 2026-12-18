"""Render evidence from committed snapshot reports, not invented KPI values."""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

root = Path(__file__).resolve().parents[1]
summary = json.loads((root / "artifacts/summary.json").read_text())
metrics = pd.read_csv(root / "artifacts/rule_metrics.csv")
schools = pd.read_csv(root / "artifacts/mart_school.csv").sort_values("accepted")
fig = plt.figure(figsize=(13, 7.6), facecolor="#F4F7FA", layout="constrained")
gs = fig.add_gridspec(3, 4, height_ratios=[0.7, 1.1, 2.9])
title = fig.add_subplot(gs[0, :])
title.axis("off")
title.text(0, .7, "Data Governance Command Center", fontsize=24, weight="bold", color="#153C57")
title.text(0, .18, f"Snapshot sintético • referência {summary['as_of']} • gate {summary['quality_gate']}",
           fontsize=11, color="#426178")
cards = [
    ("LINHAS RECEBIDAS", f"{summary['raw_rows']:,}".replace(",", ".")),
    ("ACEITAS", f"{summary['accepted_rows']:,}".replace(",", ".")),
    ("QUARENTENA", f"{summary['quarantined_rows']:,}".replace(",", ".")),
    ("SCORE PONDERADO", f"{summary['weighted_quality_pct']:.2f}%".replace(".", ",")),
]
for i, (label, value) in enumerate(cards):
    ax = fig.add_subplot(gs[1, i])
    ax.set_facecolor("white")
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.text(.06, .72, label, transform=ax.transAxes, fontsize=10, color="#426178", weight="bold")
    ax.text(.06, .24, value, transform=ax.transAxes, fontsize=24, color="#087E8B", weight="bold")
ax = fig.add_subplot(gs[2, :2], facecolor="white")
colors = metrics["severity"].map({"BLOCK": "#CF5A51", "WARN": "#E9A23B"})
bars = ax.bar(metrics["id"], metrics.failed, color=colors, width=.7)
ax.bar_label(bars, color="#153C57", fontsize=9, padding=2)
ax.set_title("Violações por regra", loc="left", color="#153C57", weight="bold")
ax.set_ylabel("Linhas")
ax.set_ylim(0, max(metrics.failed) * 1.2)
ax.grid(axis="y", alpha=.16)
ax.set_axisbelow(True)
ax2 = fig.add_subplot(gs[2, 2:], facecolor="white")
bars = ax2.barh(schools.school_name, schools.accepted, color="#087E8B")
ax2.bar_label(bars, color="#153C57", fontsize=9, padding=3)
ax2.set_title("Matrículas aceitas por escola", loc="left", color="#153C57", weight="bold")
ax2.set_xlabel("Matrículas")
ax2.set_xlim(0, max(schools.accepted) * 1.18)
ax2.grid(axis="x", alpha=.16)
ax2.set_axisbelow(True)
for axis in [ax, ax2]:
    for spine in ["top", "right", "left", "bottom"]:
        axis.spines[spine].set_visible(False)
fig.savefig(root / "docs/assets/quality-report.png", dpi=150)
