"""Build all SVG sheets for the wayfinding specification (order 2752)."""
from __future__ import annotations

import json
from pathlib import Path

from svgkit import (BRASS, FONT, INK, MUTED, PAPER, RED, STONE, TEAL, arrow,
                    brand_mark, circle, defs, dim_h, dim_v, esc, floor_line,
                    human, line, multiline, north_arrow, path, rect, scale_bar,
                    t, text_width, wrap)
from wayfinding import (PAIR_MIN, PALETTE, ROOT, SIGNS, SIGNS_BY_ID, STANDARD,
                        all_height_points, contrast_ratio, scale_row_for,
                        symbol_size_mm, type_scale_rows)

SIGN_DIR = ROOT / "assets" / "signs"
SHEET_DIR = ROOT / "assets" / "sheets"
ARROW_DIR = ROOT / "assets" / "arrows"

W, H = 1600, 1200


def document(w, h, body, title):
    head = '<?xml version="1.0" encoding="UTF-8"?>' + chr(10)
    head += (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
             f'viewBox="0 0 {w} {h}">')
    head += f"<title>{esc(title)}</title>" + defs() + rect(0, 0, w, h, PAPER)
    return head + body + "</svg>"


def header(no, cn, en, sub="", total=15):
    out = [line(70, 118, 1530, 118, STONE, 1.2)]
    out.append(t(70, 38, "16 / 空间导视规范", 14, INK, "start", "700", tracking=2))
    out.append(t(70, 60, "WAYFINDING STANDARD", 9, MUTED, "start", "500", tracking=2.4))
    out.append(t(1530, 38, f"SHEET {no} / {total}", 11, MUTED, "end", "600", tracking=1.5))
    out.append(t(1530, 60, "S2-BRAND-016", 9, MUTED, "end", "500", tracking=2))
    out.append(t(70, 146, no, 11, BRASS, "start", "700", tracking=2))
    out.append(t(70, 196, cn, 44, INK, "start", "700"))
    out.append(t(70, 226, en.upper(), 13, MUTED, "start", "500", tracking=2.2))
    if sub:
        out.append(t(1530, 196, sub, 12, MUTED, "end", "500"))
    return "".join(out)


def footer(no, total=15, base=1146):
    return "".join([
        line(70, base, 1530, base, STONE, 1),
        t(70, base + 26, "MEMBERSHIP SPACE · WAYFINDING SPEC v1.0", 9, MUTED, "start", "500", tracking=1.6),
        t(800, base + 26, "虚构示例 FICTIONAL SAMPLE", 9, MUTED, "middle", "500", tracking=1.2),
        t(1530, base + 26, f"{no} / {total}", 9, MUTED, "end", "500", tracking=1.2),
    ])


def badge(number, x, y):
    return "".join([
        circle(x, y, 12, PAPER, INK, 1.2),
        t(x, y + 4.5, str(number), 12, INK, "middle", "700"),
    ])


def panel_base(x, y, w, h, fill, stroke, radius=6, shadow=True):
    out = [rect(x, y, w, h, fill, stroke, 1.2, radius, shadow=shadow)]
    return "".join(out)


def content_entrance(s, x, y, w, h):
    out = [brand_mark(x + w * 0.06, y + h * 0.30, h * 0.34, PAPER, BRASS)]
    out.append(line(x + w * 0.36, y + h * 0.32, x + w * 0.36 + w * 0.48, y + h * 0.32, BRASS, max(1.0, 4 * s)))
    out.append(t(x + w * 0.36, y + h * 0.50, "会员空间", 120 * s, PAPER, "start", "700", tracking=4 * s))
    out.append(t(x + w * 0.36, y + h * 0.635, "MEMBER SPACE", 92 * s, PAPER, "start", "500", tracking=6 * s))
    out.append(t(x + w * 0.36, y + h * 0.715, "产业资源连接平台  INDUSTRY RESOURCE PLATFORM",
                 24 * s, PAPER, "start", "400", opacity=0.82))
    out.append(t(x + w * 0.94, y + h * 0.10, "L1", 30 * s, BRASS, "end", "700", tracking=2 * s))
    return "".join(out)


