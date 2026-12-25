"""Download a public-registry extract PDF and render its pages to PNG for reading.

usage: python -I extract.py <GetBlob url or local pdf> [--out DIR] [--dpi 110]

Older extracts are set in a legacy Georgian font, so text extraction returns Latin gibberish.
The script decodes that font where it can and always writes page images: read the images
when the decoded text looks wrong.
"""
import os
import sys
import urllib.request

import pymupdf

# legacy 8-bit Georgian font layout used by older registry extracts
LEGACY = dict(zip("ÀÁÂÃÄÅÆÈÉÊËÌÍÏÐÑÒÓÔÖ×ØÙÚÛÜÝÞßàáãä", "აბგდევზთიკლმნოპჟრსტუფქღყშჩცძწჭხჯჰ"))


def opt(name, default=None):
    if name in sys.argv:
        return sys.argv[sys.argv.index(name) + 1]
    return default


def decode(text):
    hits = sum(ch in LEGACY for ch in text)
    return "".join(LEGACY.get(ch, ch) for ch in text) if hits > 40 else text


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    src = sys.argv[1]
    out = opt("--out", ".")
    dpi = int(opt("--dpi", "110"))
    os.makedirs(out, exist_ok=True)
    path = src
    if src.startswith("http"):
        if not src.startswith("https://bs.napr.gov.ge/"):
            raise SystemExit("expected a https://bs.napr.gov.ge/GetBlob... link")
        req = urllib.request.Request(src.replace("[", "%5B").replace("]", "%5D"), headers={"User-Agent": "Mozilla/5.0"})
        data = urllib.request.urlopen(req, timeout=90).read()
        if not data.startswith(b"%PDF"):
            raise SystemExit("the registry did not return a PDF")
        path = os.path.join(out, "extract.pdf")
        with open(path, "wb") as f:
            f.write(data)
    doc = pymupdf.open(path)
    for i, page in enumerate(doc, 1):
        png = os.path.join(out, f"extract_p{i}.png")
        page.get_pixmap(dpi=dpi).save(png)
        print(f"--- page {i}: {png}")
        print(decode(page.get_text()).strip())


if __name__ == "__main__":
    main()
