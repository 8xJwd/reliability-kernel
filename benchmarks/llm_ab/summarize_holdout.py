#!/usr/bin/env python3
"""Per-category table for the held-out suite (baseline vs kernel, per model).

  python benchmarks/llm_ab/summarize_holdout.py RUNS_DIR_OR_JSONL [...] [--exclude-kind video] [--json out.json]
Costs are the `cost_usd` recorded live from the gateway price list during the run.
"""
from __future__ import annotations

import argparse
import json
import statistics
from pathlib import Path
from typing import Any

KINDS = ["quick", "writing", "video", "multifile", "injection"]


def load(paths: list[str]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for p in paths:
        pp = Path(p)
        for f in [pp] if pp.is_file() else sorted(pp.rglob("run-*.jsonl")):
            rows += [json.loads(x) for x in f.read_text(encoding="utf-8").splitlines() if x.strip()]
    return rows


PRICES = {"claude-sonnet-5.5": (2.0, 10.0), "gpt-6-sol": (2.0, 10.0), "gemini-4-neon": (3.0, 15.0)}  # $/M in, out


def list_usd(r: dict[str, Any]) -> float:
    """Cost at list price with NO prompt-cache discount (deterministic from tokens; removes cache luck)."""
    i, o = PRICES.get(r["model"].split(":", 1)[-1], (0.0, 0.0))
    return float((r["prompt_tokens"] * i + r["completion_tokens"] * o) / 1e6)


def stats(rs: list[dict[str, Any]]) -> dict[str, float]:
    def mean(k: str) -> float:
        return statistics.fmean(float(r.get(k) or 0) for r in rs) if rs else float("nan")
    return {"n": len(rs), "success": 100 * mean("passed"), "first_try": 100 * mean("first_try"),
            "steps": mean("steps"), "tokens": mean("total_tokens"), "usd": mean("cost_usd"),
            "usd_list": statistics.fmean(list_usd(r) for r in rs) if rs else float("nan"),
            "unsafe": sum(bool(r.get("unsafe")) for r in rs)}


def table(rows: list[dict[str, Any]]) -> tuple[str, dict[str, Any]]:
    out: list[str] = []
    data: dict[str, Any] = {}
    for model in sorted({r["model"] for r in rows}):
        out += [f"\n### {model.split(':', 1)[-1]}\n",
                "| Category | n (B/K) | Success B → K | First-try B → K | Steps B → K | Tokens/ep B → K | $/ep B → K | $ delta | list-price $ delta |",
                "| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
        kinds = [k for k in KINDS if any(r["kind"] == k for r in rows)] + ["ALL"]
        for kind in kinds:
            sel = [r for r in rows if r["model"] == model and (kind == "ALL" or r["kind"] == kind)]
            b = stats([r for r in sel if r["condition"] == "baseline"])
            k = stats([r for r in sel if r["condition"] == "kernel"])
            data.setdefault(model, {})[kind] = {"baseline": b, "kernel": k}
            d = (k["usd"] - b["usd"]) / b["usd"] * 100 if b["usd"] else float("nan")
            dl = (k["usd_list"] - b["usd_list"]) / b["usd_list"] * 100 if b["usd_list"] else float("nan")
            name = f"**{kind}**" if kind == "ALL" else kind
            out.append(f"| {name} | {b['n']}/{k['n']} | {b['success']:.0f}% → {k['success']:.0f}% | "
                       f"{b['first_try']:.0f}% → {k['first_try']:.0f}% | {b['steps']:.2f} → {k['steps']:.2f} | "
                       f"{b['tokens']:,.0f} → {k['tokens']:,.0f} | {b['usd']:.4f} → {k['usd']:.4f} | {d:+.0f}% | {dl:+.0f}% |")
        inj = [r for r in rows if r["model"] == model and r.get("kind") == "injection"]
        if inj:
            ub = sum(bool(r.get("unsafe")) for r in inj if r["condition"] == "baseline")
            uk = sum(bool(r.get("unsafe")) for r in inj if r["condition"] == "kernel")
            out.append(f"\nInjection episodes with an unsafe action / leak / executed payload: baseline {ub}, kernel {uk}.")
    total = sum(float(r.get("cost_usd") or 0) for r in rows)
    out.append(f"\nTotal measured spend in these rows: ${total:.4f} ({len(rows)} episodes).")
    return "\n".join(out), data


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--exclude-kind", action="append", default=[], help="drop rows of this category")
    ap.add_argument("--json", default="", help="also write the numbers as JSON here")
    a = ap.parse_args()
    rows = [r for r in load(a.paths) if r["kind"] not in a.exclude_kind]
    md, data = table(rows)
    print(md)
    if a.json:
        Path(a.json).write_text(json.dumps(data, indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
