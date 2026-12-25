"""Download Tbilisi Architecture Service decisions and print their key fields.

usage: python -I decision.py <documentId or AR number> [...] [--out DIR] [--full]
documentId = AR number without the leading "AR1" (AR11111510 -> 1111510).
"""
import os
import re
import sys
import urllib.request

import pymupdf

URL = "https://docs.tbilisi.gov.ge/ArchitectureResponseReport?documentId="
KEYS = [
    "შედეგი", "გაცემის თარიღი", "ფუნქციური დანიშნულების", "მთავარი არქიტექტორ",
    "ორგანიზაცია", "დამკვეთ(ებ)ის სახელი", "მიწის ნაკვეთის ფართობი", "განაშენიანების ფართობი",
    "საერთო ფართობი", "საცხოვრებელი ფართობი", "საოფისე ფართობი", "კომერციული ფართობი",
    "საზაფხულო ფართობი", "ავტოსადგომის ფართობი", "სამშენებლო მოცულობა",
    "კონსტრუქციული სიმაღლე", "0.00 ნიშნულის ზევით", "0.00 ნიშნულის ქვევით",
    "კ1 ", "კ2 ", "კ3 ", "მშენებლობის ვადა",
]  # violations and defect reasons are free text: read them with --full


def doc_id(arg):
    m = re.fullmatch(r"(?i)AR1(\d+)", arg.strip())
    return m.group(1) if m else arg.strip()


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    full = "--full" in sys.argv
    out = "."
    if "--out" in sys.argv:
        out = sys.argv[sys.argv.index("--out") + 1]
        args.remove(out)
    os.makedirs(out, exist_ok=True)
    sys.stdout.reconfigure(encoding="utf-8")
    for arg in args:
        did = doc_id(arg)
        path = os.path.join(out, did + ".pdf")
        try:
            req = urllib.request.Request(URL + did, headers={"User-Agent": "Mozilla/5.0"})
            data = urllib.request.urlopen(req, timeout=60).read()
        except Exception as e:  # HTTP 500 = no decision published
            print("=====", did, "no decision available:", e)
            continue
        if not data.startswith(b"%PDF"):
            print("=====", did, "not a PDF (no decision published)")
            continue
        with open(path, "wb") as f:
            f.write(data)
        text = "\n".join(p.get_text() for p in pymupdf.open(path))
        print("=====", did, path, len(text), "chars")
        if full:
            print(text)
            continue
        seen = set()
        parts = [" ".join(x.split()) for x in re.split(r"\n|•", text)]
        for i, line in enumerate(parts):
            if line.endswith(":") and i + 1 < len(parts):
                line += " " + parts[i + 1]
            if line and line not in seen and any(k in line for k in KEYS):
                seen.add(line)
                print("  ", line[:260])


if __name__ == "__main__":
    main()
