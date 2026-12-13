"""Build the non-sign reference sheets: hierarchy, type scale, arrows, plan, palette."""
from __future__ import annotations

from build_svgs import (H, W, badge, document, draw_plan, footer, header,
                        panel_base)
from svgkit import (BRASS, FONT, INK, MUTED, PAPER, RED, STONE, TEAL, arrow,
                    circle, dim_h, dim_v, esc, floor_line, human, line,
                    multiline, north_arrow, path, rect, scale_bar, t,
                    text_width, wrap)
from wayfinding import (PALETTE, ROOT, SIGNS, STANDARD, contrast_ratio,
                        contrast_rows, scale_row_for, symbol_size_mm,
                        type_scale_rows)

SHEET_DIR = ROOT / "assets" / "sheets"
ARROW_DIR = ROOT / "assets" / "arrows"


def hierarchy_sheet():
    out = [header("00", "导视层级体系", "Wayfinding Hierarchy", "L1–L4 · 信息由少到多，字高由大到小", total=15)]
    levels = [
        ("L1", "一级 · 入口与楼层总索引", "Entrance & Floor Index",
         "识别建筑入口、判断楼层与整体分区；只放必要信息。",
         ["入口主标识 2400×1200", "楼层总索引 1200×1800", "楼层导览图 1000×1400"],
         "视距 5–20 m｜中文字高 40–120 mm｜信息层级 1–2 级"),
        ("L2", "二级 · 区域指引与方向", "Zone Guidance & Direction",
         "在节点处分流，回答「往哪走」；箭头 + 目的地名称成组出现。",
         ["方向牌 吊挂 1200×300", "方向牌 墙贴 900×250", "方向牌 落地 600×1800", "区域识别牌 800×400"],
         "视距 3–10 m｜中文字高 45–60 mm｜信息层级 2 级"),
        ("L3", "三级 · 识别", "Identification",
         "到达后确认具体房间、工位或设施；编号优先，名称其次。",
         ["门牌 300×150", "会议室牌 400×200", "工位牌 200×100", "公共设施牌 250×250"],
         "视距 1–3 m｜中文字高 25–45 mm｜信息层级 1 级"),
        ("L4", "四级 · 提示与规定", "Notice & Rules",
         "说明使用规则与行为提示；文字为主，不承载寻路信息。",
         ["提示与规定牌 600×900"],
         "视距 1–3 m｜中文字高 24 mm｜信息层级 3–5 条"),
    ]
    y0 = 268
    for index, (code, cn, en, desc, examples, meta) in enumerate(levels):
        y = y0 + index * 204
        out.append(rect(70, y, 1460, 176, "#FBF8F1", STONE, 1, 4))
        out.append(circle(126, y + 54, 30, INK))
        out.append(t(126, y + 60, code, 18, PAPER, "middle", "700", tracking=1))
        out.append(t(180, y + 34, cn, 22, INK, "start", "700"))
        out.append(t(180, y + 58, en.upper(), 10, MUTED, "start", "500", tracking=1.6))
        out.append(multiline(180, y + 88, wrap(desc, 520, 12), 12, MUTED, "start", "400", 1.5))
        out.append(t(740, y + 34, meta, 11, BRASS, "start", "600"))
        for chip_index, chip in enumerate(examples):
            cy = y + 58 + (chip_index // 2) * 34
            cx = 740 + (chip_index % 2) * 360
            out.append(rect(cx, cy, 344, 26, PAPER, STONE, 1, 13))
            out.append(t(cx + 14, cy + 17, chip, 10, INK, "start", "500"))
        if index < 3:
            out.append(line(126, y + 84, 126, y + 204, INK, 1.2, dash="3 4"))
            out.append(path(f"M126,{y + 204} l-4,-8 l8,0 Z", INK, "none", 1))
    out.append(t(70, 1108, "层级规则：越靠近入口，视距越远、字高越大、信息越少；同一节点只出现一个主层级，避免信息重叠。",
                 11, MUTED, "start", "500"))
    out.append(footer("00", total=15))
    return document(W, H, "".join(out), "00 导视层级体系 Wayfinding Hierarchy")


def distance_sheet():
    out = [header("11", "视距与字高", "Viewing Distance & Letter Height", f"{STANDARD} · 附录 A", total=15)]
    rows = type_scale_rows()
    out.append(rect(70, 270, 420, 330, INK, "none", 0, 4))
    out.append(t(96, 306, "计算依据", 12, BRASS, "start", "600", tracking=1.4))
    out.append(t(96, 342, "a = 0.01 D", 30, PAPER, "start", "700"))
    out.append(t(96, 372, "D 为观察距离（mm）；a 为图形符号角标边长", 10, PAPER, "start", "400", opacity=0.8))
    out.append(line(96, 392, 464, 392, "#3A4C58", 1))
    out.append(t(96, 422, "中文字高 ≥ 0.3a", 18, PAPER, "start", "600"))
    out.append(t(96, 450, "英文字高 ≥ 0.23a", 18, PAPER, "start", "600"))
    out.append(t(96, 478, "设计值 ≥ D / 250（可读性复核）", 14, PAPER, "start", "500"))
    out.append(t(96, 514, f"依据：{STANDARD} 8.5.1、附录 A 表 A.1", 10, BRASS, "start", "600"))
    out.append(t(96, 536, "视线偏移角 5° 内；超出或弱视人群应增大", 9, PAPER, "start", "400", opacity=0.75))
    out.append(t(96, 570, "英文字高按首个大写字母高度计。", 9, PAPER, "start", "400", opacity=0.75))

    tx = 530
    out.append(rect(tx, 270, 1000, 330, "#FBF8F1", STONE, 1, 4))
    heads = ["视距 D", "符号 a", "中文最小", "英文最小", "中文设计", "英文设计"]
    widths = [100, 150, 170, 170, 190, 190]
    cx = tx + 25
    for head, cw in zip(heads, widths):
        out.append(t(cx, 306, head, 11, MUTED, "start", "600"))
        cx += cw
    out.append(line(tx + 20, 320, tx + 980, 320, STONE, 1))
    for index, row in enumerate(rows):
        ry = 352 + index * 60
        values = [f"{row['distance_m']} m", f"{row['symbol_a_mm']:g} mm", f"{row['cn_min_mm']:g} mm",
                  f"{row['en_min_mm']:g} mm", f"{row['cn_design_mm']:g} mm", f"{row['en_design_mm']:g} mm"]
        cx = tx + 25
        for value_index, (value, cw) in enumerate(zip(values, widths)):
            weight = "700" if value_index >= 4 else "500"
            out.append(t(cx, ry, value, 15, INK if value_index >= 4 else MUTED, "start", weight))
            cx += cw
        out.append(line(tx + 20, ry + 18, tx + 980, ry + 18, STONE, 0.8))
    out.append(t(tx + 25, 584, "最小值为标准下限；设计值同时满足 D/250 可读性复核，图纸按设计值出图。", 10, MUTED, "start", "400"))

    out.append(t(70, 680, "字高实尺对比", 16, INK, "start", "700"))
    out.append(t(70, 702, "按 2.2 px/mm 绘制，仅用于直观比较；实际以 mm 标注为准。", 10, MUTED, "start", "400"))
    base_y = 980
    positions = [110, 420, 730, 1120]
    for index, row in enumerate(rows):
        size = row["cn_design_mm"] * 2.2
        cx = positions[index]
        out.append(t(cx, base_y + 70, f"{row['distance_m']} m", 14, INK, "middle", "700"))
        out.append(t(cx, base_y + 92, f"设计中文 {row['cn_design_mm']:g} mm", 10, MUTED, "middle", "500"))
        out.append(t(cx, base_y + 108, f"标准最小 {row['cn_min_mm']:g} mm", 9, MUTED, "middle", "400"))
        out.append(t(cx, base_y + 6, "会", size, INK, "middle", "700"))
        out.append(line(cx - size / 2, base_y + 12, cx + size / 2, base_y + 12, BRASS, 1.2))
    out.append(t(70, 1116, "注：20 m 档 80 mm 用于入口主标识；3 m 档 12 mm 用于近距离门牌/提示牌，实际按信息重要性上调。",
                 10, MUTED, "start", "400"))
    out.append(footer("11", total=15))
    return document(W, H, "".join(out), "11 视距与字高 Viewing Distance and Letter Height")


def arrows_sheet():
    directions = [
        ("arrow-n", 0, "正前 / 向上", "FORWARD / UP"),
        ("arrow-ne", 45, "右前上", "UP-RIGHT"),
        ("arrow-e", 90, "向右", "RIGHT"),
        ("arrow-se", 135, "右后下", "DOWN-RIGHT"),
        ("arrow-s", 180, "向后 / 向下", "BACK / DOWN"),
        ("arrow-sw", 225, "左后下", "DOWN-LEFT"),
        ("arrow-w", 270, "向左", "LEFT"),
        ("arrow-nw", 315, "左前上", "UP-LEFT"),
    ]
    out = [header("12", "8 方向箭头组件", "8-Direction Arrow Components", "GB/T 10001.1 方向符号 · a=50 mm 示例", total=15)]
    out.append(t(70, 268, "箭头组件以 SVG symbol 交付：assets/arrows/arrows-8.svg；箭头角标与首字间距 = 0.5a，允许 0.3a–0.75a。",
                 11, MUTED, "start", "500"))
    for index, (sid, rotation, cn, en) in enumerate(directions):
        col = index % 4
        row = index // 4
        x = 70 + col * 370
        y = 300 + row * 330
        out.append(rect(x, y, 344, 296, "#FBF8F1", STONE, 1, 4))
        out.append(t(x + 18, y + 26, sid, 10, MUTED, "start", "600", tracking=0.8))
        out.append(t(x + 326, y + 26, f"{rotation}°", 9, MUTED, "end", "500"))
        out.append(arrow(x + 24, y + 50, 64, rotation, INK))
        out.append(rect(x + 24, y + 50, 64, 64, "none", STONE, 0.8))
        out.append(t(x + 42, y + 218, cn, 14, INK, "start", "700"))
        out.append(t(x + 42, y + 238, en, 8, MUTED, "start", "500", tracking=1.2))
        out.append(line(x + 92, y + 139, x + 158, y + 139, INK, 1, marker=True))
        out.append(line(x + 92, y + 134, x + 92, y + 144, INK, 0.8))
        out.append(line(x + 158, y + 134, x + 158, y + 144, INK, 0.8))
        out.append(t(x + 125, y + 129, "25 mm", 8, INK, "middle", "600"))
        out.append(t(x + 125, y + 155, "0.5a（a=50 mm）", 7, MUTED, "middle", "500"))
        out.append(t(x + 172, y + 150, "会议室", 22, INK, "start", "700"))
        out.append(t(x + 172, y + 170, "MEETING", 10, MUTED, "start", "500", tracking=1.4))
        out.append(t(x + 18, y + 274, "箭头不单独使用，不指向文字；与文字基线与中文字高居中对齐。", 8, MUTED, "start", "400"))
    out.append(t(70, 1000, "间距规则：箭头角标 → 首个中文字符 0.5a（可调 0.3a–0.75a）；箭头角标 → 牌边 ≥0.5a；中文 → 英文行距 ≤ 英文字高。",
                 10, MUTED, "start", "500"))
    out.append(t(70, 1022, "a = 0.01D：3 m→30 mm（间距 15 mm）、5 m→50 mm（25 mm）、10 m→100 mm（50 mm）、20 m→200 mm（100 mm）。",
                 10, MUTED, "start", "500"))
    out.append(footer("12", total=15))
    return document(W, H, "".join(out), "12 8 方向箭头组件 8-Direction Arrow Components")


def floor_plan_sheet():
    out = [header("13", "楼层导览图示例", "Floor Guide Map Example", "虚构平面 · 3F · 图面上方为北", total=15)]
    ox, oy = 80, 292
    ppm = 15.0
    bw, bh = 54 * ppm, 36 * ppm
    out.append(rect(ox, oy, bw, bh, PAPER, INK, 2, 2))
    # corridor band
    out.append(rect(ox, oy + 15 * ppm, bw, 4 * ppm, STONE))
    out.append(t(ox + bw / 2, oy + 17.6 * ppm, "公共走廊  PUBLIC CORRIDOR", 10, MUTED, "middle", "500", tracking=1))
    rooms = [
        (0, 0, 10, 15, "会员服务", "MEMBER SERVICES"),
        (10, 0, 6, 15, "前台", "RECEPTION"),
        (16, 0, 10, 15, "会议室 A", "MEETING A"),
        (26, 0, 10, 15, "会议室 B", "MEETING B"),
        (36, 0, 18, 15, "多功能厅", "MULTIPURPOSE"),
        (0, 19, 8, 17, "茶水间", "PANTRY"),
        (8, 19, 8, 17, "卫生间", "RESTROOM"),
        (16, 19, 24, 17, "开放办公", "OPEN OFFICE"),
        (40, 19, 6, 17, "电梯厅", "LIFTS"),
        (46, 19, 6, 8, "楼梯", "STAIRS"),
        (46, 27, 6, 9, "设备", "PLANT"),
        (52, 19, 2, 17, "", ""),
    ]
    for rx, ry, rw, rh, cn, en in rooms:
        x1, y1 = ox + rx * ppm, oy + ry * ppm
        x2, y2 = x1 + rw * ppm, y1 + rh * ppm
        out.append(rect(x1, y1, rw * ppm, rh * ppm, "none", INK, 1.1))
        if cn:
            out.append(t((x1 + x2) / 2, (y1 + y2) / 2 - 2, cn, 10, INK, "middle", "600"))
            out.append(t((x1 + x2) / 2, (y1 + y2) / 2 + 12, en, 6.5, MUTED, "middle", "500", tracking=0.8))
    # doors
    out.append(rect(ox + 43 * ppm, oy + 15 * ppm, 1.2 * ppm, 4 * ppm, PAPER))
    # you are here
    mx, my = ox + 43 * ppm, oy + 17.6 * ppm
    out.append(circle(mx, my, 9, RED, "none", 0))
    out.append(circle(mx, my, 18, "none", RED, 1.2, 0.55))
    out.append(line(mx + 18, my - 24, mx + 120, my - 60, RED, 1, dash="3 3"))
    out.append(t(mx + 124, my - 64, "您在此处", 13, RED, "start", "700"))
    out.append(t(mx + 124, my - 50, "YOU ARE HERE", 8, RED, "start", "500", tracking=1.4))
    out.append(north_arrow(ox + bw - 40, oy + 44, 26))
    out.append(scale_bar(ox + 30, oy + bh - 26, ppm, 5, 5))
    out.append(dim_h(ox, ox + bw, oy - 18, "54 000", 11))
    out.append(dim_v(ox - 22, oy, oy + bh, "36 000", 11, INK, "left"))
    out.append(t(ox + bw / 2, oy + bh + 40, "3F 平面 · 虚构示例 · 54 m × 36 m · 比例 1:200（A3 图幅）", 10, MUTED, "middle", "500"))
    # right notes
    nx = 1000
    out.append(t(nx, 300, "绘制规则", 15, INK, "start", "700"))
    rules = [
        "只保留承重墙、主要隔墙与出入口，家具不画。",
        "房间以功能名称为主，编号为辅；字号按 3 m 视距取 25 mm。",
        "「您在此处」为红点 + 双环，位于当前楼层电梯厅。",
        "图面上方为北（N），与现场指北针一致；入口在下方。",
        "比例尺、指北针、图例三件套固定放在图面右下/左上。",
        "无障碍路线用铜金虚线，宽度 3 mm，不与其他流线混用。",
    ]
    for index, rule in enumerate(rules):
        ry = 334 + index * 58
        out.append(t(nx, ry, f"{index + 1:02d}", 9, BRASS, "start", "700"))
        out.append(multiline(nx + 26, ry, wrap(rule, 470, 11), 11, MUTED, "start", "400", 1.5))
    out.append(rect(nx, 720, 500, 150, "#FBF8F1", STONE, 1, 4))
    out.append(t(nx + 18, 750, "图例 LEGEND", 10, MUTED, "start", "600", tracking=1.2))
    out.append(circle(nx + 30, 782, 7, RED))
    out.append(t(nx + 48, 786, "您在此处 / YOU ARE HERE", 10, INK, "start", "500"))
    out.append(rect(nx + 22, 806, 16, 16, "none", INK, 1))
    out.append(t(nx + 48, 819, "房间 / ROOM", 10, INK, "start", "500"))
    out.append(line(nx + 240, 782, nx + 280, 782, BRASS, 2, dash="4 3"))
    out.append(t(nx + 290, 786, "无障碍路线", 10, INK, "start", "500"))
    out.append(north_arrow(nx + 270, 820, 18))
    out.append(t(nx + 300, 819, "指北针", 10, INK, "start", "500"))
    # orientation note card
    out.append(rect(nx, 900, 500, 130, INK, "none", 0, 4))
    out.append(t(nx + 18, 934, "朝向说明", 11, BRASS, "start", "600", tracking=1.2))
    out.append(t(nx + 18, 962, "图面上方为北，与现场一致；", 13, PAPER, "start", "600"))
    out.append(t(nx + 18, 986, "入口位于图面下方，电梯厅居中偏右。", 13, PAPER, "start", "600"))
    out.append(t(nx + 18, 1010, "现场安装时以指北针复核，不旋转图面。", 10, PAPER, "start", "400", opacity=0.8))
    out.append(t(70, 1090, "本页平面为虚构示例，仅用于规范说明；不含真实建筑、客户或个人信息。", 10, MUTED, "start", "400"))
    out.append(footer("13", total=15))
    return document(W, H, "".join(out), "13 楼层导览图示例 Floor Guide Map Example")


def palette_sheet():
    out = [header("14", "色彩、材质与对比度", "Colour, Material & Contrast", "WCAG 2.1 对比度 ≥ 4.5:1", total=15)]
    names = [("ink", "深墨蓝", "主文字 / 深底"), ("paper", "暖白", "主底色"),
             ("brass", "铜金", "强调 / 层级"), ("teal", "深青", "设施牌"),
             ("stone", "浅石", "分隔 / 次级"), ("safety_red", "安全红", "仅标准安全标志")]
    for index, (key, cn, usage) in enumerate(names):
        x = 70 + index * 244
        out.append(rect(x, 270, 224, 120, PALETTE[key]["hex"], STONE, 1, 3))
        fg = PAPER if key in ("ink", "teal", "safety_red") else INK
        out.append(t(x + 18, 318, cn, 18, fg, "start", "700"))
        out.append(t(x + 18, 342, PALETTE[key]["hex"], 10, fg, "start", "500", tracking=1))
        out.append(t(x + 18, 366, usage, 9, fg, "start", "400", opacity=0.8))
    out.append(t(70, 440, "对比度校验（正文与底色）", 14, INK, "start", "700"))
    out.append(t(70, 460, "按 WCAG 2.1 相对亮度公式计算；所有文字组合 ≥ 4.5:1，主文字组合 ≥ 7:1。", 10, MUTED, "start", "400"))
    heads = ["前景", "背景", "对比度", "用途"]
    xs = [90, 330, 560, 720]
    for head, xx in zip(heads, xs):
        out.append(t(xx, 492, head, 10, MUTED, "start", "600", tracking=1))
    out.append(line(80, 504, 1000, 504, STONE, 1))
    for index, row in enumerate(contrast_rows()):
        ry = 532 + index * 38
        out.append(rect(84, ry - 20, 22, 22, row["fg_hex"], STONE, 1, 2))
        out.append(t(116, ry - 4, PALETTE[row["foreground"]]["cn"], 11, INK, "start", "600"))
        out.append(rect(324, ry - 20, 22, 22, row["bg_hex"], STONE, 1, 2))
        out.append(t(356, ry - 4, PALETTE[row["background"]]["cn"], 11, INK, "start", "600"))
        out.append(t(560, ry - 4, f"{row['ratio']:.2f} : 1", 12, INK, "start", "700"))
        out.append(t(720, ry - 4, "通过" if row["pass"] else "不通过", 11, TEAL if row["pass"] else RED, "start", "700"))
        out.append(line(80, ry + 10, 1000, ry + 10, STONE, 0.7))
    out.append(t(70, 840, "字体与材质", 14, INK, "start", "700"))
    out.append(t(70, 880, "中文字体：思源黑体 / 微软雅黑（常规或 Medium）", 12, INK, "start", "500"))
    out.append(t(70, 904, "英文字体：Arial / Inter（Regular 或 Medium）", 12, INK, "start", "500"))
    out.append(t(70, 928, "笔画粗细：常规为主；发光字笔画不低于 12 mm，避免夜间糊边。", 10, MUTED, "start", "400"))
    out.append(t(70, 952, "表面：全部哑光（光泽度 ≤ 10 GU），避免灯箱/窗边反光。", 10, MUTED, "start", "400"))
    mats = [("亚克力", "Acrylic", "5 mm 透明/瓷白"), ("铝板烤漆", "Powder-coated Alu", "2.5–3 mm"),
            ("拉丝不锈钢", "Brushed Steel", "1.5 mm"), ("UV 打印", "UV Print", "哑光覆膜"), ("可替换插片", "Insert", "1 mm 铝片")]
    for index, (cn, en, spec) in enumerate(mats):
        x = 70 + index * 292
        y = 980
        out.append(rect(x, y, 272, 96, "#FBF8F1", STONE, 1, 3))
        out.append(rect(x, y, 8, 96, BRASS if index % 2 == 0 else TEAL))
        out.append(t(x + 22, y + 34, cn, 14, INK, "start", "700"))
        out.append(t(x + 22, y + 54, en.upper(), 7.5, MUTED, "start", "500", tracking=1.2))
        out.append(t(x + 22, y + 78, spec, 10, MUTED, "start", "400"))
    out.append(footer("14", total=15))
    return document(W, H, "".join(out), "14 色彩、材质与对比度 Colour Material and Contrast")


def build_arrows_component():
    ARROW_DIR.mkdir(parents=True, exist_ok=True)
    directions = [
        ("arrow-n", 0, "正前 / 向上"), ("arrow-ne", 45, "右前上"),
        ("arrow-e", 90, "向右"), ("arrow-se", 135, "右后下"),
        ("arrow-s", 180, "向后 / 向下"), ("arrow-sw", 225, "左后下"),
        ("arrow-w", 270, "向左"), ("arrow-nw", 315, "左前上"),
    ]
    parts = ['<?xml version="1.0" encoding="UTF-8"?>',
             '<svg xmlns="http://www.w3.org/2000/svg" width="0" height="0" style="position:absolute">']
    parts.append("<title>8-direction arrow symbols (GB/T 10001.1 geometry)</title>")
    parts.append("<defs>")
    for sid, rotation, cn in directions:
        parts.append(f'<symbol id="{sid}" viewBox="0 0 100 100">')
        parts.append(f'<g transform="rotate({rotation},50,50)">')
        parts.append('<path d="M50,90 L50,28" fill="none" stroke="currentColor" stroke-width="12" stroke-linecap="round"/>')
        parts.append('<path d="M28,48 L50,26 L72,48" fill="none" stroke="currentColor" stroke-width="12" stroke-linecap="round" stroke-linejoin="round"/>')
        parts.append("</g></symbol>")
    parts.append("</defs>")
    parts.append("</svg>")
    (ARROW_DIR / "arrows-8.svg").write_text(chr(10).join(parts), encoding="utf-8", newline=chr(10))


def build_reference_sheets():
    SHEET_DIR.mkdir(parents=True, exist_ok=True)
    sheets = {
        "00-hierarchy.svg": hierarchy_sheet(),
        "11-viewing-distance.svg": distance_sheet(),
        "12-arrows.svg": arrows_sheet(),
        "13-floor-plan.svg": floor_plan_sheet(),
        "14-palette.svg": palette_sheet(),
    }
    for name, svg in sheets.items():
        (SHEET_DIR / name).write_text(svg, encoding="utf-8", newline=chr(10))
    build_arrows_component()
    return len(sheets)


if __name__ == "__main__":
    print("reference sheets:", build_reference_sheets())
