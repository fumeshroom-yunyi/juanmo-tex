#!/usr/bin/env python3
"""Build a LaTeX project and print a compact, actionable report.

Examples:
    python texbuild.py main.tex
    python texbuild.py paper/ --engine xelatex --outdir build
    python texbuild.py main.tex --shell-escape --clean
    python texbuild.py main.tex --json

The script picks a sensible engine (XeLaTeX for CJK/fontspec documents),
drives latexmk when available, and turns the .log into a short list of
errors instead of dumping thousands of log lines.
"""
from __future__ import annotations

import sys

# Keep the skill directory clean: texbuild imports logscan, and we do not want
# a __pycache__ folder appearing next to the scripts.
sys.dont_write_bytecode = True

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from logscan import ERROR, WARNING, parse, read_text  # noqa: E402

AUX_SUFFIXES = (
    ".aux", ".bbl", ".bcf", ".blg", ".brf", ".fdb_latexmk", ".fls", ".log",
    ".out", ".run.xml", ".synctex.gz", ".synctex", ".toc", ".lof", ".lot",
    ".nav", ".snm", ".vrb", ".xdv", ".idx", ".ilg", ".ind", ".dlg", ".glo",
    ".gls", ".glg", ".ist", ".acn", ".acr", ".alg", ".loa", ".lol", ".upa",
    ".upb", ".bcf", ".spl", ".thm", ".sls", ".maf", ".mtc", ".ptc",
)
ENGINE_FLAG = {"pdflatex": "-pdf", "xelatex": "-xelatex", "lualatex": "-lualatex"}
MAIN_CANDIDATES = ("main.tex", "paper.tex", "thesis.tex", "root.tex", "article.tex", "report.tex")
MAGIC = re.compile(r"%\s*!TEX\s+(?:program|TS-program)\s*=\s*([A-Za-z]+)")
XETEX_HINT = re.compile(r"\\(?:usepackage|documentclass)(?:\[[^\]]*\])?\{[^}]*(?:ctex|xeCJK|fontspec|unicode-math|polyglossia)")
LUATEX_HINT = re.compile(r"\\(?:usepackage|RequirePackage)\{[^}]*(?:luacode|luatexja)|\\directlua|\\usepackage\[[^\]]*\]\{fontspec\}")


def pick_main(directory: Path) -> Path:
    for name in MAIN_CANDIDATES:
        p = directory / name
        if p.is_file() and "\\documentclass" in read_text(p):
            return p.resolve()

    candidates = []
    for p in sorted(directory.glob("*.tex")):
        try:
            if re.search(r"^\s*\\documentclass", read_text(p), re.MULTILINE):
                candidates.append(p)
        except OSError:
            continue
    if len(candidates) == 1:
        return candidates[0].resolve()
    if not candidates:
        raise FileNotFoundError(f"no .tex file with \\documentclass in {directory}; pass the main file explicitly")
    names = ", ".join(p.name for p in candidates)
    raise RuntimeError(f"ambiguous main file in {directory} ({names}); pass one explicitly")


def find_main(target: str | None) -> Path:
    if target:
        path = Path(target)
        if path.is_dir():
            return pick_main(path.resolve())
        if path.suffix.lower() != ".tex":
            path = path.with_suffix(".tex")
        if not path.is_file():
            raise FileNotFoundError(f"main file not found: {path}")
        return path.resolve()
    return pick_main(Path.cwd())


def detect_engine(main: Path) -> tuple[str | None, str]:
    """Return (engine, reason). engine=None means: let latexmk's rc decide."""
    text = read_text(main)
    magic = MAGIC.search(text)
    if magic and magic.group(1).lower() in ENGINE_FLAG:
        return magic.group(1).lower(), "magic comment"
    if LUATEX_HINT.search(text):
        return "lualatex", "LuaTeX-specific packages"
    if XETEX_HINT.search(text):
        return "xelatex", "CJK/fontspec packages"
    if (main.parent / ".latexmkrc").is_file() or (main.parent / "latexmkrc").is_file():
        return None, "latexmkrc"
    return "pdflatex", "no fontspec/CJK packages"


