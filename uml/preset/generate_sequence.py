#!/usr/bin/env python3
"""Render a UML sequence diagram from a JSON interaction spec.

The preset owns visual tokens; the spec owns participants and ordered messages.
Messages are laid out top-to-bottom, activation bars are derived from matching
sync/return messages, and all coordinates are computed so labels cannot collide.
"""
from __future__ import annotations

import argparse
import copy
import html
import json
import os
import re
import subprocess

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


def native_path(path: str) -> str:
    if os.name == "nt" and re.match(r"^/[A-Za-z]/", path):
        return path[1].upper() + ":" + path[2:]
    return path


def load_font(path: str, size: float, fallback: str):
    for candidate in (path, fallback):
        if candidate and os.path.exists(native_path(candidate)):
            return ImageFont.truetype(native_path(candidate), int(size))
    return ImageFont.load_default()


def split_word(word: str, font: ImageFont.ImageFont, width: float) -> list[str]:
    """Split a long identifier at camelCase/underscore/hyphen boundaries."""
    if font.getlength(word) <= width:
        return [word]
    pieces: list[str] = []
    current = ""
    for char in word:
        trial = current + char
        if font.getlength(trial) <= width:
            current = trial
            continue
        cut = 0
        for index in range(1, len(current)):
            if current[index - 1] in "_-/" or (current[index - 1].islower() and char.isupper()):
                cut = index
        if cut:
            pieces.append(current[:cut])
            current = current[cut:] + char
        else:
            pieces.append(current)
            current = char
    if current:
        pieces.append(current)
    return pieces


def wrap(text: str, font: ImageFont.ImageFont, width: float) -> list[str]:
    lines: list[str] = []
    for paragraph in re.sub(r"\\+n", "\n", str(text)).split("\n"):
        words: list[str] = []
        for word in paragraph.split():
            words.extend(split_word(word, font, width))
        current = ""
        for word in words:
            trial = (current + " " + word).strip()
            if font.getlength(trial) <= width or not current:
                current = trial
            else:
                lines.append(current)
                current = word
        if current or not lines:
            lines.append(current)
    return lines


def text_cell(cell_id: str, value: str, style: str, x: float, y: float,
              w: float, h: float, parent: str = "1") -> str:
    return (
        f'<mxCell id="{cell_id}" value="{html.escape(value, quote=True)}" style="{style}" '
        f'vertex="1" parent="{parent}"><mxGeometry x="{fmt(x)}" y="{fmt(y)}" '
        f'width="{fmt(w)}" height="{fmt(h)}" as="geometry" /></mxCell>'
    )


def box_cell(cell_id: str, style: str, x: float, y: float, w: float, h: float) -> str:
    return (
        f'<mxCell id="{cell_id}" value="" style="{style}" vertex="1" parent="1">'
        f'<mxGeometry x="{fmt(x)}" y="{fmt(y)}" width="{fmt(w)}" height="{fmt(h)}" as="geometry" />'
        "</mxCell>"
    )


def edge_cell(cell_id: str, style: str, x1: float, y1: float, x2: float, y2: float,
              points: list[tuple[float, float]] | None = None) -> str:
    array = ""
    if points:
        array = '<Array as="points">' + "".join(
            f'<mxPoint x="{fmt(px)}" y="{fmt(py)}" />' for px, py in points
        ) + "</Array>"
    return (
        f'<mxCell id="{cell_id}" style="{style}" edge="1" parent="1">'
        f'<mxGeometry relative="1" as="geometry"><mxPoint x="{fmt(x1)}" y="{fmt(y1)}" as="sourcePoint" />'
        f'<mxPoint x="{fmt(x2)}" y="{fmt(y2)}" as="targetPoint" />{array}</mxGeometry></mxCell>'
    )


class Participant:
    def __init__(self, spec: dict) -> None:
        self.id = spec["id"]
        self.name = spec.get("name", self.id)
        self.kind = spec.get("kind", "participant")
        self.center = 0.0
        self.header_lines: list[str] = []
        self.header_h = 0.0


class Message:
    def __init__(self, spec: dict) -> None:
        self.id = str(spec.get("id", ""))
        self.source = spec["from"]
        self.target = spec["to"]
        self.kind = spec.get("type", "sync")
        self.text = spec.get("text", "")
        self.activate = list(spec.get("activate", []))
        self.deactivate = list(spec.get("deactivate", []))
        self.lines: list[str] = []
        self.label_h = 0.0
        self.y = 0.0
        self.label_top = 0.0
        self.label_x = 0.0
        self.label_w = 0.0


