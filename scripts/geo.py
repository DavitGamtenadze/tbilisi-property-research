"""Distance and compass bearing from a subject point to one or more other points.

usage: python -I geo.py <lat> <lon> <lat2> <lon2> [<lat3> <lon3> ...]

Prints metres and bearing (degrees clockwise from north, with a 16-point compass name)
from the first point to each of the others. Flat-earth maths, fine under about 5 km.
"""
import math
import sys

NAMES = ["N", "NNE", "NE", "ENE", "E", "ESE", "SE", "SSE", "S", "SSW", "SW", "WSW", "W", "WNW", "NW", "NNW"]


def main():
    v = [float(a) for a in sys.argv[1:]]
    if len(v) < 4 or len(v) % 2:
        raise SystemExit(__doc__)
    lat, lon = v[0], v[1]
    for i in range(2, len(v), 2):
        dx = (v[i + 1] - lon) * 111320 * math.cos(math.radians(lat))
        dy = (v[i] - lat) * 111320
        bearing = math.degrees(math.atan2(dx, dy)) % 360
        print(f"{v[i]:.6f} {v[i + 1]:.6f}: {math.hypot(dx, dy):.0f} m at {bearing:.0f} deg ({NAMES[round(bearing / 22.5) % 16]})")


if __name__ == "__main__":
    main()
