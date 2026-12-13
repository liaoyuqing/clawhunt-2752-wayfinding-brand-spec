"""Small SVG drawing kit used by the wayfinding sheet builder."""
from __future__ import annotations

from html import escape

PAPER = "#F6F2E9"
INK = "#10222E"
BRASS = "#C8A45C"
TEAL = "#1E5A66"
STONE = "#E7E1D5"
RED = "#B3261E"
MUTED = "#5C6B72"
FONT = "Microsoft YaHei, Noto Sans SC, PingFang SC, Arial, sans-serif"


def esc(value: str) -> str:
    return escape(str(value), quote=True)


def text_width(value: str, size: float) -> float:
    total = 0.0
    for ch in str(value):
        if ord(ch) > 0x2E80:
            total += size * 1.0
        elif ch == " ":
            total += size * 0.3
        elif ch in "il.,:;!'|":
            total += size * 0.28
        else:
            total += size * 0.58
    return total


def wrap(value: str, max_width: float, size: float) -> list[str]:
    lines = []
    current = ""
    for ch in str(value):
        trial = current + ch
        if current and text_width(trial, size) > max_width:
            lines.append(current)
            current = ch
        else:
            current = trial
    if current:
        lines.append(current)
    return lines


def t(x, y, value, size=16, fill=INK, anchor="start", weight="400",
      tracking=0, opacity=1.0, family=FONT):
    extra = ""
    if tracking:
        extra = f' letter-spacing="{tracking}"'
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-family="{family}" font-size="{size:.1f}" '
            f'fill="{fill}" text-anchor="{anchor}" font-weight="{weight}"'
            f'{extra} opacity="{opacity}">{esc(value)}</text>')


def multiline(x, y, lines, size=16, fill=INK, anchor="start", weight="400",
              leading=1.5, opacity=1.0):
    out = []
    for index, line in enumerate(lines):
        out.append(t(x, y + index * size * leading, line, size, fill, anchor, weight, opacity=opacity))
    return "".join(out)


def rect(x, y, w, h, fill="none", stroke="none", sw=1, rx=0, opacity=1.0, shadow=False):
    shadow_attr = ' filter="url(#sh)"' if shadow else ""
    return (f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}" rx="{rx}" '
            f'opacity="{opacity}"{shadow_attr}/>')


def line(x1, y1, x2, y2, stroke=INK, sw=1, dash=None, opacity=1.0, marker=False):
    dash_attr = f' stroke-dasharray="{dash}"' if dash else ""
    marker_attr = ' marker-start="url(#ah)" marker-end="url(#ah)"' if marker else ""
    return (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
            f'stroke="{stroke}" stroke-width="{sw}" opacity="{opacity}"'
            f'{dash_attr}{marker_attr}/>')


def circle(cx, cy, r, fill="none", stroke="none", sw=1, opacity=1.0):
    return (f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{fill}" '
            f'stroke="{stroke}" stroke-width="{sw}" opacity="{opacity}"/>')


def path(d, fill="none", stroke=INK, sw=1, opacity=1.0, cap="butt", join="miter"):
    return (f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" '
            f'opacity="{opacity}" stroke-linecap="{cap}" stroke-linejoin="{join}"/>')


def defs():
    return (
        '<defs>'
        '<marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
        'orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 Z" fill="#10222E"/></marker>'
        '<filter id="sh" x="-12%" y="-12%" width="130%" height="135%">'
        '<feDropShadow dx="0" dy="5" stdDeviation="9" flood-color="#10222E" flood-opacity="0.16"/>'
        '</filter>'
        '<pattern id="hatch" width="10" height="10" patternTransform="rotate(45)" '
        'patternUnits="userSpaceOnUse"><line x1="0" y1="0" x2="0" y2="10" '
        'stroke="#10222E" stroke-width="1.4" opacity="0.35"/></pattern>'
        '</defs>'
    )


def dim_h(x1, x2, y, label, size=13, color=INK, label_y=None):
    out = [line(x1 - 8, y, x2 + 8, y, color, 1, marker=True)]
    out.append(line(x1, y - 7, x1, y + 7, color, 1))
    out.append(line(x2, y - 7, x2, y + 7, color, 1))
    ly = y - 9 if label_y is None else label_y
    width = text_width(label, size) + 10
    out.append(rect((x1 + x2) / 2 - width / 2, ly - size - 2, width, size + 6, PAPER))
    out.append(t((x1 + x2) / 2, ly, label, size, color, "middle", "600"))
    return "".join(out)


def dim_v(x, y1, y2, label, size=13, color=INK, side="right"):
    out = [line(x, y1 - 8, x, y2 + 8, color, 1, marker=True)]
    out.append(line(x - 7, y1, x + 7, y1, color, 1))
    out.append(line(x - 7, y2, x + 7, y2, color, 1))
    width = text_width(label, size) + 8
    if side == "right":
        lx = x + 12
        out.append(t(lx, (y1 + y2) / 2 + size * 0.35, label, size, color, "start", "600"))
        out.append(rect(lx - 2, (y1 + y2) / 2 - size * 0.8, width, size * 1.5, PAPER, opacity=0.0))
    else:
        lx = x - 12
        out.append(t(lx, (y1 + y2) / 2 + size * 0.35, label, size, color, "end", "600"))
    return "".join(out)


