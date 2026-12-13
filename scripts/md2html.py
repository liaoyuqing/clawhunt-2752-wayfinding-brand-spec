"""Convert the wayfinding spec Markdown to a print-ready HTML book."""
from __future__ import annotations

import html
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MD = ROOT / "spec" / "16-space-wayfinding-spec.md"
OUT_DIR = ROOT / "docs" / "spec"
OUT = OUT_DIR / "spec-book.html"

CAPTIONS = {
    "00-hierarchy": "00 导视层级体系 L1–L4",
    "01-entrance-main": "01 入口主标识 2400 × 1200",
    "02-floor-directory": "02 楼层总索引 1200 × 1800",
    "03-floor-plan": "03 楼层平面导览图 1000 × 1400",
    "04-directional": "04 方向指示牌 三种安装方式",
    "05-zone": "05 区域识别牌 800 × 400",
    "06-door": "06 门牌 300 × 150",
    "07-meeting": "07 会议室牌 400 × 200",
    "08-workstation": "08 工位牌 200 × 100",
    "09-facility": "09 公共设施牌 250 × 250",
    "10-rules": "10 提示与规定牌 600 × 900",
    "11-viewing-distance": "11 视距与字高四档表",
    "12-arrows": "12 八方向箭头组件与间距",
    "13-floor-plan": "13 楼层导览图绘制示例（虚构平面）",
    "14-palette": "14 色彩、材质与对比度",
}

CSS = """
@page { size: A4; margin: 16mm 15mm 18mm; }
@page landscape { size: A4 landscape; margin: 12mm 12mm 14mm; }
* { box-sizing: border-box; }
body { font-family: "Microsoft YaHei", "Noto Sans SC", sans-serif; color: #10222E;
       font-size: 9.5pt; line-height: 1.72; margin: 0; }
h1 { font-size: 25pt; letter-spacing: 1pt; margin: 0 0 4mm; }
h2 { font-size: 14pt; margin: 9mm 0 3mm; padding-bottom: 1.6mm;
     border-bottom: 1.4pt solid #C8A45C; page-break-after: avoid; }
h3 { font-size: 11pt; margin: 6mm 0 2mm; color: #1E5A66; page-break-after: avoid; }
p { margin: 0 0 3mm; text-align: justify; }
ul, ol { margin: 0 0 3mm 5mm; padding: 0; }
li { margin-bottom: 1.2mm; }
table { width: 100%; border-collapse: collapse; margin: 2mm 0 4mm;
        font-size: 8.2pt; page-break-inside: auto; }
th { background: #10222E; color: #F6F2E9; font-weight: 600; text-align: left;
     padding: 2mm 2.2mm; border: 0.4pt solid #10222E; }
td { padding: 1.8mm 2.2mm; border: 0.4pt solid #E7E1D5; vertical-align: top; }
tr:nth-child(even) td { background: #FBF8F1; }
tr { page-break-inside: avoid; }
blockquote { margin: 3mm 0; padding: 3mm 4mm; background: #F6F2E9;
             border-left: 2.4pt solid #C8A45C; }
code { font-family: Consolas, monospace; font-size: 8.4pt; background: #F1ECE1;
       padding: 0.4mm 1.2mm; border-radius: 1mm; }
hr { border: none; border-top: 0.6pt solid #E7E1D5; margin: 6mm 0; }
.cover { border-top: 4mm solid #10222E; padding-top: 8mm; margin-bottom: 8mm; }
.cover .meta { color: #5C6B72; font-size: 9pt; letter-spacing: 0.6pt; }
.cover .cn { font-size: 34pt; font-weight: 700; margin: 4mm 0 2mm; }
.cover .en { font-size: 11pt; color: #5C6B72; letter-spacing: 2.4pt; }
.keep { page-break-inside: avoid; }
.flow { page-break-inside: auto; }
.appendix { page: landscape; page-break-before: always; }
.appendix h2 { font-size: 16pt; }
figure { margin: 0 0 6mm; page-break-inside: avoid; }
figure img { width: auto; max-width: 100%; max-height: 172mm; margin: 0 auto; border: 0.5pt solid #E7E1D5; display: block; }
figcaption { font-size: 8pt; color: #5C6B72; margin-top: 1.6mm; }
.fig-page { page-break-after: always; }
.fig-page:last-child { page-break-after: auto; }
.footer { margin-top: 6mm; font-size: 8pt; color: #5C6B72; }
"""