def clean_aux(main: Path, outdir: Path) -> list[Path]:
    removed = []
    for directory in {main.parent, outdir}:
        if not directory.is_dir():
            continue
        for ext in AUX_SUFFIXES:
            p = directory / (main.stem + ext)
            if p.is_file():
                try:
                    p.unlink()
                    removed.append(p)
                except OSError:
                    pass
    return removed


def run(cmd: list[str], cwd: Path, timeout: int) -> tuple[int, str, bool]:
    exe = cmd[0]
    resolved = shutil.which(exe)
    if resolved:
        cmd = [resolved, *cmd[1:]]
        if resolved.lower().endswith((".bat", ".cmd")):
            cmd = [os.environ.get("COMSPEC", "cmd.exe"), "/c", *cmd]
    env = os.environ.copy()
    env.update({"max_print_line": "1000", "error_line": "254", "half_error_line": "238"})
    try:
        proc = subprocess.run(
            cmd, cwd=str(cwd), env=env, timeout=timeout,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        )
        output = proc.stdout.decode("utf-8", "replace")
        if "\ufffd" in output:
            output = proc.stdout.decode("gb18030", "replace")
        return proc.returncode, output, False
    except subprocess.TimeoutExpired as exc:
        out = (exc.stdout or b"").decode("utf-8", "replace")
        return 124, out, True


def run_latexmk(main: Path, engine: str | None, outdir: Path, args: argparse.Namespace) -> tuple[int, str, bool]:
    cmd = ["latexmk", "-interaction=nonstopmode", "-file-line-error",
           "-synctex=1", f"-outdir={outdir}"]
    if not args.keep_going:
        cmd.append("-halt-on-error")
    if engine:
        cmd.append(ENGINE_FLAG[engine])
    if args.shell_escape:
        cmd.append("-shell-escape")
    cmd.append(main.name)
    return run(cmd, main.parent, args.timeout)


def run_manual(main: Path, engine: str, outdir: Path, args: argparse.Namespace) -> tuple[int, str, bool]:
    """Fallback when latexmk is unavailable: engine + bib tool + rerun passes."""
    exe = engine
    cmd = [exe, "-interaction=nonstopmode", "-file-line-error", "-synctex=1",
           f"-output-directory={outdir}"]
    if not args.keep_going:
        cmd.append("-halt-on-error")
    if args.shell_escape:
        cmd.append("-shell-escape")
    cmd.append(main.name)

    chunks: list[str] = []
    code = 0
    for pass_no in range(4):
        code, out, timed_out = run(cmd, main.parent, args.timeout)
        chunks.append(out)
        if timed_out or code != 0:
            break
        log_path = outdir / f"{main.stem}.log"
        log = read_text(log_path) if log_path.is_file() else ""
        if pass_no == 0:
            if re.search(r"\\bibliography\{", read_text(main)) and shutil.which("bibtex"):
                bcode, bout, _ = run(["bibtex", main.stem], outdir, args.timeout)
                chunks.append(bout)
                if bcode != 0:
                    code = bcode
                    break
            elif re.search(r"(?:biblatex|\\addbibresource)", read_text(main)) and shutil.which("biber"):
                bcode, bout, _ = run(["biber", main.stem], outdir, args.timeout)
                chunks.append(bout)
                if bcode != 0:
                    code = bcode
                    break
        if not re.search(r"Rerun to get|Please \(re\)run|undefined references", log, re.I):
            break
    return code, "\n".join(chunks), False


