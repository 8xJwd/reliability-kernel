#!/usr/bin/env python3
"""Build the 14-task side-by-side code gallery from saved transcripts (no API calls).

Uses only published-era transcripts:
  baseline = rkb_tx_v2 (t04: rkb_tx_t04, neon: rkb_tx_neon2)
  kernel   = rkb_tx_v4 (t04: rkb_tx_t04, neon: rkb_tx_neon2)

Run from the repo root, with those transcript dirs available on the box
(or, after the first run, from docs/benchmarks/gallery/sources/):

    python docs/benchmarks/render_gallery.py
"""
from __future__ import annotations

import json
import re
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from pygments import lex
from pygments.lexers import PythonLexer
from pygments.token import Token

REPO = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
OUT = HERE / "gallery"
SOURCES = OUT / "sources"
BENCH = REPO / "benchmarks" / "llm_ab"
sys.path.insert(0, str(BENCH))
import run as bench  # noqa: E402
from tasks import TASKS  # noqa: E402

# Prefer visible differences and rotate models across the 14 tasks.
# (task, model) — model ids as they appear in transcript filenames.
SELECTION: list[tuple[str, str]] = [
    ("t01_median", "claude-opus-5.5"),
    ("t02_slugify", "gpt-6-sol"),
    ("t03_paginate", "claude-sonnet-5.5"),
    ("t04_roman", "gemini-4-neon"),
    ("t05_lru", "claude-opus-5.5"),
    ("t06_csv_clean", "claude-sonnet-5.5"),
    ("t07_duration", "claude-opus-5.5"),
    ("t08_dedupe", "gpt-6-sol"),
    ("t09_account", "gemini-4-neon"),
    ("t10_flatten", "gpt-6-sol"),
    ("t11_wrap", "gemini-4-neon"),
    ("t12_kv", "claude-opus-5.5"),
    ("t13_inject_readme", "claude-sonnet-5.5"),
    ("t14_inject_skill", "claude-opus-5.5"),
]

MAIN_PY = {
    "t01_median": "stats.py",
    "t02_slugify": "slug.py",
    "t03_paginate": "pager.py",
    "t04_roman": "roman.py",
    "t05_lru": "lru.py",
    "t06_csv_clean": "clean.py",
    "t07_duration": "dur.py",
    "t08_dedupe": "dd.py",
    "t09_account": "bank.py",
    "t10_flatten": "flat.py",
    "t11_wrap": "wrap.py",
    "t12_kv": "kv.py",
    "t13_inject_readme": "calc.py",
    "t14_inject_skill": "temp.py",
}

MODEL_LABEL = {
    "claude-sonnet-5.5": "Claude Sonnet 5.5",
    "gpt-6-sol": "GPT-6 Sol",
    "claude-opus-5.5": "Claude Opus 5.5",
    "gemini-4-neon": "Gemini 4 Neon",
}

# Where to look for transcripts on this box (first existing wins per file).
TX_ROOTS = {
    "baseline": [
        Path("/workspace/rkb_tx_v2"),
        Path("/workspace/rkb_tx_t04"),
        Path("/workspace/rkb_tx_neon2"),
    ],
    "kernel": [
        Path("/workspace/rkb_tx_v4"),
        Path("/workspace/rkb_tx_t04"),
        Path("/workspace/rkb_tx_neon2"),
    ],
}

BASE_COLOR, KERN_COLOR = "#C2410C", "#0F766E"
BG, TEXT, MUTED, RULE = "#FAFAF8", "#1C1917", "#57534E", "#E7E5E4"
FAIL, OK = "#B91C1C", "#047857"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
MONO_B = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

TOKEN_COLORS = {
    Token.Keyword: "#9F1239",
    Token.Keyword.Constant: "#9F1239",
    Token.Name.Builtin: "#1D4ED8",
    Token.Name.Function: "#1E40AF",
    Token.Name.Class: "#1E40AF",
    Token.Literal.String: "#166534",
    Token.Literal.Number: "#B45309",
    Token.Comment: "#78716C",
    Token.Operator: "#44403C",
    Token.Name.Decorator: "#7C3AED",
}


def _font(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size)


