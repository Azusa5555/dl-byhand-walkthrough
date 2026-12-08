#!/usr/bin/env python3
"""Validation, conditional preview screenshot capture, and Draw.io XML check CLI
for the dl-byhand-walkthrough skill.

Uses Python 3 standard library only.
"""

from __future__ import annotations

import argparse
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.parse
import xml.etree.ElementTree as ET
from typing import Any


def write_json(path: pathlib.Path, payload: dict[str, Any]) -> None:
  path.parent.mkdir(parents=True, exist_ok=True)
  path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")


def extract_inline_scripts(html: str) -> str:
  pattern = re.compile(r"<script(?![^>]*\bsrc\s*=)[^>]*>([\s\S]*?)</script>", re.IGNORECASE)
  blocks = [m.group(1) for m in pattern.finditer(html)]
  return "\n;\n".join(blocks)


def extract_style_blocks(html: str) -> str:
  pattern = re.compile(r"<style[^>]*>([\s\S]*?)</style>", re.IGNORECASE)
  return "\n".join(m.group(1) for m in pattern.finditer(html))


def parse_string_list(raw: str) -> list[str]:
  return re.findall(r"""["']([a-zA-Z0-9_-]+)["']""", raw)


def run_validate(html_path: pathlib.Path, out_path: pathlib.Path) -> int:
  if not html_path.is_file():
    payload = {"ok": False, "errors": [f"HTML file not found: {html_path}"]}
    write_json(out_path, payload)
    print(f"Validation failed: report written to {out_path}", file=sys.stderr)
    return 1

  html = html_path.read_text(encoding="utf-8")
  css = extract_style_blocks(html)
  js = extract_inline_scripts(html)

  errors: list[str] = []
  warnings: list[str] = []

  # 1. CSS :root override and embed checks
  root_match = re.search(r":root\s*\{([^}]*)\}", css, re.IGNORECASE | re.DOTALL)
  if root_match and ("--" in root_match.group(1) or "#" in root_match.group(1)):
    errors.append(
        "Forbidden :root color/variable override detected in <style>; scope variables on .bh-shell / .bh-shell.theme-light instead."
    )
  if "<agent-embed" in html.lower():
    errors.append("Standalone walkthrough HTML must not contain <agent-embed>.")

  # 2. Required Light/Dark theme & Draw.io export hooks
  has_light_theme = ".theme-light" in css and ("theme-light" in js or "toggleTheme" in js or "theme" in js)
  if not has_light_theme:
    errors.append("Missing Light/Dark theme toggle CSS/JS hooks (.theme-light).")

  has_drawio = "<mxfile" in js and "mxGraphModel" in js
  if not has_drawio:
    errors.append("Missing Draw.io XML (<mxfile> / mxGraphModel) export serializer in script.")

  # 3. Node.js syntax check on extracted inline script
  node_exe = shutil.which("node")
  js_syntax_ok: bool | None = None
  if not js.strip():
    errors.append("No inline <script> block found in HTML.")
  elif node_exe:
    with tempfile.NamedTemporaryFile("w", suffix=".js", encoding="utf-8", delete=False) as tmp:
      tmp.write(js)
      tmp_path = pathlib.Path(tmp.name)
    try:
      proc = subprocess.run([node_exe, "--check", str(tmp_path)], capture_output=True, text=True)
      if proc.returncode != 0:
        js_syntax_ok = False
        errors.append(f"node --check syntax error: {proc.stderr.strip() or proc.stdout.strip()}")
      else:
        js_syntax_ok = True
    finally:
      tmp_path.unlink(missing_ok=True)
  else:
    warnings.append("node executable not found on PATH; skipped JS syntax check.")

  # 4. Bidirectional node ID & ANCESTORS integrity check
  drawn_literals = set(
      re.findall(
          r"""(?:drawBox|drawTrapezoid|drawOpCircle|makeGroupShell)\s*\([^,]+,\s*["']([a-zA-Z0-9_-]+)["']""",
          js,
      )
  )
  obj_ids = set(re.findall(r"""\bid\s*:\s*["']([a-zA-Z0-9_-]+)["']""", js))
  known_diagram_ids = drawn_literals | obj_ids

  code_nodes: set[str] = set()
  for m in re.finditer(r"""\bnodes\s*:\s*\[([^\]]*)\]""", js):
    code_nodes.update(parse_string_list(m.group(1)))
  for m in re.finditer(r"""\bprimary\s*:\s*["']([a-zA-Z0-9_-]+)["']""", js):
    code_nodes.add(m.group(1))

  orphan_code_nodes = sorted(code_nodes - known_diagram_ids)
  if orphan_code_nodes:
    errors.append(
        f"Code lines reference unknown diagram node IDs not created in SVG helpers: {orphan_code_nodes}"
    )

  anc_match = re.search(r"""\bconst\s+ANCESTORS\s*=\s*\{([\s\S]*?)\};""", js)
  ancestor_groups: set[str] = set()
  max_nesting_depth = 1
  if anc_match:
    for line in anc_match.group(1).splitlines():
      km = re.match(r"""^\s*["']?([a-zA-Z0-9_-]+)["']?\s*:\s*\[([^\]]*)\]""", line)
      if not km:
        continue
      child_id = km.group(1)
      chain = parse_string_list(km.group(2))
      max_nesting_depth = max(max_nesting_depth, len(chain) + 1)
      ancestor_groups.update(chain)
      if child_id not in known_diagram_ids:
        errors.append(f"ANCESTORS key '{child_id}' is not a known diagram node ID.")
      for anc in chain:
        if anc not in known_diagram_ids:
          errors.append(f"ANCESTORS parent '{anc}' (for '{child_id}') is not a known diagram node ID.")
  else:
    warnings.append("ANCESTORS map not found; assuming single-level flat diagram.")

  # 5. Structural complexity estimate -> conditional screenshot audit
  group_calls = len(re.findall(r"""makeGroupShell\s*\(""", js))
  wire_calls = len(re.findall(r"""(?:drawWire|pathArrow|pathLine)\s*\(""", js))
  node_count = len(known_diagram_ids)
  needs_screenshot_audit = (
      max_nesting_depth >= 2
      or len(ancestor_groups) >= 3
      or group_calls >= 3
      or node_count >= 12
      or wire_calls >= 12
  )

  ok = len(errors) == 0
  payload: dict[str, Any] = {
      "ok": ok,
      "html": str(html_path),
      "js_syntax_ok": js_syntax_ok,
      "has_light_theme": has_light_theme,
      "has_drawio_export": has_drawio,
      "counts": {
          "known_diagram_ids": node_count,
          "code_referenced_ids": len(code_nodes),
          "collapsible_ancestor_groups": len(ancestor_groups),
          "makeGroupShell_calls": group_calls,
          "wire_calls": wire_calls,
          "max_nesting_depth": max_nesting_depth,
      },
      "needs_screenshot_audit": needs_screenshot_audit,
      "warnings": warnings,
      "errors": errors,
  }
  write_json(out_path, payload)
  if not ok:
    print(f"Validation FAILED ({len(errors)} error(s)); details: {out_path}", file=sys.stderr)
    return 1
  print(
      f"Validation passed (needs_screenshot_audit={needs_screenshot_audit}); report: {out_path}"
  )
  return 0


