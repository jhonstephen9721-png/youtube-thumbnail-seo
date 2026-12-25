# YouTube Thumbnail + SEO Pack (Local)

A small, local-first tool for independent YouTube creators. It generates:

- 3 A/B thumbnail variants at 1280x720 (PNG) for YouTube Test & Compare
- A mobile-size preview sheet to check readability at phone size
- A markdown SEO/upload pack: negative-hook title options, thumbnail text,
  description skeleton, tags, pinned comment, and an upload checklist

No network calls. No AI image generation. No stock photos.
Python standard library + Pillow only.

## Why

Half of all channels sit at 2-10% impressions CTR; ~4-5% is average and
8-10% is excellent. This tool is built on those honest benchmarks (see
`references/ctr-research.md`) instead of hype: big readable text (3 words
or fewer), one focal subject, high contrast, and a curiosity gap between
title and thumbnail.

## Quick start

```bash
pip install -r requirements.txt

# SEO / upload pack
python3 scripts/seo_pack.py --topic "looks rich vs is rich" \
  --category fable --keyword "quiet wealth" --out examples/sample-seo-pack.md

# Thumbnails (3 variants + mobile check)
python3 scripts/thumbnail.py --text "YOU'RE NOT RICH" \
  --category fable --out examples --name sample
```

Categories: `finance`, `history`, `fable`, `education`, `default`.
An optional subject image can be passed with `--image path/to/subject.png`.

## Rules baked in

- Thumbnail text: 3 words or fewer, one word per line, huge and bold
- Text left, one focal subject right, bottom-right kept clear for the
  YouTube timestamp overlay
- Thumbnail text must not repeat the title
- Titles lead with a negative hook and keep the keyword early
- Every pack includes an upload checklist and a mobile readability check

## Status

Early-stage project, actively maintained by its author and used for real
video uploads. Issues and pull requests are welcome.

## License

MIT — see `LICENSE`.
