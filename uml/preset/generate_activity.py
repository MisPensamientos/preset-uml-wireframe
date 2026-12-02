#!/usr/bin/env python3
"""Render an activity diagram from an explicit JSON layout.

The JSON layout is intentionally explicit: coordinates are chosen by the
author, while this script applies the approved SIKAP HSU activity preset
(one frame, connected dividers, one start, one end, monochrome shapes).

Usage:
    python generate_activity.py --spec activity_login_layout.json
    python generate_activity.py --spec layout.json --out ../drawio/name.drawio --png
"""
from __future__ import annotations

import argparse
import copy
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from xml.sax.saxutils import escape

from PIL import Image, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))


def load_json(path: str) -> dict:
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)


def merge(base: dict, override: dict) -> dict:
    result = copy.deepcopy(base)
    for key, value in override.items():
        if isinstance(value, dict) and isinstance(result.get(key), dict):
            result[key] = merge(result[key], value)
        else:
            result[key] = value
    return result


def fmt(value: float | int) -> str:
    number = float(value)
    if number.is_integer():
        return str(int(number))
    return f"{number:.2f}".rstrip("0").rstrip(".")


def safe_id(value: str) -> str:
    return re.sub(r"[^A-Za-z0-9_]", "_", value)


def native_path(path: str) -> str:
    if os.name == "nt" and re.match(r"^/[A-Za-z]/", path):
        return path[1].upper() + ":" + path[2:]
    return path


def find_chrome() -> str:
    candidates = [
        os.environ.get("CHROME_EXE", ""),
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    ]
    for candidate in candidates:
        if candidate and os.path.isfile(native_path(candidate)):
            return native_path(candidate)
    found = shutil.which("chrome") or shutil.which("chromium") or shutil.which("msedge")
    if found:
        return found
    raise SystemExit("Chrome/Edge tidak ditemukan; set CHROME_EXE")


def export_svg_to_png(drawio: str, source: str, png: str, scale: int = 2) -> None:
    svg = os.path.splitext(png)[0] + ".svg"
    subprocess.run(
        [drawio, "--export", "--format", "svg", "--theme", "light", "--output", svg, source],
        check=True,
    )
    head = Path(svg).read_text(encoding="utf-8", errors="ignore")[:2000]
    match = re.search(r'width="([0-9.]+)px" +height="([0-9.]+)px"', head)
    if not match:
        raise SystemExit(f"Ukuran SVG tidak ditemukan: {svg}")
    width = round(float(match.group(1)))
    height = round(float(match.group(2)))
    chrome = find_chrome()
    subprocess.run(
        [
            chrome,
            "--headless=new",
            "--disable-gpu",
            "--hide-scrollbars",
            "--no-sandbox",
            "--no-first-run",
            f"--force-device-scale-factor={scale}",
            "--run-all-compositor-stages-before-draw",
            f"--screenshot={png}",
            f"--window-size={width},{height}",
            Path(svg).resolve().as_uri(),
        ],
        check=True,
    )
    if not os.path.isfile(png) or os.path.getsize(png) == 0:
        raise SystemExit(f"PNG gagal dibuat dari SVG: {png}")
    with Image.open(png) as image:
        ImageOps.expand(image.convert("RGB"), border=16, fill="white").save(png)


def xml_attr(value: str) -> str:
    return escape(str(value), {'"': "&quot;"})


def svg_escape(value: str) -> str:
    return escape(str(value).replace("<br>", " "), {'"': "&quot;"})


def svg_wrap(text: str, max_w: float, font_size: float) -> list[str]:
    """Pecah teks per <br> lalu bungkus per kata; lebar huruf diperkirakan 0.55 em."""
    limit = max(4, int(max_w / (font_size * 0.5)))
    lines: list[str] = []
    for chunk in str(text).split("<br>"):
        words = chunk.split()
        if not words:
            lines.append("")
            continue
        current = ""
        for word in words:
            candidate = f"{current} {word}".strip()
            if len(candidate) <= limit:
                current = candidate
            else:
                if current:
                    lines.append(current)
                current = word
        if current:
            lines.append(current)
    return lines


