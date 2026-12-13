"""Wayfinding specification data model and calculations (order 2752).

Pure standard-library Python 3.11. All dimensions are millimetres unless a
field name says otherwise. Viewing distances are metres.
"""
from __future__ import annotations

import csv
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "spec" / "data"

# --- colour system ---------------------------------------------------------

PALETTE = {
    "ink": {"hex": "#10222E", "cn": "深墨蓝", "en": "Deep Ink"},
    "paper": {"hex": "#F6F2E9", "cn": "暖白", "en": "Warm Paper"},
    "brass": {"hex": "#C8A45C", "cn": "铜金", "en": "Brass"},
    "teal": {"hex": "#1E5A66", "cn": "深青", "en": "Deep Teal"},
    "stone": {"hex": "#E7E1D5", "cn": "浅石", "en": "Light Stone"},
    "safety_red": {"hex": "#B3261E", "cn": "安全红", "en": "Safety Red"},
}

# foreground, background, expected role
CONTRAST_PAIRS = [
    ("paper", "ink", "一级：入口主标识 / 吊挂方向牌（深底浅字）"),
    ("ink", "paper", "二级：楼层索引 / 区域指引 / 门牌（浅底深字）"),
    ("ink", "brass", "铜金强调块上的深色字（铜金不作浅色文字底色）"),
    ("paper", "teal", "公共设施牌（深青底浅字）"),
    ("ink", "stone", "提示与规定牌的次级信息区"),
    ("paper", "safety_red", "安全标志辅助文字（仅限标准原图配套）"),
]

PAIR_MIN = 4.5


def _lin(channel: float) -> float:
    return channel / 12.92 if channel <= 0.03928 else ((channel + 0.055) / 1.055) ** 2.4


