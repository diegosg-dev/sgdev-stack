---
name: blender-product-promo
description: >-
  Build a high-energy 3D product promo video using Blender (bpy), real animated
  app UI textures, synthetic beat-synced audio, and FFmpeg. Use when the user
  asks for a Blender promo video, 3D launch teaser, animated app showcase, or a
  fast low-res concept sketch before a full-resolution render.
---

# Blender Product Promo Video

Turn a product's real UI, brand palette, fonts, and optional 3D mascot into a beat-synced 3D promo video. Always prove the concept with a fast low-res sketch (e.g. `360p` at `10fps`) before committing to a full `1080p`/`30fps` render.

## Workflow

1. **Check environment and gather real assets**
   - Check disk space, memory, and GPU availability (`nvidia-smi`, `df -h`) before rendering; respect shared GPUs.
   - Locate or set up a Python environment with `bpy` (Cycles OptiX/GPU), `numpy`, `scipy`, and `pillow`.
   - Collect the product's real palette, logo, font files (instantiate variable fonts to static `.ttf` if needed), and high-res app screenshots. Measure exact pixel coordinates of key buttons, toggles, preview frames, and timelines.

2. **Plan a beat-synced storyboard**
   - Pick a tempo grid (e.g., `150 BPM` → `0.4s` per beat) and split the film into short, self-contained shot functions with fixed `(start, end)` ranges.
   - Keep the **real product UI** readable and central for feature beats; use 3D motion, mascot interaction, and camera punches to sell each interaction rather than hiding the app behind pure abstraction.

3. **Generate animated UI frame sequences (`ui_tex.py`)**
   - Build per-frame PNGs from real screenshots instead of recreating the UI poorly in 3D geometry.
   - Animate concrete state changes: live zoom around clicked controls, toggles flipping with glow, blur sweeping over secrets, AI checklist ticking, or layout resizing between wide and vertical formats.
   - Use a lower-res texture scale for sketches (e.g. half-res) and a `UI_FULL=1` toggle for native-res master renders.
   - Stitch key frames into a contact sheet and inspect before starting any 3D render.

4. **Build the 3D scenes (`shots.py`)**
   - Use a studio cyclorama where camera rays see clean brand colors while bounce light stays softer so white/UI elements never tint.
   - Mount UI textures on a thin beveled hardware window with an emissive screen shader blended with a light Fresnel gloss coat.
   - Map measured UI pixel coordinates directly into the window's 3D local space so 3D pointers, click ripples, and highlights land accurately.
   - Disable `use_persistent_data` when swapping image textures per frame so Cycles refreshes every frame.

5. **Synthesize audio (`sound.py`)**
   - Generate a beat-locked soundtrack (`numpy`/`scipy`) with groove hits, clicks, pops, whooshes, thuds, and chimes timed to the exact shot timestamps.
   - Add light reverb, soft-clip (`tanh`), normalize, and write a `48kHz` WAV file.

6. **Validate with stills, then render the sketch**
   - Render sparse test stills across all shots first (run only 1–2 parallel workers on small/shared GPUs). Inspect a contact sheet for framing, cropping, pointer alignment, and readable UI.
   - Render the full sketch frames (skip already-rendered frames so runs are resumable).
   - Reuse unchanged shots (like an approved intro or logo finale) when iterating on middle scenes.

7. **Post-process, encode, and verify (`post.py`)**
   - Apply subtle glow (dialed down during UI-heavy shots so small text stays crisp), light vignette, film grain, and beat-synced flash frames.
   - Place titles in safe top/bottom margins; add high-contrast pill badges when text crosses busy UI edges.
   - Encode with FFmpeg (`libx264`, `yuv420p`, AAC `192k`, `+faststart`), verify streams/duration with `ffprobe`, and inspect a final contact sheet of the encoded MP4.
   - Hold the full-resolution master render (`1080p`/`30fps`, `UI_FULL=1`) until the user approves the sketch.

## Gotchas

- **Missing font glyphs**: Draw small icons (sparkles, checkmarks, scissors) as vector shapes in Pillow instead of relying on Unicode characters that may render as blank boxes.
- **Double-exposure morphs**: When animating between wide and vertical layouts, switch sources cleanly mid-snap instead of crossfading mismatched text layouts.
- **Stale UI frames in Cycles**: Keep `render.use_persistent_data = False` when swapping image textures frame by frame.
- **Haloed UI text**: Keep emissive bloom low during app showcase shots so crisp UI copy stays legible.
- **Overlapping text & old playheads**: Patch out static pointers/playheads/captions when building clean base plates before compositing animated ones.
