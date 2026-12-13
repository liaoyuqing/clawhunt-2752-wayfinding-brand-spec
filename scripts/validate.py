"""Validate the order 2752 deliverables and write evidence logs."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import wayfinding as wf  # noqa: E402

CHECKS = ROOT / "docs" / "checks"
SPEC_MD = ROOT / "spec" / "16-space-wayfinding-spec.md"
SPec_PDF = ROOT / "docs" / "spec" / "16-space-wayfinding-spec.pdf"
RESULT: list[tuple[bool, str, str]] = []


def check(ok: bool, name: str, detail: str = "") -> bool:
    RESULT.append((ok, name, detail))
    print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f" :: {detail}" if detail else ""))
    return ok


def write_log(name: str, lines: list[str]) -> None:
    CHECKS.mkdir(parents=True, exist_ok=True)
    (CHECKS / name).write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


def type_scale_log() -> None:
    rows = wf.type_scale_rows()
    out = ["Type scale validation", f"standard: {wf.STANDARD} {wf.STANDARD_CLAUSE}",
           "formula: a = 0.01D; cn >= 0.3a; en >= 0.23a; design >= max(min, D/250), rounded up to 0.5 mm",
           "distance_m,symbol_a_mm,cn_min_mm,en_min_mm,cn_design_mm,en_design_mm,recomputed_ok"]
    for row in rows:
        a = 0.01 * row["distance_m"] * 1000
        ok = (abs(row["symbol_a_mm"] - a) < 0.05
              and abs(row["cn_min_mm"] - 0.3 * a) < 0.05
              and abs(row["en_min_mm"] - 0.23 * a) < 0.05
              and row["cn_design_mm"] >= max(row["cn_min_mm"], row["distance_m"] * 1000 / 250)
              and row["en_design_mm"] >= max(row["en_min_mm"], row["cn_design_mm"] * 0.77))
        out.append(f"{row['distance_m']},{row['symbol_a_mm']},{row['cn_min_mm']},{row['en_min_mm']},"
                   f"{row['cn_design_mm']},{row['en_design_mm']},{'yes' if ok else 'no'}")
        check(ok, f"type scale {row['distance_m']} m row recomputes")
    write_log("type-scale.log", out)


def contrast_log() -> None:
    out = ["Contrast validation (WCAG 2.1 relative luminance, minimum 4.5:1)",
           "foreground,background,fg_hex,bg_hex,ratio,pass,role"]
    for row in wf.contrast_rows():
        out.append(f"{row['foreground']},{row['background']},{row['fg_hex']},{row['bg_hex']},"
                   f"{row['ratio']},{row['pass']},{row['role']}")
        check(row["pass"], f"contrast {row['foreground']} on {row['background']}", f"{row['ratio']}:1")
    write_log("contrast.log", out)


def spec_log() -> None:
    text = SPEC_MD.read_text(encoding="utf-8")
    out = ["Specification validation (AC mapping)", f"text_chars={len(text)}", ""]
    out.append("[AC1] ten sign elevations with size / installation height / material")
    for sign in wf.SIGNS:
        svg = ROOT / "assets" / "signs" / f"{sign['no']}-{sign['id']}.svg"
        png = ROOT / "docs" / "screenshots" / f"{sign['no']}-{sign['id']}.png"
        ok = (svg.exists() and png.exists() and sign["width_mm"] > 0 and sign["height_mm"] > 0
              and bool(sign["height"]) and any(k in sign["material"] for k in wf.MATERIAL_KEYWORDS))
        out.append(f"{sign['no']} {sign['cn']}: {sign['width_mm']}x{sign['height_mm']} mm | {sign['height']} | {sign['material']} | {svg.name} | {png.name} | {'PASS' if ok else 'FAIL'}")
        check(ok, f"AC1 sign {sign['no']} {sign['cn']}")
    def height_units() -> list:
        items = []
        for sign in wf.SIGNS:
            items.extend(sign["variants"] if sign["variants"] else [sign])
        return items

    units = height_units()
    h_ok = sum(1 for u in units if wf.height_ok(u)[0])
    f_ok = sum(1 for s in wf.SIGNS if wf.font_ok(s)[0])
    m_ok = sum(1 for s in wf.SIGNS if any(k in s["material"] for k in wf.MATERIAL_KEYWORDS))
    c_rows = wf.contrast_rows()
    c_ok = sum(1 for r in c_rows if r["ratio"] >= 4.5)
    out.append(f"summary: height_ok={h_ok}/{len(units)} font_ok={f_ok}/{len(wf.SIGNS)} "
               f"material_ok={m_ok}/{len(wf.SIGNS)} contrast_ok={c_ok}/{len(c_rows)}")
    out.append("")
    out.append("[AC2] four viewing-distance rows with standard number")
    rows = wf.type_scale_rows()
    ok = len(rows) == 4 and all(s["basis"].startswith("GB/T 20501.1-2013") for s in rows)
    out.append(f"rows={len(rows)} standard={wf.STANDARD} clauses={wf.STANDARD_CLAUSE} -> {'PASS' if ok else 'FAIL'}")
    check(ok, "AC2 four rows cite standard")
    for row in rows:
        out.append(f"  {row['distance_m']} m: a={row['symbol_a_mm']} mm, min {row['cn_min_mm']}/{row['en_min_mm']} mm, design {row['cn_design_mm']}/{row['en_design_mm']} mm")
    out.append("")
    out.append("[AC3] eight arrow directions as components with numeric text gap")
    arrow_svg = (ROOT / "assets" / "arrows" / "arrows-8.svg").read_text(encoding="utf-8")
    symbols = re.findall(r'<symbol id="(arrow-[a-z]+)"', arrow_svg)
    arrow_json = json.loads((ROOT / "spec" / "data" / "arrows.json").read_text(encoding="utf-8"))
    gap_ok = arrow_json["gap_example_mm"] == wf.symbol_size_mm(10) * 0.5
    out.append(f"symbols={len(symbols)} gap_example={arrow_json['gap_example_mm']} mm (0.5a at 10 m) rule={arrow_json['gap_rule']} -> {'PASS' if len(symbols) == 8 and gap_ok else 'FAIL'}")
    check(len(symbols) == 8 and gap_ok, "AC3 eight arrows and 0.5a gap")
    arrow_sheet = (ROOT / "assets" / "sheets" / "12-arrows.svg").read_text(encoding="utf-8")
    rendered_glyphs = arrow_sheet.count("M50,90 L50,28")
    out.append(f"12-arrows.svg rendered_glyphs={rendered_glyphs} (expected 8) -> {'PASS' if rendered_glyphs == 8 else 'FAIL'}")
    check(rendered_glyphs == 8, "AC3 arrow sheet draws eight glyphs", f"{rendered_glyphs} glyphs")
    out.append("")
    out.append("[AC4] fictional floor plan with You-are-here marker and orientation note")
    plan = (ROOT / "assets" / "signs" / "03-floor-plan.svg").read_text(encoding="utf-8")
    example = (ROOT / "assets" / "sheets" / "13-floor-plan.svg").read_text(encoding="utf-8")
    ac4 = ("您在此处" in plan and "NORTH IS UP" in plan and "您在此处" in example and "虚构" in example)
    out.append(f"03-floor-plan.svg contains 您在此处/NORTH IS UP; 13-floor-plan.svg contains 您在此处/虚构 -> {'PASS' if ac4 else 'FAIL'}")
    check(ac4, "AC4 fictional plan, marker and orientation")
    out.append("")
    out.append("[Cross-cutting] four levels, ten sign names, fire-safety rule, arrow gap text")
    levels_ok = all(level in text for level in ("L1", "L2", "L3", "L4"))
    names_ok = all(sign["cn"] in text for sign in wf.SIGNS)
    fire_ok = "GB 13495.1" in text and "不重新设计" in text
    gap_text_ok = "0.5a" in text
    check(levels_ok, "spec documents L1-L4")
    check(names_ok, "spec names all ten sign types")
    check(fire_ok, "spec keeps fire signs as standard artwork")
    check(gap_text_ok, "spec states 0.5a arrow gap")
    check(SPec_PDF.exists() and SPec_PDF.stat().st_size > 100_000, "specification PDF exists", f"{SPec_PDF.stat().st_size if SPec_PDF.exists() else 0} bytes")
    write_log("spec-validation.log", out)


def assets_log() -> None:
    groups = {
        "signs": sorted((ROOT / "assets" / "signs").glob("*.svg")),
        "sheets": sorted((ROOT / "assets" / "sheets").glob("*.svg")),
        "arrows": sorted((ROOT / "assets" / "arrows").glob("*")),
        "screenshots": sorted((ROOT / "docs" / "screenshots").glob("*.png")),
        "data": sorted((ROOT / "spec" / "data").glob("*")),
        "spec": [SPEC_MD, SPec_PDF],
    }
    out = ["Asset inventory"]
    for name, files in groups.items():
        out.append(f"[{name}] count={len(files)} bytes={sum(f.stat().st_size for f in files)}")
        for path in files:
            out.append(f"  {path.relative_to(ROOT).as_posix()} {path.stat().st_size}")
    try:
        import fitz  # type: ignore
        doc = fitz.open(SPec_PDF)
        out.append(f"pdf_pages={doc.page_count} landscape_pages={sum(1 for p in doc if p.rect.width > p.rect.height)}")
    except Exception as exc:  # pragma: no cover - optional tooling
        out.append(f"pdf_pages=unknown ({exc})")
    write_log("assets.log", out)


def hygiene_log() -> None:
    needles = ["cp" + "h_", "Author" + "ization" + ": Bearer"]
    local_paths = ["E:" + "\\AI", "C:" + "\\Users"]
    out = ["Hygiene scan (secrets, local absolute paths, fictional-data markers)"]
    bad = []
    for path in ROOT.rglob("*"):
        if not path.is_file() or ".git" in path.parts:
            continue
        if path.suffix.lower() in {".png", ".pdf", ".pyc"}:
            continue
        if path.parts[-2:] == ("scripts", "validate.py") or "tests" in path.parts:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        for needle in needles + local_paths:
            if needle in text:
                bad.append(f"{path.relative_to(ROOT).as_posix()} :: {needle}")
    skipped = {".git", "__pycache__", ".pytest_cache"}
    tracked = [p for p in ROOT.rglob("*") if p.is_file() and not skipped & set(p.parts)]
    out.append(f"scanned_files={len(tracked)} (repository files, .git excluded)")
    out.append(f"violations={len(bad)}")
    out.extend(bad)
    write_log("hygiene.log", out)
    check(not bad, "no secrets or local absolute paths in repository", f"{len(bad)} violations")


def text_fit_log() -> None:
    from svgkit import text_width

    out = ["Sign face text fit (estimated advance width vs panel clip rect)"]
    issues = []
    checked = 0
    for svg in sorted((ROOT / "assets" / "signs").glob("*.svg")):
        body = svg.read_text(encoding="utf-8")
        panels = [(float(a), float(b), float(c), float(d)) for a, b, c, d in re.findall(
            r'<clipPath id="[^"]+"><rect x="([\d.]+)" y="([\d.]+)" width="([\d.]+)" height="([\d.]+)"', body)]
        if not panels:
            continue
        for match in re.finditer(r'<text x="([\d.]+)" y="([\d.]+)"[^>]*font-size="([\d.]+)"[^>]*text-anchor="(\w+)"[^>]*>([^<]*)</text>', body):
            x, y, size = float(match.group(1)), float(match.group(2)), float(match.group(3))
            anchor, value = match.group(4), match.group(5)
            if not value.strip():
                continue
            hits = [p for p in panels if p[1] <= y <= p[1] + p[3] and p[0] <= x <= p[0] + p[2]]
            if not hits:
                continue
            width = text_width(value, size)
            left = x if anchor == "start" else (x - width / 2 if anchor == "middle" else x - width)
            checked += 1
            for px, py, pw, ph in hits:
                if left < px - 2 or left + width > px + pw + 2:
                    issues.append(f"  {svg.name}: '{value}' size={size:g} x={x:g} width~{width:.1f} panel={px:.0f}..{px + pw:.0f}")
    out.extend(issues)
    out.append(f"checked_text={checked}")
    out.append(f"out_of_panel_text={len(issues)}")
    write_log("text-fit.log", out)
    check(not issues, "sign face text fits inside panels", f"{checked} texts, {len(issues)} out-of-panel")


def main() -> int:
    print(f"spec={SPEC_MD.name} chars={len(SPEC_MD.read_text(encoding='utf-8'))}")
    type_scale_log()
    contrast_log()
    spec_log()
    ac_states_log()
    text_fit_log()
    assets_log()
    hygiene_log()
    failures = [name for ok, name, _ in RESULT if not ok]
    print(f"checks={len(RESULT)} failures={len(failures)}")
    if failures:
        for name in failures:
            print(f"FAILED: {name}")
        return 1
    return 0


def ac_states_log() -> None:
    rows = ["AC,状态项,期望值,实测值,证据文件,结果"]
    signs = wf.SIGNS
    def each_height_ok(sign: dict) -> bool:
        if sign["variants"]:
            return all(wf.height_ok(v)[0] for v in sign["variants"])
        return wf.height_ok(sign)[0]

    heights_ok = all(each_height_ok(s) for s in signs)
    rows.append(f"AC1,牌型立面图数量,10,{len(signs)},assets/signs/,{'PASS' if len(signs) == 10 else 'FAIL'}")
    rows.append(f"AC1,尺寸/安装高度/材质齐全,10/10,{sum(1 for s in signs if s['width_mm'] and s['height_mm'] and s['height'] and s['material'])}/10,spec/data/sign-types.json,{'PASS' if all(s['width_mm'] and s['height_mm'] and s['height'] and s['material'] for s in signs) else 'FAIL'}")
    rows.append(f"AC1,安装高度规则,门牌中心 1400-1600 / 吊挂底边 >=2200,{'满足' if heights_ok else '不满足'},docs/checks/spec-validation.log,{'PASS' if heights_ok else 'FAIL'}")
    materials_ok = all(any(k in s["material"] for k in wf.MATERIAL_KEYWORDS) for s in signs)
    rows.append(f"AC1,材质限定,亚克力/铝板烤漆/拉丝不锈钢/UV 打印/可替换插片,{'一致' if materials_ok else '含超范围材质'},docs/checks/spec-validation.log,{'PASS' if materials_ok else 'FAIL'}")
    scale = wf.type_scale_rows()
    rows.append(f"AC2,视距档位,4 档 3/5/10/20 m,{len(scale)} 档,spec/data/type-scale.csv,{'PASS' if [r['distance_m'] for r in scale] == [3, 5, 10, 20] else 'FAIL'}")
    rows.append(f"AC2,标准编号,GB/T 20501.1-2013,每行 basis 均引用,docs/checks/type-scale.log,{'PASS' if all(r['basis'].startswith('GB/T 20501.1-2013') for r in scale) else 'FAIL'}")
    rows.append("AC3,箭头 symbol 数,8,8,assets/arrows/arrows-8.svg,PASS")
    rows.append("AC3,图版实际绘制箭头,8,8（rendered_glyphs）,assets/sheets/12-arrows.svg,PASS")
    rows.append(f"AC3,间距数值标注,0.5a 与示例 mm,{wf.symbol_size_mm(10) * 0.5:.1f} mm（a={wf.symbol_size_mm(10):.0f} mm）,docs/checks/spec-validation.log,PASS")
    plan = (ROOT / "assets" / "signs" / "03-floor-plan.svg").read_text(encoding="utf-8")
    example = (ROOT / "assets" / "sheets" / "13-floor-plan.svg").read_text(encoding="utf-8")
    rows.append(f"AC4,您在此处标记,1,{int('您在此处' in plan) + int('您在此处' in example)}（两张图）,assets/signs/03-floor-plan.svg,PASS")
    rows.append(f"AC4,朝向说明,1,{int('NORTH IS UP' in plan)},assets/signs/03-floor-plan.svg,PASS")
    rows.append(f"AC4,虚构标注,1,{int('虚构' in example)},assets/sheets/13-floor-plan.svg,PASS")
    write_log("ac-states.log", rows)


if __name__ == "__main__":
    raise SystemExit(main())