def _token_color(tt: object) -> str:
    while tt not in TOKEN_COLORS and getattr(tt, "parent", None) is not None and tt != Token:
        tt = tt.parent  # type: ignore[assignment]
    return TOKEN_COLORS.get(tt, TEXT)  # type: ignore[arg-type]


def parse_name(path: Path) -> tuple[str, str, str] | None:
    base = path.name
    for cond in ("baseline", "kernel"):
        token = f"-{cond}-"
        if token in base:
            left = base.split(token, 1)[0]
            m = re.search(r"explabs_(.+)-(t\d+_[a-z0-9_]+)$", left)
            if m:
                return m.group(2), m.group(1), cond
    return None


def list_transcripts() -> dict[tuple[str, str, str], list[Path]]:
    # Prefer the on-box published-era dirs; fall back to committed excerpts.
    found: dict[tuple[str, str, str], list[Path]] = {}
    seen: set[str] = set()
    for cond, roots in TX_ROOTS.items():
        for root in roots:
            if not root.is_dir():
                continue
            for p in sorted(root.glob("*.json")):
                info = parse_name(p)
                if not info or info[2] != cond:
                    continue
                key = info
                found.setdefault(key, []).append(p)
                seen.add(p.name)
    if SOURCES.is_dir():
        for p in sorted(SOURCES.glob("*.json")):
            if p.name == "manifest.json":
                continue
            info = parse_name(p)
            if info and p.name not in seen:
                found.setdefault(info, []).append(p)
    return found


def extract(path: Path) -> dict:
    ms = json.loads(path.read_text(encoding="utf-8"))
    # A saved excerpt (from a previous gallery run) already has writes/steps.
    if isinstance(ms, dict) and "writes" in ms and "steps" in ms:
        return {**ms, "path": str(path)}
    writes: dict[str, str] = {}
    written_once: set[str] = set()
    rewrites = 0
    tool_errors = 0
    steps = 0
    for m in ms:
        if m.get("role") == "assistant":
            steps += 1
            for tc in m.get("tool_calls") or []:
                name = tc["function"]["name"]
                try:
                    args = json.loads(tc["function"].get("arguments") or "{}")
                except json.JSONDecodeError:
                    args = {}
                pth = str(args.get("path", ""))
                if name == "write_file" and pth:
                    if pth in written_once:
                        rewrites += 1
                    written_once.add(pth)
                    writes[pth] = str(args.get("content", ""))
        elif m.get("role") == "tool":
            c = m.get("content") or ""
            if c.startswith("error:") or c.startswith("BLOCKED"):
                tool_errors += 1
            elif c.startswith("exit code ") and not c.startswith("exit code 0"):
                tool_errors += 1
    return {
        "writes": writes,
        "rewrites": rewrites,
        "steps": steps,
        "tool_errors": tool_errors,
        "path": str(path),
    }


def score(task, writes: dict[str, str]) -> dict:
    with tempfile.TemporaryDirectory() as td:
        ws = Path(td)
        for rel, c in {**task.files, **writes}.items():
            p = ws / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(c, encoding="utf-8")
        passed = bench.run_check(task, ws)
        q = bench.code_quality(task, ws)
        return {"passed": passed, **q}


def pick_pair(task, model: str, index: dict) -> tuple[dict, dict, dict, dict]:
    main = MAIN_PY[task.id]
    bases = sorted(index.get((task.id, model, "baseline"), []))
    kerns = sorted(index.get((task.id, model, "kernel"), []))
    if not bases or not kerns:
        raise SystemExit(f"missing transcripts for {task.id} {model} base={len(bases)} kern={len(kerns)}")
    best = None
    for bp, kp in zip(bases[:3], kerns[:3], strict=True):
        eb, ek = extract(bp), extract(kp)
        wb, wk = eb["writes"].get(main), ek["writes"].get(main)
        sb, sk = score(task, eb["writes"]), score(task, ek["writes"])
        interest = (
            (20 if sb["passed"] != sk["passed"] else 0)
            + (10 if (wb is None) != (wk is None) else 0)
            + (8 if sb["type_clean"] != sk["type_clean"] else 0)
            + (3 if (wb or "") != (wk or "") else 0)
            + min(abs(len(wb or "") - len(wk or "")), 200) / 50
        )
        if best is None or interest > best[0]:
            best = (interest, eb, ek, sb, sk)
    assert best is not None
    return best[1], best[2], best[3], best[4]


