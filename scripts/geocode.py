"""Find a building in Tbilisi by house or block number, using OpenStreetMap (Overpass).

usage: python -I geocode.py <number> [--place TEXT] [--bbox S,W,N,E]

<number> is the house or block number as written on the building: 109ბ, 40, 3a.
--place keeps results whose street or place tag contains TEXT (Georgian or Latin),
for example --place გლდანი or --place ერისთავ.
Default bbox covers the whole city. Prints lat lon, tags and levels for each hit.
"""
import json
import sys
import urllib.parse
import urllib.request

HOSTS = ["https://overpass-api.de/api/interpreter", "https://overpass.kumi.systems/api/interpreter"]
CITY = "41.60,44.65,41.86,45.02"


def opt(name, default=None):
    if name in sys.argv:
        return sys.argv[sys.argv.index(name) + 1]
    return default


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    number = sys.argv[1]
    place = (opt("--place") or "").lower()
    bbox = opt("--bbox", CITY)
    q = f'[out:json][timeout:60];nwr["addr:housenumber"~"^{number}$",i]({bbox});out center tags;'
    data = None
    for host in HOSTS:
        try:
            req = urllib.request.Request(host, data=urllib.parse.urlencode({"data": q}).encode(),
                                         headers={"User-Agent": "tbilisi-property-research/1.0"})
            data = json.load(urllib.request.urlopen(req, timeout=90))
            break
        except Exception as e:
            print("overpass failed:", host, e, file=sys.stderr)
    if data is None:
        raise SystemExit("no Overpass server answered; try again later")
    hits = 0
    for e in data.get("elements", []):
        t = e.get("tags", {})
        where = " ".join(v for k, v in t.items() if k.startswith("addr:") or k == "name")
        if place and place not in where.lower():
            continue
        c = e.get("center") or e
        hits += 1
        print(f'{c["lat"]:.6f} {c["lon"]:.6f}  {where}  levels={t.get("building:levels", "?")}  osm={e["type"]}/{e["id"]}')
    if not hits:
        print("no building with that number" + (f" matching '{place}'" if place else "") +
              "; try without --place, a different spelling (109ბ / 109b), or geocode the street instead")


if __name__ == "__main__":
    main()