def content_directory(s, x, y, w, h):
    out = [rect(x, y, w, h * 0.15, INK)]
    out.append(t(x + w * 0.07, y + h * 0.075, "楼层总索引", 40 * s, PAPER, "start", "700"))
    out.append(t(x + w * 0.07, y + h * 0.123, "FLOOR DIRECTORY", 31 * s, PAPER, "start", "500", tracking=2 * s))
    out.append(t(x + w * 0.93, y + h * 0.075, "3F", 60 * s, BRASS, "end", "700"))
    out.append(t(x + w * 0.93, y + h * 0.123, "CURRENT", 18 * s, PAPER, "end", "500", tracking=1.5 * s))
    rows = [
        ("5F", "会员办公", "Member Offices"),
        ("4F", "会议与培训", "Meetings & Training"),
        ("3F", "公共空间", "Public Space"),
        ("2F", "会员服务", "Member Services"),
        ("1F", "大堂与前台", "Lobby & Reception"),
        ("B1", "停车与设备", "Parking & Facilities"),
    ]
    top = y + h * 0.19
    step = h * 0.128
    for index, (floor, cn, en) in enumerate(rows):
        ry = top + index * step
        current = floor == "3F"
        if current:
            out.append(rect(x + w * 0.05, ry - step * 0.58, w * 0.90, step * 1.06, BRASS, "none", 0, 3))
        fg = INK
        out.append(t(x + w * 0.09, ry, floor, 40 * s, fg, "start", "700"))
        out.append(t(x + w * 0.24, ry, cn, 34 * s, fg, "start", "600"))
        out.append(t(x + w * 0.24, ry + step * 0.40, en, 22 * s, fg, "start", "400", opacity=0.82 if current else 0.72))
        out.append(line(x + w * 0.05, ry + step * 0.58, x + w * 0.95, ry + step * 0.58, STONE, 1))
    out.append(line(x + w * 0.205, top - step * 0.30, x + w * 0.205, top + step * 5.4, BRASS, max(1.0, 2 * s)))
    return "".join(out)


def draw_plan(x, y, w, h, seed_label=True):
    out = [rect(x, y, w, h, PAPER, INK, 1.4, 2)]
    out.append(rect(x + w * 0.04, y + h * 0.05, w * 0.92, h * 0.90, "none", INK, 1.0))
    rooms = [
        (0.06, 0.08, 0.24, 0.26, "会员服务"),
        (0.32, 0.08, 0.18, 0.26, "前台"),
        (0.52, 0.08, 0.20, 0.26, "会议室 A"),
        (0.74, 0.08, 0.20, 0.26, "会议室 B"),
        (0.06, 0.38, 0.20, 0.24, "培训室"),
        (0.28, 0.38, 0.14, 0.24, "电话亭"),
        (0.06, 0.66, 0.22, 0.26, "茶水间"),
        (0.30, 0.66, 0.18, 0.26, "卫生间"),
        (0.50, 0.66, 0.20, 0.26, "开放办公"),
        (0.74, 0.40, 0.20, 0.52, "多功能厅"),
    ]
    for rx, ry, rw, rh, label in rooms:
        out.append(rect(x + w * rx, y + h * ry, w * rw, h * rh, "none", INK, 0.9, 1))
        size = max(6.0, min(11.0, w * 0.032))
        out.append(t(x + w * (rx + rw / 2), y + h * (ry + rh / 2), label, size, MUTED, "middle", "500"))
    out.append(rect(x + w * 0.06, y + h * 0.335, w * 0.88, h * 0.045, STONE))
    out.append(t(x + w * 0.74, y + h * 0.365, "公共走廊  PUBLIC CORRIDOR", max(6.0, w * 0.021), MUTED, "middle", "500", tracking=0.6))
    out.append(rect(x + w * 0.50, y + h * 0.66, w * 0.20, h * 0.26, "none", INK, 0.9, 1))
    out.append(rect(x + w * 0.62, y + h * 0.80, w * 0.06, h * 0.12, STONE, INK, 0.8, 1))
    out.append(t(x + w * 0.65, y + h * 0.865, "电梯", max(5.0, w * 0.018), MUTED, "middle", "500"))
    mx, my = x + w * 0.30, y + h * 0.3575
    out.append(circle(mx, my, max(5.0, w * 0.013), BRASS, RED, 1.2))
    out.append(circle(mx, my, max(9.0, w * 0.026), "none", RED, 1.0, 0.45))
    if seed_label:
        lx = mx + max(14.0, w * 0.036)
        out.append(rect(lx - 4, my - 14, max(64.0, w * 0.13), 26, PAPER, "none", 0, 2))
        out.append(t(lx, my - 1, "您在此处", max(8.0, w * 0.028), RED, "start", "700"))
        out.append(t(lx, my + max(9.0, w * 0.025), "YOU ARE HERE", max(6.0, w * 0.020), RED, "start", "500"))
    out.append(north_arrow(x + w * 0.90, y + h * 0.13, max(12.0, w * 0.045)))
    return "".join(out)


