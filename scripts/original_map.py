#!/usr/bin/env python3
"""Draw an original schematic map in code — no map tiles, no screenshots.

Input JSON:
{
  "title": "Suez route",
  "bounds": [min_lon, min_lat, max_lon, max_lat],
  "places": [{"name": "Port Said", "lon": 32.3, "lat": 31.26}],
  "routes": [{"name": "Canal", "points": [[32.3,31.26],[32.55,30.0]]}],
  "regions": [{"name": "Egypt", "points": [[29,31],[34,31],[34,22],[29,22]]}]
}
Every map is drawn from coordinates the creator supplies, so the result is
original artwork for that video rather than copied map imagery.
"""
import argparse, json
from PIL import Image, ImageDraw, ImageFont

def project(lon, lat, bounds, size, pad=70):
    min_lon, min_lat, max_lon, max_lat = bounds
    w, h = size
    x = pad + (lon - min_lon) / (max_lon - min_lon) * (w - 2 * pad)
    y = h - pad - (lat - min_lat) / (max_lat - min_lat) * (h - 2 * pad)
    return x, y

def font(size):
    for path in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                 "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    return ImageFont.load_default()

def draw(data, size=(1280, 720)):
    img = Image.new("RGB", size, (16, 42, 58))
    d = ImageDraw.Draw(img, "RGBA")
    bounds = data["bounds"]
    # graticule
    for i in range(1, 8):
        x = size[0] * i / 8; y = size[1] * i / 8
        d.line([(x, 0), (x, size[1])], fill=(255, 255, 255, 28))
        d.line([(0, y), (size[0], y)], fill=(255, 255, 255, 28))
    for region in data.get("regions", []):
        pts = [project(lon, lat, bounds, size) for lon, lat in region["points"]]
        d.polygon(pts, fill=(238, 196, 120, 210), outline=(255, 255, 255, 255), width=3)
        cx = sum(p[0] for p in pts) / len(pts); cy = sum(p[1] for p in pts) / len(pts)
        d.text((cx, cy), region["name"].upper(), font=font(34), fill=(40, 32, 18), anchor="mm")
    for route in data.get("routes", []):
        pts = [project(lon, lat, bounds, size) for lon, lat in route["points"]]
        d.line(pts, fill=(255, 122, 61, 255), width=7, joint="curve")
    for place in data.get("places", []):
        x, y = project(place["lon"], place["lat"], bounds, size)
        d.ellipse([x-9, y-9, x+9, y+9], fill=(255, 255, 255), outline=(20, 20, 20), width=3)
        d.text((x + 16, y - 14), place["name"], font=font(30), fill=(255, 255, 255),
               stroke_width=3, stroke_fill=(0, 0, 0))
    if data.get("title"):
        d.rectangle([0, 0, size[0], 76], fill=(0, 0, 0, 150))
        d.text((36, 38), data["title"], font=font(38), fill=(255, 255, 255), anchor="lm")
    d.text((size[0]-30, size[1]-28), "Original map drawn in code — not to scale",
           font=font(20), fill=(255, 255, 255), anchor="rm")
    return img

def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("spec", help="JSON map specification")
    p.add_argument("--out", default="map.png")
    a = p.parse_args(argv)
    data = json.load(open(a.spec, encoding="utf-8"))
    draw(data).save(a.out)
    print(f"Wrote {a.out}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