def pages_in(log_path: Path) -> int | None:
    if not log_path.is_file():
        return None
    m = re.search(r"Output written on .*?\((\d+) pages?", read_text(log_path))
    return int(m.group(1)) if m else None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("main", nargs="?", help="main .tex file or its directory")
    parser.add_argument("--engine", choices=("auto", *ENGINE_FLAG), default="auto")
    parser.add_argument("--outdir", default=".", help="output directory, relative to the main file (default: .)")
    parser.add_argument("--shell-escape", action="store_true", help="needed by minted/some external tools")
    parser.add_argument("--keep-going", action="store_true", help="do not halt at the first error")
    parser.add_argument("--clean", action="store_true", help="remove aux files before building")
    parser.add_argument("--clean-only", action="store_true", help="remove aux files and exit")
    parser.add_argument("--timeout", type=int, default=240, help="seconds (default: 240)")
    parser.add_argument("--json", action="store_true", help="machine-readable report on stdout")
    parser.add_argument("--limit", type=int, default=20, help="max errors/warnings in the report")
    args = parser.parse_args(argv)

    try:
        main_file = find_main(args.main)
    except (FileNotFoundError, RuntimeError) as exc:
        print(f"texbuild: {exc}", file=sys.stderr)
        return 3

    outdir = (main_file.parent / args.outdir).resolve()
    outdir.mkdir(parents=True, exist_ok=True)

    removed = clean_aux(main_file, outdir) if (args.clean or args.clean_only) else []
    if args.clean_only:
        print(f"texbuild: removed {len(removed)} auxiliary file(s) for {main_file.name}")
        return 0

    if args.engine == "auto":
        engine, reason = detect_engine(main_file)
    else:
        engine, reason = args.engine, "explicit --engine"

    started = time.monotonic()
    if shutil.which("latexmk"):
        code, output, timed_out = run_latexmk(main_file, engine, outdir, args)
        driver = "latexmk"
    else:
        engine = engine or "pdflatex"
        code, output, timed_out = run_manual(main_file, engine, outdir, args)
        driver = "manual"
    elapsed = time.monotonic() - started

    log_path = outdir / f"{main_file.stem}.log"
    issues = parse(read_text(log_path)) if log_path.is_file() else []
    errors = [x for x in issues if x.severity == ERROR]
    warnings = [x for x in issues if x.severity == WARNING]
    pdf_path = outdir / f"{main_file.stem}.pdf"
    pdf_exists = pdf_path.is_file() and pdf_path.stat().st_size > 0
    ok = code == 0 and not errors and pdf_exists

    if args.json:
        report = {
            "ok": ok,
            "driver": driver,
            "engine": engine or "latexmkrc",
            "engine_reason": reason,
            "main": str(main_file),
            "log": str(log_path),
            "pdf": str(pdf_path) if pdf_exists else None,
            "pages": pages_in(log_path),
            "duration_s": round(elapsed, 2),
            "exit_code": code,
            "timed_out": timed_out,
            "counts": {"errors": len(errors), "warnings": len(warnings)},
            "errors": [x.__dict__ for x in errors[:args.limit]],
            "warnings": [x.__dict__ for x in warnings[:args.limit]],
        }
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 0 if ok else 1

    status = "OK" if ok else ("TIMEOUT" if timed_out else "FAILED")
    print(f"texbuild: {status}  {main_file.name}  [{engine or 'latexmkrc'} · {driver} · {elapsed:.1f}s]")
    if ok:
        pages = pages_in(log_path)
        print(f"  PDF: {pdf_path}" + (f"  ({pages} pages)" if pages else ""))
        if warnings:
            print(f"  Warnings: {len(warnings)}")
            for w in warnings[:args.limit]:
                where = f" {w.file}:{w.line}" if w.file and w.line else ""
                print(f"    - [{w.kind}]{where} {w.message}")
        return 0

    if errors:
        print(f"  Errors ({len(errors)}):")
        for n, e in enumerate(errors[:args.limit], 1):
            where = ""
            if e.file:
                where = f" {e.file}" + (f":{e.line}" if e.line else "")
            print(f"    {n}.{where} {e.message}")
            for ctx in e.context[:4]:
                print(f"       {ctx}")
    else:
        print("  No TeX error was parsed; inspect the tail of the build output:")
        for line in output.strip().splitlines()[-30:]:
            print(f"    {line}")
    if warnings:
        print(f"  Warnings: {len(warnings)} (first {min(len(warnings), 5)} shown by --json or logscan.py)")
    print(f"  Log: {log_path}")
    return 1


if __name__ == "__main__":
    sys.exit(main())
