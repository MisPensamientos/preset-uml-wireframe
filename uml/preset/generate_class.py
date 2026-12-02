#!/usr/bin/env python3
"""Render a UML class diagram from an explicit JSON layout.

The layout chooses class positions and orthogonal waypoints. The preset owns
the visual tokens (font sizes, stroke, arrowhead size, colors, box width).
This mirrors generate_activity.py: geometry is explicit, styling is reusable.

Usage:
    python generate_class.py --spec class_diagram.json
    python generate_class.py --spec class_diagram.json --out ../drawio/class_diagram.drawio --png
"""
from __future__ import annotations

import argparse
import copy
import html
import json
import os
import re
import subprocess
from xml.sax.saxutils import escape

from PIL import ImageFont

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
    return f"{number:.4f}".rstrip("0").rstrip(".")


def safe_id(value: str) -> str:
    return re.sub(r"[^A-Za-z0-9_]", "_", value)


def native_path(path: str) -> str:
    if os.name == "nt" and re.match(r"^/[A-Za-z]/", path):
        return path[1].upper() + ":" + path[2:]
    return path


def xml_attr(value: str) -> str:
    return escape(str(value), {'"': "&quot;"})


def load_font(path: str, size: float, fallback: str) -> ImageFont.ImageFont:
    for candidate in (path, fallback):
        if candidate and os.path.exists(native_path(candidate)):
            return ImageFont.truetype(native_path(candidate), int(size))
    return ImageFont.load_default()


def wrap(text: str, font: ImageFont.FreeTypeFont, width: float) -> list[str]:
    words = text.split()
    lines: list[str] = []
    current = ""
    for word in words:
        trial = (current + " " + word).strip()
        if font.getlength(trial) <= width or not current:
            current = trial
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def split_long(text: str, font: ImageFont.FreeTypeFont, width: float) -> list[str]:
    """Split an overlong identifier at an underscore, keeping it in the box."""
    if font.getlength(text) <= width:
        return [text]
    cut = None
    for index, char in enumerate(text):
        if char == "_" and font.getlength(text[: index + 1]) <= width:
            cut = index + 1
    if cut is None:
        cut = len(text)
        while cut > 1 and font.getlength(text[:cut]) > width:
            cut -= 1
    return [text[:cut]] + split_long("  " + text[cut:], font, width)


class ClassInfo:
    def __init__(self, spec: dict, cfg: dict, measure_font: ImageFont.FreeTypeFont):
        self.name = spec["name"]
        self.x = float(spec["x"])
        self.y = float(spec["y"])
        self.attributes = spec.get("attributes", [])
        self.methods = spec.get("methods", [])
        self.title = spec.get("title") or [self.name]
        self.w = float(cfg["class_box"]["width"])
        lh = float(cfg["line_height"])
        split_width = float(cfg["class_box"]["inner_width"]) - 2

        self.attr_display: list[str] = []
        for attribute in self.attributes:
            self.attr_display.extend(split_long(attribute, measure_font, split_width))
        self.method_display: list[str] = []
        for method in self.methods:
            self.method_display.extend(split_long(method, measure_font, split_width))

        self.title_lines = len(self.title)
        self.title_h = self.title_lines * lh + float(cfg["class_box"]["title_padding"])
        self.attrs_h = len(self.attr_display) * lh + float(cfg["class_box"]["attribute_padding"])
        self.methods_h = len(self.method_display) * lh + float(cfg["class_box"]["method_padding"])
        self.h = self.title_h + self.attrs_h + self.methods_h + 8

    @property
    def bottom(self) -> float:
        return self.y + self.h


