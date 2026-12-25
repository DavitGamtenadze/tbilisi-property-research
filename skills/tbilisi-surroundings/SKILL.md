---
name: tbilisi-surroundings
description: Find what is approved, under construction or planned around a property in Tbilisi, with distance, direction and height - neighbouring towers, demolitions, kindergartens, warehouses - and what that means for view, sun and traffic. Use when the user asks about the surroundings, the neighbours, what will be built next door, or whether a view will be blocked.
---

# Surroundings

The method: sweep the cadastral blocks around the subject, keep the filings that change the skyline, place each one on the map, and rank by what the subject will actually feel.

Scripts are in `scripts/` at the repository root (in a flat skills-directory install: inside the `tbilisi-property-research` skill folder).

## Steps

1. **Fix the subject point**: latitude and longitude of the building (listing page source, `geocode.py`, or `parcel_map.py --locate <code> --near <lat> <lon>`), and for a flat, its floor height above ground (floor number times about 3 m) and the direction its windows face if known.

2. **Choose the blocks.** Render a wide map: `python -I scripts/parcel_map.py <lat> <lon> wide.png --span 600`. Read the block prefixes (`01.12.08.037`, `.036`, …) of every parcel inside the radius that matters: 150 m for sun and noise, 300 m for view, further only along the direction the flat faces.

3. **Sweep them** with `scripts/sweep.js` (`BLOCKS`, `SINCE` set five to seven years back) as in `tbilisi-permit-sweep`. Hundreds of parcels return thousands of rows.

4. **Filter to what changes the skyline**: class III and IV filings, actions "ახალი მშენებლობა", "რეკონსტრუქცია", "დემონტაჟი", and land-use conditions for class IV objects. Drop interior works, signage, fences, and class I or II annexes unless they touch the subject's boundary.

5. **Read the decisions** (`decision.py`) for each survivor: height above ground, total area, K2, function, customer, term end, status.

6. **Place each one.** `python -I scripts/parcel_map.py --locate <code> --near <lat> <lon> --span 800` prints the parcel centroid with distance and bearing from the subject. `geo.py` does the same for any pair of coordinates.

7. **Rank by impact**, nearest and tallest first, and for each say what it does to the subject:
   - **Blocks view or sun**: it lies within the flat's facing sector, and its height above ground exceeds the flat's floor height. Give the angle it rises above the horizon: `atan((its height - flat height) / distance)`.
   - **Construction nuisance**: within about 150 m with a term still running. Give the term end.
   - **Changes the area**: schools, kindergartens, retail, warehouses, road works. Say which way it cuts.
   - **Too far to matter**: say so in one line and move on.

## Reading it right

- **Demolition filings come first.** A demolition permit on an old low building is the earliest sign of a tower; the construction filing follows on the same or a renumbered parcel.
- **Land-use conditions ("გაპი")** for a class IV object show intent a year or more before any drawings.
- **Approved is not built**, and "left unreviewed" is not cancelled: the owner can refile.
- **Zoning caps K2**; an approved K2 far above the neighbours signals a special agreement and a likely precedent for the next parcel.
- **Empty or industrial parcels** next door with no filings are an open risk, not a guarantee of open sky. Say who owns them if the registry shows it.
- Locations from street geocoding are approximate; centroids from the parcel map are good to a few metres.

Done when every skyline-changing filing inside the chosen radius is listed with distance, bearing, height, status and term, each with a one-line effect on the subject, and the radius and date range of the sweep are stated.
