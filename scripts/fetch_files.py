"""Download files listed by filing.js (signed applications, messages, attachments) and summarise them.

usage: python -I fetch_files.py filing.json [--out DIR] [--text]
       python -I fetch_files.py <url> [<url> ...] [--out DIR] [--text]

filing.json is the saved result of scripts/filing.js. --text prints the first lines of each PDF.
"""
import json
import os
import re
import sys
import urllib.request

import pymupdf

ALLOWED = ("https://esign.tbilisi.gov.ge/", "https://docs.tbilisi.gov.ge/")


def urls_from(arg):
    if arg.startswith("http"):
        return [("file", arg)]
    with open(arg, encoding="utf-8") as f:
        data = json.load(f)
    out = [("signed_" + re.sub(r"\D", "", s.get("signedAt", ""))[:12], s["url"]) for s in data.get("signed", [])]
    for m in data.get("messages", []):
        out.append(("msg_" + m.get("no", ""), m["url"]))
        if m.get("attachment"):
            out.append(("att_" + m.get("no", ""), m["attachment"]))
    return out


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    out = "."
    if "--out" in sys.argv:
        out = sys.argv[sys.argv.index("--out") + 1]
        args.remove(out)
    show = "--text" in sys.argv
    os.makedirs(out, exist_ok=True)
    sys.stdout.reconfigure(encoding="utf-8")
    n = 0
    for arg in args:
        for name, url in urls_from(arg):
            if not url.startswith(ALLOWED):
                print("skip (unexpected host):", url)
                continue
            n += 1
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
                data = urllib.request.urlopen(req, timeout=180).read()
            except Exception as e:
                print(f"{name}: failed: {e}")
                continue
            ext = ".pdf" if data.startswith(b"%PDF") else ".zip" if data.startswith(b"PK") else ".bin"
            path = os.path.join(out, f"{n:02d}_{name}{ext}")
            with open(path, "wb") as f:
                f.write(data)
            line = f"{path}  {len(data) // 1024} KB"
            if ext == ".pdf":
                doc = pymupdf.open(path)
                sizes = sorted({(round(p.rect.width), round(p.rect.height)) for p in doc})
                line += f"  {len(doc)} page(s) {sizes[:3]}"
                if show:
                    line += "\n    " + " | ".join(doc[0].get_text().split("\n"))[:600]
            print(line)


if __name__ == "__main__":
    main()
