# YouTube Thumbnail + SEO Toolkit (Local-First)

[![Tests](https://github.com/jhonstephen9721-png/youtube-thumbnail-seo/actions/workflows/tests.yml/badge.svg)](https://github.com/jhonstephen9721-png/youtube-thumbnail-seo/actions/workflows/tests.yml) [![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE) ![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)

A free, local-first production toolkit for independent YouTube creators who
want **original, accessible videos** without stock footage, copied maps, or
paid AI generation. Everything runs on your own computer: no network calls,
no tracking, no API keys. Python + Pillow only.

Built and maintained by Muhammad Anas Siddiq, an independent creator and used for real video
uploads (history, finance, and story channels).

## Tools

| Tool | What it does |
|---|---|
| `scripts/thumbnail.py` | 3 A/B thumbnail variants (1280x720 PNG) for YouTube Test & Compare, plus a mobile-size readability sheet |
| `scripts/seo_pack.py` | Upload pack: negative-hook titles, thumbnail text, description skeleton, tags, pinned comment, checklist |
| `scripts/subtitles.py` | SRT / WebVTT subtitles from a plain-text script, with per-language wrapping (English, Urdu/Arabic, Hindi, Korean, Chinese, Japanese and more; auto-detected) |
| `scripts/original_map.py` | Original schematic maps drawn in code from coordinates you supply — no map tiles, no screenshots, no copied imagery |
| `scripts/chapters.py` | YouTube chapter markers with validation (00:00 start, 3+ chapters, 10s minimum) |
| `scripts/loudness.py` | Pre-upload WAV level check: peak/RMS in dBFS and gain to target, no network |
| `scripts/pinned_comment.py` | Honest pinned-comment questions by niche (history/finance/story) — no engagement begging |
| `scripts/video_qc.py` | Pre-upload QC for a finished video (needs ffmpeg): duration, resolution, loudness LUFS, true peak, silent gaps — pass/warn/fail, `--json` for scripts |

![Demo: thumbnail variants and original map](docs/demo.gif)

![Thumbnail variant example](examples/sample-a-dark.png)

![Original map example](examples/suez-map.png)

## Why this exists

Small creators face three traps: stock footage and copied maps create
reused-content and copyright risk; AI generation costs money per video;
and packaging advice online promises impossible numbers (there is no 70%
CTR — half of all channels sit at 2-10% impressions CTR, ~4-5% is average,
8-10% is excellent; see `references/ctr-research.md`).

This toolkit takes the honest, original route: draw your own thumbnails
and maps in code, write your own titles with a real curiosity gap, ship
subtitles, and check everything at phone size before uploading.

## Quick start

```bash
pip install -r requirements.txt

# Thumbnails: 3 variants + mobile check
python3 scripts/thumbnail.py --text "YOU'RE NOT RICH" --category fable \
  --out examples --name sample

# SEO / upload pack
python3 scripts/seo_pack.py --topic "looks rich vs is rich" \
  --category fable --keyword "quiet wealth" --out examples/sample-seo-pack.md

# Subtitles (SRT or WebVTT)
python3 scripts/subtitles.py examples/script.txt --out examples/sample-subtitles.srt
python3 scripts/subtitles.py examples/script.txt --lang ur   # or zh / ja / hi / ko …

# Original map from coordinates
python3 scripts/original_map.py examples/suez-map.json --out examples/suez-map.png

# Chapters and audio level check
python3 scripts/chapters.py examples/chapters.txt
python3 scripts/loudness.py narration.wav
python3 scripts/video_qc.py finished-video.mp4   # QC before upload
```

Categories: `finance`, `history`, `fable`, `education`, `default`.

## Rules baked in

- Thumbnail text: 3 words or fewer, huge and bold, readable at ~160px wide
- Thumbnail text must not repeat the title (curiosity gap)
- Bottom-right corner kept clear for the YouTube timestamp overlay
- Titles lead with a negative hook, keyword early, one honest promise
- Maps are original artwork drawn from your coordinates, labelled not to scale
- Subtitles wrap to readable lines with correct SRT/VTT timing

## Examples

Generated examples live in `examples/`: thumbnail variants, a mobile-check
sheet, an SEO pack, subtitles, and an original Suez Canal route map.

Three complete example projects — finance, history and fable, each with
script, chapters, subtitles, SEO pack, pinned comment and 3 thumbnail
variants — live in `examples/projects/`. Regenerate them all with:

```bash
python3 scripts/build_examples.py
```

## Development

```bash
python3 -m unittest discover -s tests -v
```

CI runs the test suite on Python 3.10, 3.11, and 3.12 for every push and
pull request. See `CONTRIBUTING.md`, `docs/ROADMAP.md`, and `CHANGELOG.md`.

## Status

Early-stage and actively maintained. Issues and pull requests are welcome —
especially from creators in low-bandwidth or low-budget settings who need
local tools that work offline.

## License

MIT — see `LICENSE`.

---

If this saves you time on an upload, a star helps other small creators find it. Issues and pull requests are welcome — see the roadmap in `docs/ROADMAP.md`.
