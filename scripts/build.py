"""Build every data file and SVG sheet for order 2752."""
from __future__ import annotations

import build_sheets
import build_svgs
import wayfinding


def main() -> dict:
    payload = wayfinding.write_data()
    signs = build_svgs.build_signs()
    sheets = build_sheets.build_reference_sheets()
    result = {
        "signs": signs,
        "sheets": sheets,
        "scale_rows": len(payload["scale"]),
        "contrast_pairs": len(payload["contrasts"]),
        "arrows": len(payload["arrows"]["directions"]),
    }
    print(f"built signs={signs} reference_sheets={sheets} "
          f"scale_rows={result['scale_rows']} contrast_pairs={result['contrast_pairs']} "
          f"arrows={result['arrows']}")
    return result


if __name__ == "__main__":
    main()
