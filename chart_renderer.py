"""Render query values to a self-contained, downloadable SVG."""
from html import escape
from pathlib import Path
from uuid import uuid4
from decimal import Decimal
import math
import textwrap


def _lines(value, width):
    return textwrap.wrap(str(value), width=width, break_long_words=True,
                         break_on_hyphens=False, replace_whitespace=True) or ['']


def _number(value):
    # The renderer receives numeric query values; do not add artificial decimal places.
    if isinstance(value, str):
        value = Decimal(value)
    if float(value).is_integer():
        return format(int(value), ',')
    return format(value, ',')


def render_chart(chart, directory, caption="", chart_type="bar"):
    if not chart or not chart.get("values"):
        return None
    labels, raw_values = chart["labels"], chart["values"]
    if len(labels) != len(raw_values) or len(raw_values) > 100:
        raise ValueError("Invalid chart size")
    values = [float(v) for v in raw_values]
    if not all(math.isfinite(v) and v >= 0 for v in values):
        raise ValueError("Invalid chart values")
    if chart_type not in ("bar", "pie", "line"):
        raise ValueError("Invalid chart type")
    if chart_type == "pie" and (len(values) > 12 or not math.isfinite(sum(values)) or sum(values) <= 0):
        raise ValueError("Pie chart requires 1–12 categories and a positive total")
    if chart_type == "line" and not 2 <= len(values) <= 20:
        raise ValueError("Line chart requires 2–20 ordered points")
    if chart_type == "line":
        x_values = chart.get("x_values")
        if (not isinstance(x_values, list) or len(x_values) != len(values)
                or any(type(x) not in (int, float) or not math.isfinite(x) for x in x_values)
                or any(a >= b for a, b in zip(x_values, x_values[1:]))
                or not math.isfinite(x_values[-1] - x_values[0])):
            raise ValueError("Line chart requires strictly increasing numeric coordinates")
    title, unit = str(chart.get("title", "集計結果")), str(chart.get("unit", ""))
    title_lines = _lines(title, 43)
    caption_lines = _lines(caption, 76) if caption else []
    top = 30 + len(title_lines) * 28 + len(caption_lines) * 19 + 25
    maximum = max(values) or 1
    if chart_type == 'pie':
        colors = ('#2563eb', '#dc2626', '#059669', '#9333ea', '#d97706', '#0891b2', '#be185d', '#4d7c0f', '#4338ca', '#b45309', '#0f766e', '#7e22ce')
        total = sum(values)
        angle = -math.pi / 2
        slices, sides = [], [[], []]
        for i, (label, value, raw_value) in enumerate(zip(labels, values, raw_values)):
            fraction = value / total
            end = angle + fraction * 2 * math.pi
            mid = (angle + end) / 2
            percentage = '<0.01%' if 0 < fraction * 100 < 0.01 else f'{fraction * 100:.2f}%'
            text = f'{i + 1}. {label}: {_number(raw_value)}{unit} ({percentage})'
            item = {'index': i, 'start': angle, 'end': end, 'mid': mid,
                    'fraction': fraction, 'lines': _lines(text, 19)}
            slices.append(item)
            sides[math.cos(mid) >= 0].append(item)
            angle = end
        for side in sides:
            side.sort(key=lambda item: math.sin(item['mid']))
        side_heights = [sum(max(32, len(item['lines']) * 19 + 10) for item in side) for side in sides]
        body_height = max(360, *side_heights)
        height = top + body_height + 35
    elif chart_type == 'bar':
        rows = [( _lines(label, 14), _lines(_number(value) + unit, 17)) for label, value in zip(labels, raw_values)]
        row_heights = [max(42, max(len(a), len(b)) * 19 + 14) for a, b in rows]
        height = top + sum(row_heights) + 35
    else:
        rows = [_lines(f'{i + 1}. {label}: {_number(value)}{unit}', 32) for i, (label, value) in enumerate(zip(labels, raw_values))]
        row_heights = [max(len(rows[i]), len(rows[i+1]) if i+1 < len(rows) else 0) * 19 + 10 for i in range(0, len(rows), 2)]
        height = top + 370 + sum(row_heights) + 30
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="{height}" viewBox="0 0 1100 {height}" role="img" aria-labelledby="title desc">',
             '<title id="title">' + escape(title) + '</title>',
             '<desc id="desc">' + escape(caption) + '</desc>',
             '<rect width="100%" height="100%" fill="#ffffff"/>',
             '<g font-family="Noto Sans CJK JP, Meiryo, sans-serif" fill="#18243b">']
    for i, line in enumerate(title_lines):
        parts.append(f'<text x="30" y="{30 + i * 28}" font-size="23" font-weight="bold">{escape(line)}</text>')
    for i, line in enumerate(caption_lines):
        parts.append(f'<text x="30" y="{30 + len(title_lines) * 28 + i * 19}" font-size="13">{escape(line)}</text>')
    if chart_type == 'bar':
        y = top
        for (label_lines, number_lines), value, row_height in zip(rows, values, row_heights):
            for j, line in enumerate(label_lines):
                parts.append(f'<text x="240" y="{y + 18 + j * 19}" text-anchor="end" font-size="15">{escape(line)}</text>')
            parts.append(f'<rect x="260" y="{y}" width="{value / maximum * 600:.3f}" height="28" rx="4" fill="#2563eb"/>')
            for j, line in enumerate(number_lines):
                parts.append(f'<text x="{270 + value / maximum * 600:.3f}" y="{y + 18 + j * 19}" font-size="15">{escape(line)}</text>')
            y += row_height
    elif chart_type == 'pie':
        cx, cy, radius = 550, top + body_height / 2, 150
        for item in slices:
            i, start, end, fraction = item['index'], item['start'], item['end'], item['fraction']
            if fraction >= 1:
                parts.append(f'<circle cx="{cx}" cy="{cy}" r="{radius}" fill="{colors[i]}"/>')
            elif fraction > 0:
                x1, y1 = cx + radius * math.cos(start), cy + radius * math.sin(start)
                x2, y2 = cx + radius * math.cos(end), cy + radius * math.sin(end)
                parts.append(f'<path d="M {cx} {cy} L {x1:.6f} {y1:.6f} A {radius} {radius} 0 {int(fraction > .5)} 1 {x2:.6f} {y2:.6f} Z" fill="{colors[i]}"/>')
        for right, side in enumerate(sides):
            y = top + (body_height - side_heights[right]) / 2
            for item in side:
                i, mid = item['index'], item['mid']
                row_height = max(32, len(item['lines']) * 19 + 10)
                target_y = y + row_height / 2
                if item['fraction'] > 0:
                    x1, y1 = cx + radius * math.cos(mid), cy + radius * math.sin(mid)
                    elbow = 735 if right else 365
                    tip = 755 if right else 345
                    parts.append(f'<polyline class="pie-leader" points="{x1:.3f},{y1:.3f} {elbow},{target_y:.3f} {tip},{target_y:.3f}" fill="none" stroke="{colors[i]}" stroke-width="2"/>')
                x = 765 if right else 335
                anchor = 'start' if right else 'end'
                for j, line in enumerate(item['lines']):
                    parts.append(f'<text x="{x}" y="{y + 18 + j * 19:.3f}" text-anchor="{anchor}" font-size="15">{escape(line)}</text>')
                y += row_height
    else:
        parts.append(f'<path d="M 70 {top+35} V {top+290} H 1020" fill="none" stroke="#18243b"/>')
        parts.append(f'<text x="70" y="{top+20}" font-size="14">{escape(unit or "値")}: {_number(maximum)}</text>')
        parts.append(f'<text x="70" y="{top+315}" font-size="14">{escape(_number(x_values[0]))}</text>')
        parts.append(f'<text x="1020" y="{top+315}" text-anchor="end" font-size="14">{escape(_number(x_values[-1]))}</text>')
        points = []
        for x_value, value in zip(x_values, values):
            x = 70 + (x_value - x_values[0]) * 950 / (x_values[-1] - x_values[0])
            y = top + 290 - value / maximum * 240
            points.append((x, y))
        parts.append(f'<polyline points="{" ".join(f"{x:.3f},{y:.3f}" for x, y in points)}" fill="none" stroke="#2563eb" stroke-width="3"/>')
        for (x, y), label, value in zip(points, labels, raw_values):
            parts.append(f'<circle cx="{x:.3f}" cy="{y:.3f}" r="4" fill="#2563eb"><title>{escape(str(label))}: {escape(_number(value) + unit)}</title></circle>')
        y = top + 350
        for i in range(0, len(rows), 2):
            for column in range(2):
                if i + column < len(rows):
                    for j, line in enumerate(rows[i + column]):
                        parts.append(f'<text x="{70 + column * 500}" y="{y + j * 19}" font-size="14">{escape(line)}</text>')
            y += row_heights[i // 2]
    parts += ['</g></svg>']
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / ('web_' + uuid4().hex + '.svg')
    path.write_text('\n'.join(parts), encoding='utf-8')
    return path
