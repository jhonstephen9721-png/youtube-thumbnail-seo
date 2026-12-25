#!/usr/bin/env python3
"""Build SRT/WebVTT subtitles locally from a plain-text script.

Input format, one caption per line, optionally prefixed with a duration:
    3.5 | Britain did not invade Egypt for land.
    It invaded to protect a stock purchase.
Lines without a duration use --seconds each. No network, stdlib only.
"""
import argparse, sys, textwrap

def parse(text, default_seconds=3.0):
    captions, start = [], 0.0
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        seconds = default_seconds
        if "|" in line:
            head, _, rest = line.partition("|")
            try:
                seconds = float(head.strip()); line = rest.strip()
            except ValueError:
                pass
        if seconds <= 0:
            raise ValueError("caption duration must be positive")
        captions.append((start, start + seconds, line))
        start += seconds
    return captions

def stamp(seconds, sep=","):
    ms = int(round(seconds * 1000))
    h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d}{sep}{ms:03d}"

def render(captions, fmt="srt", width=42):
    out = []
    if fmt == "vtt":
        out.append("WEBVTT\n")
    for i, (a, b, line) in enumerate(captions, 1):
        wrapped = "\n".join(textwrap.wrap(line, width=width)) or line
        sep = "." if fmt == "vtt" else ","
        if fmt == "srt":
            out.append(str(i))
        out.append(f"{stamp(a, sep)} --> {stamp(b, sep)}")
        out.append(wrapped + "\n")
    return "\n".join(out)

def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("script", help="text file, or - for stdin")
    p.add_argument("--format", choices=["srt", "vtt"], default="srt")
    p.add_argument("--seconds", type=float, default=3.0)
    p.add_argument("--out")
    a = p.parse_args(argv)
    text = sys.stdin.read() if a.script == "-" else open(a.script, encoding="utf-8").read()
    result = render(parse(text, a.seconds), a.format)
    if a.out:
        open(a.out, "w", encoding="utf-8").write(result)
        print(f"Wrote {a.out}")
    else:
        print(result)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