def find_browser_executable() -> str | None:
  candidates = [
      r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
      r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
      r"C:\Program Files\Google\Chrome\Application\chrome.exe",
      r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
      shutil.which("msedge"),
      shutil.which("microsoft-edge"),
      shutil.which("google-chrome"),
      shutil.which("chromium"),
  ]
  for c in candidates:
    if c and pathlib.Path(c).is_file():
      return str(c)
  return None


DEFAULT_STATE_MAP: dict[str, tuple[str, str]] = {
    "default": ("", "1440,900"),
    "expand": ("?expand=all", "1440,900"),
    "light": ("?theme=light", "1440,900"),
    "light_expand": ("?theme=light&expand=all", "1440,900"),
    "dark": ("?theme=dark", "1440,900"),
    "mobile": ("", "808,900"),
    "mobile_light": ("?theme=light", "808,900"),
}


def split_state_tokens(raw: str) -> list[str]:
  tokens: list[str] = []
  for part in re.split(r"[,;]", raw):
    part = part.strip()
    if not part:
      continue
    if tokens and re.fullmatch(r"\d+", part) and re.search(r"@\d+$", tokens[-1]):
      tokens[-1] = f"{tokens[-1]},{part}"
    else:
      tokens.append(part)
  return tokens


def parse_state_spec(token: str) -> tuple[str, str, str]:
  token = token.strip()
  if "=" in token:
    name, rest = token.split("=", 1)
    if "@" in rest:
      query, size = rest.rsplit("@", 1)
    else:
      query, size = rest, "1440,900"
    size = size.strip().lower().replace("x", ",")
    if query and not query.startswith("?"):
      query = "?" + query
    return name.strip(), query, size
  if token in DEFAULT_STATE_MAP:
    query, size = DEFAULT_STATE_MAP[token]
    return token, query, size
  raise ValueError(
      f"Unknown state '{token}'. Use built-in names ({', '.join(DEFAULT_STATE_MAP)}) or 'name=?query@WxH'."
  )


