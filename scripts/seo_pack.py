#!/usr/bin/env python3
"""Local YouTube SEO pack generator — stdlib only, no network.

From a topic it writes a markdown pack: negative-hook title options
(first), <=3-word thumbnail text that does NOT repeat the title,
description skeleton, tags, pinned comment, upload checklist.

Usage:
  python3 seo_pack.py --topic "looks rich vs is rich" --category fable \
      --keyword "quiet wealth" --out ~/workspace/thumbnail-seo-samples/felix-ep2-seo.md
"""
import argparse
import os
import re

# Negative-hook first: loss / mistake / stop framing outperforms neutral
# phrasing for curiosity, and it is John's standing rule for video openings.
TITLE_FORMULAS = {
    "finance": [
        "Stop {doing}: The {topic} Mistake Costing You Money",
        "You're Losing Money on {topic} (Here's the Math)",
        "Don't {doing} Until You See This {topic} Number",
        "The {topic} Trap Nobody Warns You About",
        "Why {topic} Isn't Working for You",
        "{topic}, Explained With Real Numbers",
        "I Ran the {topic} Math. The Result Surprised Me",
        "What Nobody Tells You About {topic}",
    ],
    "history": [
        "The {topic} Story You Were Never Taught",
        "Everything You Know About {topic} Is Wrong",
        "Why {topic} Really Collapsed",
        "The Dark Side of {topic}",
        "How {topic} Changed the World (And Nobody Noticed)",
        "{topic}: The Untold Story",
        "What Life Was Really Like in {topic}",
        "The Mistake That Ended {topic}",
    ],
    "fable": [
        "You're Not {topic}. You Just Look Like It.",
        "Stop Trying to Look {topic}",
        "The {topic} Trap (A Fox Explains)",
        "Why Looking {topic} Keeps You Poor",
        "Nobody Is Impressed by Your {topic}",
        "{topic} Is What You Don't See",
        "The Fox Who Faked {topic}",
        "What Rich People Never Show You",
    ],
    "education": [
        "Stop Learning {topic} the Wrong Way",
        "Why {topic} Feels So Hard (It's Not You)",
        "The {topic} Mistake Every Beginner Makes",
        "Don't Start {topic} Until You Know This",
        "{topic} Explained in 10 Minutes",
        "What Your Teacher Never Told You About {topic}",
        "The Only {topic} Guide You Need",
        "I Wish I Knew This About {topic} Earlier",
    ],
}
TITLE_FORMULAS["default"] = TITLE_FORMULAS["education"]

THUMB_IDEAS = {
    "finance": ["STOP THIS", "YOU'RE LOSING", "THE MATH LIES", "DON'T DO IT", "25% PENALTY?"],
    "history": ["NEVER TAUGHT", "IT'S A LIE", "THEY HID THIS", "DARK TRUTH", "REALLY HAPPENED?"],
    "fable":   ["YOU'RE NOT RICH", "LOOKS RICH", "FAKE RICH", "NOBODY CARES", "STOP PRETENDING"],
    "education": ["WRONG WAY", "STOP THIS", "NOBODY TOLD YOU", "TOO HARD?", "START HERE"],
}
THUMB_IDEAS["default"] = THUMB_IDEAS["education"]

PINNED = {
    "finance": "Be honest — have you made this mistake yet, or did you catch it in time?",
    "history": "Which part of this story surprised you most?",
    "fable":   "Be honest — are you building wealth, or building the look of wealth?",
    "education": "What part of this finally clicked for you?",
}
PINNED["default"] = PINNED["education"]


def title_case(s):
    return " ".join(w if w.isupper() else w.capitalize() for w in s.split())


def build(topic, category, keyword, doing):
    formulas = TITLE_FORMULAS.get(category, TITLE_FORMULAS["default"])
    titles = []
    for f in formulas:
        t = f.format(topic=title_case(topic), doing=doing or "Doing This")
        if keyword and keyword.lower() not in t.lower() and len(t) < 52:
            t = f"{t} | {title_case(keyword)}"
        titles.append(t)
    thumbs = THUMB_IDEAS.get(category, THUMB_IDEAS["default"])
    tags = [keyword or topic, topic, f"{topic} explained", category,
            "Felix the Fox" if category == "fable" else f"{category} documentary"]
    tag_str = ", ".join(dict.fromkeys(t.lower() for t in tags if t))[:500]

    lines = [f"# SEO pack — {topic} ({category})", "",
             "## Title options (negative hook first, aim <= 50-60 chars, keyword early)"]
    for i, t in enumerate(titles, 1):
        flag = "  <-- over 60 chars, trim" if len(t) > 60 else ""
        lines.append(f"{i}. {t}  ({len(t)} chars){flag}")
    lines += ["", "## Thumbnail text (<=3 words, must NOT repeat the title — curiosity gap)"]
    lines += [f"- {t}" for t in thumbs]
    lines += ["", "Generate 3 variants and A/B them:",
              "```",
              f'python3 scripts/thumbnail.py --text "{thumbs[0]}" --category {category} '
              "--image <character.png> --out <dir> --name <slug>",
              "```",
              "", "## Description skeleton",
              f"{titles[0]} — the part nobody tells you, in one sitting.",
              "", "In this video:", "- The negative hook: what goes wrong and why",
              "- The real numbers / real story, step by step",
              "- What to do instead", "",
              "Chapters:", "00:00 The mistake", "00:30 The story", "02:00 The numbers",
              "04:00 What to do instead", "",
              "Sources: <primary sources here — IRS/SSA, GOV.UK, museum/archive>",
              ]
    if category == "finance":
        lines.append("General education only, not financial or tax advice for your situation.")
    lines += ["", "## Tags (<=500 chars)", tag_str, "",
              "## Pinned comment", PINNED.get(category, PINNED["default"]), "",
              "## Upload checklist",
              "- [ ] Title <=60 chars, keyword in first half",
              "- [ ] 3 thumbnails uploaded via Test & Compare (Studio > thumbnail > Test & compare)",
              "- [ ] Thumbnail readable at 160px wide (mobile-check sheet), bottom-right corner clear",
              "- [ ] First 2 description lines carry the hook + keyword",
              "- [ ] Chapters, sources, pinned comment added",
              "- [ ] Negative hook lands in the first 5 seconds of the video itself",
              "",
              "Honest CTR target: YouTube says half of channels/videos sit at 2-10% "
              "impressions CTR; ~4-5% is average, 8-10% excellent, 10%+ exceptional. "
              "There is no 70% CTR category — anyone claiming that is selling something."]
    return "\n".join(lines) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--topic", required=True)
    ap.add_argument("--category", default="default",
                    choices=["finance", "history", "fable", "education", "default"])
    ap.add_argument("--keyword", default="", help="main search keyword, put early in titles")
    ap.add_argument("--doing", default="", help="verb phrase for 'Stop ___' formulas")
    ap.add_argument("--out", help="output .md path (default: print to stdout)")
    args = ap.parse_args()
    pack = build(args.topic, args.category, args.keyword, args.doing)
    if args.out:
        os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
        with open(args.out, "w") as fh:
            fh.write(pack)
        print(f"Wrote {args.out} ({len(pack)} chars)")
    else:
        print(pack)


if __name__ == "__main__":
    main()