def content_plan(s, x, y, w, h):
    out = [rect(x, y, w, h, PAPER)]
    out.append(t(x + w * 0.07, y + h * 0.055, "3F 楼层导览", 25 * s, INK, "start", "700"))
    out.append(t(x + w * 0.07, y + h * 0.085, "FLOOR GUIDE", 19 * s, MUTED, "start", "500", tracking=2 * s))
    out.append(t(x + w * 0.93, y + h * 0.055, "3F", 40 * s, BRASS, "end", "700"))
    out.append(draw_plan(x + w * 0.07, y + h * 0.11, w * 0.86, h * 0.62))
    out.append(line(x + w * 0.07, y + h * 0.755, x + w * 0.93, y + h * 0.755, STONE, 1))
    out.append(t(x + w * 0.07, y + h * 0.795, "图面上方为北  NORTH IS UP", 15 * s, INK, "start", "600"))
    out.append(t(x + w * 0.07, y + h * 0.835, "比例 1:200 · 无障碍路线以铜金虚线表示", 11 * s, MUTED, "start", "400"))
    out.append(north_arrow(x + w * 0.90, y + h * 0.84, 10))
    return "".join(out)


def content_directional(s, x, y, w, h, a_mm=100):
    dark = True
    out = [rect(x, y, w, h, INK)]
    ax = x + 0.5 * a_mm * s
    ay = y + h / 2 - a_mm * s / 2
    out.append(arrow(ax, ay, a_mm * s, 0, PAPER))
    tx = ax + a_mm * s + 0.5 * a_mm * s
    cn, en = "会议室", "MEETING ROOMS"
    cn_size, en_size = 60 * s, 46 * s
    cn_avail = x + w - tx - max(4.0, 0.06 * w)
    en_avail = x + w - tx - max(4.0, 0.10 * w)
    cn_width = text_width(cn, cn_size)
    if cn_width > cn_avail:
        cn_size *= cn_avail / cn_width
    en_width = text_width(en, en_size) * 1.12 + 1.5 * s * max(0, len(en) - 1)
    if en_width > en_avail:
        en_size = max(4.0, en_size * en_avail / en_width)
        en_width = text_width(en, en_size) * 1.12
    out.append(t(tx, y + h * 0.52, cn, cn_size, PAPER, "start", "700"))
    out.append(t(tx, y + h * 0.80, en, en_size, PAPER, "start", "500", tracking=min(1.5 * s, en_avail / max(len(en), 1) * 0.05)))
    out.append(t(x + w * 0.92, y + h * 0.16, "L2", max(8.0, 22 * s), BRASS, "end", "700"))
    return "".join(out)


def content_zone(s, x, y, w, h):
    out = [rect(x, y, w, h, PAPER)]
    out.append(rect(x, y, 40 * s, h, BRASS))
    out.append(t(x + 0.22 * w, y + h * 0.58, "A", 160 * s, BRASS, "start", "700"))
    out.append(t(x + 0.44 * w, y + h * 0.44, "A 区", 45 * s, INK, "start", "700"))
    out.append(t(x + 0.44 * w, y + h * 0.56, "ZONE A", 35 * s, MUTED, "start", "500", tracking=2 * s))
    out.append(line(x + 0.44 * w, y + h * 0.64, x + 0.92 * w, y + h * 0.64, STONE, max(1, 1.2 * s)))
    out.append(t(x + 0.44 * w, y + h * 0.75, "会议与培训", 30 * s, INK, "start", "500"))
    out.append(t(x + 0.44 * w, y + h * 0.85, "MEETINGS & TRAINING", 18 * s, MUTED, "start", "400"))
    out.append(t(x + w * 0.94, y + h * 0.16, "3F", 28 * s, BRASS, "end", "700"))
    return "".join(out)


