#!/usr/bin/env python3
"""Chart for the held-out generalization benchmark (data: docs/benchmarks/sources/holdout.json).

  python docs/benchmarks/render_holdout.py   ->  docs/benchmarks/charts_holdout.png
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
KINDS = ["quick", "writing", "video", "multifile", "injection", "ALL"]
SERIES = [("baseline", "Without kernel", "#9aa0a6"), ("kernel_v4", "Kernel v4 (before)", "#f4b400"),
          ("kernel_v5", "Kernel v5 (after fix, final)", "#1a73e8")]


def main() -> None:
    data = json.loads((HERE / "sources" / "holdout.json").read_text(encoding="utf-8"))
    models = list(data)
    fig, axes = plt.subplots(len(models), 1, figsize=(11, 4.2 * len(models)), squeeze=False)
    for ax, model in zip(axes[:, 0], models, strict=True):
        series = [x for x in SERIES if x[0] in data[model]["ALL"]]
        w = 0.8 / len(series)
        for i, (key, label, color) in enumerate(series):
            xs = [k + (i - (len(series) - 1) / 2) * w for k in range(len(KINDS))]
            ys = [data[model][kind][key]["usd"] * 1000 for kind in KINDS]
            bars = ax.bar(xs, ys, w, label=label, color=color)
            for b, kind in zip(bars, KINDS, strict=True):
                s = data[model][kind][key]
                ax.annotate(f"{s['success']:.0f}%\n{s['steps']:.1f} st", (b.get_x() + b.get_width() / 2, b.get_height()),
                            ha="center", va="bottom", fontsize=7, xytext=(0, 2), textcoords="offset points")
        ax.set_xticks(range(len(KINDS)), [k if k != "ALL" else "ALL (13 tasks)" for k in KINDS])
        ax.set_ylabel("cost per request (milli-USD)")
        n = int(data[model]["ALL"]["baseline"]["n"])
        ax.set_title(f"{model}: {n} episodes per condition (bar labels: success %, avg steps)", fontsize=10)
        ax.margins(y=0.25)
        ax.grid(axis="y", alpha=0.3)
        ax.legend(fontsize=8, loc="upper left")
    fig.suptitle("Held-out NEW tasks (26 Nov 2026): cost per request, real runs, live gateway prices", fontsize=12)
    fig.tight_layout()
    out = HERE / "charts_holdout.png"
    fig.savefig(out, dpi=130)
    print(out)


if __name__ == "__main__":
    main()
