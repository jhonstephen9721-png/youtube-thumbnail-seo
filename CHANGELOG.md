# Changelog

## 0.5.0
- Subtitle wrapping by language (`--lang`, auto-detected by script):
  Chinese/Japanese wrap by character at full-width width and never start
  a line with closing punctuation; Urdu/Arabic/Persian, Hindi and Korean
  get script-suited widths; `--width` overrides. Closes roadmap issue #2.
- 17 tests total.

## 0.4.0
- Pinned-comment generator (`scripts/pinned_comment.py`) — closes roadmap issue #1.
- Issue and pull-request templates; README badges (CI, license, Python).
- 13 tests total.

## 0.3.0
- Chapter marker generator with YouTube rule validation (`scripts/chapters.py`).
- Pre-upload WAV loudness/level check (`scripts/loudness.py`).
- README screenshots from generated examples; 10 tests total.

## 0.2.0
- Original schematic map generator (`scripts/original_map.py`): maps drawn
  in code from creator-supplied coordinates — no tiles, no screenshots.
- Subtitle builder (`scripts/subtitles.py`): SRT and WebVTT from plain text.
- Test suite and GitHub Actions CI (Python 3.10-3.12).
- Contributing, security, and roadmap documents.

## 0.1.0
- Thumbnail generator: 3 A/B variants at 1280x720 plus mobile-size check.
- SEO/upload pack generator with negative-hook titles and honest CTR rules.
