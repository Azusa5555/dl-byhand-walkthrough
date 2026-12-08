# dl-byhand-walkthrough

Interactive [`byhand.ai`](https://pro.byhand.ai/)-style architecture & PyTorch code walkthrough generator skill for deep learning pipelines — featuring bidirectional Diagram ↔ Code highlighting, multi-level expand/collapse, **Light / Dark theme switching**, and live **Draw.io (`.drawio` XML) export**.

一款面向深度学习模型与训练/推理流水线的交互式代码导览 Skill：自动解析真实代码生成类似 `byhand.ai` 的双栏交互网页（左侧层级架构图 + 右侧精炼 PyTorch 实现），支持**暗色/日间模式切换**、**图↔代码双向联动**以及实时导出可编辑 **`.drawio` XML**。

---

## Key Features | 核心特性

- **Grounded Source & Config Discovery** — Locates local or remote (SSH) model modules, forward hooks, and YAML/CLI configs automatically (or reads user-uploaded files), preventing fabricated class names or tensor dimensions.
- **Interactive Hierarchical Architecture SVG** — Clean semantic color coding (embedding, attention/backbone, structural ops, outputs/losses), pan/zoom (`- / % / +`, keyboard `0 / + / -`), and multi-level expand/collapse (`dblclick` or `Enter`).
- **Bidirectional Diagram ↔ Code Linking** — Click any block to scroll and highlight matching PyTorch lines in gold; click any code line to auto-expand collapsed ancestor containers and highlight corresponding blocks in blue.
- **Multi-Branch Configuration Toggle** — Compare dataset variants, model scales (`Base` vs `Large`), or training/inference branches cleanly from the top toolbar.
- **Light / Dark Theme Switching** — Toggle between dark studio aesthetic and high-contrast daylight mode (ideal for slides & papers), scoped cleanly without touching `:root`.
- **One-Click Draw.io (`.drawio`) Export** — Serializes the active SVG scene graph (containers as `swimlane`, trapezoids, ellipses, orthogonal routed wires with explicit waypoints, active theme colors) into valid `<mxfile>` XML for copy or download.
- **Built-in QA Validation CLI** — Pure Python 3 stdlib script (`scripts/walkthrough_tools.py`) checking inline JS syntax (`node --check`), node-to-code ID integrity, Draw.io XML schema validity, and optional headless Chromium/Edge screenshots on complex multi-layer graphs.

---

## Repository Structure | 目录结构

```text
dl-byhand-walkthrough/
├── SKILL.md                             # Main skill instructions & workflow
├── references/
│   ├── theme_and_layout_spec.md         # Dark/Light theme tokens & SVG anti-collision rules
│   └── drawio_export_spec.md            # Live scene-graph to <mxfile> XML serializer spec
├── scripts/
│   └── walkthrough_tools.py             # Stdlib CLI: validate, preview, verify-drawio
└── examples/
    └── transformer_block_byhand.html    # Standalone Pre-LN GQA + RoPE + SwiGLU demo (open directly in browser)
```

---

## Quick Demo | 在线预览示例

Download or open [`examples/transformer_block_byhand.html`](./examples/transformer_block_byhand.html) directly in any modern browser (no build step required):
- Switch between `Llama-Base (d=2048)` and `Llama-Large (d=4096)`
- Click `☀️ 日间` / `🌙 暗色` to switch themes
- Double-click `GQA Attention` or `SwiGLU MLP` (or click `全部展开`) to inspect submodules
- Click `导出 Draw.io` to copy or download the active `.drawio` XML

---

## Installation | 安装方法

Clone or copy this folder into your coding agent's global or project skills directory:

- **Antigravity / Codex Global**: `~/.agents/skills/dl-byhand-walkthrough/`
- **Antigravity Global Config**: `~/.gemini/config/skills/dl-byhand-walkthrough/`
- **Claude Code Global**: `~/.claude/skills/dl-byhand-walkthrough/`
- **Project-Local**: `<your-project>/.agents/skills/dl-byhand-walkthrough/`

```bash
git clone https://github.com/Azusa5555/dl-byhand-walkthrough.git ~/.agents/skills/dl-byhand-walkthrough
```

---

## Usage Prompts | 使用示例

Ask your AI coding agent naturally after installing the skill:

- *"Use `dl-byhand-walkthrough` to explain the forward pass and tensor shapes of our model in this repo."*
- *"把刚才我上传的 PyTorch 模型训练 pipeline 做成 `byhand` 风格的交互式架构导览，支持日间模式和 Draw.io 导出。"*

---

## Validation CLI (`walkthrough_tools.py`)

Requires Python 3.10+ (stdlib only) and optionally `uv`, `node` (`node --check`), and Edge/Chrome for conditional complex-diagram screenshots:

```bash
# Validate JS syntax, bidirectional ID mapping, Light/Dark & Draw.io hooks
uv run scripts/walkthrough_tools.py validate --html examples/transformer_block_byhand.html --output validate.json

# Verify exported .drawio XML schema and mxCell references
uv run scripts/walkthrough_tools.py verify-drawio --xml sample.drawio --output drawio_check.json

# Capture headless Edge/Chrome previews across states (only needed on complex graphs)
uv run scripts/walkthrough_tools.py preview --html examples/transformer_block_byhand.html --states default,expand,light,mobile --out-dir previews --output preview.json
```

---

## License

[MIT](./LICENSE)
