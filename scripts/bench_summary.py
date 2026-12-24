#!/usr/bin/env python3
"""The benchmarks of every platform side by side, from the files CI's jobs uploaded.

Usage: scripts/bench_summary.py DIR          reads DIR/bench-LABEL/*.md
       scripts/bench_summary.py --self-test
"""

import pathlib
import re
import sys

PLATFORMS = [
    ("windows-latest", "Windows x86-64"),
    ("ubuntu-24.04", "Linux x86-64"),
    ("linux-arm64", "Linux arm64"),
    ("macos-15", "macOS arm64"),
    ("macos-intel", "macOS x86-64"),
]
NOTE = (
    "Medians in milliseconds, each from one run on a shared machine: compare the cases of one "
    "column, not the columns. On the Windows machine a frame that changed waits for the display, "
    "about 16 or 31 ms whatever it draws, so Render says little there."
)


def tables(text):
    """{(section, case, rows): value}; idle's two columns are two cases without rows."""
    found = {}
    for part in re.split(r"^### ", text, flags=re.M)[1:]:
        # "Render (Win32 + Direct2D)" and "Render (AppKit ...)" are one section.
        section = part.split("\n", 1)[0].split(" (")[0]
        for name, rows, ms in re.findall(r"^\| (.+?) \| (\d+) \| ([\d.]+) \|", part, re.M):
            found[section, name, int(rows)] = ms
        for name, loop, process in re.findall(r"^\| ([^|]+) \| (\d+\.\d+) \| ([\d.]*) \|$", part, re.M):
            found[section, f"{name}: loop", None] = loop
            found[section, f"{name}: process", None] = process
    return found


def report(results):
    """Markdown for {label: tables(...)}: one table a section, one column a platform."""
    keys = list(dict.fromkeys(k for label, _ in PLATFORMS for k in results.get(label, {})))
    lines = ["## Benchmarks on every platform", "", NOTE]
    missing = [name for label, name in PLATFORMS if not results.get(label)]
    if missing:
        lines += ["", f"No results from {', '.join(missing)}."]
    for section in dict.fromkeys(k[0] for k in keys):
        lines += ["", f"### {section}", ""]
        lines.append("| case | rows | " + " | ".join(name for _, name in PLATFORMS) + " |")
        lines.append("|---|---:|" + "---:|" * len(PLATFORMS))
        for key in (k for k in keys if k[0] == section):
            cells = [results.get(label, {}).get(key, "") for label, _ in PLATFORMS]
            lines.append(f"| {key[1]} | {'' if key[2] is None else key[2]} | " + " | ".join(cells) + " |")
    return "\n".join(lines)


def self_test():
    head = "| case | rows | median ms | p95 ms | runs |\n|---|---:|---:|---:|---:|\n"
    win = tables(
        f"## Benchmarks: x\n\n### Core (no window)\n\n{head}| a (b) | 100 | 0.5 | 0.6 | 200 |\n"
        f"\n### Render (Win32 + Direct2D)\n\n{head}| a (b) | 100 | 15.7 | 31.3 | 200 |\n"
        "\n### Idle wake-ups per second (win32)\n\n| case | loop | process |\n|---|---:|---:|\n| nothing | 0.0 |  |\n"
    )
    mac = tables(f"### Render (AppKit + CoreGraphics + CoreText)\n\n{head}| a (b) | 100 | 0.117 | 0.7 | 200 |\n")
    assert win["Core", "a (b)", 100] == "0.5" and win["Render", "a (b)", 100] == "15.7", win
    assert win["Idle wake-ups per second", "nothing: process", None] == "", win
    assert len(win) == 4, win
    text = report({"windows-latest": win, "macos-15": mac})
    assert "| a (b) | 100 | 15.7 |  |  | 0.117 |  |" in text, text
    assert "No results from Linux x86-64, Linux arm64, macOS x86-64." in text, text
    print("self-test ok")


def main(args):
    if args == ["--self-test"]:
        return self_test()
    if len(args) != 1:
        raise SystemExit(__doc__)
    results = {}
    for label, _ in PLATFORMS:
        files = sorted(pathlib.Path(args[0], f"bench-{label}").glob("*.md"))
        results[label] = tables("\n".join(f.read_text(encoding="utf-8") for f in files))
    if not any(results.values()):
        raise SystemExit(f"no benchmark results in {args[0]}")
    print(report(results))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
