<div align="center">

# dl-byhand-walkthrough

**English** | [简体中文](./README.zh-CN.md)

Interactive [`byhand.ai`](https://pro.byhand.ai/)-style architecture & PyTorch code walkthrough generator skill for deep learning pipelines — featuring bidirectional Diagram ↔ Code highlighting, multi-level expand/collapse, **Light / Dark theme switching**, and live **Draw.io (`.drawio` XML) export**.

</div>

---

## Key Features

- **Grounded Source & Config Discovery** — Locates local or remote (SSH) model modules, forward hooks, and YAML/CLI configs automatically (or reads user-uploaded files), preventing fabricated class names or tensor dimensions.
- **Interactive Hierarchical Architecture SVG** — Clean semantic color coding (embedding, attention/backbone, structural ops, outputs/losses), pan/zoom (`- / % / +`, keyboard `0 / + / -`), and multi-level expand/collapse (`dblclick` or `Enter`).
- **Bidirectional Diagram ↔ Code Linking** — Click any block to scroll and highlight matching PyTorch lines in gold; click any code line to auto-expand collapsed ancestor containers and highlight corresponding blocks in blue.
- **Multi-Branch Configuration Toggle** — Compare dataset variants, model scales (`Base` vs `Large`), or training/inference branches cleanly from the top toolbar.
- **Light / Dark Theme Switching** — Toggle between the dark studio aesthetic and high-contrast daylight mode (ideal for slides & papers), scoped cleanly without touching `:root`.
- **One-Click Draw.io (`.drawio`) Export** — Serializes the active SVG scene graph (containers as `swimlane`, trapezoids, ellipses, orthogonal routed wires with explicit waypoints, and active theme colors) into valid `<mxfile>` XML for copy or download.
- **Built-in QA Validation CLI** — Pure Python 3 stdlib script (`scripts/walkthrough_tools.py`) checking inline JS syntax (`node --check`), node-to-code ID integrity, Draw.io XML schema validity, and conditional headless Chromium/Edge screenshot audits on complex multi-layer graphs.

---

## Visual Showcase

### 1. Hierarchical Architecture & Diagram → Code Linking (Dark Mode)

Expand or collapse multi-level modules (`GQA Attention + RoPE`, `SwiGLU FeedForward`) on demand. Clicking any node (`Grouped-Query SDPA`) highlights matching PyTorch forward lines in **gold** and scrolls to them automatically.

![Dark Mode Multi-Level Expand & Diagram-to-Code Gold Highlighting](./assets/preview_dark_link.png)

### 2. Model Scale Toggle, Light Mode & Code → Diagram Auto-Expand

Switch model configurations (`Base · 2048D` ↔ `Large · 4096D`) and toggle **Daylight / Dark** themes with one click. Clicking any PyTorch line (e.g. Line 27 `SwiGLU`) highlights corresponding modules in **blue** and automatically expands collapsed ancestor containers.

![Light Mode Scale Switch & Code-to-Diagram Blue Auto-Expand](./assets/preview_light_codelink.png)

### 3. Live Draw.io (`.drawio` XML) Export

Serialize the exact current view—preserving active config values, expand/collapse state, `swimlane` container nesting, trapezoids, orthogonal routed edges, and theme colors—into standard `<mxfile>` XML for copy or `.drawio` download.

![Draw.io XML Export Modal](./assets/preview_drawio_export.png)

---

## Repository Structure

```text
dl-byhand-walkthrough/
├── README.md                            # English documentation
├── README.zh-CN.md                      # 简体中文文档
├── LICENSE                              # MIT License
├── SKILL.md                             # Main skill instructions & workflow
├── assets/                              # Showcase screenshots for README
├── references/
│   ├── theme_and_layout_spec.md         # Dark/Light theme tokens & SVG anti-collision rules
│   └── drawio_export_spec.md            # Live scene-graph to <mxfile> XML serializer spec
├── scripts/
│   └── walkthrough_tools.py             # Stdlib CLI: validate, preview, verify-drawio
└── examples/
    └── transformer_block_byhand.html    # Standalone Pre-LN GQA + RoPE + SwiGLU demo
```

---

## Quick Demo

Download or open [`examples/transformer_block_byhand.html`](./examples/transformer_block_byhand.html) directly in any modern browser (no build step required):

- Switch between `Base · 2048D (16H/4KV)` and `Large · 4096D (32H/8KV)`
- Click `☀️ 日间` / `🌙 暗色` to toggle Light and Dark themes
- Double-click `GQA Attention + RoPE` or `SwiGLU FeedForward` (or click `全部展开`) to inspect submodules
- Click any block or PyTorch code line to jump and highlight bidirectionally
- Click `导出 Draw.io` to copy or download the active `.drawio` XML

---

## Installation

Clone or copy this repository into your coding agent's global or project-local skills directory:

- **Antigravity / Codex Global**: `~/.agents/skills/dl-byhand-walkthrough/`
- **Antigravity Global Config**: `~/.gemini/config/skills/dl-byhand-walkthrough/`
- **Claude Code Global**: `~/.claude/skills/dl-byhand-walkthrough/`
- **Project-Local**: `<your-project>/.agents/skills/dl-byhand-walkthrough/`

```bash
git clone https://github.com/Azusa5555/dl-byhand-walkthrough.git ~/.agents/skills/dl-byhand-walkthrough
```

---

## Usage Prompts

Ask your AI coding agent naturally after installing the skill:

- *"Use `dl-byhand-walkthrough` to explain the forward pass and tensor shapes of our model in this repo."*
- *"Build a byhand-style interactive walkthrough for this PyTorch training + inference pipeline with Light/Dark mode and Draw.io export."*

---

## Validation CLI (`walkthrough_tools.py`)

Requires Python 3.10+ (stdlib only), and optionally `uv`, `node` (`node --check`), and Edge/Chrome for conditional complex-diagram screenshot inspection:

```bash
# Validate JS syntax, bidirectional ID mapping, Light/Dark & Draw.io hooks
uv run scripts/walkthrough_tools.py validate --html examples/transformer_block_byhand.html --output validate.json

# Verify exported .drawio XML schema and mxCell references
uv run scripts/walkthrough_tools.py verify-drawio --xml sample.drawio --output drawio_check.json

# Capture headless Edge/Chrome previews across states (needed only for complex graphs)
uv run scripts/walkthrough_tools.py preview --html examples/transformer_block_byhand.html --states default,expand,light,mobile --out-dir previews --output preview.json
```

---

## License

[MIT](./LICENSE)