def inline(text: str) -> str:
    text = html.escape(text, quote=False)
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', text)
    return text


def table_block(rows: list[str]) -> str:
    cells = [[c.strip() for c in row.strip().strip("|").split("|")] for row in rows]
    head, body = cells[0], cells[2:]
    out = ["<table>", "<thead><tr>"]
    out += [f"<th>{inline(c)}</th>" for c in head]
    out.append("</tr></thead><tbody>")
    for row in body:
        out.append("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in row) + "</tr>")
    out.append("</tbody></table>")
    return "".join(out).replace("<table>", f'<table class="{"keep" if len(body) <= 6 else "flow"}">', 1)


def convert(md: str) -> str:
    lines = md.splitlines()
    out: list[str] = []
    i = 0
    in_list = None
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()
        if not stripped:
            if in_list:
                out.append(f"</{in_list}>")
                in_list = None
            i += 1
            continue
        if stripped.startswith("|"):
            block = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                block.append(lines[i])
                i += 1
            if in_list:
                out.append(f"</{in_list}>")
                in_list = None
            if len(block) >= 3:
                out.append(table_block(block))
            continue
        heading = re.match(r"^(#{1,4})\s+(.*)$", stripped)
        if heading:
            if in_list:
                out.append(f"</{in_list}>")
                in_list = None
            level = len(heading.group(1))
            out.append(f"<h{level}>{inline(heading.group(2))}</h{level}>")
            i += 1
            continue
        if stripped == "---":
            if in_list:
                out.append(f"</{in_list}>")
                in_list = None
            out.append("<hr>")
            i += 1
            continue
        ordered = re.match(r"^\d+\.\s+(.*)$", stripped)
        bullet = re.match(r"^[-*]\s+(.*)$", stripped)
        if ordered or bullet:
            tag = "ol" if ordered else "ul"
            if in_list != tag:
                if in_list:
                    out.append(f"</{in_list}>")
                out.append(f"<{tag}>")
                in_list = tag
            body = ordered.group(1) if ordered else bullet.group(1)
            out.append(f"<li>{inline(body)}</li>")
            i += 1
            continue
        if stripped.startswith(">"):
            out.append(f"<blockquote>{inline(stripped[1:].strip())}</blockquote>")
            i += 1
            continue
        if in_list:
            out.append(f"</{in_list}>")
            in_list = None
        out.append(f"<p>{inline(stripped)}</p>")
        i += 1
    if in_list:
        out.append(f"</{in_list}>")
    return "\n".join(out)


def figure_appendix() -> str:
    out = ['<section class="appendix">', "<h2>附录 A 图版（15 张）</h2>",
           "<p>以下图版与 assets/ 中 SVG 文件一一对应，可直接导入 Figma 或用于施工交底。</p>"]
    files = sorted((ROOT / "assets" / "signs").glob("*.svg")) + sorted((ROOT / "assets" / "sheets").glob("*.svg"))
    for index, svg in enumerate(files):
        rel = "../../assets/" + svg.relative_to(ROOT / "assets").as_posix()
        cap = CAPTIONS.get(svg.stem, svg.stem)
        out.append(f'<div class="fig-page"><figure><img src="{rel}" alt="{html.escape(cap)}">')
        out.append(f"<figcaption>图 A.{index + 1}　{html.escape(cap)}　（{svg.name}）</figcaption></figure></div>")
    out.append("</section>")
    return "\n".join(out)


def main() -> int:
    md = MD.read_text(encoding="utf-8")
    body = convert(md).replace("<h1>16 空间导视规范</h1>", "", 1)
    cover = (
        '<div class="cover"><div class="meta">S2-BRAND-016 · WAYFINDING STANDARD · v1.0</div>'
        '<div class="cn">16 空间导视规范</div>'
        '<div class="en">SPACE WAYFINDING STANDARD</div></div>'
    )
    page = ("<!DOCTYPE html><html lang=\"zh-CN\"><head><meta charset=\"utf-8\">"
            "<title>16 空间导视规范 S2-BRAND-016</title><style>" + CSS + "</style></head><body>"
            + cover + body + figure_appendix() + "</body></html>")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    OUT.write_text(page, encoding="utf-8", newline="\n")
    print(f"wrote {OUT.relative_to(ROOT).as_posix()} chars={len(page)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