def luminance(hex_value: str) -> float:
    text = hex_value.lstrip("#")
    values = [int(text[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    r, g, b = (_lin(v) for v in values)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast_ratio(fg: str, bg: str) -> float:
    a, b = luminance(fg), luminance(bg)
    light, dark = max(a, b), min(a, b)
    return (light + 0.05) / (dark + 0.05)


def contrast_rows() -> list[dict]:
    rows = []
    for fg, bg, role in CONTRAST_PAIRS:
        ratio = contrast_ratio(PALETTE[fg]["hex"], PALETTE[bg]["hex"])
        rows.append({
            "foreground": fg,
            "background": bg,
            "fg_hex": PALETTE[fg]["hex"],
            "bg_hex": PALETTE[bg]["hex"],
            "ratio": round(ratio, 2),
            "min": PAIR_MIN,
            "pass": ratio >= PAIR_MIN,
            "role": role,
        })
    return rows


# --- viewing distance / type scale ----------------------------------------

DISTANCES_M = [3, 5, 10, 20]
STANDARD = "GB/T 20501.1-2013"
STANDARD_CLAUSE = "8.5.1、附录 A 表 A.1"


def symbol_size_mm(distance_m: float) -> float:
    """a = 0.01 D (D in mm), GB/T 20501.1-2013 Annex A."""
    return 0.01 * distance_m * 1000.0


def min_chinese_mm(distance_m: float) -> float:
    """Chinese minimum height 0.3a, clause 8.5.1."""
    return 0.3 * symbol_size_mm(distance_m)


def min_english_mm(distance_m: float) -> float:
    """English minimum height 0.23a, Annex A table A.1."""
    return 0.23 * symbol_size_mm(distance_m)


def _ceil_half(value: float) -> float:
    return math.ceil(value * 2) / 2


def type_scale_rows() -> list[dict]:
    rows = []
    for d in DISTANCES_M:
        a = symbol_size_mm(d)
        cn_min = min_chinese_mm(d)
        en_min = min_english_mm(d)
        # design value: not below the standard minimum and not below the
        # 1/250 viewing-distance legibility rule used for public signage.
        cn_rec = _ceil_half(max(cn_min, d * 1000 / 250))
        en_rec = _ceil_half(max(en_min, cn_rec * 0.77))
        rows.append({
            "distance_m": d,
            "symbol_a_mm": round(a, 1),
            "cn_min_mm": round(cn_min, 1),
            "en_min_mm": round(en_min, 1),
            "cn_design_mm": cn_rec,
            "en_design_mm": en_rec,
            "basis": f"{STANDARD} {STANDARD_CLAUSE}（a=0.01D；中 0.3a、英 0.23a）",
        })
    return rows


# --- sign family ----------------------------------------------------------

MATERIAL_KEYWORDS = ["亚克力", "铝板烤漆", "拉丝不锈钢", "UV 打印", "可替换插片"]


def sign(no, sid, cn, en, w, h, level, view_m, fg, bg, mount, height, material,
         cn_mm, en_mm, notes, variants=None):
    return {
        "no": no,
        "id": sid,
        "cn": cn,
        "en": en,
        "width_mm": w,
        "height_mm": h,
        "level": level,
        "view_m": view_m,
        "fg": fg,
        "bg": bg,
        "mount": mount,
        "height": height,
        "material": material,
        "cn_mm": cn_mm,
        "en_mm": en_mm,
        "notes": notes,
        "variants": variants or [],
    }


SIGNS = [
    sign("01", "entrance-main", "入口主标识", "Entrance Main Sign", 2400, 1200, 1, 20,
         "paper", "ink",
         "独立式：100×100×3 mm 方管钢架背衬 + M12 化学锚栓，墙面/落地一体",
         "底边离地 900 mm（顶边 2100 mm）",
         "3 mm 铝板烤漆（哑光）+ 10 mm 亚克力发光字，内置 4000 K 模组",
         120, 92,
         "建筑主入口雨棚下或门头墙面；夜间照度 150–200 lx，表面哑光防眩。"),
    sign("02", "floor-directory", "楼层总索引", "Floor Directory", 1200, 1800, 1, 5,
         "ink", "paper",
         "落地贴墙：40 mm 铝型材挂件 + 四点固定，离墙 40 mm",
         "牌面中心离地 1500 mm（1.4–1.6 m 视高带）",
         "3 mm 铝板烤漆 + 可替换插片导轨（1 mm 铝片，磁吸压条）",
         40, 31,
         "电梯厅正对面；信息按 5F→B1 自上而下排列，右侧对齐楼层号。"),
    sign("03", "floor-plan", "楼层平面导览图", "Floor Guide Map", 1000, 1400, 1, 3,
         "ink", "paper",
         "墙贴：25 mm 铝框 + 四点膨胀螺栓，离墙 30 mm",
         "牌面中心离地 1500 mm",
         "3 mm UV 打印亚克力面板 + 铝框，哑光覆膜",
         25, 19,
         "图面上方为北；含「您在此处」标记、比例尺与无障碍路线。"),
    sign("04", "directional", "方向指示牌", "Directional Sign", 1200, 300, 2, 10,
         "paper", "ink",
         "三种安装方式：吊挂 / 墙贴 / 落地（见下方分列）",
         "吊挂底边 ≥ 2200 mm；墙贴中心 1500 mm；落地顶边 1800 mm",
         "铝板烤漆（双面）/ 亚克力 UV / 拉丝不锈钢折弯，哑光",
         60, 46,
         "箭头使用 GB/T 10001.1 方向符号，角标边长 a=0.01D；箭头与首字间距 0.5a。",
         variants=[
             {"id": "hang", "cn": "吊挂式", "en": "Suspended", "w": 1200, "h": 300,
              "mount": "Φ8 不锈钢吊杆 ×2 + 顶面转接件", "height": "底边离地 2300 mm",
              "material": "2.5 mm 铝板烤漆（双面）+ 铝蜂窝芯",
              "height_mode": "hang", "bottom_mm": 2300},
             {"id": "wall", "cn": "墙贴式", "en": "Wall Mounted", "w": 900, "h": 250,
              "mount": "四点铝挂件 + 尼龙胀塞", "height": "牌面中心离地 1500 mm",
              "material": "5 mm 亚克力 UV 打印 + 铝边条",
              "height_mode": "center", "center_mm": 1500},
             {"id": "floor", "cn": "落地式", "en": "Floor Standing", "w": 600, "h": 1800,
              "mount": "铸铁配重底座 600×300 mm + 内六角调平脚",
              "height": "顶边离地 1800 mm", "material": "1.5 mm 拉丝不锈钢折弯 + 5 mm 亚克力面板",
              "height_mode": "top", "top_mm": 1800},
         ]),
    sign("05", "zone", "区域识别牌", "Zone Identification", 800, 400, 2, 5,
         "ink", "paper",
         "墙贴：四点铝挂件，离墙 15 mm",
         "牌面中心离地 1500 mm",
         "5 mm 亚克力 UV 打印 + 铝边条，圆角 R10",
         45, 35,
         "区域字母 + 区域名 + 功能清单；色带宽度 40 mm，铜金。"),
    sign("06", "door", "门牌", "Door Plate", 300, 150, 3, 3,
         "ink", "paper",
         "门侧墙贴：3M VHB 胶 + 两点尼龙胀塞",
         "牌面中心离地 1500 mm（允许 1400–1600 mm）",
         "3 mm 亚克力 + 2 mm 铝底板，圆角 R6",
         40, 31,
         "门牌中心与门把手同侧，距门框 100 mm；编号使用阿拉伯数字。"),
    sign("07", "meeting", "会议室牌", "Meeting Room Plate", 400, 200, 3, 3,
         "ink", "paper",
         "墙贴：四点铝挂件，离墙 12 mm",
         "牌面中心离地 1500 mm",
         "5 mm 亚克力 + 可替换插片（会议室名 / 状态）",
         45, 35,
         "会议室名 + 编号 + 状态插片；状态插片可替换为「使用中 / 空闲」。"),
    sign("08", "workstation", "工位牌", "Workstation Plate", 200, 100, 3, 1,
         "ink", "paper",
         "台面立式：铝合金夹，夹持 10–40 mm 隔断",
         "台面 750 mm + 250 mm（牌面中心离地约 1000 mm）",
         "3 mm 亚克力 + 铝合金夹，双面丝印",
         25, 19,
         "工位编号 + 部门，不出现个人姓名；双面同内容。"),
    sign("09", "facility", "公共设施牌", "Facility Sign", 250, 250, 3, 3,
         "paper", "teal",
         "墙贴：四点铝挂件，离墙 12 mm",
         "牌面中心离地 1500 mm",
         "5 mm 亚克力 UV 打印（圆角 R8），图形符号按 GB/T 10001.1 原图置入",
         28, 22,
         "图形符号区域 a=250 mm；中文位于符号下方，英文再下一行。"),
    sign("10", "rules", "提示与规定牌", "House Rules Sign", 600, 900, 4, 3,
         "ink", "paper",
         "墙贴：四点铝挂件，离墙 12 mm",
         "牌面中心离地 1500 mm",
         "3 mm 铝板烤漆 + UV 打印（哑光）",
         24, 18,
         "仅列通用提示与规定；消防安全标志另按 GB 13495.1 标准原图制作，不重新设计。"),
]

# Explicit installation geometry keeps drawing, table and check on one source of truth.
GEOMETRY = {
    "entrance-main": {"height_mode": "bottom", "bottom_mm": 900},
    "floor-directory": {"height_mode": "center", "center_mm": 1500},
    "floor-plan": {"height_mode": "center", "center_mm": 1500},
    "zone": {"height_mode": "center", "center_mm": 1500},
    "door": {"height_mode": "center", "center_mm": 1500},
    "meeting": {"height_mode": "center", "center_mm": 1500},
    "workstation": {"height_mode": "desk", "center_mm": 1000, "desk_mm": 750},
    "facility": {"height_mode": "center", "center_mm": 1500},
    "rules": {"height_mode": "center", "center_mm": 1500},
}
for _sign in SIGNS:
    _sign.update(GEOMETRY.get(_sign["id"], {}))

SIGNS_BY_ID = {s["id"]: s for s in SIGNS}


def all_height_points(sign_item: dict) -> list[dict]:
    points = []
    if sign_item["variants"]:
        for v in sign_item["variants"]:
            points.append(v)
    else:
        points.append(sign_item)
    return points


def height_ok(item: dict) -> tuple[bool, str]:
    mode = item.get("height_mode")
    if mode is None:
        text = item.get("height", "")
        if "底边离地" in text:
            mode = "bottom"
        elif "顶边离地" in text:
            mode = "top"
        else:
            mode = "center"
    if mode == "hang":
        value = item.get("bottom_mm")
        return value is not None and value >= 2200, f"吊挂底边 {value} mm，要求 ≥2200 mm"
    if mode == "center":
        value = item.get("center_mm")
        return value is not None and 1400 <= value <= 1600, f"中心 {value} mm，要求 1400–1600 mm"
    if mode == "desk":
        value = item.get("center_mm")
        return value is not None and 900 <= value <= 1100, f"台面牌中心 {value} mm，要求 900–1100 mm"
    if mode == "top":
        value = item.get("top_mm")
        return value is not None and value <= 2200, f"顶边 {value} mm，要求 ≤2200 mm"
    value = item.get("bottom_mm")
    return value is not None and value >= 0, f"底边 {value} mm"


def scale_row_for(distance_m: float) -> dict:
    rows = type_scale_rows()
    for row in rows:
        if row["distance_m"] >= distance_m:
            return row
    return rows[-1]


def font_ok(sign_item: dict) -> tuple[bool, str]:
    row = scale_row_for(sign_item["view_m"])
    ok_cn = sign_item["cn_mm"] >= row["cn_design_mm"]
    ok_en = sign_item["en_mm"] >= row["en_design_mm"]
    return ok_cn and ok_en, (
        f"{sign_item['view_m']} m 档设计值 中 {row['cn_design_mm']} / 英 {row['en_design_mm']} mm；"
        f"实际 中 {sign_item['cn_mm']} / 英 {sign_item['en_mm']} mm"
    )


def sign_contrast(sign_item: dict) -> float:
    return contrast_ratio(PALETTE[sign_item["fg"]]["hex"], PALETTE[sign_item["bg"]]["hex"])


def write_data() -> dict:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    scale = type_scale_rows()
    (DATA_DIR / "type-scale.json").write_text(
        json.dumps({"standard": STANDARD, "clauses": STANDARD_CLAUSE,
                    "formula": "a = 0.01D; 中文字高 >= 0.3a; 英文字高 >= 0.23a; 设计值另按 D/250 复核",
                    "rows": scale}, ensure_ascii=False, indent=2) + chr(10), encoding="utf-8", newline=chr(10))
    with (DATA_DIR / "type-scale.csv").open("w", encoding="utf-8", newline="") as fh:
        writer = csv.writer(fh, lineterminator="\n")
        writer.writerow(["distance_m", "symbol_a_mm", "cn_min_mm", "en_min_mm",
                         "cn_design_mm", "en_design_mm", "basis"])
        for r in scale:
            writer.writerow([r["distance_m"], r["symbol_a_mm"], r["cn_min_mm"],
                             r["en_min_mm"], r["cn_design_mm"], r["en_design_mm"], r["basis"]])

    contrasts = contrast_rows()
    with (DATA_DIR / "contrast-pairs.csv").open("w", encoding="utf-8", newline="") as fh:
        writer = csv.writer(fh, lineterminator="\n")
        writer.writerow(["foreground", "background", "fg_hex", "bg_hex", "ratio", "min", "pass", "role"])
        for r in contrasts:
            writer.writerow([r["foreground"], r["background"], r["fg_hex"], r["bg_hex"],
                             r["ratio"], r["min"], r["pass"], r["role"]])
    (DATA_DIR / "palette.json").write_text(
        json.dumps(PALETTE, ensure_ascii=False, indent=2) + chr(10), encoding="utf-8", newline=chr(10))

    signs_payload = []
    for s in SIGNS:
        item = dict(s)
        item["contrast"] = round(sign_contrast(s), 2)
        if s["variants"]:
            checks = [height_ok(v) for v in s["variants"]]
            item["height_ok"] = all(ok for ok, _ in checks)
            item["height_check"] = "；".join(text for _, text in checks)
        else:
            item["height_ok"], item["height_check"] = height_ok(s)
        item["font_ok"], item["font_check"] = font_ok(s)
        item["material_ok"] = any(k in s["material"] for k in MATERIAL_KEYWORDS)
        item["contrast_ok"] = item["contrast"] >= PAIR_MIN
        signs_payload.append(item)
    (DATA_DIR / "sign-types.json").write_text(
        json.dumps(signs_payload, ensure_ascii=False, indent=2) + chr(10), encoding="utf-8", newline=chr(10))

    arrows = {
        "standard": "GB/T 10001.1 方向符号；GB/T 20501.1-2013 表 1、6.2、8.3.1",
        "symbol_size": "a = 0.01D（D 为观察距离，mm）",
        "gap_rule": "箭头角标与首字间距 = 0.5a（允许 0.3a–0.75a）",
        "gap_example_mm": round(symbol_size_mm(10) * 0.5, 1),
        "directions": [
            {"id": "arrow-n", "cn": "正前 / 向上", "rotation": 0},
            {"id": "arrow-ne", "cn": "右前上", "rotation": 45},
            {"id": "arrow-e", "cn": "向右", "rotation": 90},
            {"id": "arrow-se", "cn": "右后下", "rotation": 135},
            {"id": "arrow-s", "cn": "向后 / 向下", "rotation": 180},
            {"id": "arrow-sw", "cn": "左后下", "rotation": 225},
            {"id": "arrow-w", "cn": "向左", "rotation": 270},
            {"id": "arrow-nw", "cn": "左前上", "rotation": 315},
        ],
    }
    (DATA_DIR / "arrows.json").write_text(
        json.dumps(arrows, ensure_ascii=False, indent=2) + chr(10), encoding="utf-8", newline=chr(10))
    return {"scale": scale, "contrasts": contrasts, "signs": signs_payload, "arrows": arrows}


if __name__ == "__main__":
    payload = write_data()
    print(f"signs={len(payload['signs'])} scale_rows={len(payload['scale'])} "
          f"contrast_pairs={len(payload['contrasts'])} arrows={len(payload['arrows']['directions'])}")
    for r in payload["scale"]:
        print(f"D={r['distance_m']:>2} m  a={r['symbol_a_mm']:>5} mm  "
              f"cn_min={r['cn_min_mm']:>5}  en_min={r['en_min_mm']:>5}  "
              f"cn_design={r['cn_design_mm']:>4}  en_design={r['en_design_mm']:>4}")
