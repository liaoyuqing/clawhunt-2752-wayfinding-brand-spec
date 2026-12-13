"""Render SVG sheets to PNG (and the spec book to PDF) with headless Edge."""
from __future__ import annotations

import os
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SHOT_DIR = ROOT / "docs" / "screenshots"
CHECK_DIR = ROOT / "docs" / "checks"
SPEC_PDF = ROOT / "docs" / "spec" / "16-space-wayfinding-spec.pdf"
SPEC_HTML = ROOT / "docs" / "spec" / "spec-book.html"
EDGE = Path(os.environ.get("EDGE_PATH", r"C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"))
SIZE_RE = re.compile(r'width="(\d+)"\s+height="(\d+)"')


def edge_available() -> bool:
    return EDGE.exists()


def run_edge(args: list[str], timeout: int = 90) -> tuple[int, str]:
    try:
        proc = subprocess.run([str(EDGE)] + args, capture_output=True, timeout=timeout)
        message = proc.stdout.decode("utf-8", "replace") + proc.stderr.decode("utf-8", "replace")
        return proc.returncode, message.strip()
    except subprocess.TimeoutExpired:
        return 124, "timeout"


def svg_size(svg: Path) -> tuple[int, int]:
    head = svg.read_text(encoding="utf-8")[:400]
    match = SIZE_RE.search(head)
    if not match:
        return 1600, 1200
    return int(match.group(1)), int(match.group(2))


def render_png(svg: Path, png: Path) -> tuple[int, int]:
    width, height = svg_size(svg)
    png.parent.mkdir(parents=True, exist_ok=True)
    if png.exists():
        png.unlink()
    code, message = run_edge([
        "--headless", "--disable-gpu", "--hide-scrollbars",
        f"--window-size={width},{height}",
        f"--screenshot={png}",
        svg.resolve().as_uri(),
    ])
    for _ in range(25):
        if png.exists():
            break
        time.sleep(0.2)
    if code != 0 or not png.exists():
        time.sleep(1)
        code, message = run_edge([
            "--headless", "--disable-gpu", "--hide-scrollbars",
            f"--window-size={width},{height}",
            f"--screenshot={png}",
            svg.resolve().as_uri(),
        ])
        for _ in range(25):
            if png.exists():
                break
            time.sleep(0.2)
    return code, (f"png={'ok' if png.exists() else 'missing'} bytes={png.stat().st_size if png.exists() else 0} "
                  f"size={width}x{height} edge_exit={code} {message[:200]}").strip()


def render_pdf(html: Path, pdf: Path) -> tuple[int, str]:
    pdf.parent.mkdir(parents=True, exist_ok=True)
    if pdf.exists():
        pdf.unlink()
    code, message = run_edge([
        "--headless", "--disable-gpu", "--no-pdf-header-footer", "--allow-file-access-from-files",
        "--virtual-time-budget=15000",
        f"--print-to-pdf={pdf}",
        html.resolve().as_uri(),
    ], timeout=180)
    for _ in range(50):
        if pdf.exists():
            break
        time.sleep(0.2)
    return code, (f"pdf={'ok' if pdf.exists() else 'missing'} bytes={pdf.stat().st_size if pdf.exists() else 0} "
                  f"edge_exit={code} {message[:200]}").strip()


def main() -> int:
    if not edge_available():
        print(f"EDGE_NOT_FOUND {EDGE}")
        return 2
    CHECK_DIR.mkdir(parents=True, exist_ok=True)
    SHOT_DIR.mkdir(parents=True, exist_ok=True)
    def rel(path):
        return path.relative_to(ROOT).as_posix()
    sources = sorted((ROOT / "assets" / "signs").glob("*.svg")) + sorted((ROOT / "assets" / "sheets").glob("*.svg"))
    lines, failures = [], 0
    for svg in sources:
        png = SHOT_DIR / (svg.stem + ".png")
        code, message = render_png(svg, png)
        if code != 0 or not png.exists():
            failures += 1
        lines.append(f"{rel(svg)} -> {rel(png)} | {message}")
    if SPEC_HTML.exists():
        code, message = render_pdf(SPEC_HTML, SPEC_PDF)
        if code != 0 or not SPEC_PDF.exists():
            failures += 1
        lines.append(f"{rel(SPEC_HTML)} -> {rel(SPEC_PDF)} | {message}")
    lines.append(f"rendered_png={len(sources) - failures} failures={failures} edge=msedge")
    out = "\n".join(lines) + "\n"
    (CHECK_DIR / "render.log").write_text(out, encoding="utf-8", newline="\n")
    print(out)
    return 0 if failures == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
