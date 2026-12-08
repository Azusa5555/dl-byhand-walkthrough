# Theme & SVG Layout Specification (`dl-byhand-walkthrough`)

## 1. Dual Theme Token Architecture (Zero `:root` Overrides)

All theme variables MUST live on `.bh-shell` (dark default) and `.bh-shell.theme-light` (daylight/presentation mode), plus `body.theme-light` only if outer page body background needs updating — **NEVER** declare `--*` color tokens on `:root`.

### Recommended CSS Token Map

| Token | Dark Default (`.bh-shell`) | Light Mode (`.bh-shell.theme-light`) | Usage |
| :--- | :--- | :--- | :--- |
| `--bh-bg-canvas` | `#0b0b0c` | `#f8fafc` | Diagram SVG canvas background |
| `--bh-bg-code` | `#0d0e11` | `#ffffff` | Code pane background |
| `--bh-bg-panel` | `#14151a` | `#f1f5f9` | Pill toolbars, zoom controls, header |
| `--bh-border` | `#222429` | `#e2e8f0` | Pane dividers |
| `--bh-border-strong` | `#2c2f38` | `#cbd5e1` | Pill & modal borders |
| `--bh-text` | `#f3f4f6` | `#0f172a` | Primary titles & code foreground |
| `--bh-text-sub` | `#9ca3af` | `#475569` | Dimension subtitles & secondary labels |
| `--bh-text-muted` | `#6b7280` | `#64748b` | Line numbers, comments, hints |
| `--bh-edge` | `#525866` | `#94a3b8` | Orthogonal tensor wires & arrowheads |
| `--bh-edge-skip` | `#6b7280` | `#64748b` | Residual / Stage-1 bypass dashed wires |
| `--bh-group-bg` | `rgba(22,24,29,0.55)` | `rgba(241,245,249,0.75)` | Expandable container fill |
| `--bh-group-stroke` | `#323642` | `#94a3b8` | Dashed container frame |
| `--bh-sel` | `#eab308` | `#d97706` | Diagram -> Code selection (Gold/Amber) |
| `--bh-sel-bg` | `rgba(234,179,8,0.14)` | `rgba(245,158,11,0.14)` | Code selected line tint |
| `--bh-lit` | `#38bdf8` | `#0284c7` | Code -> Diagram highlight (Sky/Cerulean) |
| `--bh-lit-bg` | `rgba(56,189,248,0.16)` | `rgba(14,165,233,0.12)` | Code clicked line tint |

### Semantic Module Families (SVG & Draw.io Consistent)

| Family Class | Role | Dark `(fill / stroke / accent)` | Light `(fill / stroke / accent)` |
| :--- | :--- | :--- | :--- |
| `.fam-embedding` | Input split, token embed, latent bridge | `#2c151c / #8c3b55 / #be4b6d` | `#fdf2f8 / #db2777 / #be185d` |
| `.fam-attention` | Encoders, DiT blocks, Transformer/mixer | `#1d1a38 / #5b4fb3 / #818cf8` | `#eef2ff / #4f46e5 / #4338ca` |
| `.fam-structure` | Convs, ResNets, Decoders, Root-rel | `#1b1d23 / #484e5e / #94a3b8` | `#f1f5f9 / #64748b / #334155` |
| `.fam-output` | Linear heads, `proj`, ReCons/KL losses | `#132627 / #2f7d78 / #2dd4bf` | `#f0fdfa / #0d9488 / #0f766e` |
| `.fam-norm` | Op circles (`‖`, `+`, `×`, LayerNorm/RMS) | `#23252c / #5a6070` | `#e2e8f0 / #64748b` |

> Adjust SVG `.lbl-title` / `.lbl-sub` colors dynamically via CSS variables (`fill: var(--bh-text)`, `fill: var(--bh-text-sub)`) and synchronize `<marker id="bh-arrow"> path` fill with `var(--bh-edge)` so arrowheads update instantaneously when toggling themes.

### Code Pane Syntax Palette (Light vs Dark)

- Dark mode: `.tk-key { color: #c084fc; }`, `.tk-num { color: #f59e0b; }`, `.tk-str { color: #e06c75; }`, `.tk-cmt { color: #6b7280; }`, `.tk-txt { color: #e5e7eb; }`.
- Light mode (`.theme-light`): `.tk-key { color: #7c3aed; }`, `.tk-num { color: #d97706; }`, `.tk-str { color: #dc2626; }`, `.tk-cmt { color: #64748b; }`, `.tk-txt { color: #0f172a; }`.

---

## 2. SVG Layout & Anti-Collision Rules

1. **Split Pane Shell & Mobile Breakpoint**:
   - Desktop: `50% / 50%` side-by-side (`min-height: 760px; height: 100vh;`).
   - Mobile (`@media (max-width: 900px)`): `flex-direction: column;` and **explicitly set `flex: none;` on both panes** (`height: 460px` diagram, `height: 500px` code) so flex-grow/basis doesn't stretch one pane off-screen.
2. **Group Container Stacking (`makeGroupShell`)**:
   - Append child element container (`contentLayer`) **before** header pill group (`pillG`) so internal vertical wires start cleanly under the title pill rather than stroking across text.
   - Always route multi-branch horizontal split/convergence buses at least `16px` outside or below the pill center `y` (`y - 11 .. y + 11`).
3. **CJK-Aware Pill & `↵ Enter` Badge Geometry**:
   ```js
   function calcTextWidth(str, asciiW = 7.0, cjkW = 11.5) {
     let w = 0;
     for (const ch of str) w += ch.charCodeAt(0) > 127 ? cjkW : asciiW;
     return w;
   }
   ```
   - On narrow multi-column expandable shells (`w <= 240`, e.g., parallel stream encoders of width ~`190`), when selected: shift title pill left (`pillX = x + 8`) and emit compact `"↵ 收起"` / `"↵ 展开"` next to it (`pillX + pillW + 6`) so both fit completely inside `[x, x + w]` without colliding with neighboring columns.
4. **URL & Keyboard Hooks (For Testing & Power Users)**:
   - `?ds=<key>` / `?cfg=<key>`: preselect config pill.
   - `?theme=light|dark`: start in Light or Dark mode.
   - `?expand=all|none`: expand or collapse all collapsible groups on load.
   - `?sel=<nodeId>` / `?line=<0-based-idx>`: trigger Diagram->Code or Code->Diagram state on load.
   - Keyboard shortcuts: `Enter` (toggle selected expandable node), `0` (fit diagram), `+`/`=` (zoom in), `-` (zoom out), `Esc` (close export modal).
