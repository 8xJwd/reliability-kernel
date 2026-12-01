# Motion & Studio Direction Archetypes (Anti-Slideshow Reference)

Never default every product video to dark-navy (`#050811`) + cyan/mint frosted glass cards. Choose or synthesize a distinct visual archetype tailored to the subject, brand tone, and target platform.

## 1. Visual Archetypes (Rotate Deliberately)

| Archetype | Ground & Accent Palette | Typography Pairing | Signature Visual Grammar |
| :--- | :--- | :--- | :--- |
| **A. Swiss Industrial Kinetic** *(Teenage Engineering × Dieter Rams)* | Chalk Bone `#F3EFE6`, Carbon `#0B0B0C`, Signal Vermilion `#FF3B00`, Acid Volt `#D4FF00` | `Syne` / `Unbounded` (800) + `Instrument Serif` (italic) + `Space Mono` | Razor fractures, stark 1px rules, hydraulic data crushes, full-bleed counters, hardware LEDs |
| **B. Sculptural 3D Monolith** *(`@remotion/three`)* | Studio Obsidian `#0A0A0C` / Raw Alabaster `#EDEAE2`, Brushed Titanium, rim-lit accents | Condensed grotesk (`Space Grotesk` / `Oswald`) + architectural serif | True WebGL meshes & metallic rings driven strictly by `useCurrentFrame()` (`<ThreeCanvas>`) |
| **C. Brutalist Editorial Zine** | Warm Newsprint `#F4EFE2`, Matte Onyx `#141414`, Cobalt Ink `#1D4ED8`, Paper Grain | High-contrast display serif + tabular typewriter monospace | Scissored paper cutouts, tilted ticker bands, kinetic rubber-stamp slams, chromatic shock cuts |
| **D. Organic Editorial Film** | Deep Espresso `#16120F` / Ivory Linen `#FAF7F0`, Terracotta `#C85A32`, Sage `#70826D` | Editorial serif display + clean humanist sans | Slow cinematic focus pulls, tactile grain, circular iris wipes, typographic poetry |
| **E. High-Energy Kinetic Minimal** *(Apple "Don't Blink")* | Alternated Pure White `#FFFFFF` & Pitch Black `#000000`, single Electric Signal Accent | Heavy geometric grotesk (`72–240px`) centered | 1.2–2.2s percussive beats, 2–6 words max per frame, rhythmically synced to 124–132 BPM SFX |

## 2. Anti-Slideshow Cinema Rules

1. **Ban Mockup Cards by Default**: Do NOT wrap every beat inside macOS red/yellow/green window chrome with a floating top status badge. Treat the entire 1080p/9:16 frame as the poster itself.
2. **Hard Word Budget**: Keep headline beats to `2–6` impactful words (`>= 84px` at 1080px width; `>= 110px` at 1920px width). Let typography scale collide cleanly with frame edges when bold.
3. **Rapid Percussive Rhythm**: Rotate visual beats every `1.5–3.0s`, using chromatic inversions (light → dark → acid accent), circular iris masks (`clip-path: circle(...)`), hydraulic compressions, and physical shears instead of slow card fades.
4. **Live Continuous Motion**: Never let a beat go static for `>= 2.0s`; sustain ambient camera orbit (`useCurrentFrame()`), sweeping optical scanners, specular sheens, or micro-typography motion through the final frame.
5. **Bespoke Soundtracks**: Rotate audio textures per archetype — dry rimshots/woodblocks/keystrokes/analog subs (`124–132 BPM`) for kinetic cuts, warm acoustic/ambient beds for editorial pieces, normalized to `-16..-14 LUFS` (`0` silence intervals).

## 3. Remotion 4.0 Deterministic Engine Rules

- Drive 100% of DOM, SVG (`@remotion/paths` `evolvePath`), noise (`@remotion/noise`), and 3D WebGL (`<ThreeCanvas>` from `@remotion/three`) animations strictly from `useCurrentFrame()`, `useVideoConfig()`, `spring()`, and `interpolate()`.
- Inside `<ThreeCanvas>`, **forbid `useFrame()`**; compute mesh rotations and camera positions purely from `frame / fps` so renders are frame-exact and zero-flicker.
- Set `Camera` 3D tilt back to flat (`0deg`) once entrance motion finishes if rendering dense small labels (`< 24px`), preventing Chromium subpixel stroke dropouts.
- Support both `1920x1080` (`16:9` widescreen) and `1080x1920` (`9:16` vertical social) via responsive `useVideoConfig()` dimensions (`isVertical = height > width`).
- Strip all build metadata with FFmpeg (`-map_metadata -1 -c copy -movflags +faststart`) and validate with `rk_verify.py --domain video`, `rk_vision.py --mode video`, and frame inspection.