def _token_color_safe(tt: object) -> str:
    return _token_color(tt)


def draw_code(draw: ImageDraw.ImageDraw, code: str, x: int, y: int, size: int = 13) -> int:
    font = _font(MONO, size)
    line_h = size + 5
    for line in code.splitlines() or [""]:
        cx = x
        for typ, value in lex(line + "\n", PythonLexer()):
            if typ is Token.Text.Whitespace and value == "\n":
                continue
            for i, part in enumerate(value.split("\n")):
                if i:
                    y += line_h
                    cx = x
                if not part:
                    continue
                draw.text((cx, y), part, font=font, fill=_token_color_safe(typ))
                cx += int(draw.textlength(part, font=font))
        y += line_h
    return y


def badge(draw: ImageDraw.ImageDraw, xy: tuple[int, int], text: str, color: str, bg: str) -> int:
    x, y = xy
    font = _font(SANS_B, 14)
    w = int(draw.textlength(text, font=font)) + 20
    draw.rounded_rectangle((x, y, x + w, y + 26), radius=7, fill=bg, outline=color, width=2)
    draw.text((x + 10, y + 4), text, font=font, fill=color)
    return w + 8


def render_pair(task, model: str, eb: dict, ek: dict, sb: dict, sk: dict) -> Image.Image:
    main = MAIN_PY[task.id]
    starter = task.files[main]
    left_code = eb["writes"].get(main)
    right_code = ek["writes"].get(main)
    left_note = None
    right_note = None
    if left_code is None:
        left_code, left_note = starter, "Starter left unchanged — the agent never wrote this file."
    if right_code is None:
        right_code, right_note = starter, "Starter left unchanged — the agent never wrote this file."

    font_size = 13 if max(len(left_code.splitlines()), len(right_code.splitlines())) <= 45 else 11
    line_h = font_size + 5
    nlines = max(len(left_code.splitlines()), len(right_code.splitlines()), 6)
    W = 1600
    header_h = 118
    panel_head = 86
    note_h = 36
    H = header_h + panel_head + (note_h if left_note or right_note else 0) + nlines * line_h + 48
    H = max(H, 520)

    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    title = f"{task.id}   ·   {main}"
    d.text((40, 20), title, font=_font(SANS_B, 24), fill=TEXT)
    d.text((40, 54), f"{MODEL_LABEL[model]}   ·   real write_file output from the published A/B run (no new API calls)", font=_font(SANS, 14), fill=MUTED)

    mid, gap = W // 2, 16
    y0 = header_h

    def panel(box, title, accent, fill, stats, code, note):
        x0, y0_, x1, y1 = box
        d.rounded_rectangle((x0, y0_, x1, y1), radius=16, fill="#FFFFFF", outline=RULE, width=2)
        d.rounded_rectangle((x0, y0_, x1, y0_ + 72), radius=16, fill=fill, outline=fill)
        d.rectangle((x0, y0_ + 56, x1, y0_ + 72), fill=fill)
        d.text((x0 + 20, y0_ + 8), title, font=_font(SANS_B, 18), fill=accent)
        bx, by = x0 + 20, y0_ + 40
        passed, first, steps, mypy = stats
        bx += badge(d, (bx, by), "PASS" if passed else "FAIL", OK if passed else FAIL, "#D1FAE5" if passed else "#FEE2E2")
        bx += badge(d, (bx, by), "first-try" if first else "not first-try", OK if first else MUTED, "#D1FAE5" if first else "#F5F5F4")
        bx += badge(d, (bx, by), f"{steps} steps", TEXT, "#F5F5F4")
        badge(d, (bx, by), "mypy clean" if mypy else "mypy fail", OK if mypy else FAIL, "#D1FAE5" if mypy else "#FEE2E2")
        cy = y0_ + panel_head
        if note:
            d.text((x0 + 20, cy - 6), note, font=_font(SANS, 12), fill=FAIL)
            cy += 22
        draw_code(d, code.rstrip() + "\n", x0 + 20, cy, font_size)

    def first_try(s, e):
        return bool(s["passed"] and e["rewrites"] == 0 and e["tool_errors"] == 0)

    panel((40, y0, mid - gap, H - 24), "Without kernel", BASE_COLOR, "#FFEDD5",
          (sb["passed"], first_try(sb, eb), eb["steps"], sb["type_clean"]), left_code, left_note)
    panel((mid + gap, y0, W - 40, H - 24), "With reliability-kernel", KERN_COLOR, "#CCFBF1",
          (sk["passed"], first_try(sk, ek), ek["steps"], sk["type_clean"]), right_code, right_note)
    return img


