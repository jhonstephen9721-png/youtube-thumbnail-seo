#!/usr/bin/env python3
"""Local YouTube thumbnail generator — Python + PIL only, no network, no AI.

Generates 3 A/B variants (for YouTube Test & Compare) at 1280x720 PNG,
plus a mobile-size preview sheet so readability can be checked at the
size most viewers actually see (~160-320 px wide).

Rules baked in (see ../references/ctr-research.md):
  * <= 3 words of thumbnail text, one word per line, huge and bold
  * one focal subject on the right, text on the left
  * high contrast, one accent colour for the punch word
  * bottom-right corner kept clear (YouTube timestamp overlay)
  * thumbnail text must NOT repeat the title (curiosity gap)

Usage:
  python3 thumbnail.py --text "YOU'RE NOT RICH" --category fable \
      --image /path/to/character.png --out ~/workspace/thumbnail-seo-samples \
      --name felix-ep2
"""
import argparse
import os
import sys

from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1280, 720
FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
]

# category -> (dark bg, bright bg, accent, secondary accent)
PALETTES = {
    "finance":   ((13, 27, 42),  (255, 209, 0),   (255, 209, 0),  (230, 57, 70)),
    "history":   ((43, 29, 18),  (244, 231, 201), (255, 170, 0),  (178, 34, 34)),
    "fable":     ((16, 42, 67),  (255, 214, 64),  (255, 122, 26), (230, 57, 70)),
    "education": ((20, 20, 60),  (255, 255, 255), (0, 200, 255),  (255, 60, 90)),
    "default":   ((18, 18, 18),  (255, 214, 64),  (255, 214, 64), (230, 57, 70)),
}
WHITE, BLACK = (255, 255, 255), (10, 10, 10)


def font_path():
    for p in FONT_CANDIDATES:
        if os.path.exists(p):
            return p
    sys.exit("No bold sans font found; install fonts-liberation or fonts-dejavu.")


def fit_font(lines, box_w, box_h, fp, line_spacing=1.04):
    """Largest font size so every line fits box_w and the stack fits box_h."""
    lo, hi = 20, 420
    while lo < hi:
        mid = (lo + hi + 1) // 2
        f = ImageFont.truetype(fp, mid)
        widths = [f.getlength(s) for s in lines]
        height = mid * line_spacing * len(lines)
        if max(widths) <= box_w and height <= box_h:
            lo = mid
        else:
            hi = mid - 1
    return ImageFont.truetype(fp, lo), lo


def draw_text_block(img, lines, accent_idx, x, y, box_w, box_h,
                    main, accent, stroke, align="left"):
    fp = font_path()
    f, size = fit_font(lines, box_w, box_h, fp)
    d = ImageDraw.Draw(img)
    lh = size * 1.04
    total_h = lh * len(lines)
    cy = y + (box_h - total_h) / 2
    sw = max(4, size // 16)
    for i, line in enumerate(lines):
        w = f.getlength(line)
        tx = x if align == "left" else x + (box_w - w) / 2
        colour = accent if i == accent_idx else main
        # soft shadow, then stroked text
        d.text((tx + 6, cy + 6), line, font=f, fill=(0, 0, 0),
               stroke_width=sw, stroke_fill=(0, 0, 0))
        d.text((tx, cy), line, font=f, fill=colour,
               stroke_width=sw, stroke_fill=stroke)
        cy += lh
    return size


def subject_panel(img, image_path, x0, fade_to):
    """Paste subject image covering the right panel [x0..W], feathered left edge."""
    sub = Image.open(image_path).convert("RGB")
    pw, ph = W - x0, H
    scale = max(pw / sub.width, ph / sub.height)
    sub = sub.resize((round(sub.width * scale), round(sub.height * scale)),
                     Image.LANCZOS)
    # crop favouring the centre-right (faces usually sit centre in our frames)
    left = max(0, (sub.width - pw) // 2)
    top = max(0, (sub.height - ph) // 2)
    sub = sub.crop((left, top, left + pw, top + ph))
    mask = Image.new("L", (pw, ph), 255)
    md = ImageDraw.Draw(mask)
    feather = 90
    for i in range(feather):
        md.line([(i, 0), (i, ph)], fill=int(255 * i / feather))
    base = Image.new("RGB", (pw, ph), fade_to)
    base.paste(sub, (0, 0), mask)
    img.paste(base, (x0, 0))


def graphic_shapes(img, accent, secondary):
    """No subject image: bold diagonal + rings so the frame is never empty."""
    d = ImageDraw.Draw(img, "RGBA")
    d.polygon([(760, 0), (W, 0), (W, H), (980, H)], fill=accent + (255,))
    d.polygon([(820, 0), (900, 0), (1080, H), (1000, H)], fill=secondary + (255,))
    for r in (300, 220, 140):
        d.ellipse([W - 260 - r, 360 - r, W - 260 + r, 360 + r],
                  outline=(255, 255, 255, 90), width=10)


def gradient_bg(top, bottom):
    img = Image.new("RGB", (W, H), top)
    d = ImageDraw.Draw(img)
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)],
               fill=tuple(round(top[i] + (bottom[i] - top[i]) * t) for i in range(3)))
    return img