def content_door(s, x, y, w, h):
    out = [rect(x, y, w, h, PAPER, INK, 1.2, 6 * s)]
    out.append(rect(x, y, w, 8 * s, BRASS, "none", 0, 0))
    out.append(t(x + w * 0.10, y + h * 0.52, "3-08", 40 * s, INK, "start", "700", tracking=1 * s))
    out.append(t(x + w * 0.10, y + h * 0.78, "会员服务", 18 * s, INK, "start", "500"))
    out.append(t(x + w * 0.10, y + h * 0.90, "MEMBER SERVICES", 10 * s, MUTED, "start", "400"))
    out.append(t(x + w * 0.90, y + h * 0.28, "3F", 18 * s, BRASS, "end", "700"))
    return "".join(out)


def content_meeting(s, x, y, w, h):
    out = [rect(x, y, w, h, PAPER, INK, 1.2, 6 * s)]
    out.append(t(x + w * 0.08, y + h * 0.46, "云杉厅", 45 * s, INK, "start", "700"))
    out.append(t(x + w * 0.08, y + h * 0.64, "SPRUCE", 35 * s, MUTED, "start", "500", tracking=2 * s))
    out.append(t(x + w * 0.08, y + h * 0.82, "3-12 · 12 座", 16 * s, MUTED, "start", "400"))
    out.append(rect(x + w * 0.66, y + h * 0.26, w * 0.26, h * 0.24, BRASS, "none", 0, 3 * s))
    out.append(t(x + w * 0.79, y + h * 0.43, "使用中", 13 * s, INK, "middle", "600"))
    return "".join(out)


def content_workstation(s, x, y, w, h):
    out = [rect(x, y, w, h, PAPER, INK, 1.2, 4 * s)]
    out.append(rect(x, y, 6 * s, h, BRASS))
    out.append(t(x + w * 0.14, y + h * 0.55, "A-12", 25 * s, INK, "start", "700"))
    out.append(t(x + w * 0.14, y + h * 0.78, "开放办公", 12 * s, INK, "start", "500"))
    out.append(t(x + w * 0.14, y + h * 0.90, "OPEN OFFICE", 8 * s, MUTED, "start", "400"))
    return "".join(out)


def content_facility(s, x, y, w, h):
    out = [rect(x, y, w, h, TEAL)]
    cx, cy = x + w / 2, y + h * 0.38
    cup = max(8.0, 36 * s)
    out.append(path(f"M{cx - cup:.1f},{cy - cup * 0.55:.1f} L{cx + cup * 0.55:.1f},{cy - cup * 0.55:.1f} "
                    f"L{cx + cup * 0.42:.1f},{cy + cup * 0.55:.1f} L{cx - cup * 0.42:.1f},{cy + cup * 0.55:.1f} Z",
                    "none", PAPER, max(1.0, 2 * s)))
    out.append(path(f"M{cx + cup * 0.55:.1f},{cy - cup * 0.30:.1f} C{cx + cup * 1.05:.1f},{cy - cup * 0.30:.1f} "
                    f"{cx + cup * 1.05:.1f},{cy + cup * 0.28:.1f} {cx + cup * 0.50:.1f},{cy + cup * 0.28:.1f}",
                    "none", PAPER, max(1.0, 2 * s)))
    out.append(t(cx, y + h * 0.70, "茶水间", 28 * s, PAPER, "middle", "700"))
    out.append(t(cx, y + h * 0.82, "PANTRY", 22 * s, PAPER, "middle", "500", tracking=2 * s))
    out.append(t(cx, y + h * 0.92, "3F", 12 * s, BRASS, "middle", "600"))
    return "".join(out)


