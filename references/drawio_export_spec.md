# Draw.io (`.drawio` XML) Export Specification

## Overview

Never hand-maintain a second diagram definition for Draw.io export. Instead, capture geometric primitives into a lightweight `scene` buffer inside `renderDiagram()` whenever SVG elements are created, so the exported `<mxfile>` XML stays 100% synchronized with:

1. Active model/dataset configuration (`Base vs Large`, `Train vs Inference`, etc.).
2. Active expand/collapse state (export collapsed overview OR fully expanded internals).
3. Active theme colors (Dark presentation or Light paper-friendly palette).

---

## 1. Scene Graph Capture Pattern

Reset `scene` at the start of `renderDiagram()`:

```js
let scene = { groups: [], nodes: [], edges: [], labels: [] };
```

Each SVG helper records its geometry concurrently:

- **`makeGroupShell(parent, id, x, y, w, h, title, parentGroupId = null)`**:
  Push `{ id, parentId: parentGroupId || "1", x, y, w, h, title }`. Return `id` (or attach `data-group-id`) so child nodes pass `parentGroupId`!
  - Important Draw.io coordinate convention: inside a `swimlane` container (`vertex="1"`), child nodes use **coordinates relative to the parent container `(node.x - group.x, node.y - group.y)`**! Keeping absolute `(x, y)` in `scene` and subtracting ancestor group offsets inside `serializeToDrawioXml()` is clean and bug-free.
- **`drawBox(parent, id, x, y, w, h, title, sub, fam, ..., parentGroupId = null)`**:
  Push `{ id, kind: "box", parentId: parentGroupId || "1", x, y, w, h, title, sub: sub || "", fam }`.
- **`drawTrapezoid(parent, id, x, y, w, h, title, sub, fam, widenUp, parentGroupId = null)`**:
  Push `{ id, kind: "trapezoid", widenUp, parentId: parentGroupId || "1", x, y, w, h, title, sub: sub || "", fam }`.
- **`drawOpCircle(parent, id, cx, cy, r, symbol, fam, parentGroupId = null)`**:
  Push `{ id, kind: "circle", parentId: parentGroupId || "1", x: cx - r, y: cy - r, w: 2 * r, h: 2 * r, title: symbol, sub: "", fam }`.
- **`drawWire(parent, points, opts = {})`**:
  Replace raw `M x0 y0 L x1 y1 ...` string construction with a small helper `drawWire(parent, [[x0, y0], [x1, y1], ...], { cls, arrow, parentGroupId })` that BOTH draws the SVG `<path>` AND pushes `{ points, dashed: cls === "edge-skip", arrow: !!arrow, parentId: parentGroupId || "1" }` into `scene.edges`!
- **`drawTextLabel(parent, x, y, text, parentGroupId = null)`**:
  Record tensor I/O annotations (`x: (b, l, 262)`, `Stage 1 skip`, etc.) as transparent borderless text vertices (`fillColor=none;strokeColor=none;`).

---

## 2. Draw.io Palette Mapping & XML Serialization

Use a single helper `serializeToDrawioXml(scene, docTitle, isLight)`:

```js
function escXml(s) {
  return String(s)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&apos;");
}
```

### Style Presets

1. **Swimlane Group Container** (`parent="1"` or parent group's mxCell ID):
   `swimlane;startSize=24;rounded=1;arcSize=8;dashed=1;dashPattern=4 3;container=1;collapsible=0;whiteSpace=wrap;html=1;fontStyle=1;fontSize=11;fillColor={groupBg};strokeColor={groupStroke};fontColor={textColor};swimlaneFillColor={groupBg};`
2. **Standard Module Box**:
   `rounded=1;whiteSpace=wrap;html=1;arcSize=14;fillColor={fam.fill};strokeColor={fam.stroke};fontColor={textColor};strokeWidth=1.5;verticalAlign=middle;`
3. **Trapezoid (`drawTrapezoid`)**:
   - Note: In Draw.io, `shape=trapezoid;perimeter=trapezoidPerimeter;fixedSize=1;size=14;whiteSpace=wrap;html=1;` narrows at the TOP (`widenUp = true`, matching SVG wider bottom) by default; when narrowing at the BOTTOM (`widenUp = false`, e.g., projections / losses), append `direction=east;`? No — `flipV=1;` cleanly flips the trapezoid upside-down while keeping text upright! (Never use `rotation=180` which flips text upside-down.)
4. **Operation Circle (`‖`, `+`)**:
   `ellipse;whiteSpace=wrap;html=1;aspect=fixed;fillColor={fam.fill};strokeColor={fam.stroke};fontColor={textColor};fontStyle=1;fontSize=13;`
5. **Text Label (`x: (b, l, D)`, skip hint)**:
   `text;html=1;align=center;verticalAlign=middle;resizable=0;points=[];autosize=0;strokeColor=none;fillColor=none;fontColor={subColor};fontSize=11;fontStyle=2;`
6. **Orthogonal Edge with Waypoints**:
   ```xml
   <mxCell id="c_edge_0" value="" style="edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;html=1;strokeColor=#525866;strokeWidth=1.4;endArrow=classic;endFill=1;dashed=0;" edge="1" parent="1">
     <mxGeometry relative="1" as="geometry">
       <mxPoint x="380" y="78" as="sourcePoint"/>
       <mxPoint x="380" y="120" as="targetPoint"/>
       <!-- Intermediate waypoints if points.length > 2 -->
       <Array as="points">
         <mxPoint x="56" y="120"/>
       </Array>
     </mxGeometry>
   </mxCell>
   ```
   - Note: Even when edges start/end inside a nested group, storing edge `parent="1"` with absolute canvas `(x, y)` coordinates guarantees clean rendering in draw.io without coordinate-offset surprises on cross-container arrows!

### Two-Line Rich HTML Label Format

Since `html=1` is enabled on vertex styles:
```js
const val = sub
  ? `<b>${escXml(title)}</b><br/><font style="font-size:10px" color="${subHex}">${escXml(sub)}</font>`
  : `<b>${escXml(title)}</b>`;
```
Escape `val` cleanly when emitting `value="${escXml(val)}"` inside `<mxCell>`.

---

## 3. UI Modal & Export Controls

Provide a toolbar button (`导出 Draw.io`) that:
1. Calls `serializeToDrawioXml(lastScene, ...)` on click.
2. Opens a clean theme-aware overlay showing (assign both `.value` and `.textContent` on the `<textarea>` so DOM snapshots and copy work reliably):
   - Element count summary (`Groups / Nodes / Edges`).
   - Read-only `<textarea>` containing the formatted `<mxfile>...</mxfile>` XML.
   - **Copy XML** (`navigator.clipboard.writeText(...)` with fallback selection copy + `"已复制 ✓"` feedback).
   - **Download `.drawio`** (Blob `application/xml` anchor download named `<model>_<cfg>.drawio`).
3. Closeable via `×` button, backdrop click, or `Escape` key.
