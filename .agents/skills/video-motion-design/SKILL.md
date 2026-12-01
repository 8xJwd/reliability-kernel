---
name: video-motion-design
description: Studio-grade motion-design video production: art direction, kinetic typography, spring choreography, 112 BPM sound design & FFmpeg/vision QA.
license: Proprietary
compatibility: "Python 3.10+, Playwright Chromium, FFmpeg/FFprobe, NumPy/SciPy"
metadata:
  author: "8xJwd"
  version: "0.1.0"
  category: "creative-video"
allowed-tools: "run_command read_file write_file edit_file"
---

# `video-motion-design` — Studio Motion-Design Video Production

Create cinema-grade `1920x1080` product showcase, keynote, and teaser videos rendered deterministically frame-by-frame (`t = frame / fps`) via headless Chromium + FFmpeg + procedural stereo audio. Zero remote CDNs, zero static slideshows.

## 1. Anti-Slop Art Direction Lock
- **Ban static dark-card slideshows**: never arrange 3–6 static bordered boxes on a dark rectangle and swap slides with hard `display: none` cuts.
- **Bespoke visual identity**: define 1 obsidian studio surface (`#050811`), 1 primary key light (`#38bdf8` cyan / `#10b981` emerald), 1 threat/contrast accent (`#ef4444`), muted slate hierarchy (`#94a3b8` / `#cbd5e1`), and subtle SVG fractal film grain (`opacity: 0.035`).
- **Editorial word discipline**: max **6–10 words** per hero headline (`clamp(56px, ..., 96px)` bold geometric display type, tight tracking `-0.035em`); subordinate data stays terse with `tabular-nums`.
- **Stage geometry & safe zones**: `1920x1080` viewport with `>= 96px` outer horizontal margin and `>= 64px` top/bottom margin. Avoid crowded bottom HUD bars unless ultra-minimal (`1–2px` progress hairline). Use subtle CSS `perspective(1400px)` only where depth elevates the composition.

## 2. Motion Choreography & Overlapping Transitions
- **Deterministic frame time**: drive EVERY animation from a single `window.renderAt(t)` function (`t = idx / FPS`)—never CSS wall-clock transitions or `requestAnimationFrame`.
- **Spring overshoot & easing**: import helpers from [references/motion-presets.md](references/motion-presets.md) (`springEase`, `easeOutExpo`, `easeInOutCubic`, `clamp01`).
- **Masked reveals**: reveal headlines via `clip-path: inset(...)` or masked translateY + opacity stagger (`60–110ms` stagger across tokens/words).
- **Overlapping `0.45–0.60s` transitions**: cross-fade with slight scale (`1.04 -> 1.00`), X/Y drift, and radial light wipe between acts so cuts feel filmic, never abrupt.
- **Continuous living ambient motion**: keep volumetric light blooms, subtle telemetry waveforms, or radar particles moving smoothly across every frame so `freezedetect` always records `0` freezes.

## 3. 6-Act Product Launch Storyboard Architecture (`45.0s @ 30fps`)
1. **Act 1 (`0.0–6.0s`) — Cold Open & Disruption**: Large masked kinetic typography hook -> brief glitching warning card shattered by a luminous radial shockwave revealing the brand title.
2. **Act 2 (`6.0–14.0s`) — Morphing System Architecture**: Animated SVG Bezier graph with flowing light packets across core tiers + compact platform glass dock.
3. **Act 3 (`14.0–22.5s`) — Live Product Interception Demo**: 3D-tilted split workbench: terminal threat veto animation on left + scanning Set-of-Mark laser pin & layout snap alignment on right.
4. **Act 4 (`22.5–31.5s`) — Animated Before/After Split-Wipe**: Smooth horizontal glass wiper gliding over genuine Before vs After captures paired with animated radial progress rings.
5. **Act 5 (`31.5–39.0s`) — Frontier Scale & Compression**: Minimalist horizontal beam gauges and typographic deltas — clean air, zero card clutter.
6. **Act 6 (`39.0–45.0s`) — Signature Outro Lockup**: Deep volumetric spotlight + frosted CLI glass pill typed in sync with keystroke ticks -> green verified shield -> bold lockup & repo URL.

## 4. Cinema Sound Design & Foley Sync
- **Musical bed (`112 BPM`, `48 kHz` stereo)**: warm sub-bass root progression (`scipy.signal` low-pass filtered saw/triangle blend), subtle arpeggiated pluck, and gentle rhythmic pulse gated during quiet Act 1 & Act 6 moments.
- **Frame-synced SFX cues**:
  - Rising filtered noise/tonal sweep (`-0.4s` before each act boundary) -> tight sub-bass thump at exact act start (`6.0s, 14.0s, 22.5s, 31.5s, 39.0s`).
  - Crisp warning percussive blip synced to red firewall denial in Act 3.
  - Pure major harmonic chime synced to green PASS verification stamps.
  - Subtle crisp mechanical keystroke ticks matching character reveal rate in Act 6.
- **Broadcast loudness**: pipe through FFmpeg `-filter:a loudnorm=I=-16:TP=-1.5:LRA=9`, `-crf 18`, `-pix_fmt yuv420p`, `-movflags +faststart`, `-map_metadata -1`.

## 5. Mandatory Verification & Keyframe Critique Loop
1. Export **6 full-res `1920x1080` keyframes** (one inside the steady state of each act) plus a matching `1920x1080` clickable poster thumbnail.
2. Run deterministic QC:
   - `python .agents/skills/reliability-kernel/scripts/rk_verify.py --domain video --target <mp4>`
   - `python .agents/skills/reliability-kernel/scripts/rk_vision.py --mode video --target <mp4> --detail foveal --brief`
3. Inspect ALL 6 keyframes, poster, and `.rk/contact_sheet_*.jpg` via `read_file`. Check typography balance, margins, contrast, zero overlap/clipping, and visual polish; refine & re-render if any defect appears.
4. Confirm `ffprobe` format/stream tags contain zero local paths or author PII.