def content_rules(s, x, y, w, h):
    out = [rect(x, y, w, h, PAPER, INK, 1.2, 4 * s)]
    out.append(rect(x, y, w, h * 0.14, INK))
    out.append(t(x + w * 0.08, y + h * 0.075, "提示与规定", 24 * s, PAPER, "start", "700"))
    out.append(t(x + w * 0.08, y + h * 0.122, "HOUSE RULES", 18 * s, PAPER, "start", "500", tracking=2 * s))
    rules = [
        ("01", "请保持安静", "QUIET PLEASE"),
        ("02", "禁止吸烟", "NO SMOKING"),
        ("03", "宠物禁止入内", "NO PETS"),
        ("04", "请勿占用会议空间", "DO NOT OCCUPY"),
    ]
    for index, (num, cn, en) in enumerate(rules):
        ry = y + h * (0.26 + index * 0.155)
        out.append(t(x + w * 0.08, ry, num, 12 * s, BRASS, "start", "700"))
        out.append(t(x + w * 0.20, ry, cn, 20 * s, INK, "start", "600"))
        out.append(t(x + w * 0.20, ry + 20 * s, en, 11 * s, MUTED, "start", "400"))
        out.append(line(x + w * 0.08, ry + 30 * s, x + w * 0.92, ry + 30 * s, STONE, 1))
    out.append(t(x + w * 0.08, y + h * 0.94, "消防安全标志使用 GB 13495.1 标准原图", 8 * s, MUTED, "start", "400"))
    return "".join(out)


CONTENT = {
    "entrance-main": content_entrance,
    "floor-directory": content_directory,
    "floor-plan": content_plan,
    "zone": content_zone,
    "door": content_door,
    "meeting": content_meeting,
    "workstation": content_workstation,
    "facility": content_facility,
    "rules": content_rules,
}


def display_scale(w, h, max_w=760, max_h=500, cap=2.6):
    return min(cap, max_w / w, max_h / h)


def spec_table(sign_item, y=842):
    x0, x1 = 70, 1530
    out = [rect(x0, y, x1 - x0, 232, "#FBF8F1", STONE, 1, 4)]
    size_label, size_value = 11, 15
    col = [x0 + 22, x0 + 270, x0 + 640, x0 + 900]
    out.append(t(col[0], y + 30, "成品尺寸", size_label, MUTED, "start", "600", tracking=1))
    dims = f"{sign_item['width_mm']} × {sign_item['height_mm']} mm"
    out.append(t(col[0], y + 54, dims, size_value, INK, "start", "600"))
    out.append(t(col[2], y + 30, "安装高度", size_label, MUTED, "start", "600", tracking=1))
    out.append(multiline(col[2], y + 54, wrap(sign_item["height"], 380, size_value), size_value, INK, "start", "600", 1.35))
    out.append(line(x0 + 22, y + 78, x1 - 22, y + 78, STONE, 1))
    out.append(t(col[0], y + 108, "材质与工艺", size_label, MUTED, "start", "600", tracking=1))
    out.append(multiline(col[0] + 110, y + 108, wrap(sign_item["material"], 860, size_value), size_value, INK, "start", "500", 1.3))
    out.append(line(x0 + 22, y + 150, x1 - 22, y + 150, STONE, 1))
    view_row = scale_row_for(sign_item["view_m"])
    out.append(t(col[0], y + 180, "设计视距", size_label, MUTED, "start", "600", tracking=1))
    out.append(t(col[0], y + 204, f"{sign_item['view_m']} m（{view_row['distance_m']} m 档）", size_value, INK, "start", "600"))
    out.append(t(col[2], y + 180, "字高（中 / 英）", size_label, MUTED, "start", "600", tracking=1))
    out.append(t(col[2], y + 204, f"{sign_item['cn_mm']} / {sign_item['en_mm']} mm", size_value, INK, "start", "600"))
    ratio = contrast_ratio(PALETTE[sign_item["fg"]]["hex"], PALETTE[sign_item["bg"]]["hex"])
    out.append(t(col[3] + 60, y + 180, "对比度", size_label, MUTED, "start", "600", tracking=1))
    out.append(t(col[3] + 60, y + 204, f"{ratio:.2f} : 1", size_value, INK, "start", "600"))
    return "".join(out)