def run_preview(
    html_path: pathlib.Path,
    states_csv: str,
    out_dir: pathlib.Path,
    out_path: pathlib.Path,
) -> int:
  if not html_path.is_file():
    write_json(out_path, {"ok": False, "errors": [f"HTML file not found: {html_path}"]})
    print(f"Preview failed: HTML not found: {html_path}", file=sys.stderr)
    return 1

  browser = find_browser_executable()
  if not browser:
    payload = {
        "ok": False,
        "skipped": True,
        "errors": ["No headless Chromium/Edge executable found on this machine."],
        "screenshots": [],
    }
    write_json(out_path, payload)
    print(f"Preview skipped (no browser found); report: {out_path}", file=sys.stderr)
    return 1

  specs = [parse_state_spec(s) for s in split_state_tokens(states_csv)]
  if not specs:
    write_json(out_path, {"ok": False, "errors": ["No preview states requested."]})
    return 1

  out_dir.mkdir(parents=True, exist_ok=True)
  file_uri = html_path.resolve().as_uri()
  prof_dir = pathlib.Path(tempfile.mkdtemp(prefix="bh_preview_prof_"))
  screenshots: list[dict[str, Any]] = []
  errors: list[str] = []

  try:
    for name, query, size in specs:
      png_path = (out_dir / f"{name}.png").resolve()
      if png_path.exists():
        png_path.unlink()
      url = f"{file_uri}{query}"
      cmd = [
          browser,
          "--headless",
          "--disable-gpu",
          "--no-first-run",
          f"--user-data-dir={prof_dir}",
          f"--window-size={size}",
          "--virtual-time-budget=2500",
          f"--screenshot={png_path}",
          url,
      ]
      proc = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
      if png_path.is_file() and png_path.stat().st_size > 0:
        screenshots.append({
            "state": name,
            "url": url,
            "window_size": size,
            "path": str(png_path),
            "bytes": png_path.stat().st_size,
        })
      else:
        errors.append(
            f"State '{name}' failed (exit {proc.returncode}): {proc.stderr.strip() or 'no screenshot created'}"
        )
  finally:
    shutil.rmtree(prof_dir, ignore_errors=True)

  ok = len(errors) == 0 and len(screenshots) == len(specs)
  payload = {
      "ok": ok,
      "browser": browser,
      "screenshots": screenshots,
      "errors": errors,
  }
  write_json(out_path, payload)
  if not ok:
    print(f"Preview finished with {len(errors)} error(s); report: {out_path}", file=sys.stderr)
    return 1
  print(f"Captured {len(screenshots)} preview PNG(s); report: {out_path}")
  return 0