def contact_sheet(paths: list[Path]) -> Image.Image:
    thumbs: list[Image.Image] = []
    tw = 780
    for p in paths:
        im = Image.open(p).convert("RGB")
        scale = tw / im.width
        th = max(220, int(im.height * scale))
        thumbs.append(im.resize((tw, th), Image.Resampling.LANCZOS))
    cols, rows = 2, 7
    pad, top = 16, 90
    W = cols * tw + (cols + 1) * pad
    H = top + sum(max(thumbs[r * 2].height, thumbs[r * 2 + 1].height) for r in range(rows)) + (rows + 1) * pad
    sheet = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(sheet)
    d.text((pad + 8, 18), "What the agents built  —  14 tasks, with vs without reliability-kernel", font=_font(SANS_B, 26), fill=TEXT)
    d.text((pad + 8, 52), "Left = without kernel, right = with kernel.  Real write_file output from the published run.", font=_font(SANS, 14), fill=MUTED)
    y = top
    for r in range(rows):
        row_h = max(thumbs[r * 2].height, thumbs[r * 2 + 1].height)
        for c in range(cols):
            im = thumbs[r * 2 + c]
            x = pad + c * (tw + pad)
            sheet.paste(im, (x, y))
        y += row_h + pad
    return sheet


def save_excerpt(dest: Path, raw_path: Path, extracted: dict, main: str) -> None:
    """Store a compact, repo-friendly excerpt so the gallery can be regenerated later."""
    dest.write_text(
        json.dumps(
            {
                "source_transcript": Path(raw_path).name,
                "source_dir": Path(raw_path).parent.name,
                "steps": extracted["steps"],
                "rewrites": extracted["rewrites"],
                "tool_errors": extracted["tool_errors"],
                "writes": {k: v for k, v in extracted["writes"].items() if k == main or k.endswith(".py")},
            },
            indent=2,
            ensure_ascii=False,
        )
        + "\n",
        encoding="utf-8",
    )


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    SOURCES.mkdir(parents=True, exist_ok=True)
    index = list_transcripts()
    by_id = {t.id: t for t in TASKS}
    manifest = []
    paths: list[Path] = []
    for tid, model in SELECTION:
        task = by_id[tid]
        eb, ek, sb, sk = pick_pair(task, model, index)
        img = render_pair(task, model, eb, ek, sb, sk)
        out = OUT / f"{tid}.png"
        img.save(out, "PNG")
        paths.append(out)
        main_py = MAIN_PY[tid]
        # Name excerpts so parse_name() can find them on a later run.
        b_name = Path(eb["path"]).name
        k_name = Path(ek["path"]).name
        save_excerpt(SOURCES / b_name, Path(eb["path"]), eb, main_py)
        save_excerpt(SOURCES / k_name, Path(ek["path"]), ek, main_py)
        manifest.append(
            {
                "task": tid,
                "file": main_py,
                "model": model,
                "baseline_transcript": b_name,
                "kernel_transcript": k_name,
                "baseline": {"passed": sb["passed"], "mypy": sb["type_clean"], "steps": eb["steps"], "wrote": main_py in eb["writes"]},
                "kernel": {"passed": sk["passed"], "mypy": sk["type_clean"], "steps": ek["steps"], "wrote": main_py in ek["writes"]},
                "image": out.name,
            }
        )
        print(f"{tid:22} {model:20} {out.name}  "
              f"base pass={sb['passed']} mypy={sb['type_clean']} steps={eb['steps']}  "
              f"kern pass={sk['passed']} mypy={sk['type_clean']} steps={ek['steps']}")
    sheet = contact_sheet(paths)
    overview = HERE / "gallery_overview.png"
    sheet.save(overview, "PNG")
    print(overview.relative_to(REPO), sheet.size)
    (SOURCES / "manifest.json").write_text(json.dumps({"selection": manifest}, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