def svg_text_block(text: str, cx: float, cy: float, max_w: float, font_size: float, bold: bool = False, max_h: float = 0) -> str:
    size = font_size
    lines = svg_wrap(text, max_w, size)
    if max_h:
        while size > 30 and len(lines) * size * 1.25 > max_h:
            size -= 2
            lines = svg_wrap(text, max_w, size)
    line_h = size * 1.25
    start = cy - (len(lines) - 1) * line_h / 2
    weight = ' font-weight="bold"' if bold else ""
    spans = "".join(
        f'<tspan x="{cx:.1f}" y="{start + i * line_h + size * 0.35:.1f}">{svg_escape(line)}</tspan>'
        for i, line in enumerate(lines)
    )
    return (
        f'<text font-family="Helvetica, Arial, sans-serif" font-size="{size:.1f}" '
        f'fill="#000000" text-anchor="middle"{weight}>{spans}</text>'
    )


def svg_shape(shape: str, x: float, y: float, w: float, h: float) -> str:
    style = 'fill="#ffffff" stroke="#000000" stroke-width="2"'
    if shape == "process":
        return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" {style}/>'
    if shape == "terminator":
        return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{h / 2}" ry="{h / 2}" {style}/>'
    if shape in ("start", "end"):
        return f'<ellipse cx="{x + w / 2}" cy="{y + h / 2}" rx="{w / 2}" ry="{h / 2}" {style}/>'
    if shape == "decision":
        cx, cy = x + w / 2, y + h / 2
        pts = f"{cx},{y} {x + w},{cy} {cx},{y + h} {x},{cy}"
        return f'<polygon points="{pts}" {style}/>'
    if shape == "io":
        k = min(w * 0.18, h * 0.45)
        pts = f"{x + k},{y} {x + w},{y} {x + w - k},{y + h} {x},{y + h}"
        return f'<polygon points="{pts}" {style}/>'
    if shape == "manual":
        k = min(w * 0.16, h * 0.5)
        pts = f"{x + k},{y} {x + w - k},{y} {x + w},{y + h} {x},{y + h}"
        return f'<polygon points="{pts}" {style}/>'
    if shape == "document":
        return (
            f'<path d="M{x},{y} H{x + w} V{y + h * 0.82} '
            f'C{x + w * 0.66},{y + h * 1.05} {x + w * 0.33},{y + h * 0.6} {x},{y + h * 0.86} Z" {style}/>'
        )
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" {style}/>'


def svg_to_png(svg_path: str, png_path: str, scale: int = 2) -> None:
    head = Path(svg_path).read_text(encoding="utf-8", errors="ignore")[:2000]
    match = re.search(r'width="([0-9.]+)" +height="([0-9.]+)"', head)
    if not match:
        raise SystemExit(f"Ukuran SVG tidak ditemukan: {svg_path}")
    width = round(float(match.group(1)))
    height = round(float(match.group(2)))
    chrome = find_chrome()
    subprocess.run(
        [
            chrome,
            "--headless=new",
            "--disable-gpu",
            "--hide-scrollbars",
            "--no-sandbox",
            "--no-first-run",
            f"--force-device-scale-factor={scale}",
            "--run-all-compositor-stages-before-draw",
            f"--screenshot={png_path}",
            f"--window-size={width},{height}",
            Path(svg_path).resolve().as_uri(),
        ],
        check=True,
    )
    if not os.path.isfile(png_path) or os.path.getsize(png_path) == 0:
        raise SystemExit(f"PNG gagal dibuat dari SVG: {png_path}")
    with Image.open(png_path) as image:
        ImageOps.expand(image.convert("RGB"), border=16, fill="white").save(png_path)


