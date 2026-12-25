"""Render the public-registry parcel map around a point, optionally highlighting a parcel.

usage:
  python -I parcel_map.py <lat> <lon> out.png [--span 160] [--code 01.11.12.002.013] [--title "text"]
  python -I parcel_map.py --locate 01.11.12.002.013 --near <lat> <lon> [--span 800]

--span is the map width/height in metres. --locate prints the parcel centroid (lat lon)
found inside the search window, for distance and bearing work.
"""
import io
import math
import sys
import urllib.parse
import urllib.request

import numpy as np
from PIL import Image, ImageDraw, ImageFont

WMS = "https://nv.napr.gov.ge/geoserver/ows"
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131 Safari/537.36"}
SIZE = 1400
FONTS = ["C:/Windows/Fonts/sylfaen.ttf", "/usr/share/fonts/truetype/noto/NotoSansGeorgian-Regular.ttf",
         "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/System/Library/Fonts/Supplemental/Arial Unicode.ttf"]


def load_font(size):
    for path in FONTS:
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    return ImageFont.load_default()


def opt(name, default=None):
    if name in sys.argv:
        return sys.argv[sys.argv.index(name) + 1]
    return default


def bbox(lat, lon, span):
    dlat = span / 111320 / 2
    dlon = span / (111320 * math.cos(math.radians(lat))) / 2
    return lon - dlon, lat - dlat, lon + dlon, lat + dlat


def getmap(box, layers, transparent, code=None):
    p = {"SERVICE": "WMS", "VERSION": "1.1.1", "REQUEST": "GetMap", "LAYERS": layers, "STYLES": "",
         "SRS": "EPSG:4326", "BBOX": ",".join(f"{v:.7f}" for v in box), "WIDTH": SIZE, "HEIGHT": SIZE,
         "FORMAT": "image/png", "TRANSPARENT": "true" if transparent else "false"}
    if code:
        p["CQL_FILTER"] = f"CADCODE='{code}'"
    req = urllib.request.Request(WMS + "?" + urllib.parse.urlencode(p), headers=UA)
    data = urllib.request.urlopen(req, timeout=90).read()
    if not data.startswith(b"\x89PNG"):
        raise SystemExit("map server did not return an image: " + data[:200].decode("utf-8", "replace"))
    return Image.open(io.BytesIO(data))


def mask_of(box, code):
    a = np.array(getmap(box, "cite:LR_PARCELS", True, code).convert("RGBA"))
    return a[:, :, 3] > 0


def main():
    span = float(opt("--span", "160"))
    if "--locate" in sys.argv:
        code = opt("--locate")
        i = sys.argv.index("--near")
        lat, lon = float(sys.argv[i + 1]), float(sys.argv[i + 2])
        span = float(opt("--span", "800"))
        box = bbox(lat, lon, span)
        m = mask_of(box, code)
        if not m.any():
            raise SystemExit(f"{code}: not inside a {span:.0f} m window; widen --span")
        ys, xs = np.nonzero(m)
        clon = box[0] + (xs.mean() + 0.5) / SIZE * (box[2] - box[0])
        clat = box[3] - (ys.mean() + 0.5) / SIZE * (box[3] - box[1])
        dx = (clon - lon) * 111320 * math.cos(math.radians(lat))
        dy = (clat - lat) * 111320
        print(f"{code} centroid {clat:.6f} {clon:.6f} | {math.hypot(dx, dy):.0f} m at "
              f"{math.degrees(math.atan2(dx, dy)) % 360:.0f} deg from the search point "
              f"(outline thickness only; +/- a few metres)")
        return

    lat, lon, out = float(sys.argv[1]), float(sys.argv[2]), sys.argv[3]
    code, title = opt("--code"), opt("--title")
    box = bbox(lat, lon, span)
    im = getmap(box, "cite:LR_PARCELS,cite:LR_BUILDINGS", False).convert("RGB")
    if code:
        m = mask_of(box, code)
        if m.any():
            a = np.array(im).astype(float)
            a[m] = a[m] * 0.55 + np.array([40, 110, 220]) * 0.45
            im = Image.fromarray(a.astype("uint8"))
        else:
            print("warning:", code, "is not inside this window")
    d = ImageDraw.Draw(im)
    font = load_font(24)
    if title:
        d.rectangle([0, 0, SIZE, 44], fill=(255, 255, 255))
        d.text((14, 8), title, font=font, fill=(20, 20, 20))
    bar = 20 if span <= 400 else 100
    px = bar / span * SIZE
    d.rectangle([28, SIZE - 70, 60 + px, SIZE - 22], fill=(255, 255, 255))
    d.line([40, SIZE - 34, 40 + px, SIZE - 34], fill=(0, 0, 0), width=4)
    d.text((40, SIZE - 66), f"{bar} m", font=font, fill=(0, 0, 0))
    # centre cross = the requested point
    c = SIZE // 2
    d.line([c - 12, c, c + 12, c], fill=(200, 0, 0), width=3)
    d.line([c, c - 12, c, c + 12], fill=(200, 0, 0), width=3)
    im.save(out)
    print(out, f"{span / SIZE:.3f} m/px, north up, red cross = {lat:.6f} {lon:.6f}")


if __name__ == "__main__":
    main()