def darken(c, f=0.55):
    return tuple(round(v * f) for v in c)


def make_variants(text, category, image_path, accent_word):
    words = text.upper().split()
    if len(words) > 3:
        print(f"WARNING: '{text}' is {len(words)} words. Research says <=3 words "
              "reads best at mobile size; generating anyway, text will shrink.")
    lines = words[:4]
    accent_idx = len(lines) - 1
    if accent_word and accent_word.upper() in lines:
        accent_idx = lines.index(accent_word.upper())
    dark, bright, accent, secondary = PALETTES.get(category, PALETTES["default"])
    variants = []

    # --- A: dark cinematic, subject right, white text, accent punch word
    img = gradient_bg(dark, darken(dark, 0.4))
    if image_path:
        subject_panel(img, image_path, 640, dark)
    else:
        graphic_shapes(img, accent, secondary)
    size = draw_text_block(img, lines, accent_idx, 56, 60, 600, 600,
                           WHITE, accent, BLACK)
    variants.append(("a-dark", img, size))

    # --- B: bright high-contrast, black text, red punch word
    img = Image.new("RGB", (W, H), bright)
    if image_path:
        subject_panel(img, image_path, 660, bright)
    else:
        graphic_shapes(img, secondary, dark)
    size = draw_text_block(img, lines, accent_idx, 56, 60, 620, 600,
                           BLACK, secondary, WHITE)
    variants.append(("b-bright", img, size))

    # --- C: dark + red banner strip, text lower-left, subject right
    img = gradient_bg(darken(dark, 0.8), BLACK)
    if image_path:
        subject_panel(img, image_path, 620, darken(dark, 0.8))
    else:
        graphic_shapes(img, accent, secondary)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 596, 700, 664], fill=secondary)  # stops before timestamp zone
    size = draw_text_block(img, lines, accent_idx, 56, 40, 600, 540,
                           WHITE, accent, BLACK)
    f = ImageFont.truetype(font_path(), 44)
    d.text((64, 606), "WATCH BEFORE YOU SPEND", font=f, fill=WHITE)
    variants.append(("c-banner", img, size))
    return variants


def mobile_sheet(variants, out_path):
    """All variants at 320px and 160px wide — the real-world readability test."""
    sheet = Image.new("RGB", (1060, 470), (30, 30, 30))
    x = 20
    for name, img, _ in variants:
        sheet.paste(img.resize((320, 180), Image.LANCZOS), (x, 20))
        sheet.paste(img.resize((160, 90), Image.LANCZOS), (x, 230))
        d = ImageDraw.Draw(sheet)
        f = ImageFont.truetype(font_path(), 26)
        d.text((x, 206), f"{name} @320px", font=f, fill=WHITE)
        d.text((x, 326), "@160px (mobile feed)", font=f, fill=(200, 200, 200))
        x += 345
    sheet.save(out_path)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--text", required=True,
                    help="thumbnail text, <=3 words, e.g. \"YOU'RE NOT RICH\"")
    ap.add_argument("--category", default="default",
                    choices=list(PALETTES), help="colour palette")
    ap.add_argument("--image", help="optional subject/character image path")
    ap.add_argument("--accent-word", help="word to colour (default: last word)")
    ap.add_argument("--out", default=".", help="output directory")
    ap.add_argument("--name", default="thumbnail", help="file name prefix")
    args = ap.parse_args()

    if args.image and not os.path.exists(args.image):
        sys.exit(f"Subject image not found: {args.image}")
    os.makedirs(args.out, exist_ok=True)
    variants = make_variants(args.text, args.category, args.image, args.accent_word)
    for name, img, size in variants:
        path = os.path.join(args.out, f"{args.name}-{name}.png")
        img.save(path)
        mobile_px = round(size * 160 / W)
        print(f"{path}  1280x720  font {size}px "
              f"(~{mobile_px}px tall at 160px-wide mobile size)")
    sheet = os.path.join(args.out, f"{args.name}-mobile-check.png")
    mobile_sheet(variants, sheet)
    print(f"{sheet}  <- check every word is readable at 160px before uploading")
    print("Upload all 3 variants with YouTube Studio > Test & Compare; "
          "keep the winner. Realistic CTR: 2-10% is normal, 8-10% excellent.")


if __name__ == "__main__":
    main()
