#!/usr/bin/env python3
"""Render PDF pages to PNG so the result can be compared with the original.

Examples:
    python pdfpreview.py exam.pdf
    python pdfpreview.py exam.pdf --pages 1,3-5 --dpi 150
    python pdfpreview.py exam.pdf --outdir preview --width 1200 --json

Requires pdftoppm (ships with TeX Live and Poppler).
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path


def parse_pages(spec: str | None) -> list[tuple[int, int]]:
    if not spec:
        return []
    ranges: list[tuple[int, int]] = []
    for chunk in spec.split(","):
        chunk = chunk.strip()
        if not chunk:
            continue
        m = re.fullmatch(r"(\d+)\s*-\s*(\d+)", chunk)
        if m:
            first, last = int(m.group(1)), int(m.group(2))
            if first < 1 or last < first:
                raise ValueError(f"invalid page range: {chunk}")
            ranges.append((first, last))
        elif chunk.isdigit() and int(chunk) >= 1:
            ranges.append((int(chunk), int(chunk)))
        else:
            raise ValueError(f"invalid page selector: {chunk}")
    return ranges


def pdf_pages(pdf: Path) -> int | None:
    if not shutil.which("pdfinfo"):
        return None
    proc = subprocess.run(["pdfinfo", str(pdf)], capture_output=True)
    text = proc.stdout.decode("utf-8", "replace")
    m = re.search(r"^Pages:\s+(\d+)", text, re.MULTILINE)
    return int(m.group(1)) if m else None


def render(pdf: Path, outdir: Path, ranges: list[tuple[int, int]], dpi: int,
           width: int | None, timeout: int) -> list[Path]:
    outdir.mkdir(parents=True, exist_ok=True)
    pdftoppm = shutil.which("pdftoppm")
    if not pdftoppm:
        raise FileNotFoundError("pdftoppm not found; install Poppler or use TeX Live's binary")
    created: list[Path] = []
    for first, last in ranges:
        for page in range(first, last + 1):
            target = outdir / f"page-{page:03d}.png"
            cmd = [pdftoppm, "-png", "-singlefile", "-r", str(dpi),
                   "-f", str(page), "-l", str(page)]
            if width:
                cmd += ["-scale-to-x", str(width), "-scale-to-y", "-1"]
            cmd += [str(pdf), str(target.with_suffix(""))]
            proc = subprocess.run(cmd, capture_output=True, timeout=timeout)
            if proc.returncode != 0:
                msg = proc.stderr.decode("utf-8", "replace").strip() or f"pdftoppm exited {proc.returncode}"
                raise RuntimeError(msg)
            if not target.is_file():
                if page == 1:
                    raise RuntimeError("pdftoppm produced no output for page 1")
                break
            created.append(target)
    return created


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("pdf", help="PDF file to render")
    parser.add_argument("--outdir", help="output directory (default: <pdf>-preview)")
    parser.add_argument("--pages", help="page selector, e.g. 1,3-5 (default: all)")
    parser.add_argument("--dpi", type=int, default=110, help="resolution (default: 110)")
    parser.add_argument("--width", type=int, help="scale each page to this pixel width")
    parser.add_argument("--clean", action="store_true", help="delete existing page-*.png first")
    parser.add_argument("--timeout", type=int, default=120, help="seconds (default: 120)")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)

    pdf = Path(args.pdf).resolve()
    if not pdf.is_file():
        print(f"pdfpreview: PDF not found: {pdf}", file=sys.stderr)
        return 2

    try:
        ranges = parse_pages(args.pages)
    except ValueError as exc:
        print(f"pdfpreview: {exc}", file=sys.stderr)
        return 2

    total = pdf_pages(pdf)
    if not ranges:
        ranges = [(1, total)] if total else [(1, 9999)]

    outdir = Path(args.outdir).resolve() if args.outdir else pdf.with_name(f"{pdf.stem}-preview")
    if args.clean:
        for old in outdir.glob("page-*.png"):
            old.unlink()

    try:
        files = render(pdf, outdir, ranges, args.dpi, args.width, args.timeout)
    except (FileNotFoundError, RuntimeError, subprocess.TimeoutExpired) as exc:
        print(f"pdfpreview: {exc}", file=sys.stderr)
        return 1

    if args.json:
        print(json.dumps({
            "ok": True,
            "pdf": str(pdf),
            "pages": total,
            "outdir": str(outdir),
            "rendered": [str(p) for p in files],
        }, ensure_ascii=False, indent=2))
    else:
        print(f"pdfpreview: {len(files)} page(s) -> {outdir}")
        for path in files:
            print(f"  {path.name}  ({path.stat().st_size:,} bytes)")
        if total:
            print(f"  PDF has {total} page(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
