#!/usr/bin/env python3
"""Generate an honest pinned-comment question for a YouTube video.

A good pinned comment asks one specific question viewers can answer from
their own experience. It never begs for likes/subscribes and never
promises anything the video does not deliver.
"""
import argparse

STYLES = {
    "history": [
        "What surprised you most about {topic}?",
        "If you had been there during {topic}, what would you have done differently?",
        "Which part of {topic} should I cover next?",
    ],
    "finance": [
        "Have you checked how {topic} affects your own numbers yet?",
        "What is the one question about {topic} you still want answered?",
        "Did {topic} change what you plan to do this year?",
    ],
    "story": [
        "What would you have done in this situation?",
        "Which moment in this story stayed with you?",
        "Should there be a part two? What should happen next?",
    ],
    "general": [
        "What is your experience with {topic}?",
        "What did I miss about {topic}?",
        "Which part of {topic} should I explain next?",
    ],
}

def generate(topic, style="general", next_video=None):
    topic = topic.strip()
    if not topic:
        raise ValueError("topic is required")
    questions = [q.format(topic=topic) for q in STYLES.get(style, STYLES["general"])]
    lines = ["Pinned comment options (pick one):", ""]
    lines += [f"{i}. {q}" for i, q in enumerate(questions, 1)]
    if next_video:
        lines += ["", f"Next video: {next_video.strip()}"]
    return "\n".join(lines) + "\n"

def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--topic", required=True)
    p.add_argument("--style", choices=sorted(STYLES), default="general")
    p.add_argument("--next-video")
    p.add_argument("--out")
    a = p.parse_args(argv)
    result = generate(a.topic, a.style, a.next_video)
    if a.out:
        open(a.out, "w", encoding="utf-8").write(result); print(f"Wrote {a.out}")
    else:
        print(result, end="")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
