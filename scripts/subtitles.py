#!/usr/bin/env python3
"""Build SRT/WebVTT subtitles locally from a plain-text script.

Input format, one caption per line, optionally prefixed with a duration:
    3.5 | Britain did not invade Egypt for land.
    It invaded to protect a stock purchase.
Lines without a duration use --seconds each. No network, stdlib only.

Wrapping follows the caption language (--lang, default auto-detect):
Chinese/Japanese wrap by character (they have no spaces) at a narrower
width because the glyphs are full-width, and a line never starts with
closing punctuation. Urdu/Arabic/Persian and Hindi get widths suited to
their scripts; other languages use the usual 42 characters. --width
overrides the per-language width.
"""
import argparse, re, sys, textwrap

# Recommended characters per caption line, by language. Full-width
# scripts (zh/ja) need roughly half the count of Latin text.
LANG_WIDTHS = {
    "en": 42, "es": 42, "fr": 42, "de": 42, "pt": 42, "id": 42, "tr": 42,
    "ur": 36, "ar": 36, "fa": 36, "hi": 38, "ko": 28, "zh": 21, "ja": 21,
}
CJK_LANGS = {"zh", "ja"}
# Characters that must not start a caption line in Chinese/Japanese.
NO_LINE_START = "。、！？：；）」』】〉》”’.,!?;:%)]}"

def detect_lang(line):
    """Guess the caption language from its script; default English."""
    if re.search(r"[\u3040-\u30ff]", line):
        return "ja"
    if re.search(r"[\u4e00-\u9fff]", line):
        return "zh"
    if re.search(r"[\uac00-\ud7a3]", line):
        return "ko"
    if re.search(r"[\u0600-\u06ff\u0750-\u077f]", line):
        return "ur"  # Urdu/Arabic/Persian share wrapping rules here
    if re.search(r"[\u0900-\u097f]", line):
        return "hi"
    return "en"

def wrap_caption(line, lang="auto", width=None):
    """Wrap one caption into display lines for its language."""
    if lang == "auto":
        lang = detect_lang(line)
    width = width or LANG_WIDTHS.get(lang, 42)
    if lang in CJK_LANGS:
        text = re.sub(r"\s+", "", line)
        lines = []
        while len(text) > width:
            cut = width
            # Pull closing punctuation up so it never starts a line.
            while cut < len(text) and text[cut] in NO_LINE_START:
                cut += 1
            lines.append(text[:cut])
            text = text[cut:]
        if text:
            lines.append(text)
        return lines or [line]
    return textwrap.wrap(line, width=width, break_long_words=False,
                         break_on_hyphens=False) or [line]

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

def render(captions, fmt="srt", width=None, lang="auto"):
    out = []
    if fmt == "vtt":
        out.append("WEBVTT\n")
    for i, (a, b, line) in enumerate(captions, 1):
        wrapped = "\n".join(wrap_caption(line, lang=lang, width=width))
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
    p.add_argument("--lang", default="auto",
                   choices=["auto"] + sorted(LANG_WIDTHS),
                   help="caption language for wrapping (default: auto-detect)")
    p.add_argument("--width", type=int,
                   help="characters per line (overrides the language width)")
    p.add_argument("--out")
    a = p.parse_args(argv)
    text = sys.stdin.read() if a.script == "-" else open(a.script, encoding="utf-8").read()
    result = render(parse(text, a.seconds), a.format, width=a.width, lang=a.lang)
    if a.out:
        open(a.out, "w", encoding="utf-8").write(result)
        print(f"Wrote {a.out}")
    else:
        print(result)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
