#!/usr/bin/env python3
"""Generate YouTube chapter markers from a simple outline.

Input, one chapter per line (seconds or mm:ss, then title):
    0:00 The hook
    0:45 Why it matters
    2:10 The turning point
YouTube requires the first chapter at 00:00 and at least 3 chapters,
each at least 10 seconds long. This tool validates those rules.
"""
import argparse, sys

def parse_time(value):
    parts = value.strip().split(":")
    if len(parts) == 1:
        return int(parts[0])
    if len(parts) == 2:
        return int(parts[0]) * 60 + int(parts[1])
    if len(parts) == 3:
        return int(parts[0]) * 3600 + int(parts[1]) * 60 + int(parts[2])
    raise ValueError(f"bad timestamp: {value}")

def parse(text):
    chapters = []
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        stamp, _, title = line.partition(" ")
        if not title.strip():
            raise ValueError(f"chapter needs a title: {line}")
        chapters.append((parse_time(stamp), title.strip()))
    chapters.sort()
    if not chapters or chapters[0][0] != 0:
        raise ValueError("first chapter must start at 0:00")
    if len(chapters) < 3:
        raise ValueError("YouTube needs at least 3 chapters")
    for (a, _), (b, _) in zip(chapters, chapters[1:]):
        if b - a < 10:
            raise ValueError("each chapter must be at least 10 seconds")
    return chapters

def render(chapters):
    lines = []
    for seconds, title in chapters:
        h, rem = divmod(seconds, 3600); m, s = divmod(rem, 60)
        stamp = f"{h}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"
        lines.append(f"{stamp} {title}")
    return "\n".join(lines) + "\n"

def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("outline", help="text file, or - for stdin")
    p.add_argument("--out")
    a = p.parse_args(argv)
    text = sys.stdin.read() if a.outline == "-" else open(a.outline, encoding="utf-8").read()
    result = render(parse(text))
    if a.out:
        open(a.out, "w", encoding="utf-8").write(result); print(f"Wrote {a.out}")
    else:
        print(result, end="")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
