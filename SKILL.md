---
name: dl-byhand-walkthrough
description: >-
  Creates standalone byhand.ai-style interactive architecture and PyTorch code
  walkthroughs for deep learning pipelines, supporting automatic local/SSH file
  discovery or uploaded scripts, hierarchical expand/collapse with bidirectional
  code-to-diagram highlighting, light/dark theme switching, and Draw.io (.drawio)
  XML export. Use when asked to visually explain a deep learning model, training
  or inference pipeline, tensor shapes, or multi-stage network architecture in
  interactive HTML walkthrough form.
---

# Deep Learning Byhand Walkthrough (`dl-byhand-walkthrough`)

## Overview

Generates a self-contained, two-pane interactive HTML code walkthrough inspired by `byhand.ai`, tailored for deep learning model architectures, multi-stage training/inference pipelines, and tensor flow visualization:

- **Left Pane (Interactive Architecture SVG)**: Semantic-colored hierarchical diagram with multi-level expand/collapse (`dblclick` or `Enter`), pan/zoom (`- / % / +` + keyboard `0 / + / -`), dataset/branch configuration switcher pills, Stage/skip bypass routing, Light/Dark theme toggle, and real-time **Export to Draw.io XML** (copy & download `.drawio`).
- **Right Pane (Distilled PyTorch Implementation)**: Compact, real-code-faithful forward/loss snippet with syntax highlighting, shape comments, and bidirectional linkage:
  - **Diagram -> Code**: Gold highlight on primary/secondary lines + smooth center scroll.
  - **Code -> Diagram**: Vivid blue highlight + automatic expansion of collapsed ancestor groups.

## Dependencies

- **`generative_ui`** *(required)*: Governs HTML artifact creation (`write_file` / `edit_file` with `ArtifactMetadata`), allowlisted Tailwind script (`tailwindcss.min.js`), standalone placement (`> 450px` high, NO `<agent-embed>` tag), and the rule prohibiting color variable overrides on `:root`.
- **`uv`** *(required for validation CLI)*: Executes `scripts/walkthrough_tools.py` cleanly via `uv run` (only Python 3 stdlib needed; if `uv` is unavailable on PATH, install via the `uv` skill or fall back cleanly with explicit notice).
- **`paper-reading`** *(optional)*: Use when pairing a codebase with a research paper to align diagram terminology with actual implementation.

## Quick Start

1. Inspect real model/pipeline source files and config/training scripts (local workspace or SSH / uploaded files).
2. Map the pipeline into 4-7 top-level hierarchical stages, 2-3 nested sub-layers where useful, and distilled PyTorch code lines bound to node IDs.
3. Write the standalone `.html` artifact in the conversation artifact directory following [theme_and_layout_spec.md](./references/theme_and_layout_spec.md) and [drawio_export_spec.md](./references/drawio_export_spec.md).
4. Run validation (`validate`); run `preview` screenshots + `read_file` visual inspection **only** if structural complexity flags `needs_screenshot_audit: true` (or when fixing visual defects).

## Utility Scripts

All helper checks live in [walkthrough_tools.py](./scripts/walkthrough_tools.py) (Python 3 stdlib only, invoked with `uv run`):

- **`validate`**: Syntax-checks inline `<script>` (`node --check`), verifies `:root` safety, checks bidirectional `data-node` <-> `nodes[]` <-> `ANCESTORS` ID integrity, confirms Light/Dark & Draw.io export hooks, and computes complexity (`needs_screenshot_audit`):
  ```bash
  uv run "<skill-dir>/scripts/walkthrough_tools.py" validate --html "<artifact>.html" --output "<scratch>/validate.json"
  ```
- **`preview`** *(conditional — run only when `needs_screenshot_audit` is `true`)*: Captures multi-state headless Edge/Chrome screenshots (`default`, `expand`, `light`, `mobile`) into clean PNGs for `read_file` visual verification:
  ```bash
  uv run "<skill-dir>/scripts/walkthrough_tools.py" preview --html "<artifact>.html" --states default,expand,light,mobile --out-dir "<scratch>/previews" --output "<scratch>/preview.json"
  ```
- **`verify-drawio`** *(recommended on template changes or smoke tests)*: Validates an exported `.drawio` XML file for well-formed `<mxfile>` structure, unique `mxCell` IDs, and valid parent/edge wiring:
  ```bash
  uv run "<skill-dir>/scripts/walkthrough_tools.py" verify-drawio --xml "<scratch>/sample.drawio" --output "<scratch>/drawio_check.json"
  ```

## Workflow

### 1. Grounded Code & Config Discovery

1. Locate target model definitions (`nn.Module`, `forward`, loss modules) plus training/evaluation launch scripts and config/YAML files (`run/*.sh`, `opt.txt`, `configs/*.yaml`). For remote workspaces (e.g., SSH hosts), query read-only via `run_command`; for uploaded files, read directly via `read_file`.
2. Verify every class name, field name (`x_embedder`, `proj_out`, etc.), tensor dimension, activation/normalization behavior, and hyperparameter literal against actual files.
   - **Rule on unresolved constants**: If a dimension or flag cannot be resolved statically from configs/scripts, keep the symbolic config name (e.g., `hidden_size`) in labels/code and list unresolved parameters explicitly in your final response. **Never invent dimensions or class names.**
