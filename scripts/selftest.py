#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Offline deterministic self-check for the wayfinding spec repository.

Runs with the Python standard library only: no network, no Edge, no system
fonts. It copies the repository to a temporary directory, re-runs the
generators there, and byte-compares the results against the committed
artifacts before validating the committed PDF and PNG structure.

Usage: python scripts/selftest.py
"""
from __future__ import annotations

import re
import shutil
import struct
import subprocess
import sys
import tempfile
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PDF = ROOT / 'docs' / 'spec' / '16-space-wayfinding-spec.pdf'
SHOTS = ROOT / 'docs' / 'screenshots'
HTML = ROOT / 'docs' / 'spec' / 'spec-book.html'

PNG_EXPECT = {
    '00-hierarchy': (1600, 1200),
    '01-entrance-main': (1600, 1200),
    '02-floor-directory': (1600, 1200),
    '03-floor-plan': (1600, 1200),
    '04-directional': (1600, 1520),
    '05-zone': (1600, 1200),
    '06-door': (1600, 1200),
    '07-meeting': (1600, 1200),
    '08-workstation': (1600, 1200),
    '09-facility': (1600, 1200),
    '10-rules': (1600, 1200),
    '11-viewing-distance': (1600, 1200),
    '12-arrows': (1600, 1200),
    '13-floor-plan': (1600, 1200),
    '14-palette': (1600, 1200),
}

checks = 0
failures: list[str] = []


def check(ok: bool, label: str) -> bool:
    global checks
    checks += 1
    if not ok:
        failures.append(label)
    return ok


def run(args: list[str], cwd: Path) -> tuple[int, str]:
    proc = subprocess.run(
        [sys.executable, *args],
        cwd=str(cwd),
        capture_output=True,
        text=True,
        encoding='utf-8',
        errors='replace',
    )
    return proc.returncode, (proc.stdout or '') + (proc.stderr or '')


def png_size(path: Path) -> tuple[int, int] | None:
    data = path.read_bytes()[:24]
    if len(data) < 24 or data[:8] != b'\x89PNG\r\n\x1a\n' or data[12:16] != b'IHDR':
        return None
    return struct.unpack('>II', data[16:24])


def pdf_pages(data: bytes) -> int:
    pages = len(re.findall(rb'/Type /Page\b', data))
    counts = [int(n) for n in re.findall(rb'/Count (\d+)', data)]
    if counts and max(counts) != pages:
        return -1
    return pages


def main() -> int:
    if not check(PDF.is_file(), 'committed PDF exists'):
        print('selftest: FAIL committed PDF exists')
        return 1
    pdf = PDF.read_bytes()
    check(pdf.startswith(b'%PDF-'), 'PDF header %PDF-')
    check(len(pdf) > 1_200_000, 'PDF size > 1200000 bytes')
    check(pdf_pages(pdf) == 24, 'PDF page count = 24')

    for stem, (w, h) in PNG_EXPECT.items():
        path = SHOTS / f'{stem}.png'
        size = png_size(path) if path.is_file() else None
        check(size == (w, h), f'PNG {stem} {w}x{h}')

    with tempfile.TemporaryDirectory(prefix='wayfinding-selftest-') as tmp:
        work = Path(tmp) / 'repo'
        shutil.copytree(
            ROOT,
            work,
            ignore=shutil.ignore_patterns('.git', '__pycache__', '.pytest_cache'),
        )
        code, out = run(['scripts/build.py'], work)
        check(code == 0, 'build.py exit 0')
        if code != 0:
            print(out.strip()[-800:])
        code, out = run(['scripts/md2html.py'], work)
        check(code == 0, 'md2html.py exit 0')
        if code != 0:
            print(out.strip()[-800:])

        generated = sorted(
            p for p in (work / 'assets').rglob('*.svg')
        ) + sorted((work / 'spec' / 'data').glob('*')) + [work / 'docs' / 'spec' / 'spec-book.html']
        for path in generated:
            if not path.is_file():
                continue
            rel = path.relative_to(work)
            original = ROOT / rel
            same = original.is_file() and original.read_bytes() == path.read_bytes()
            check(same, f'generated deterministic {rel.as_posix()}')
        check(len(generated) == 23, 'generated file count = 23')

        code, out = run(['scripts/validate.py'], work)
        check(code == 0, 'validate.py exit 0')
        last = [line for line in out.splitlines() if line.startswith('checks=')]
        check(bool(last) and last[-1].endswith('failures=0'), 'validate.py failures=0')

        code, out = run(['-m', 'unittest', 'discover', '-s', 'tests', '-v'], work)
        check(code == 0, 'unittest exit 0')
        check('OK' in out, 'unittest result OK')

    if failures:
        for label in failures:
            print(f'selftest: FAIL {label}')
        return 1
    print(f'selftest: OK checks={checks}')
    return 0


if __name__ == '__main__':
    sys.exit(main())