def height_diagram(item, x, floor_y, scale=0.22, width=230, compact=False):
    out = [t(x, floor_y - 500, "安装高度示意", 11, MUTED, "start", "600", tracking=1)]
    out.append(t(x, floor_y - 484, "INSTALL HEIGHT 示意", 8, MUTED, "start", "400"))
    out.append(floor_line(x, x + width, floor_y))
    human(x + 42, floor_y, scale)
    bx = x + 96
    bw = 54
    mode = item.get("height_mode")
    if mode is None:
        text = item.get("height", "")
        if "底边离地" in text:
            mode = "bottom"
        elif "顶边离地" in text:
            mode = "top"
        else:
            mode = "center"
    sign_obj = SIGNS_BY_ID.get(item.get("id"))
    sh = item.get("h") or (sign_obj["height_mm"] if sign_obj else 300)
    if mode == "hang":
        bottom = item.get("bottom_mm", 2300)
        top = bottom + sh
        ceiling = floor_y - 3200 * scale
        out.append(line(x, ceiling, x + width, ceiling, MUTED, 1, dash="6 5"))
        out.append(t(x + width, ceiling - 8, "吊顶 3.20 m", 9, MUTED, "end", "500"))
        out.append(line(bx + 8, ceiling, bx + 8, floor_y - top * scale, INK, 1.4))
        out.append(line(bx + bw - 8, ceiling, bx + bw - 8, floor_y - top * scale, INK, 1.4))
    elif mode == "top":
        top = item.get("top_mm", 1800)
        bottom = top - sh
    elif mode in ("center", "desk"):
        center = item.get("center_mm", 1500)
        bottom = center - sh / 2
        top = center + sh / 2
    else:
        bottom = item.get("bottom_mm", 900)
        top = bottom + sh
    y_top = floor_y - top * scale
    y_bottom = floor_y - bottom * scale
    fill = "#10222E" if item.get("fg") == "paper" else "#F6F2E9"
    out.append(rect(bx, y_top, bw, max(4, y_bottom - y_top), fill, INK, 1.2, 2))
    out.append(line(bx + bw / 2, y_top, bx + bw / 2, y_bottom, BRASS, 0.8, dash="2 3"))
    if mode == "desk":
        out.append(line(bx + bw / 2, floor_y - 750 * scale, bx + bw / 2, y_bottom, INK, 2))
    eye = floor_y - 1500 * scale
    out.append(line(x, eye, x + width, eye, MUTED, 0.8, dash="2 4"))
    out.append(t(x + width, eye - 5, "视高 1.50 m", 9, MUTED, "end", "500"))
    if item.get("id") == "workstation" or item.get("height_mode") == "desk":
        desk = floor_y - 750 * scale
        out.append(line(x + 70, desk, x + width, desk, MUTED, 1))
        out.append(t(x + 74, desk - 6, "台面 750", 9, MUTED, "start", "500"))
    target = floor_y - (bottom if mode in ("hang", "bottom") else (top + bottom) / 2) * scale
    out.append(dim_v(x + width - 6, target, floor_y, f"{int(bottom if mode in ('hang', 'bottom') else (top + bottom) / 2)}", 11, INK, "left"))
    label = item.get("height", "")
    out.append(multiline(x, floor_y + 56, wrap(label, width - 5, 9), 9, MUTED, "start", "500", 1.3))
    return "".join(out)


def callout_list(sign_item, x=1190, y=300, width=344):
    out = [t(x, y, "图例 CALLOUTS", 11, MUTED, "start", "600", tracking=1.4)]
    entries = [
        (1, "材质与工艺", sign_item["material"]),
        (2, "字高 / 视距", f"中文 {sign_item['cn_mm']} mm / 英文 {sign_item['en_mm']} mm；设计视距 {sign_item['view_m']} m"),
        (3, "安装做法", sign_item["mount"]),
    ]
    ry = y + 32
    for number, title, body in entries:
        out.append(badge(number, x + 8, ry - 4))
        out.append(t(x + 28, ry, title, 12, INK, "start", "700"))
        lines = wrap(body, width - 30, 11)
        out.append(multiline(x + 28, ry + 18, lines[:5], 11, MUTED, "start", "400", 1.45))
        ry += 30 + min(len(lines), 5) * 16
    return "".join(out)