def main() -> None:
    parser = argparse.ArgumentParser(description="Render a UML sequence diagram from JSON")
    parser.add_argument("--spec", required=True)
    parser.add_argument("--preset", default=os.path.join(HERE, "sequence_preset.json"))
    parser.add_argument("--out", required=True)
    parser.add_argument("--png", action="store_true")
    parser.add_argument("--png-path")
    parser.add_argument("--scale", default="2")
    parser.add_argument("--drawio", default=os.environ.get("DRAWIO_EXE"))
    args = parser.parse_args()

    preset = load_json(args.preset)
    spec = load_json(args.spec)
    cfg = merge(preset, spec)

    font_cfg = cfg["font"]
    family = font_cfg.get("family", "Helvetica")
    font_size = float(font_cfg.get("size", 40))
    line_h = float(font_cfg.get("line_height", 48))
    regular = load_font(
        font_cfg.get("regular_file", "C:/Windows/Fonts/arial.ttf"),
        font_size,
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    )

    canvas_cfg = cfg["canvas"]
    box_w = float(canvas_cfg.get("header_width", 280))
    margin = float(canvas_cfg.get("margin", 40))
    top = float(canvas_cfg.get("top", 40))
    bottom_margin = float(canvas_cfg.get("bottom_margin", 80))

    participants = [Participant(item) for item in cfg["participants"]]
    if len(participants) < 2:
        raise SystemExit("sequence membutuhkan minimal 2 participant")
    requested_w = float(canvas_cfg.get("width", 0) or 0)
    if requested_w:
        canvas_w = requested_w
        gap = (canvas_w - 2 * margin - box_w) / (len(participants) - 1)
    else:
        gap = float(canvas_cfg.get("gap", 400))
        canvas_w = margin * 2 + box_w + (len(participants) - 1) * gap
    for index, participant in enumerate(participants):
        participant.center = margin + box_w / 2 + index * gap
        participant.header_lines = wrap(participant.name, regular, box_w - 2 * 10 - 4)

    base_header_h = float(canvas_cfg.get("header_height", 90))
    header_h = max(
        base_header_h,
        max(len(item.header_lines) for item in participants) * line_h + 24,
    )
    for participant in participants:
        participant.header_h = header_h

    actor_h = float(cfg["actor"].get("height", 80))
    actor_name_h = max(
        (len(item.header_lines) for item in participants if item.kind == "actor"),
        default=1,
    ) * line_h + 6
    header_h = max(header_h, actor_h + 4 + actor_name_h + 8)
    for participant in participants:
        participant.header_h = header_h

    header_bottom = top + header_h
    message_start = max(float(canvas_cfg.get("message_start", 190)), header_bottom + 48)

    messages = [Message(item) for item in cfg["messages"]]
    for index, message in enumerate(messages, 1):
        if not message.id:
            message.id = f"m{index:02d}"
    msg_cfg = cfg["message"]
    fragment_cfg = cfg.get("fragment", {})
    fragment_top_pad = float(fragment_cfg.get("top_pad", 86))
    fragment_operand_gap = float(fragment_cfg.get("operand_gap", 40))
    row_gap = float(msg_cfg.get("row_gap", 26))
    label_gap = float(msg_cfg.get("label_gap", 8))
    self_offset = float(msg_cfg.get("self_offset", 52))
    self_drop = float(msg_cfg.get("self_drop", 44))

    y = message_start
    for message in messages:
        if message.kind == "self":
            source_index = next(i for i, item in enumerate(participants) if item.id == message.source)
            cx = participants[source_index].center
            direction = 1 if source_index + 1 < len(participants) else -1
            if direction == 1:
                right_edge = participants[source_index + 1].center - 40
                available = right_edge - (cx + self_offset + 14)
            else:
                left_edge = participants[source_index - 1].center + 40
                available = (cx - self_offset - 14) - left_edge
            message.label_w = max(180, min(800, available))
            message.lines = wrap(message.text, regular, message.label_w)
            message.label_h = len(message.lines) * line_h
            message.label_top = y
            message.y = y + message.label_h + label_gap
            message.label_x = cx + direction * (self_offset + 14)
            if direction == -1:
                message.label_x = cx - self_offset - 14 - message.label_w
            y = max(message.y + self_drop + 28, message.y + row_gap)
        else:
            x1 = next(item.center for item in participants if item.id == message.source)
            x2 = next(item.center for item in participants if item.id == message.target)
            message.label_w = max(200, abs(x2 - x1) - 80)
            message.lines = wrap(message.text, regular, message.label_w)
            message.label_h = len(message.lines) * line_h
            message.y = y + message.label_h + label_gap
            message.label_top = y
            message.label_x = (x1 + x2) / 2 - message.label_w / 2
            y = message.y + row_gap

    last_y = messages[-1].y if messages else message_start
    content_bottom = last_y + 48

    fragment_boxes: list[dict] = []
    for fragment in cfg.get("fragments", []):
        operands = fragment.get("operands", [])
        resolved = []
        for operand in operands:
            start_id = str(operand.get("start", ""))
            end_id = str(operand.get("end", ""))
            start_index = next((i for i, item in enumerate(messages) if item.id == start_id), None)
            end_index = next((i for i, item in enumerate(messages) if item.id == end_id), None)
            if start_index is None or end_index is None or end_index < start_index:
                raise SystemExit(f"fragment {fragment.get('id')} operand {operand.get('guard')} tidak valid")
            resolved.append({
                "guard": operand.get("guard", ""),
                "start_index": start_index,
                "end_index": end_index,
            })
        if not resolved:
            continue
        first_index = min(item["start_index"] for item in resolved)
        last_index = max(item["end_index"] for item in resolved)
        first_message = messages[first_index]
        last_message = messages[last_index]
        frame_top = max(top + header_h + 12, first_message.label_top - fragment_top_pad)
        frame_bottom = last_message.y + 42
        fragment_boxes.append({
            "id": str(fragment.get("id", "frag")),
            "type": fragment.get("type", "alt"),
            "label": fragment.get("label", ""),
            "operands": resolved,
            "x": 12.0,
            "y": frame_top,
            "w": canvas_w - 24,
            "h": frame_bottom - frame_top,
        })
        content_bottom = max(content_bottom, frame_bottom + 20)

    canvas_h = content_bottom
    if canvas_h < content_bottom:
        print(f"WARNING: konten {content_bottom:.0f}px melebihi kanvas {canvas_h:.0f}px")

    # Activation intervals follow the explicit activate/deactivate commands in
    # the interaction spec, just like PlantUML's activate/deactivate lines.
    active: dict[str, float] = {}
    intervals: dict[str, list[tuple[float, float]]] = {item.id: [] for item in participants}
    first_y = messages[0].y if messages else message_start
    for participant_id in cfg.get("initial_active", []):
        active[participant_id] = first_y - 12
    for message in messages:
        for participant_id in message.activate:
            if participant_id not in active:
                active[participant_id] = message.y - 12
        for participant_id in message.deactivate:
            if participant_id in active:
                intervals[participant_id].append((active.pop(participant_id), message.y + 12))
    for participant_id, start in list(active.items()):
        intervals[participant_id].append((start, last_y + 28))

    def is_active(participant_id: str, point_y: float) -> bool:
        return any(start <= point_y <= end for start, end in intervals.get(participant_id, []))

    stroke = float(cfg["message"].get("stroke", 2))
    arrow_size = float(cfg["message"].get("arrow_size", 16))
    line_style = f"strokeWidth={fmt(stroke)};strokeColor=#000000;"
    common_text = (
        f"text;html=1;align=center;verticalAlign=middle;fontFamily={family};"
        "fontColor=#000000;strokeColor=none;fillColor=none;whiteSpace=wrap;"
        f"fontSize={fmt(font_size)};"
    )
    header_text_style = common_text + "fontStyle=1;"
    participant_style = (
        "rounded=0;whiteSpace=wrap;html=1;fillColor=#ffffff;strokeColor=#000000;"
        f"strokeWidth={fmt(float(cfg['participant'].get('stroke', 2)))};"
    )
    lifeline_style = (
        "edgeStyle=none;curved=0;rounded=0;html=1;endArrow=none;dashed=1;"
        f"strokeWidth={fmt(stroke)};strokeColor=#000000;"
    )
    sync_style = (
        "edgeStyle=none;curved=0;rounded=0;html=1;endArrow=classic;endFill=1;"
        f"endSize={fmt(arrow_size)};{line_style}"
    )
    return_style = (
        "edgeStyle=none;curved=0;rounded=0;html=1;endArrow=open;endFill=0;dashed=1;"
        f"endSize={fmt(arrow_size)};{line_style}"
    )
    self_style = sync_style

    cells: list[str] = []

    # White page background keeps a visible margin around the whole diagram;
    # draw.io otherwise crops exported PNGs to the outermost shape.
    cells.append(
        box_cell(
            "bg", "rounded=0;whiteSpace=wrap;html=1;fillColor=#ffffff;strokeColor=none;",
            0, 0, canvas_w, canvas_h,
        )
    )

    # Header + lifelines.
    for index, participant in enumerate(participants):
        x = participant.center - box_w / 2
        if participant.kind == "actor":
            actor_w = float(cfg["actor"].get("width", 64))
            cells.append(
                box_cell(
                    f"actor_{participant.id}",
                    "shape=umlActor;verticalLabelPosition=bottom;verticalAlign=top;html=1;"
                    f"outlineConnect=0;fillColor=none;strokeColor=#000000;strokeWidth={fmt(stroke)};"
                    f"fontFamily={family};fontColor=#000000;fontSize={fmt(font_size)};",
                    participant.center - actor_w / 2, top, actor_w, actor_h,
                )
            )
            name_y = top + actor_h - 8
            actor_name_style = header_text_style.replace(
                "verticalAlign=middle", "verticalAlign=top"
            )
            cells.append(
                text_cell(
                    f"head_{participant.id}", "<br>".join(participant.header_lines), actor_name_style,
                    x, name_y, box_w, max(actor_name_h, participant.header_h - actor_h - 4),
                )
            )
            lifeline_y = top + participant.header_h
        else:
            cells.append(box_cell(f"part_{participant.id}", participant_style, x, top, box_w, header_h))
            cells.append(
                text_cell(
                    f"head_{participant.id}", "<br>".join(participant.header_lines), header_text_style,
                    4, 0, box_w - 8, header_h, parent=f"part_{participant.id}",
                )
            )
            lifeline_y = top + header_h
        cells.append(
            edge_cell(
                f"life_{participant.id}", lifeline_style,
                participant.center, lifeline_y, participant.center, canvas_h - 12,
            )
        )

    # Activation bars.
    activation_w = float(cfg["activation"].get("width", 14))
    for participant in participants:
        for index, (start, end) in enumerate(intervals.get(participant.id, [])):
            if end <= start:
                continue
            cells.append(
                box_cell(
                    f"act_{participant.id}_{index}",
                    "rounded=0;whiteSpace=wrap;html=1;fillColor=#ffffff;"
                    f"strokeColor=#000000;strokeWidth={fmt(stroke)};",
                    participant.center - activation_w / 2, start, activation_w, end - start,
                )
            )

    # Combined fragments (alt/opt). Draw the frame before messages so labels
    # and arrows remain on top, but after activation bars so bars stay visible.
    fragment_text = (
        f"text;html=1;align=left;verticalAlign=middle;fontFamily={family};"
        "fontColor=#000000;strokeColor=none;fillColor=none;whiteSpace=wrap;"
        f"fontSize={fmt(max(34.0, font_size * float(fragment_cfg.get('label_font_ratio', 0.82))))};fontStyle=1;"
    )
    fragment_guard = (
        f"text;html=1;align=left;verticalAlign=middle;fontFamily={family};"
        "fontColor=#000000;strokeColor=none;fillColor=none;whiteSpace=wrap;"
        f"fontSize={fmt(max(30.0, font_size * float(fragment_cfg.get('guard_font_ratio', 0.72))))};"
    )
    fragment_stroke = (
        "rounded=0;whiteSpace=wrap;html=1;fillColor=none;strokeColor=#000000;"
        f"strokeWidth={fmt(stroke)};"
    )
    separator_style = (
        "edgeStyle=none;curved=0;rounded=0;html=1;endArrow=none;dashed=1;"
        f"strokeWidth={fmt(stroke)};strokeColor=#000000;"
    )
    for fragment in fragment_boxes:
        fid = re.sub(r"[^A-Za-z0-9_-]", "-", fragment["id"])
        fx, fy, fw, fh = fragment["x"], fragment["y"], fragment["w"], fragment["h"]
        cells.append(box_cell(f"frag_{fid}", fragment_stroke, fx, fy, fw, fh))
        heading = fragment["type"]
        if fragment.get("label"):
            heading += f" [{fragment['label']}]"
        cells.append(text_cell(
            f"frag_{fid}_title", heading, fragment_text,
            fx + 10, fy + 4, min(fw - 20, 720), 38,
        ))
        first_operand = fragment["operands"][0]
        cells.append(text_cell(
            f"frag_{fid}_guard_0", f"[{first_operand['guard']}]", fragment_guard,
            fx + 22, fy + 46, min(fw - 44, 560), 34,
        ))
        for operand_index, operand in enumerate(fragment["operands"][1:], 1):
            start_message = messages[operand["start_index"]]
            separator_y = start_message.label_top - fragment_operand_gap
            cells.append(edge_cell(
                f"frag_{fid}_sep_{operand_index}", separator_style,
                fx, separator_y, fx + fw, separator_y,
            ))
            cells.append(text_cell(
                f"frag_{fid}_guard_{operand_index}", f"[{operand['guard']}]", fragment_guard,
                fx + 22, separator_y + 6, min(fw - 44, 560), 34,
            ))

    # Messages and their labels.
    for index, message in enumerate(messages):
        x1 = next(item.center for item in participants if item.id == message.source)
        x2 = next(item.center for item in participants if item.id == message.target)
        if message.kind == "self":
            direction = 1 if x1 < canvas_w - 340 else -1
            loop_x = x1 + direction * self_offset
            start_x = x1 + direction * (activation_w / 2)
            cells.append(
                edge_cell(
                    f"msg_{index}", self_style,
                    start_x, message.y, start_x, message.y + self_drop,
                    [(loop_x, message.y), (loop_x, message.y + self_drop)],
                )
            )
            cells.append(
                text_cell(
                    f"lbl_{index}", "<br>".join(message.lines), common_text,
                    message.label_x, message.label_top, message.label_w, message.label_h,
                )
            )
            continue

        if x2 > x1:
            sx = x1 + (activation_w / 2 if is_active(message.source, message.y) else 0)
            tx = x2 - (activation_w / 2 if is_active(message.target, message.y) else 0)
        else:
            sx = x1 - (activation_w / 2 if is_active(message.source, message.y) else 0)
            tx = x2 + (activation_w / 2 if is_active(message.target, message.y) else 0)
        style = return_style if message.kind == "return" else sync_style
        cells.append(edge_cell(f"msg_{index}", style, sx, message.y, tx, message.y))
        cells.append(
            text_cell(
                f"lbl_{index}", "<br>".join(message.lines), common_text,
                message.label_x, message.label_top, message.label_w, message.label_h,
            )
        )

    xml = (
        '<mxfile host="app.diagrams.net" modified="2026-11-19T00:00:00.000Z" '
        'agent="Hermes" version="32.7.4" type="device">'
        f'<diagram id="sikap-sequence-{re.sub(r"[^A-Za-z0-9_-]", "-", cfg["meta"].get("name", "sequence"))}" '
        f'name="{html.escape(cfg["meta"].get("name", "Sequence"))}">'
        f'<mxGraphModel dx="{fmt(canvas_w)}" dy="{fmt(canvas_h)}" grid="0" gridSize="10" '
        'guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" '
        f'pageWidth="{fmt(canvas_w)}" pageHeight="{fmt(canvas_h)}" math="0" shadow="0">'
        '<root><mxCell id="0" /><mxCell id="1" parent="0" />'
        + "".join(cells)
        + "</root></mxGraphModel></diagram></mxfile>"
    )

    with open(args.out, "w", encoding="utf-8") as handle:
        handle.write(xml)

    print(f"canvas {fmt(canvas_w)} x {fmt(canvas_h)}; header {fmt(header_h)}; messages {len(messages)}")
    for message in messages:
        print(
            f"{message.source:>8} -> {message.target:<8} {message.kind:<6} "
            f"y={fmt(message.y):>6} lines={len(message.lines)}"
        )

    if args.png:
        if not args.drawio:
            raise SystemExit("--drawio atau DRAWIO_EXE wajib diisi untuk ekspor PNG")
        png_path = args.png_path or os.path.splitext(args.out)[0] + ".png"
        subprocess.run(
            [
                native_path(args.drawio), "--export", "--format", "png",
                "--scale", str(args.scale), "--border", "0",
                "--output", png_path, args.out,
            ],
            check=True,
        )
        print("png", png_path)


if __name__ == "__main__":
    main()