def write_svg(cfg: dict, out: str) -> None:
    """Renderer SVG mandiri (draw.io CLI tidak tersedia): bentuk flowchart standar."""
    frame = cfg["frame"]
    canvas = cfg["canvas"]
    width = float(canvas["width"])
    height = float(canvas["height"])
    font_size = float(cfg.get("font", {}).get("size", 23))
    label_cfg = cfg.get("label", {}) or {}
    label_font = float(label_cfg.get("font_size") or cfg.get("label_font_size", font_size * 0.82))
    halo = float(label_cfg.get("halo_width", 10))
    header_font = float(cfg.get("header_font_size", font_size))
    header_h = float(cfg.get("header_height", 36))
    content_bottom = max(
        (float(n["y"]) + float(n["h"]) for n in cfg.get("nodes", [])),
        default=float(frame["y"]) + float(frame["height"]),
    )
    height = max(height, content_bottom + 60)
    frame_height = max(float(frame["height"]), height - float(frame["y"]) - 24)
    items: list[str] = [f'<rect width="{width}" height="{height}" fill="#ffffff"/>']
    items.append(svg_shape("process", float(frame["x"]), float(frame["y"]), float(frame["width"]), frame_height).replace('fill="#ffffff" ', 'fill="none" '))
    for divider in cfg.get("dividers", []):
        x = float(divider["x"] if isinstance(divider, dict) else divider)
        items.append(f'<line x1="{x}" y1="{frame["y"]}" x2="{x}" y2="{float(frame["y"]) + frame_height}" stroke="#000000" stroke-width="2"/>')
    if cfg.get("header_line", True):
        y = float(frame["y"]) + header_h
        items.append(f'<line x1="{frame["x"]}" y1="{y}" x2="{float(frame["x"]) + float(frame["width"])}" y2="{y}" stroke="#000000" stroke-width="2"/>')
    for header in cfg.get("headers", []):
        hx = float(header.get("x", frame["x"]))
        hw = float(header.get("width", frame["width"]))
        items.append(svg_text_block(header.get("label", ""), hx + hw / 2, float(frame["y"]) + header_h / 2, hw - 24, header_font, bold=True))

    geometry = {}
    for node in cfg.get("nodes", []):
        node_id = safe_id(node["id"])
        kind = node.get("type", "action")
        x, y, w, h = (float(node[k]) for k in ("x", "y", "w", "h"))
        text = node.get("text", "")
        if not text and node.get("type") in ("start", "end"):
            text = str(cfg.get(node.get("type"), {}).get("label", ""))
        geometry[node_id] = (x, y, w, h)
        if kind == "label":
            items.append(
                svg_text_block(text, x + w / 2, y + h / 2, max(w, 400), label_font, bold=True)
                .replace("<text ", f'<text stroke="#ffffff" stroke-width="{halo:g}" paint-order="stroke" stroke-linejoin="round" ', 1)
            )
            continue
        if kind == "start":
            shape = cfg.get("start", {}).get("shape", "start")
        elif kind == "end":
            shape = cfg.get("end", {}).get("shape", "end")
        elif kind == "decision":
            shape = "decision"
        elif kind in ("io", "manual", "document", "display"):
            shape = kind
        else:
            shape = "process"
        items.append(svg_shape(shape, x, y, w, h))
        if kind == "end" and shape == "end":
            inner = float(node.get("inner", cfg.get("end", {}).get("inner", 20)))
            items.append(f'<ellipse cx="{x + w / 2}" cy="{y + h / 2}" rx="{inner / 2}" ry="{inner / 2}" fill="#000000"/>')
        if kind in ("start", "end") and not text:
            continue
        pad = 44.0
        if shape == "io":
            pad = 2 * min(w * 0.18, h * 0.45) + 24
        elif shape == "manual":
            pad = 2 * min(w * 0.16, h * 0.5) + 24
        elif shape == "decision":
            pad = w * 0.36
        elif shape == "terminator":
            pad = h * 0.6
        items.append(svg_text_block(text, x + w / 2, y + h / 2, w - pad, float(node.get("font_size", font_size)), max_h=h - 28))

    for edge_spec in cfg.get("edges", []):
        sx, sy, sw, sh = geometry[safe_id(edge_spec["source"])]
        tx, ty, tw, th = geometry[safe_id(edge_spec["target"])]
        exit_xy = edge_spec.get("exit", [0.5, 0.5])
        entry_xy = edge_spec.get("entry", [0.5, 0.5])
        pts = [(sx + float(exit_xy[0]) * sw, sy + float(exit_xy[1]) * sh)]
        pts += [(float(px), float(py)) for px, py in edge_spec.get("points") or []]
        pts.append((tx + float(entry_xy[0]) * tw, ty + float(entry_xy[1]) * th))
        poly = " ".join(f"{px:.1f},{py:.1f}" for px, py in pts)
        items.append(
            f'<polyline points="{poly}" fill="none" stroke="#000000" stroke-width="2" '
            f'marker-end="url(#arrow)"/>'
        )

    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}"><defs>'
        '<marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
        '<path d="M0,0 L10,5 L0,10 z" fill="#000000"/></marker></defs>'
        + "".join(items)
        + "</svg>"
    )
    Path(out).write_text(svg, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Render an activity diagram from JSON")
    parser.add_argument("--spec", default=os.path.join(HERE, "activity_spec.json"))
    parser.add_argument("--preset", default=os.path.join(HERE, "activity_preset.json"))
    parser.add_argument("--out")
    parser.add_argument("--png", action="store_true")
    parser.add_argument("--png-path")
    parser.add_argument("--svg", action="store_true")
    parser.add_argument("--drawio", default=os.environ.get("DRAWIO_EXE"))
    args = parser.parse_args()

    preset = load_json(args.preset)
    spec = load_json(args.spec)
    cfg = merge(preset, spec)

    font_size = float(cfg.get("font", {}).get("size", 23))
    font_family = cfg.get("font", {}).get("family", "Helvetica")
    stroke = float(cfg.get("stroke_width", 1.5))
    colors = cfg.get("colors", {})
    fill = colors.get("fill", "#ffffff")
    stroke_color = colors.get("stroke", "#000000")
    text_color = colors.get("text", "#000000")
    header_height = float(cfg.get("header_height", 36))
    frame = cfg["frame"]
    canvas = cfg["canvas"]
    width_px = float(canvas["width"])
    height_px = float(canvas["height"])

    common = f"fontSize={fmt(font_size)};fontFamily={font_family};strokeWidth={fmt(stroke)};fillColor={fill};strokeColor={stroke_color};fontColor={text_color};"
    frame_style = f"rounded=0;whiteSpace=wrap;html=1;{common}"
    action_shape = str(cfg.get("action", {}).get("shape", "activity"))
    if action_shape == "process":
        action_style = f"rounded=0;whiteSpace=wrap;html=1;{common}"
    else:
        action_style = f"rounded=1;arcSize={fmt(cfg.get('action', {}).get('arcSize', 12))};whiteSpace=wrap;html=1;{common}"
    decision_style = f"rhombus;whiteSpace=wrap;html=1;{common}"
    terminator_style = f"rounded=1;arcSize=50;whiteSpace=wrap;html=1;{common}"
    io_style = (
        "shape=parallelogram;perimeter=parallelogramPerimeter;fixedSize=1;size=40;"
        f"whiteSpace=wrap;html=1;{common}"
    )
    manual_style = (
        "shape=trapezoid;perimeter=trapezoidPerimeter;fixedSize=1;size=40;direction=north;"
        f"whiteSpace=wrap;html=1;{common}"
    )
    document_style = f"shape=document;boundedLbl=1;whiteSpace=wrap;html=1;{common}"
    start_style = f"ellipse;html=1;fillColor={stroke_color};strokeColor={stroke_color};strokeWidth={fmt(stroke)};"
    end_outer_style = f"ellipse;html=1;fillColor={fill};strokeColor={stroke_color};strokeWidth={fmt(stroke)};"
    end_inner_style = f"ellipse;html=1;fillColor={stroke_color};strokeColor={stroke_color};strokeWidth={fmt(stroke)};"
    edge_style = f"edgeStyle=none;curved=0;rounded=0;html=1;endArrow=classic;endFill=1;strokeWidth={fmt(stroke)};strokeColor={stroke_color};"
    label_style = f"text;html=1;align=center;verticalAlign=middle;fontSize={fmt(cfg.get('label_font_size', font_size * 0.82))};fontStyle=1;fontColor={text_color};"
    header_font_size = float(cfg.get("header_font_size", font_size))
    header_style = f"text;html=1;align=center;verticalAlign=middle;fontSize={fmt(header_font_size)};fontStyle=1;fontColor={text_color};"
    divider_style = f"edgeStyle=none;curved=0;rounded=0;html=1;endArrow=none;strokeWidth={fmt(stroke)};strokeColor={stroke_color};"

    cells: list[str] = []

    def vertex(cell_id: str, value: str, style: str, x: float, y: float, w: float, h: float) -> None:
        cells.append(
            f'<mxCell id="{cell_id}" value="{xml_attr(value)}" style="{style}" vertex="1" parent="1">'
            f'<mxGeometry x="{fmt(x)}" y="{fmt(y)}" width="{fmt(w)}" height="{fmt(h)}" as="geometry" /></mxCell>'
        )

    def line(cell_id: str, x1: float, y1: float, x2: float, y2: float) -> None:
        cells.append(
            f'<mxCell id="{cell_id}" style="{divider_style}" edge="1" parent="1">'
            f'<mxGeometry relative="1" as="geometry"><mxPoint x="{fmt(x1)}" y="{fmt(y1)}" as="sourcePoint" />'
            f'<mxPoint x="{fmt(x2)}" y="{fmt(y2)}" as="targetPoint" /></mxGeometry></mxCell>'
        )

    def edge(cell_id: str, source: str, target: str, exit_xy: list[float], entry_xy: list[float], points: list[list[float]]) -> None:
        style = (
            edge_style
            + f"exitX={fmt(exit_xy[0])};exitY={fmt(exit_xy[1])};"
            + f"entryX={fmt(entry_xy[0])};entryY={fmt(entry_xy[1])};"
        )
        pts = ""
        if points:
            pts = '<Array as="points">' + "".join(f'<mxPoint x="{fmt(x)}" y="{fmt(y)}" />' for x, y in points) + "</Array>"
        cells.append(
            f'<mxCell id="{cell_id}" style="{style}" edge="1" parent="1" source="{source}" target="{target}">'
            f'<mxGeometry relative="1" as="geometry">{pts}</mxGeometry></mxCell>'
        )

    frame_x = float(frame["x"])
    frame_y = float(frame["y"])
    frame_w = float(frame["width"])
    frame_h = float(frame["height"])

    vertex("frame", "", frame_style, frame_x, frame_y, frame_w, frame_h)

    for index, divider in enumerate(cfg.get("dividers", []), start=1):
        x = float(divider["x"] if isinstance(divider, dict) else divider)
        line(f"divider_{index}", x, frame_y, x, frame_y + frame_h)

    if cfg.get("header_line", True):
        line("header_line", frame_x, frame_y + header_height, frame_x + frame_w, frame_y + header_height)

    for index, header in enumerate(cfg.get("headers", []), start=1):
        vertex(
            f"head_{index}",
            header.get("label", ""),
            header_style,
            float(header.get("x", frame_x)),
            frame_y,
            float(header.get("width", frame_w)),
            header_height,
        )

    geometry: dict[str, tuple[float, float, float, float]] = {}

    def node_style(base_style: str, node: dict) -> str:
        if "font_size" not in node:
            return base_style
        return re.sub(r"fontSize=[^;]+", f"fontSize={fmt(float(node['font_size']))}", base_style)

    for node in cfg.get("nodes", []):
        node_id = safe_id(node["id"])
        node_type = node.get("type", "action")
        x = float(node["x"])
        y = float(node["y"])
        w = float(node["w"])
        h = float(node["h"])
        value = node.get("text", "")
        if node_type == "action":
            vertex(node_id, value, action_style, x, y, w, h)
        elif node_type == "decision":
            vertex(node_id, value, node_style(decision_style, node), x, y, w, h)
        elif node_type == "start":
            if str(cfg.get("start", {}).get("shape", "circle")) == "terminator":
                vertex(node_id, value, terminator_style, x, y, w, h)
            else:
                vertex(node_id, "", start_style, x, y, w, h)
        elif node_type == "end":
            if str(cfg.get("end", {}).get("shape", "circle")) == "terminator":
                vertex(node_id, value, terminator_style, x, y, w, h)
            else:
                inner = float(node.get("inner", cfg.get("end", {}).get("inner", 20)))
                vertex(node_id, "", end_outer_style, x, y, w, h)
                vertex(f"{node_id}__inner", "", end_inner_style, x + (w - inner) / 2, y + (h - inner) / 2, inner, inner)
        elif node_type == "io":
            vertex(node_id, value, node_style(io_style, node), x, y, w, h)
        elif node_type == "manual":
            vertex(node_id, value, node_style(manual_style, node), x, y, w, h)
        elif node_type == "document":
            vertex(node_id, value, node_style(document_style, node), x, y, w, h)
        elif node_type == "label":
            vertex(node_id, value, node_style(label_style, node), x, y, w, h)
        else:
            raise SystemExit(f"Tipe node tidak dikenal: {node_type}")
        geometry[node_id] = (x, y, w, h)

    problems: list[str] = []
    for edge_spec in cfg.get("edges", []):
        source = safe_id(edge_spec["source"])
        target = safe_id(edge_spec["target"])
        if source not in geometry or target not in geometry:
            raise SystemExit(f"Edge {edge_spec.get('id')} merujuk node yang tidak ada")
        exit_xy = edge_spec.get("exit", [0.5, 0.5])
        entry_xy = edge_spec.get("entry", [0.5, 0.5])
        points = edge_spec.get("points", [])
        edge(safe_id(edge_spec["id"]), source, target, exit_xy, entry_xy, points)

        sx, sy, sw, sh = geometry[source]
        tx, ty, tw, th = geometry[target]
        path = [(sx + float(exit_xy[0]) * sw, sy + float(exit_xy[1]) * sh)]
        path += [(float(px), float(py)) for px, py in points]
        path.append((tx + float(entry_xy[0]) * tw, ty + float(entry_xy[1]) * th))
        for (x1, y1), (x2, y2) in zip(path, path[1:]):
            if abs(x1 - x2) > 0.01 and abs(y1 - y2) > 0.01:
                problems.append(f"{edge_spec['id']}: segmen diagonal ({fmt(x1)},{fmt(y1)})->({fmt(x2)},{fmt(y2)})")

    name = cfg.get("name", "Activity Diagram")
    diagram_id = cfg.get("diagram_id", safe_id(name.lower()))
    output = args.out or cfg.get("output", "activity_diagram.drawio")
    output = os.path.abspath(output)
    os.makedirs(os.path.dirname(output), exist_ok=True)

    xml = f'''<mxfile host="app.diagrams.net" pages="1">
  <diagram id="{diagram_id}" name="{xml_attr(name)}">
    <mxGraphModel dx="{fmt(width_px)}" dy="{fmt(height_px)}" grid="0" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="{fmt(width_px)}" pageHeight="{fmt(height_px)}" math="0" shadow="0">
      <root>
        <mxCell id="0" />
        <mxCell id="1" parent="0" />
        {chr(10).join('        ' + cell for cell in cells)}
      </root>
    </mxGraphModel>
  </diagram>
</mxfile>
'''
    with open(output, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(xml)
    print(f"drawio: {output}")
    if problems:
        print("PERINGATAN geometri:")
        for problem in problems:
            print(" -", problem)

    if args.svg or args.png:
        svg = os.path.splitext(output)[0] + ".svg"
        write_svg(cfg, svg)
        print(f"svg:    {svg}")
        if args.png:
            png = args.png_path or os.path.splitext(output)[0] + ".png"
            svg_to_png(svg, png, scale=2)
            print(f"png:    {png}")
        return

    if args.png:
        if not args.drawio:
            raise SystemExit("--png membutuhkan --drawio atau environment variable DRAWIO_EXE")
        exe = native_path(args.drawio)
        if not os.path.isfile(exe):
            raise SystemExit(f"draw.io tidak ditemukan: {exe}")
        png = args.png_path or os.path.splitext(output)[0] + ".png"
        if str(cfg.get("png_renderer", "drawio")) == "chrome_svg":
            export_svg_to_png(exe, output, png, scale=2)
        else:
            subprocess.run(
                [exe, "--export", "--format", "png", "--scale", "2", "--border", "8", "--output", png, output],
                check=True,
            )
        if not os.path.isfile(png) or os.path.getsize(png) == 0:
            raise SystemExit(f"PNG gagal dibuat: {png}")
        print(f"png:    {png}")


if __name__ == "__main__":
    main()