def sign_sheet(sign_item, index, total=15):
    s = display_scale(sign_item["width_mm"], sign_item["height_mm"])
    pw = sign_item["width_mm"] * s
    ph = sign_item["height_mm"] * s
    cx = 480
    px = cx - pw / 2
    py = 300 + (520 - ph) / 2
    out = [header(sign_item["no"], sign_item["cn"], sign_item["en"],
                  f"L{sign_item['level']} · 视距 {sign_item['view_m']} m", total=total)]
    out.append(panel_base(px, py, pw, ph, PALETTE[sign_item["bg"]]["hex"], INK, 6))
    clip_id = f"clip{sign_item['no']}"
    out.append(f'<defs><clipPath id="{clip_id}"><rect x="{px:.1f}" y="{py:.1f}" width="{pw:.1f}" height="{ph:.1f}" rx="6"/></clipPath></defs>')
    out.append(f'<g clip-path="url(#{clip_id})">')
    out.append(CONTENT[sign_item["id"]](s, px, py, pw, ph))
    out.append("</g>")
    out.append(dim_h(px, px + pw, py - 34, f"{sign_item['width_mm']}", 13))
    out.append(dim_v(px + pw + 34, py, py + ph, f"{sign_item['height_mm']}", 13))
    ratio_text = f"图示放大 {s:.2f}×（尺寸以标注为准）" if s >= 0.9 else f"图示比例 1:{1 / s:.1f}（尺寸以标注为准）"
    out.append(t(px + pw / 2, py + ph + 46, f"成品尺寸 {sign_item['width_mm']} × {sign_item['height_mm']} mm · {ratio_text}", 11, MUTED, "middle", "500"))
    for number, by in ((1, py + 26), (2, py + ph * 0.40), (3, py + ph - 26)):
        out.append(line(px - 8, by, px, by, MUTED, 0.8, dash="2 2"))
        out.append(badge(number, px - 20, by))
    out.append(height_diagram(sign_item, 930, 800, scale=0.22, width=225))
    out.append(callout_list(sign_item, 1188, 292, 342))
    out.append(spec_table(sign_item))
    out.append(footer(sign_item["no"], total=total))
    return document(W, H, "".join(out), f"{sign_item['no']} {sign_item['cn']} {sign_item['en']}")


def mounting_diagram(x=900, floor_y=1000, scale=0.25):
    out = [t(x, 310, "三种安装方式高度叠加", 11, MUTED, "start", "600", tracking=1)]
    out.append(t(x, 326, "INSTALL HEIGHT OVERLAY (示意)", 8, MUTED, "start", "400"))
    out.append(floor_line(x, x + 280, floor_y))
    ceiling = floor_y - 3200 * scale
    out.append(line(x, ceiling, x + 280, ceiling, MUTED, 1, dash="6 5"))
    out.append(t(x + 280, ceiling - 8, "吊顶 3.20 m", 9, MUTED, "end", "500"))
    human(x + 34, floor_y, scale)
    bars = [
        (x + 86, 0, 1800, "落地 1800", BRASS),
        (x + 144, 1375, 1625, "墙贴 1500", TEAL),
        (x + 202, 2300, 2600, "吊挂 2300", INK),
    ]
    for bx, bottom, top, label, colour in bars:
        y_top = floor_y - top * scale
        y_bottom = floor_y - bottom * scale
        out.append(rect(bx, y_top, 30, max(4, y_bottom - y_top), colour, "none", 0, 2))
        out.append(line(bx + 15, y_top - 6, bx + 15, y_top - 14, MUTED, 0.8))
        out.append(t(bx + 15, y_top - 18, label, 8, INK, "middle", "600"))
    out.append(t(x, 1040, "同一节点只选一种安装方式；吊挂底边 ≥2.2 m，墙贴中心 1.5 m，落地顶边 1.8 m。", 8.5, MUTED, "start", "400"))
    return "".join(out)