3. Identify any natural multi-branch toggles (e.g., Dataset A vs B, Train vs Inference, Base vs Large) so the top-left pill bar switches both SVG shapes/annotations and PyTorch code literals dynamically.

### 2. Hierarchical Architecture & Code Decomposition

1. Structure the computational graph top-to-bottom along tensor flow (`Input (b, l, D)` -> preprocessing/split -> parallel/residual/attention blocks -> bottleneck/norm -> generator/decoder -> `Loss` trapezoid & `Output`):
   - Group multi-step internals inside expandable `makeGroupShell` containers (`preproc`, `encoders`, `attn_block`, `backbone`, `decoder`, etc.).
   - Default initial view to readable overview (expand 1–2 focal layers by default; keep sub-layers collapsed so total overview fits cleanly at initial zoom).
   - Route horizontal fan-out/convergence buses cleanly **outside or below** group title pills (`contentLayer` drawn before `pillG`), and label skip/bypass wires cleanly (e.g., `Residual skip`).
2. Distill ~60–110 lines of faithful PyTorch code on the right pane:
   - Keep line length compact (`<= 76` chars where practical) at `11.8px` monospace so no desktop line clips horizontally.
   - Annotate every interactive line with `{ t: "...", nodes: [...], primary?: "..." }` and register all nested child IDs in `ANCESTORS`.

### 3. Build Standalone HTML Artifact (Themes + Draw.io Scene Graph)

Follow [theme_and_layout_spec.md](./references/theme_and_layout_spec.md) and [drawio_export_spec.md](./references/drawio_export_spec.md):

1. Write `<artifact_dir>/<topic>_byhand.html` using `write_file` / `edit_file` with `ArtifactMetadata` (`UserFacing: true`, `RequestFeedback: false`). Never emit `<agent-embed>`.
2. Scope **both** dark mode (`.bh-shell`) and light mode (`.bh-shell.theme-light`) variables strictly inside `.bh-shell` — **never** declare colors on `:root`. Wire a top toolbar toggle (`🌙 暗色` / `☀️ 日间`) plus `?theme=light|dark`.
3. Record every group, shape, label, and orthogonal path into a live `scenePrimitives` list inside `renderDiagram()`, and provide a top toolbar **`导出 Draw.io`** button opening an XML preview modal with **Copy `<mxfile>` XML** and **Download `.drawio`** using `serializeToDrawioXml(...)`. Include `?export=drawio` query hook or clean modal open state.

### 4. Validate & Conditional Visual Audit

1. **Always** run `walkthrough_tools.py validate` after the final edit. Fix any JS syntax error, broken `nodes[]`/`ANCESTORS` ID mapping, or `:root` violation immediately.
2. **Conditional Screenshot Check**:
   - Inspect `needs_screenshot_audit` in `validate.json`.
   - When `true` (complex diagrams: nested collapsible levels `>= 2`, parallel multi-stream buses `>= 3`, or `>= 12` nodes) — OR whenever the user asks for visual verification — run `walkthrough_tools.py preview` for `default,expand,light,mobile` and inspect the PNGs via `read_file` for label/pill overlaps, badge collisions, light-theme legibility, and narrow-screen stacking.
   - When `false` (compact linear/shallow diagrams), skip screenshot capture to keep turnaround fast unless layout doubts arise.
3. Clean up temporary preview directories/files from `scratch/` after inspection, and link the final standalone `.html` artifact using `[filename.html](file:///...)`.

## Rate Limiting

Not applicable — this skill performs only local/SSH source inspection and local headless validation without external REST/HTTP API calls.

## Common Mistakes

1. **Pill/Edge Overlap or Clipped `↵ Enter` Badges**: Drawing container title pills before internal wires, or placing `"↵ Enter 收起"` outside narrow multi-column sub-blocks (`w <= 240`). Fix: append `pillG` after `contentLayer`, route buses outside pill bands, compute CJK-aware pill widths (`calcTextWidth`), and use compact aligned badges (`↵ 收起`) on narrow sub-containers.
2. **Orphaned Node Links or Wrong Transpose**: Renaming a diagram box ID (`x_embeddor` vs `x_embedder`, `dit_embed`) without updating code `nodes[]` and `ANCESTORS`, or writing shorthand `.T` on a 3D tensor `(b, l, d)` instead of `.transpose(1, 2)`. Fix: rely on `walkthrough_tools.py validate` and inspect actual `forward` signatures.
3. **Host Theme Leakage & Stale Draw.io Export**: Overriding CSS variables on `:root` (breaking Antigravity UI theming) or hardcoding static Draw.io XML that ignores active dataset switches and expanded layers. Fix: scope `.bh-shell.theme-light`, keep `renderDiagram()` as the single source of truth feeding `scenePrimitives`, and serialize `<mxfile>` dynamically from `scenePrimitives`.
