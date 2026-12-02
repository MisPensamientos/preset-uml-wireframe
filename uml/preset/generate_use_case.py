#!/usr/bin/env python3
"""Generate a use case diagram in the approved SIKAP HSU preset style.

Usage:
    python generate_use_case.py
    python generate_use_case.py --spec diagram.json --out ../drawio/use_case_diagram.drawio
    python generate_use_case.py --png --drawio "C:/path/to/draw.io.exe"

The generator only produces straight actor-use case associations: no waypoints,
no elbows, no curves. Layout defaults come from preset.json; diagram.json holds
the actors and use cases for one report.
"""

from __future__ import annotations

import argparse
import copy
import json
import os
import re
import subprocess
import sys
from xml.sax.saxutils import escape

HERE = os.path.dirname(os.path.abspath(__file__))


def load_json(path: str) -> dict:
    with open(path, "r", encoding="utf-8") as handle:
        return json.load(handle)


def deep_merge(base: dict, override: dict) -> dict:
    merged = copy.deepcopy(base)
    for key, value in override.items():
        if isinstance(value, dict) and isinstance(merged.get(key), dict):
            merged[key] = deep_merge(merged[key], value)
        else:
            merged[key] = value
    return merged


def fmt(value: float) -> str:
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value)


def esc(value: object) -> str:
    return escape(str(value), {'"': "&quot;"})


def safe_id(value: str) -> str:
    return re.sub(r"[^A-Za-z0-9_]", "_", value)


def native_exe(path: str) -> str:
    """Accept MSYS-style /c/... paths when running Python on Windows."""
    if os.name == "nt" and re.match(r"^/[A-Za-z]/", path):
        return path[1].upper() + ":" + path[2:]
    return path


def vertex(cell_id: str, value: str, style: str, x: float, y: float, w: float, h: float) -> str:
    return (
        f'<mxCell id="{esc(cell_id)}" value="{esc(value)}" style="{esc(style)}" vertex="1" parent="1">'
        f'<mxGeometry x="{fmt(x)}" y="{fmt(y)}" width="{fmt(w)}" height="{fmt(h)}" as="geometry" />'
        "</mxCell>"
    )


def edge(cell_id: str, source: str, target: str, style: str) -> str:
    return (
        f'<mxCell id="{esc(cell_id)}" style="{esc(style)}" edge="1" parent="1" '
        f'source="{esc(source)}" target="{esc(target)}">'
        '<mxGeometry relative="1" as="geometry" />'
        "</mxCell>"
    )


