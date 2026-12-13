"""Tests for the order 2752 wayfinding specification deliverables."""
from __future__ import annotations

import json
import struct
import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))

import wayfinding as wf  # noqa: E402
from svgkit import text_width  # noqa: E402

SIGN_DIR = ROOT / "assets" / "signs"
SHEET_DIR = ROOT / "assets" / "sheets"
ARROW_SVG = ROOT / "assets" / "arrows" / "arrows-8.svg"
SNAP_DIR = ROOT / "docs" / "screenshots"
SPEC_MD = ROOT / "spec" / "16-space-wayfinding-spec.md"
SPEC_PDF = ROOT / "docs" / "spec" / "16-space-wayfinding-spec.pdf"
DATA_DIR = ROOT / "spec" / "data"
SVG_NS = "{http://www.w3.org/2000/svg}"


def png_size(path: Path) -> tuple[int, int]:
    raw = path.read_bytes()
    if raw[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError(f"not a PNG: {path}")
    width, height = struct.unpack(">II", raw[16:24])
    return width, height


class SignFamilyTests(unittest.TestCase):
    def test_ten_sign_types(self):
        self.assertEqual(len(wf.SIGNS), 10)
        self.assertEqual([s["no"] for s in wf.SIGNS], [f"{i:02d}" for i in range(1, 11)])
        self.assertEqual(len({s["id"] for s in wf.SIGNS}), 10)

    def test_each_sign_has_size_height_material(self):
        for sign in wf.SIGNS:
            self.assertGreater(sign["width_mm"], 0, sign["id"])
            self.assertGreater(sign["height_mm"], 0, sign["id"])
            self.assertTrue(sign["height"].strip(), sign["id"])
            self.assertTrue(sign["mount"].strip(), sign["id"])
            self.assertTrue(any(k in sign["material"] for k in wf.MATERIAL_KEYWORDS), sign["id"])

    def test_font_sizes_meet_scale_table(self):
        for sign in wf.SIGNS:
            ok, message = wf.font_ok(sign)
            self.assertTrue(ok, message)

    def test_installation_heights_meet_rules(self):
        for sign in wf.SIGNS:
            if sign["variants"]:
                for variant in sign["variants"]:
                    ok, message = wf.height_ok(variant)
                    self.assertTrue(ok, message)
            else:
                ok, message = wf.height_ok(sign)
                self.assertTrue(ok, message)
        door = wf.SIGNS_BY_ID["door"]
        self.assertGreaterEqual(door["center_mm"], 1400)
        self.assertLessEqual(door["center_mm"], 1600)
        hang = wf.SIGNS_BY_ID["directional"]["variants"][0]
        self.assertGreaterEqual(hang["bottom_mm"], 2200)

    def test_materials_are_allowed(self):
        for sign in wf.SIGNS:
            self.assertTrue(any(k in sign["material"] for k in wf.MATERIAL_KEYWORDS), sign["id"])

    def test_every_sign_contrast_passes(self):
        for sign in wf.SIGNS:
            self.assertGreaterEqual(wf.sign_contrast(sign), wf.PAIR_MIN, sign["id"])

    def test_contrast_pairs_all_pass(self):
        rows = wf.contrast_rows()
        self.assertEqual(len(rows), 6)
        for row in rows:
            self.assertTrue(row["pass"], row)
            self.assertGreaterEqual(row["ratio"], 4.5)


class TypeScaleTests(unittest.TestCase):
    def test_four_viewing_distances(self):
        rows = wf.type_scale_rows()
        self.assertEqual([r["distance_m"] for r in rows], [3, 5, 10, 20])
        self.assertIn("GB/T 20501.1-2013", wf.STANDARD)

    def test_formula_matches_standard(self):
        for row in wf.type_scale_rows():
            a = 0.01 * row["distance_m"] * 1000
            self.assertAlmostEqual(row["symbol_a_mm"], a, places=1)
            self.assertAlmostEqual(row["cn_min_mm"], 0.3 * a, places=1)
            self.assertAlmostEqual(row["en_min_mm"], 0.23 * a, places=1)
            self.assertGreaterEqual(row["cn_design_mm"], max(row["cn_min_mm"], row["distance_m"] * 1000 / 250))
            self.assertGreaterEqual(row["en_design_mm"], max(row["en_min_mm"], row["cn_design_mm"] * 0.77))

    def test_design_values_match_drawing_data(self):
        rows = json.loads((DATA_DIR / "type-scale.json").read_text(encoding="utf-8"))
        self.assertEqual(len(rows["rows"]), 4)
        self.assertEqual([row["distance_m"] for row in rows["rows"]], [3, 5, 10, 20])
        for row in rows["rows"]:
            self.assertIn("GB/T 20501.1-2013", row["basis"])


class ArrowTests(unittest.TestCase):
    def test_eight_direction_symbols(self):
        tree = ET.parse(ARROW_SVG)
        symbols = [el for el in tree.iter() if el.tag == SVG_NS + "symbol"]
        self.assertEqual(len(symbols), 8)
        ids = {el.get("id") for el in symbols}
        expected = {"arrow-n", "arrow-ne", "arrow-e", "arrow-se",
                    "arrow-s", "arrow-sw", "arrow-w", "arrow-nw"}
        self.assertEqual(ids, expected)

    def test_gap_rule_is_half_symbol_size(self):
        data = json.loads((DATA_DIR / "arrows.json").read_text(encoding="utf-8"))
        self.assertEqual(len(data["directions"]), 8)
        self.assertEqual(data["gap_example_mm"], 50.0)
        self.assertIn("0.5a", data["gap_rule"])
        for direction in data["directions"]:
            self.assertEqual(direction["rotation"] % 45, 0)
        rotations = sorted(d["rotation"] for d in data["directions"])
        self.assertEqual(rotations, [0, 45, 90, 135, 180, 225, 270, 315])
        for distance in (3, 5, 10, 20):
            self.assertAlmostEqual(wf.symbol_size_mm(distance) * 0.5, wf.symbol_size_mm(distance) / 2)

    def test_arrow_sheet_renders_eight_glyphs(self):
        sheet = (SHEET_DIR / "12-arrows.svg").read_text(encoding="utf-8")
        self.assertEqual(sheet.count("M50,90 L50,28"), 8)
        self.assertIn("25 mm", sheet)
        self.assertIn("0.5a", sheet)


class DrawingTests(unittest.TestCase):
    def test_all_svgs_are_well_formed(self):
        files = sorted(SIGN_DIR.glob("*.svg")) + sorted(SHEET_DIR.glob("*.svg")) + [ARROW_SVG]
        self.assertEqual(len(files), 16)
        for svg in files:
            tree = ET.parse(svg)
            root = tree.getroot()
            self.assertEqual(root.tag, SVG_NS + "svg", svg.name)

    def test_ten_sign_elevations_and_five_reference_sheets(self):
        self.assertEqual(len(list(SIGN_DIR.glob("*.svg"))), 10)
        self.assertEqual(len(list(SHEET_DIR.glob("*.svg"))), 5)

    def test_floor_plan_is_fictional_with_you_are_here_and_north(self):
        plan = (ROOT / "assets" / "signs" / "03-floor-plan.svg").read_text(encoding="utf-8")
        self.assertIn("您在此处", plan)
        self.assertIn("NORTH IS UP", plan)
        self.assertIn("公共走廊", plan)
        example = (ROOT / "assets" / "sheets" / "13-floor-plan.svg").read_text(encoding="utf-8")
        self.assertIn("您在此处", example)
        self.assertIn("虚构", example)

    def test_sign_face_text_fits_inside_panels(self):
        import re

        offenders = []
        for svg in sorted(SIGN_DIR.glob("*.svg")):
            body = svg.read_text(encoding="utf-8")
            panels = [(float(a), float(b), float(c), float(d)) for a, b, c, d in re.findall(
                r'<clipPath id="[^"]+"><rect x="([\d.]+)" y="([\d.]+)" width="([\d.]+)" height="([\d.]+)"', body)]
            for match in re.finditer(
                    r'<text x="([\d.]+)" y="([\d.]+)"[^>]*font-size="([\d.]+)"[^>]*text-anchor="(\w+)"[^>]*>([^<]*)</text>', body):
                x, y, size = float(match.group(1)), float(match.group(2)), float(match.group(3))
                anchor, value = match.group(4), match.group(5)
                hits = [p for p in panels if p[1] <= y <= p[1] + p[3] and p[0] <= x <= p[0] + p[2]]
                if not hits or not value.strip():
                    continue
                width = text_width(value, size)
                left = x if anchor == "start" else (x - width / 2 if anchor == "middle" else x - width)
                for px, _py, pw, _ph in hits:
                    if left < px - 2 or left + width > px + pw + 2:
                        offenders.append(f"{svg.name}: {value} ({size:g} px)")
        self.assertEqual(offenders, [])

    def test_screenshots_and_dimensions(self):
        pngs = sorted(SNAP_DIR.glob("*.png"))
        self.assertEqual(len(pngs), 15)
        for png in pngs:
            self.assertGreater(png.stat().st_size, 20_000, png.name)
            width, height = png_size(png)
            self.assertGreaterEqual(width, 1600, png.name)
            self.assertGreaterEqual(height, 1200, png.name)

    def test_spec_pdf_exists(self):
        self.assertTrue(SPEC_PDF.exists())
        raw = SPEC_PDF.read_bytes()
        self.assertEqual(raw[:5], b"%PDF-")
        self.assertGreater(len(raw), 100_000)


class SpecTextTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = SPEC_MD.read_text(encoding="utf-8")

    def test_standard_numbers_are_cited(self):
        for standard in ("GB/T 20501.1-2013", "GB/T 10001.1", "GB 13495.1"):
            self.assertIn(standard, self.text)

    def test_four_levels_and_ten_signs_are_documented(self):
        for level in ("L1", "L2", "L3", "L4"):
            self.assertIn(level, self.text)
        for sign in wf.SIGNS:
            self.assertIn(sign["cn"], self.text)

    def test_arrow_gap_and_floor_plan_rules_are_documented(self):
        self.assertIn("0.5a", self.text)
        self.assertIn("您在此处", self.text)
        self.assertIn("图面上方为北", self.text)

    def test_data_files_cover_all_signs(self):
        payload = json.loads((DATA_DIR / "sign-types.json").read_text(encoding="utf-8"))
        self.assertEqual(len(payload), 10)
        for item in payload:
            self.assertTrue(item["height_ok"], item["id"])
            self.assertTrue(item["font_ok"], item["id"])
            self.assertTrue(item["material_ok"], item["id"])
            self.assertTrue(item["contrast_ok"], item["id"])

    def test_repository_has_no_secret_material(self):
        needles = ["cp" + "h_", "Author" + "ization" + ": Bearer"]
        for path in ROOT.rglob("*"):
            if not path.is_file() or "tests" in path.parts or ".git" in path.parts:
                continue
            if path.suffix.lower() in {".png", ".pdf", ".pyc"}:
                continue
            raw = path.read_bytes()
            try:
                text = raw.decode("utf-8")
            except UnicodeDecodeError:
                continue
            for needle in needles:
                self.assertNotIn(needle, text, path.as_posix())


if __name__ == "__main__":
    unittest.main(verbosity=2)