def main() -> None:
    parser = argparse.ArgumentParser(description="Render a UML class diagram from JSON")
    parser.add_argument("--spec", default=os.path.join(HERE, "class_diagram.json"))
    parser.add_argument("--preset", default=os.path.join(HERE, "class_preset.json"))
    parser.add_argument("--out", default=os.path.join(HERE, "class_diagram.drawio"))
    parser.add_argument("--png", action="store_true")
    parser.add_argument("--png-path")
    parser.add_argument("--scale", default="1")
    parser.add_argument("--drawio", default=os.environ.get("DRAWIO_EXE"))
    args = parser.parse_args()

    preset = load_json(args.preset)
    spec = load_json(args.spec)
    cfg = merge(preset, spec)

    font_cfg = cfg["font"]
    measure_size = float(font_cfg.get("measure_size", 72))
    regular = load_font(
        font_cfg.get("regular_file", "C:/Windows/Fonts/arial.ttf"),
        measure_size,
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    )
    bold = load_font(
        font_cfg.get("bold_file", "C:/Windows/Fonts/arialbd.ttf"),
        measure_size,
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    )
    # The title is measured with the same bold face; body width uses regular.
    _ = bold

    body_size = float(font_cfg.get("body_size", 66))
    title_size = float(font_cfg.get("title_size", 72))
    label_size = float(font_cfg.get("label_size", 30))
    family = font_cfg.get("family", "Helvetica")
    lh = float(cfg["line_height"])
    stroke = float(cfg["stroke_width"])
    colors = cfg["colors"]
    fill = colors.get("fill", "#ffffff")
    stroke_color = colors.get("stroke", "#000000")
    text_color = colors.get("text", "#000000")
    box = cfg["class_box"]
    bg_enabled = bool(cfg["canvas"].get("background", True))
    canvas_w = float(cfg["canvas"]["width"])

    classes = [ClassInfo(item, cfg, regular) for item in cfg.get("classes", [])]
    by = {item.name: item for item in classes}
    max_bottom = max((item.bottom for item in classes), default=0)
    canvas_h = float(cfg["canvas"].get("height", 0) or 0)
    if canvas_h < max_bottom:
        canvas_h = max_bottom + float(cfg["canvas"].get("bottom_margin", 200))

    common = (
        f"fontFamily={family};strokeWidth={fmt(stroke)};fillColor={fill};"
        f"strokeColor={stroke_color};fontColor={text_color};"
    )
    box_style = f"rounded=0;whiteSpace=wrap;html=1;{common}"
    text_base = f"text;html=1;strokeColor=none;fillColor=none;fontColor={text_color};fontFamily={family};"
    title_style = text_base + f"align=center;verticalAlign=middle;fontSize={fmt(title_size)};fontStyle=1;"
    body_style = (
        text_base
        + f"align=left;verticalAlign=top;fontSize={fmt(body_size)};"
        "spacingLeft=10;spacingTop=6;whiteSpace=wrap;"
    )
    divider_style = (
        "edgeStyle=none;curved=0;rounded=0;html=1;endArrow=none;"
        f"strokeWidth={fmt(stroke)};strokeColor={stroke_color};"
    )
    rel_cfg = cfg["relationship"]
    edge_style = (
        "edgeStyle=none;curved=0;rounded=0;html=1;"
        f"endArrow={rel_cfg.get('arrow', 'open')};"
        f"endFill={rel_cfg.get('end_fill', 0)};"
        f"endSize={fmt(rel_cfg.get('end_size', 18))};"
        f"strokeWidth={fmt(stroke)};strokeColor={stroke_color};"
    )
    label_style = (
        "text;html=1;align=center;verticalAlign=middle;"
        f"fontSize={fmt(label_size)};fontStyle=1;fontColor={text_color};"
        "strokeColor=none;fillColor=none;"
        f"fontFamily={family};"
    )

    cells: list[str] = []

    def cell(cell_id: str, value: str, style: str, x: float, y: float, w: float, h: float,
             parent: str = "1") -> None:
        cells.append(
            f'<mxCell id="{cell_id}" value="{html.escape(value, quote=True)}" style="{style}" vertex="1" parent="{parent}">'
            f'<mxGeometry x="{fmt(x)}" y="{fmt(y)}" width="{fmt(w)}" height="{fmt(h)}" as="geometry" /></mxCell>'
        )

    def line(cell_id: str, parent: str, x1: float, y1: float, x2: float, y2: float) -> None:
        cells.append(
            f'<mxCell id="{cell_id}" style="{divider_style}" edge="1" parent="{parent}">'
            f'<mxGeometry relative="1" as="geometry"><mxPoint x="{fmt(x1)}" y="{fmt(y1)}" as="sourcePoint" />'
            f'<mxPoint x="{fmt(x2)}" y="{fmt(y2)}" as="targetPoint" /></mxGeometry></mxCell>'
        )

    def edge(cell_id: str, source: str, target: str, exit_xy: list[float],
             entry_xy: list[float], points: list[list[float]]) -> None:
        style = (
            edge_style
            + f"exitX={fmt(exit_xy[0])};exitY={fmt(exit_xy[1])};"
            + f"entryX={fmt(entry_xy[0])};entryY={fmt(entry_xy[1])};"
        )
        point_xml = ""
        if points:
            point_xml = '<Array as="points">' + "".join(
                f'<mxPoint x="{fmt(x)}" y="{fmt(y)}" />' for x, y in points
            ) + "</Array>"
        cells.append(
            f'<mxCell id="{cell_id}" style="{style}" edge="1" parent="1" source="{source}" target="{target}">'
            f'<mxGeometry relative="1" as="geometry">{point_xml}</mxGeometry></mxCell>'
        )

    if bg_enabled:
        cell("bg", "", f"rounded=0;whiteSpace=wrap;html=1;fillColor={fill};strokeColor=none;",
             0, 0, canvas_w, canvas_h)

    for item in classes:
        cid = f"class_{safe_id(item.name)}"
        cell(cid, "", box_style, item.x, item.y, item.w, item.h)
        cell(
            f"{safe_id(item.name)}_title", "<br>".join(item.title), title_style,
            float(box["padding"]), 2, item.w - 2 * float(box["padding"]), item.title_h, parent=cid,
        )
        line(
            f"{safe_id(item.name)}_div1", cid,
            float(box["padding"]), item.title_h,
            item.w - float(box["padding"]), item.title_h,
        )
        cell(
            f"{safe_id(item.name)}_attrs", "<br>".join(item.attr_display), body_style,
            float(box["padding"]), item.title_h + 2,
            item.w - 2 * float(box["padding"]), item.attrs_h, parent=cid,
        )
        line(
            f"{safe_id(item.name)}_div2", cid,
            float(box["padding"]), item.title_h + item.attrs_h + 4,
            item.w - float(box["padding"]), item.title_h + item.attrs_h + 4,
        )
        cell(
            f"{safe_id(item.name)}_methods", "<br>".join(item.method_display), body_style,
            float(box["padding"]), item.title_h + item.attrs_h + 6,
            item.w - 2 * float(box["padding"]), item.methods_h, parent=cid,
        )

    for rel in cfg.get("edges", []):
        cid = safe_id(rel["id"])
        source = safe_id(rel["source"])
        target = safe_id(rel["target"])
        edge(cid, f"class_{source}", f"class_{target}", rel["exit"], rel["entry"], rel.get("points", []))
        source_class = by[rel["source"]]
        target_class = by[rel["target"]]
        sx = source_class.x + float(rel["exit"][0]) * source_class.w
        sy = source_class.y + float(rel["exit"][1]) * source_class.h
        tx = target_class.x + float(rel["entry"][0]) * target_class.w
        ty = target_class.y + float(rel["entry"][1]) * target_class.h

        def place(x: float, y: float, side: list[float]) -> tuple[float, float]:
            fx, fy = float(side[0]), float(side[1])
            if fx == 1:
                return x + float(rel_cfg["label_offset_side"]), y - float(rel_cfg["label_offset_above"])
            if fx == 0:
                return x - float(rel_cfg["label_offset_left"]), y - float(rel_cfg["label_offset_above"])
            if fy == 1:
                return x + 10, y + float(rel_cfg["label_offset_below"])
            return x + 10, y - float(rel_cfg["label_offset_above"])

        labels = rel.get("multiplicity", ["", ""])
        if labels[0]:
            lx, ly = place(sx, sy, rel["exit"])
            cell(
                f"{cid}_s", labels[0], label_style, lx, ly,
                float(rel_cfg["label_width_source"]), float(rel_cfg["label_height"]),
            )
        if len(labels) > 1 and labels[1]:
            lx, ly = place(tx, ty, rel["entry"])
            cell(
                f"{cid}_t", labels[1], label_style, lx, ly,
                float(rel_cfg["label_width_target"]), float(rel_cfg["label_height"]),
            )

    xml = (
        '<mxfile host="app.diagrams.net" modified="2026-11-19T00:00:00.000Z" '
        'agent="Hermes" version="32.7.4" type="device">'
        '<diagram id="sikap-class-diagram" name="Class Diagram">'
        f'<mxGraphModel dx="{fmt(canvas_w)}" dy="{fmt(canvas_h)}" grid="0" gridSize="10" '
        'guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" '
        f'pageWidth="{fmt(canvas_w)}" pageHeight="{fmt(canvas_h)}" math="0" shadow="0">'
        '<root><mxCell id="0" /><mxCell id="1" parent="0" />'
        + "".join(cells)
        + "</root></mxGraphModel></diagram></mxfile>"
    )

    with open(args.out, "w", encoding="utf-8") as handle:
        handle.write(xml)

    print(f"canvas {fmt(canvas_w)} x {fmt(canvas_h)}")
    for item in classes:
        print(
            f"{item.name:28} x={fmt(item.x):>4} y={fmt(item.y):>4} "
            f"h={fmt(item.h):>4} bottom={fmt(item.bottom):>4} "
            f"title={item.title_lines} attr={len(item.attr_display)} meth={len(item.method_display)}"
        )

    if args.png:
        if not args.drawio:
            raise SystemExit("--drawio atau DRAWIO_EXE wajib diisi untuk ekspor PNG")
        png_path = args.png_path or os.path.splitext(args.out)[0] + ".png"
        subprocess.run(
            [
                native_path(args.drawio), "--export", "--format", "png",
                "--scale", str(args.scale), "--border", "8",
                "--output", png_path, args.out,
            ],
            check=True,
        )
        print("png", png_path)


if __name__ == "__main__":
    main()