def build(cfg: dict, spec_path: str) -> tuple[str, dict]:
    canvas = cfg["canvas"]
    width = float(canvas["width"])
    height = float(canvas["height"])
    container = cfg["container"]
    column = cfg["column"]
    gaps = cfg.get("gaps", {})
    gap_left = float(gaps.get("left", 90))
    gap_right = float(gaps.get("right", 105))
    font = cfg.get("font", {})
    font_size = float(font.get("size", 22))
    font_family = font.get("family", "Helvetica")
    colors = cfg.get("colors", {})
    fill = colors.get("fill", "#ffffff")
    stroke = colors.get("stroke", "#000000")
    text = colors.get("text", "#000000")
    stroke_width = float(cfg.get("stroke_width", 1.5))
    actor_defaults = cfg.get("actor", {})
    actor_width = float(actor_defaults.get("width", 30))
    actor_height = float(actor_defaults.get("height", 60))
    label_gap = float(actor_defaults.get("label_gap", 2))

    actors = cfg.get("actors", [])
    use_cases = cfg.get("use_cases", [])
    if not actors:
        raise SystemExit("diagram.json: 'actors' kosong")
    if not use_cases:
        raise SystemExit("diagram.json: 'use_cases' kosong")

    actor_by_id: dict[str, dict] = {}
    for actor in actors:
        actor_id = str(actor["id"])
        if actor_id in actor_by_id:
            raise SystemExit(f"diagram.json: actor id duplikat: {actor_id}")
        if actor.get("side") not in ("left", "right"):
            raise SystemExit(f"diagram.json: actor {actor_id} harus punya side 'left' atau 'right'")
        actor_by_id[actor_id] = actor

    uc_ids: set[str] = set()
    for uc in use_cases:
        if uc["id"] in uc_ids:
            raise SystemExit(f"diagram.json: use case id duplikat: {uc['id']}")
        uc_ids.add(uc["id"])
        for actor_id in uc.get("actors", []):
            if actor_id not in actor_by_id:
                raise SystemExit(f"diagram.json: use case {uc['id']} merujuk actor tidak dikenal: {actor_id}")

    dashed = set(cfg.get("dashed", []))

    now = float(column.get("start_y", 40))
    col_height = float(column.get("height", 82))
    gap = float(column.get("gap", 10))
    step = col_height + gap

    margins = cfg.get("margins", {})
    if bool(cfg.get("auto_height", True)):
        content_bottom = now + len(use_cases) * col_height + (len(use_cases) - 1) * gap
        container_height = content_bottom - float(container["y"]) + float(margins.get("container_bottom", 20))
        height = float(container["y"]) + container_height + float(margins.get("canvas_bottom", 18))
    else:
        container_height = float(container["height"])
        height = float(canvas["height"])

    def row_center(row: int) -> float:
        return now + (row - 1) * step + col_height / 2

    cells: list[str] = []

    # Keep the full page width/height in PNG exports; otherwise draw.io trims
    # empty margins and diagrams of the same type end up with different sizes.
    cells.append(vertex(
        "bg", "",
        "rounded=0;whiteSpace=wrap;html=1;fillColor=#ffffff;strokeColor=none;",
        0, 0, width, height,
    ))

    container_style = (
        f"rounded=0;whiteSpace=wrap;html=1;fillColor={fill};"
        f"strokeColor={stroke};strokeWidth={fmt(stroke_width)};"
    )
    cells.append(vertex("sys", "", container_style, float(container["x"]), float(container["y"]),
                        float(container["width"]), container_height))

    uc_style = (
        f"ellipse;whiteSpace=wrap;html=1;fontSize={fmt(font_size)};fontFamily={font_family};"
        f"strokeWidth={fmt(stroke_width)};fillColor={fill};strokeColor={stroke};fontColor={text};"
    )
    for index, uc in enumerate(use_cases):
        y = now + index * step
        cells.append(vertex(f"uc_{safe_id(str(uc['id']))}", str(uc["label"]), uc_style,
                            float(column["x"]), y, float(column["width"]), col_height))

    actor_style = (
        "shape=umlActor;html=1;verticalLabelPosition=bottom;verticalAlign=top;align=center;"
        f"fontSize={fmt(font_size)};strokeWidth={fmt(stroke_width)};fillColor={fill};"
        f"strokeColor={stroke};fontColor={text};"
    )
    label_style = (
        "text;html=1;align=center;verticalAlign=top;"
        f"fontSize={fmt(font_size)};fontStyle=1;whiteSpace=wrap;fontColor={text};"
    )

    for actor in actors:
        actor_id = str(actor["id"])
        side = actor["side"]
        rows = actor.get("rows", [1, 1])
        if not isinstance(rows, list) or len(rows) not in (1, 2):
            raise SystemExit(f"diagram.json: actor {actor_id} rows harus [awal] atau [awal, akhir]")
        first = int(rows[0])
        last = int(rows[-1])
        if not (1 <= first <= last <= len(use_cases)):
            raise SystemExit(f"diagram.json: actor {actor_id} rows di luar jumlah use case")
        center = (row_center(first) + row_center(last)) / 2

        aw = float(actor.get("width", actor_width))
        ah = float(actor.get("height", actor_height))
        ax = (float(container["x"]) - gap_left - aw) if side == "left" else (
            float(container["x"]) + float(container["width"]) + gap_right)
        ay = center - ah / 2

        lw = float(actor.get("label_width", 100))
        lh = float(actor.get("label_height", 56))
        lx = ax + aw / 2 - lw / 2
        ly = ay + ah + label_gap
        if lx < 0:
            print(f"peringatan: label {actor_id} keluar kanvas (x={fmt(lx)}); perkecil label_width atau geser container",
                  file=sys.stderr)

        cells.append(vertex(f"actor_{safe_id(actor_id)}", "", actor_style, ax, ay, aw, ah))
        cells.append(vertex(f"lbl_{safe_id(actor_id)}", str(actor["label"]), label_style, lx, ly, lw, lh))

    edge_base = (
        f"edgeStyle=none;curved=0;rounded=0;html=1;endArrow=classic;endFill=1;"
        f"strokeWidth={fmt(stroke_width)};strokeColor={stroke};"
    )
    for uc in use_cases:
        uc_id = str(uc["id"])
        for actor_id in uc.get("actors", []):
            actor = actor_by_id[actor_id]
            conn = ("exitX=1;exitY=0.5;entryX=0;entryY=0.5;" if actor["side"] == "left"
                    else "exitX=0;exitY=0.5;entryX=1;entryY=0.5;")
            style = edge_base + ("dashed=1;" if uc_id in dashed else "") + conn
            cells.append(edge(f"e_{safe_id(actor_id)}_{safe_id(uc_id)}",
                              f"actor_{safe_id(actor_id)}", f"uc_{safe_id(uc_id)}", style))

    name = str(cfg.get("name", "Use Case"))
    xml = f'''<mxfile host="app.diagrams.net" pages="1">
  <diagram id="sikap-usecase" name="{esc(name)}">
    <mxGraphModel dx="{fmt(width)}" dy="{fmt(height)}" grid="0" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="{fmt(width)}" pageHeight="{fmt(height)}" math="0" shadow="0">
      <root>
        <mxCell id="0" />
        <mxCell id="1" parent="0" />
        {chr(10).join("        " + cell for cell in cells)}
      </root>
    </mxGraphModel>
  </diagram>
</mxfile>
'''
    return xml, {
        "use_cases": len(use_cases),
        "actors": len(actors),
        "edges": sum(len(uc.get("actors", [])) for uc in use_cases),
        "height": height,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate use case diagram in SIKAP HSU preset style")
    parser.add_argument("--spec", default=os.path.join(HERE, "diagram.json"),
                        help="JSON berisi actors/use_cases (default: diagram.json)")
    parser.add_argument("--preset", default=os.path.join(HERE, "preset.json"),
                        help="JSON berisi token dan geometri (default: preset.json)")
    parser.add_argument("--out", help="file .drawio keluaran (default: output di spec)")
    parser.add_argument("--png", action="store_true", help="ekspor PNG 2x setelah .drawio dibuat")
    parser.add_argument("--png-path", help="path PNG (default: nama .drawio dengan ekstensi .png)")
    parser.add_argument("--drawio", default=os.environ.get("DRAWIO_EXE"),
                        help="path draw.io Desktop untuk --png (atau set DRAWIO_EXE)")
    args = parser.parse_args()

    preset = load_json(args.preset)
    spec = load_json(args.spec)
    cfg = deep_merge(preset, spec)

    xml, stats = build(cfg, args.spec)

    out = args.out or cfg.get("output") or "use_case_diagram.drawio"
    out = os.path.abspath(out)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(xml)

    print(f"drawio: {out}")
    print(f"{stats['use_cases']} use case, {stats['actors']} aktor, {stats['edges']} edge")

    if args.png:
        if not args.drawio:
            raise SystemExit("--png membutuhkan --drawio atau environment variable DRAWIO_EXE")
        exe = native_exe(args.drawio)
        if not os.path.isfile(exe):
            raise SystemExit(f"draw.io tidak ditemukan: {exe}")
        png = args.png_path or os.path.splitext(out)[0] + ".png"
        subprocess.run([
            exe, "--export", "--format", "png", "--scale", "2",
            "--border", "8", "--output", png, out,
        ], check=True)
        if not os.path.exists(png) or os.path.getsize(png) == 0:
            raise SystemExit(f"ekspor PNG gagal: {png}")
        print(f"png:    {png}")


if __name__ == "__main__":
    main()
