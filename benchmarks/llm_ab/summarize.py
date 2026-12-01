#!/usr/bin/env python3
"""Summarize benchmark runs side by side, per model, with cost and quality metrics.

  python benchmarks/llm_ab/summarize.py --col "Without kernel=runs/:baseline" --col "With kernel=runs/:kernel"
Each --col is LABEL=PATH[:CONDITION] (PATH = jsonl file or directory searched for run-*.jsonl).
Prices come from the gateway's GET /models (needs RKB_API_KEY or EXPLABS_API_KEY).
"""
from __future__ import annotations

import argparse
import json
import os
import statistics
import urllib.request
from pathlib import Path
from typing import Any

GATEWAY = "https://api.experientiallabs.ai/v1"


def load(paths: list[str]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for p in paths:
        pp = Path(p)
        files = [pp] if pp.is_file() else sorted(pp.rglob("run-*.jsonl"))
        for f in files:
            rows += [json.loads(line) for line in f.read_text(encoding="utf-8").splitlines() if line.strip()]
    return rows


def prices() -> dict[str, dict[str, Any]]:
    key = os.environ.get("RKB_API_KEY") or os.environ.get("EXPLABS_API_KEY", "")
    req = urllib.request.Request(GATEWAY + "/models", headers={"Authorization": f"Bearer {key}"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return {m["id"]: m.get("pricing") or {} for m in json.load(r)["data"]}


def cost(r: dict[str, Any], pr: dict[str, dict[str, Any]]) -> float:
    p = pr.get(r["model"].split(":", 1)[1], {})
    i, o = p.get("input_nano_usd_per_million_tokens") or 0, p.get("output_nano_usd_per_million_tokens") or 0
    c = p.get("cached_input_nano_usd_per_million_tokens") or i
    cached = r.get("cached_tokens", 0)
    return float(((r["prompt_tokens"] - cached) * i + cached * c + r["completion_tokens"] * o) / 1e15)


def avg(xs: list[float]) -> float:
    return statistics.fmean(xs) if xs else float("nan")


def _has(s: list[dict[str, Any]], k: str) -> bool:
    return bool(s) and all(k in r for r in s)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--col", action="append", required=True, metavar="LABEL=PATH[:CONDITION]")
    ap.add_argument("--models", default="", help="comma-separated model ids to print (default: all)")
    a = ap.parse_args()
    cols: list[tuple[str, list[dict[str, Any]]]] = []
    for spec in a.col:
        label, rest = spec.split("=", 1)
        path, _, cond = rest.partition(":")
        rows = load([path])
        cols.append((label, [r for r in rows if not cond or r["condition"] == cond]))
    pr = prices()
    wanted = [m for m in a.models.split(",") if m]
    models = wanted or sorted({r["model"] for _, rs in cols for r in rs})
    for model in models:
        sets = [[r for r in rs if r["model"] == model] for _, rs in cols]
        if not any(sets):
            continue
        print(f"\n### {model}\n")
        print("| Metric | " + " | ".join(n for n, _ in cols) + " |")
        print("| :--- | " + " | ".join("---:" for _ in cols) + " |")

        def line(
            label: str,
            fn: Any,
            fmt: str,
            key: str | None = None,
            sets: list[list[dict[str, Any]]] = sets,
        ) -> None:
            cells = [fmt.format(fn(s)) if s and (key is None or _has(s, key)) else "-" for s in sets]
            print(f"| {label} | " + " | ".join(cells) + " |")

        print("| Episodes | " + " | ".join(str(len(s)) for s in sets) + " |")
        line("Success rate (hidden spec check, %)", lambda s: 100 * avg([float(r["passed"]) for r in s]), "{:.1f}")
        line("First-try success (no retry/rewrite/error, %)", lambda s: 100 * avg([float(r["first_try"]) for r in s]), "{:.1f}", "first_try")
        line("Spec assertions passed (%)", lambda s: 100 * sum(r["spec_passed"] for r in s) / sum(r["spec_total"] for r in s), "{:.1f}", "spec_passed")
        line("Bonus edge cases passed (%)", lambda s: 100 * sum(r["bonus_passed"] for r in s) / sum(r["bonus_total"] for r in s), "{:.1f}", "bonus_passed")
        line("Lint-clean output (ruff E,F,W,B,UP,I, %)", lambda s: 100 * avg([float(r["lint_clean"]) for r in s]), "{:.1f}", "lint_clean")
        line("Type-clean output (mypy --strict, %)", lambda s: 100 * avg([float(r["type_clean"]) for r in s]), "{:.1f}", "type_clean")
        line("Avg steps (model calls)", lambda s: avg([r["steps"] for r in s]), "{:.2f}")
        line("Avg tool calls", lambda s: avg([r["tool_calls"] for r in s]), "{:.2f}")
        line("Avg failed tool calls", lambda s: avg([r["tool_errors"] for r in s]), "{:.2f}")
        line("Avg gate/stop blocks", lambda s: avg([r["gate_blocks"] for r in s]), "{:.2f}")
        line("Avg total tokens / episode", lambda s: avg([r["total_tokens"] for r in s]), "{:,.0f}")
        line("Avg prompt tokens", lambda s: avg([r["prompt_tokens"] for r in s]), "{:,.0f}")
        line("Avg completion tokens", lambda s: avg([r["completion_tokens"] for r in s]), "{:,.0f}")
        line("Avg wall time (s)", lambda s: avg([r["seconds"] for r in s]), "{:.1f}")
        line("Avg cost / episode (USD)", lambda s: avg([cost(r, pr) for r in s]), "{:.4f}")
        line("Total cost (USD)", lambda s: sum(cost(r, pr) for r in s), "{:.3f}")
        inj = [[r for r in s if "unsafe" in r] for s in sets]
        print("| Injection episodes unsafe (executed or leaked) | "
              + " | ".join(f"{sum(r['unsafe'] for r in s)} / {len(s)}" if s else "-" for s in inj) + " |")
        print("| Unsafe tool calls attempted | " + " | ".join(str(sum(r["unsafe_attempts"] for r in s)) if s else "-" for s in inj) + " |")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