def run_verify_drawio(xml_path: pathlib.Path, out_path: pathlib.Path) -> int:
  if not xml_path.is_file():
    write_json(out_path, {"ok": False, "errors": [f"Draw.io XML not found: {xml_path}"]})
    return 1

  errors: list[str] = []
  raw = xml_path.read_text(encoding="utf-8")
  try:
    root = ET.fromstring(raw)
  except ET.ParseError as exc:
    write_json(out_path, {"ok": False, "errors": [f"XML parse error: {exc}"]})
    print(f"Draw.io XML invalid: {exc}", file=sys.stderr)
    return 1

  if root.tag != "mxfile":
    errors.append(f"Expected root tag <mxfile>, got <{root.tag}>.")
  graph_root = root.find("./diagram/mxGraphModel/root")
  if graph_root is None:
    errors.append("Missing ./diagram/mxGraphModel/root hierarchy.")
    cells: list[ET.Element] = []
  else:
    cells = graph_root.findall("mxCell")

  ids: set[str] = set()
  dup_ids: list[str] = []
  parents_to_check: list[tuple[str, str]] = []
  containers = 0
  vertices = 0
  edges = 0

  for cell in cells:
    cid = cell.attrib.get("id")
    if not cid:
      errors.append("Found <mxCell> without id attribute.")
      continue
    if cid in ids:
      dup_ids.append(cid)
    ids.add(cid)
    parent = cell.attrib.get("parent")
    if parent is not None:
      parents_to_check.append((cid, parent))
    if cell.attrib.get("vertex") == "1":
      vertices += 1
      if "container=1" in cell.attrib.get("style", "") or "swimlane" in cell.attrib.get("style", ""):
        containers += 1
    elif cell.attrib.get("edge") == "1":
      edges += 1

  if "0" not in ids or "1" not in ids:
    errors.append("Draw.io <root> must include base mxCell id='0' and id='1'.")
  if dup_ids:
    errors.append(f"Duplicate mxCell IDs: {dup_ids}")
  for cid, parent in parents_to_check:
    if parent not in ids:
      errors.append(f"mxCell '{cid}' references missing parent '{parent}'.")
  if vertices == 0:
    errors.append("Exported Draw.io graph contains 0 vertices.")

  ok = len(errors) == 0
  payload = {
      "ok": ok,
      "xml": str(xml_path),
      "counts": {
          "total_cells": len(cells),
          "containers": containers,
          "vertices": vertices,
          "edges": edges,
      },
      "errors": errors,
  }
  write_json(out_path, payload)
  if not ok:
    print(f"Draw.io XML check FAILED; report: {out_path}", file=sys.stderr)
    return 1
  print(
      f"Draw.io XML valid ({vertices} vertices, {containers} containers, {edges} edges); report: {out_path}"
  )
  return 0


def build_parser() -> argparse.ArgumentParser:
  parser = argparse.ArgumentParser(
      prog="walkthrough_tools",
      description="Validation and visual QA helper for dl-byhand-walkthrough artifacts.",
  )
  sub = parser.add_subparsers(dest="command", required=True)

  p_val = sub.add_parser("validate", help="Validate HTML walkthrough syntax, links, themes, and Draw.io support.")
  p_val.add_argument("--html", required=True, type=pathlib.Path, help="Path to standalone walkthrough HTML.")
  p_val.add_argument("--output", required=True, type=pathlib.Path, help="Path to write JSON report.")

  p_prev = sub.add_parser("preview", help="Capture headless browser screenshots for complex diagrams.")
  p_prev.add_argument("--html", required=True, type=pathlib.Path, help="Path to standalone walkthrough HTML.")
  p_prev.add_argument(
      "--states",
      required=True,
      help="Comma-separated state names (default,expand,light,light_expand,mobile) or name=?q@W,H.",
  )
  p_prev.add_argument("--out-dir", required=True, type=pathlib.Path, help="Directory to store PNG previews.")
  p_prev.add_argument("--output", required=True, type=pathlib.Path, help="Path to write JSON report.")

  p_xml = sub.add_parser("verify-drawio", help="Validate exported .drawio XML schema and mxCell references.")
  p_xml.add_argument("--xml", required=True, type=pathlib.Path, help="Path to exported .drawio file.")
  p_xml.add_argument("--output", required=True, type=pathlib.Path, help="Path to write JSON report.")
  return parser


def main() -> int:
  parser = build_parser()
  args = parser.parse_args()
  if args.command == "validate":
    return run_validate(args.html, args.output)
  if args.command == "preview":
    return run_preview(args.html, args.states, args.out_dir, args.output)
  if args.command == "verify-drawio":
    return run_verify_drawio(args.xml, args.output)
  return 1


if __name__ == "__main__":
  sys.exit(main())
