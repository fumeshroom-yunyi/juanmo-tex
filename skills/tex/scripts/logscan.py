#!/usr/bin/env python3
"""Extract actionable errors and warnings from a LaTeX .log file.

Usage:
    python logscan.py [main.tex|main.log] [--json] [--context 2] [--limit 30]

Exit status: 0 when no errors were found, 1 when errors were found,
2 when the log could not be read.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass, field, asdict
from pathlib import Path

ERROR_HINTS = re.compile(
    r"(Undefined control sequence|Missing (?:\\$|\{|number|control sequence|character|"
    r"\\begin|\\end|file|input|\\item)|Extra \}|Runaway argument|Emergency stop|"
    r"File `[^']*' not found|Package .* Error|Class .* Error|Illegal|Incomplete|"
    r"Bad (?:math|character|ness)|Misplaced|Too many|No room|I can't|"
    r"Use of .* doesn't match|Unicode character|Unable to|"
    r"LaTeX Error|What went wrong|undefined|not found)",
    re.IGNORECASE,
)
WARNING_START = re.compile(
    r"(?:LaTeX|Package \S+|Class \S+|Font|pdfTeX|LuaTeX|XeTeX) Warning:\s*(.*)$"
)
LOCATION = re.compile(r"^\(?(?P<file>[^\s()]+?\.(?:tex|sty|cls|bib|def)):(?P<line>\d+):\s*(?P<msg>.*)$")
LATEX_LINE = re.compile(r"^l\.(?P<line>\d+)\s?(?P<code>.*)$")
FILE_REF = re.compile(r"\((?P<file>(?:\./)?[^\s()]+?\.tex)")
OVERFULL = re.compile(r"^(?:Overfull|Underfull) \\[hv]box .*$")
MISSING_CHAR = re.compile(r"^Missing character: There is no .*$")

ERROR = "error"
WARNING = "warning"


@dataclass
class Issue:
    severity: str
    kind: str
    message: str
    file: str | None = None
    line: int | None = None
    context: list[str] = field(default_factory=list)


def read_text(path: Path) -> str:
    raw = path.read_bytes()
    for encoding in ("utf-8", "gb18030", "latin-1"):
        try:
            return raw.decode(encoding)
        except UnicodeDecodeError:
            continue
    return raw.decode("utf-8", "replace")


def clean_file(value: str | None) -> str | None:
    if not value:
        return None
    value = value.strip("\"'()[]").replace("\\", "/")
    return value[2:] if value.startswith("./") else value


def source_context(base: Path, file: str | None, line: int | None, radius: int = 2) -> list[str]:
    if not file or not line:
        return []
    name = Path(file).name
    candidate = None
    for root in (base, base.parent):
        direct = Path(file)
        if not direct.is_absolute():
            direct = root / file
        if direct.is_file():
            candidate = direct
            break
        matches = list(root.rglob(name))
        if len(matches) == 1:
            candidate = matches[0]
            break
    if candidate is None:
        return []
    try:
        lines = read_text(candidate).splitlines()
    except OSError:
        return []
    start = max(0, line - 1 - radius)
    end = min(len(lines), line + radius)
    return [f"{n + 1:>5} | {lines[n]}" for n in range(start, end)]


def parse(text: str, context_radius: int = 2) -> list[Issue]:
    lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    issues: list[Issue] = []
    current_file: str | None = None
    i = 0

    def add(issue: Issue) -> None:
        if issue.message:
            issue.message = re.sub(r"\s+", " ", issue.message).strip()
            issues.append(issue)

    while i < len(lines):
        line = lines[i].rstrip()

        ref = FILE_REF.search(line)
        if ref:
            current_file = clean_file(ref.group("file"))

        # Classic TeX error block:  ! message ... l.123 code
        if line.startswith("! "):
            message = line[2:].strip()
            block: list[str] = []
            j = i + 1
            err_line = None
            while j < len(lines) and j < i + 25:
                nxt = lines[j].rstrip()
                if nxt.startswith("! ") or (nxt == "" and err_line is not None):
                    break
                block.append(nxt.strip())
                m = LATEX_LINE.match(nxt)
                if m:
                    err_line = int(m.group("line"))
                    j += 1
                    if j < len(lines) and lines[j].strip():
                        block.append(lines[j].strip())
                    break
                j += 1
            add(Issue(ERROR, "tex", message, current_file, err_line,
                      [b for b in block if b][:8]))
            i = j + 1
            continue

        # -file-line-error form: ./main.tex:12: Undefined control sequence.
        loc = LOCATION.match(line)
        if loc and not loc.group("msg").startswith(("LaTeX Warning", "Package", "Class")):
            msg = loc.group("msg").strip()
            if ERROR_HINTS.search(msg) or not msg:
                file = clean_file(loc.group("file"))
                lineno = int(loc.group("line"))
                block = []
                j = i + 1
                while j < len(lines) and j < i + 8 and lines[j].strip():
                    block.append(lines[j].strip())
                    if LATEX_LINE.match(lines[j]):
                        break
                    j += 1
                add(Issue(ERROR, "tex", msg or "LaTeX error", file, lineno, block[:6]))
                i = j + 1
                continue

        # Warnings, potentially continued over following indented lines.
        wm = WARNING_START.search(line)
        if wm:
            message = wm.group(1).strip()
            j = i + 1
            while j < len(lines) and j < i + 12:
                nxt = lines[j].rstrip()
                if not nxt:
                    break
                if (nxt.startswith("(") or nxt.startswith("!") or
                        WARNING_START.search(nxt) or
                        nxt.startswith(("Overfull", "Underfull", "Missing character")) or
                        LOCATION.match(nxt)):
                    break
                message += " " + nxt.strip()
                j += 1
            lineno = None
            lm = re.search(r"on input line (\d+)", message)
            if lm:
                lineno = int(lm.group(1))
            add(Issue(WARNING, "latex", message, current_file, lineno))
            i = j + 1
            continue

        if OVERFULL.match(line):
            lineno = None
            lm = re.search(r"at lines? (\d+)", line)
            if lm:
                lineno = int(lm.group(1))
            add(Issue(WARNING, "box", line, current_file, lineno))
            i += 1
            continue

        if MISSING_CHAR.match(line):
            add(Issue(WARNING, "font", line, current_file))
            i += 1
            continue

        i += 1

    # De-duplicate while keeping first occurrence order.
    seen = set()
    unique = []
    for issue in issues:
        key = (issue.severity, issue.kind, issue.message, issue.file, issue.line)
        if key not in seen:
            seen.add(key)
            unique.append(issue)
    return unique


def resolve_log(path_arg: str | None) -> Path:
    if path_arg:
        p = Path(path_arg)
        if p.suffix.lower() == ".tex":
            p = p.with_suffix(".log")
        if not p.is_file():
            raise FileNotFoundError(p)
        return p
    logs = sorted(Path.cwd().glob("*.log"), key=lambda p: p.stat().st_mtime, reverse=True)
    if not logs:
        raise FileNotFoundError("no .log file found in the current directory")
    return logs[0]


def print_human(issues: list[Issue], log: Path, context_radius: int, limit: int) -> None:
    errors = [x for x in issues if x.severity == ERROR]
    warnings = [x for x in issues if x.severity == WARNING]

    def show(items: list[Issue], title: str) -> None:
        if not items:
            print(f"{title}: none")
            return
        print(f"{title} ({len(items)}):")
        for n, issue in enumerate(items[:limit], 1):
            where = ""
            if issue.file:
                where = f" {issue.file}"
                if issue.line:
                    where += f":{issue.line}"
            print(f"  {n}. [{issue.kind}]{where}: {issue.message}")
            for ctx in issue.context[:8]:
                print(f"       {ctx}")
            if context_radius and issue.file and issue.line:
                for src in source_context(log.parent, issue.file, issue.line, context_radius):
                    print(f"       src {src}")
        if len(items) > limit:
            print(f"  ... {len(items) - limit} more (raise --limit)")

    show(errors, "Errors")
    if warnings:
        print()
    show(warnings, "Warnings")
    print()
    print(f"Summary: {len(errors)} error(s), {len(warnings)} warning(s)  [{log}]")
    if not errors:
        pdf = log.with_suffix(".pdf")
        if pdf.is_file():
            print(f"PDF: {pdf} ({pdf.stat().st_size:,} bytes)")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", nargs="?", help=".tex or .log file (default: newest .log)")
    parser.add_argument("--json", action="store_true", help="machine-readable output")
    parser.add_argument("--context", type=int, default=0, metavar="N",
                        help="also print N source lines around each located issue")
    parser.add_argument("--limit", type=int, default=30, help="max issues per severity")
    args = parser.parse_args(argv)

    try:
        log = resolve_log(args.log)
    except FileNotFoundError as exc:
        print(f"logscan: {exc}", file=sys.stderr)
        return 2

    issues = parse(read_text(log), args.context)
    errors = [x for x in issues if x.severity == ERROR]
    warnings = [x for x in issues if x.severity == WARNING]

    if args.json:
        payload = {
            "ok": not errors,
            "log": str(log),
            "pdf": str(log.with_suffix(".pdf")) if log.with_suffix(".pdf").is_file() else None,
            "counts": {"errors": len(errors), "warnings": len(warnings)},
            "errors": [asdict(x) for x in errors[:args.limit]],
            "warnings": [asdict(x) for x in warnings[:args.limit]],
        }
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print_human(issues, log, args.context, args.limit)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