def callout(number, x1, y1, x2, y2, size=14):
    out = [line(x1, y1, x2, y2, MUTED, 1, dash="3 3")]
    out.append(circle(x1, y1, 5, INK))
    out.append(circle(x2, y2, 12, PAPER, INK, 1.2))
    out.append(t(x2, y2 + 4.5, str(number), 12, INK, "middle", "700"))
    return "".join(out)


def floor_line(x1, x2, y, label="±0.000"):
    out = [rect(x1, y, x2 - x1, 14, "url(#hatch)")]
    out.append(line(x1, y, x2, y, INK, 2.4))
    out.append(t(x1, y + 30, label, 12, MUTED, "start", "600"))
    return "".join(out)


def human(x, floor_y, px_per_mm, opacity=0.32):
    height = 1700 * px_per_mm
    top = floor_y - height
    head_r = height * 0.045
    out = [circle(x, top + head_r, head_r, "none", INK, 2.2, opacity)]
    out.append(circle(x + head_r * 2.4, top + head_r * 3.4, 2.5, INK))
    shoulder = top + height * 0.18
    hip = top + height * 0.52
    out.append(line(x, shoulder, x, hip, INK, 2.4, opacity=opacity))
    out.append(line(x - height * 0.10, shoulder + height * 0.04, x + height * 0.10,
                    shoulder + height * 0.04, INK, 2.4, opacity=opacity))
    out.append(line(x, hip, x - height * 0.08, floor_y, INK, 2.4, opacity=opacity))
    out.append(line(x, hip, x + height * 0.08, floor_y, INK, 2.4, opacity=opacity))
    out.append(t(x, floor_y + 26, "1.70 m", 10, MUTED, "middle", "500", opacity=0.9))
    return "".join(out)


def arrow(x, y, size, rotation=0, color=None, sw_ratio=0.12):
    fill = color or INK
    sw = max(2.0, size * sw_ratio)
    inner = f'<g transform="translate({x:.1f},{y:.1f}) scale({size / 100:.4f}) rotate({rotation},50,50)">'
    inner += (f'<path d="M50,90 L50,28" fill="none" stroke="{fill}" stroke-width="{sw * 100 / max(size, 1):.2f}" '
              f'stroke-linecap="round"/>')
    inner += (f'<path d="M28,48 L50,26 L72,48" fill="none" stroke="{fill}" '
              f'stroke-width="{sw * 100 / max(size, 1):.2f}" stroke-linecap="round" stroke-linejoin="round"/>')
    inner += "</g>"
    return inner


def brand_mark(x, y, size, fg=PAPER, accent=BRASS):
    unit = size / 3
    out = [rect(x, y, size, size, "none", fg, max(1.2, size * 0.02))]
    out.append(rect(x + unit * 0.35, y + unit * 0.35, unit * 0.9, unit * 0.9, accent))
    out.append(rect(x + unit * 1.75, y + unit * 0.35, unit * 0.9, unit * 0.9, "none", fg, max(1.0, size * 0.018)))
    out.append(rect(x + unit * 0.35, y + unit * 1.75, unit * 0.9, unit * 0.9, "none", fg, max(1.0, size * 0.018)))
    out.append(rect(x + unit * 1.75, y + unit * 1.75, unit * 0.9, unit * 0.9, "none", fg, max(1.0, size * 0.018)))
    return "".join(out)


def north_arrow(cx, cy, radius):
    out = [circle(cx, cy, radius, PAPER, INK, 1.2)]
    out.append(path(f"M{cx:.1f},{cy - radius * 0.82:.1f} L{cx + radius * 0.38:.1f},{cy + radius * 0.55:.1f} "
                    f"L{cx:.1f},{cy + radius * 0.28:.1f} L{cx - radius * 0.38:.1f},{cy + radius * 0.55:.1f} Z",
                    INK, "none", 1))
    out.append(t(cx, cy - radius * 0.95, "N", 13, INK, "middle", "700"))
    return "".join(out)


def scale_bar(x, y, px_per_m, meters=5, segments=5):
    seg = px_per_m * meters / segments
    out = []
    for index in range(segments):
        fill = INK if index % 2 == 0 else PAPER
        out.append(rect(x + index * seg, y, seg, 9, fill, INK, 1))
    out.append(t(x, y - 6, "0", 10, MUTED, "middle"))
    out.append(t(x + seg * segments, y - 6, f"{meters} m", 10, MUTED, "middle"))
    out.append(t(x + seg * segments / 2, y - 6, f"{meters / 2:g} m", 10, MUTED, "middle"))
    return "".join(out)