def directional_table(sign_item, y=1250):
    out = [rect(70, y, 1460, 208, "#FBF8F1", STONE, 1, 4)]
    cols = [92, 310, 566, 826]
    heads = ["安装方式", "成品尺寸", "安装高度", "材质与工艺"]
    for head, cx in zip(heads, cols):
        out.append(t(cx, y + 28, head, 10, MUTED, "start", "600", tracking=1))
    out.append(line(84, y + 40, 1516, y + 40, STONE, 1))
    for index, variant in enumerate(sign_item["variants"]):
        ry = y + 68 + index * 44
        out.append(t(cols[0], ry, f"{variant['cn']} {variant['en']}", 11, INK, "start", "600"))
        out.append(t(cols[1], ry, f"{variant['w']} × {variant['h']} mm", 11, INK, "start", "500"))
        out.append(t(cols[2], ry, variant["height"], 11, INK, "start", "500"))
        out.append(t(cols[3], ry, variant["material"], 10, MUTED, "start", "400"))
        out.append(line(84, ry + 16, 1516, ry + 16, STONE, 0.8))
    ratio = sign_item["contrast"] if "contrast" in sign_item else 14.57
    out.append(t(92, y + 194, f"字高 中 {sign_item['cn_mm']} / 英 {sign_item['en_mm']} mm · 设计视距 {sign_item['view_m']} m · 对比度 {ratio:.2f}:1 · 箭头-首字间距 50 mm（0.5a）",
                 9, MUTED, "start", "400"))
    return "".join(out)


def directional_sheet(sign_item, index, total=15):
    h_total = 1520
    out = [header(sign_item["no"], sign_item["cn"], sign_item["en"], "L2 · 10 m · 三种安装方式", total=total)]
    rows = sign_item["variants"]
    row_tops = [260, 580, 900]
    for row, (variant, row_y) in enumerate(zip(rows, row_tops)):
        s = min(0.50, 560 / variant["w"], 300 / variant["h"])
        pw, ph = variant["w"] * s, variant["h"] * s
        px = 210
        py = row_y + (300 - ph) / 2
        out.append(t(80, row_y + 22, f"{row + 1:02d}", 12, BRASS, "start", "700", tracking=2))
        out.append(t(80, row_y + 46, variant["cn"], 18, INK, "start", "700"))
        out.append(t(80, row_y + 64, variant["en"].upper(), 8, MUTED, "start", "500", tracking=1.4))
        out.append(panel_base(px, py, pw, ph, INK, INK, 5))
        clip = f"clipdir{row}"
        out.append(f'<defs><clipPath id="{clip}"><rect x="{px:.1f}" y="{py:.1f}" width="{pw:.1f}" height="{ph:.1f}" rx="5"/></clipPath></defs>')
        out.append(f'<g clip-path="url(#{clip})">')
        out.append(content_directional(s, px, py, pw, ph))
        out.append("</g>")
        out.append(dim_h(px, px + pw, py - 24, f"{variant['w']}", 11))
        out.append(dim_v(px + pw + 24, py, py + ph, f"{variant['h']}", 11))
        out.append(t(px, py + ph + 28, f"成品尺寸 {variant['w']} × {variant['h']} mm · {variant['mount']}", 9, MUTED, "start", "400"))
        if row < 2:
            out.append(line(70, row_y + 342, 1530, row_y + 342, STONE, 1))
    out.append(mounting_diagram(900, 1000, 0.25))
    out.append(directional_table(sign_item, y=1250))
    out.append(footer("04", total=total, base=1478))
    return document(W, h_total, "".join(out), "04 方向指示牌 Directional Sign")


def sign_svg_path(sign_item):
    return SIGN_DIR / f"{sign_item['no']}-{sign_item['id']}.svg"


def build_signs():
    SIGN_DIR.mkdir(parents=True, exist_ok=True)
    count = 0
    for sign_item in SIGNS:
        if sign_item["id"] == "directional":
            svg = directional_sheet(sign_item, 4)
        else:
            svg = sign_sheet(sign_item, count + 1)
        sign_svg_path(sign_item).write_text(svg, encoding="utf-8", newline="\n")
        count += 1
    return count
