---
name: tbilisi-cadastral-code
description: Find the cadastral code ("საკადასტრო კოდი") of a parcel, building or flat in Tbilisi from an address, a house or block number, a listing page, coordinates or a map. Use before any registry or permit lookup when the code is not given, or to check a code someone quoted.
---

# Cadastral code

Shape: `zone.sector.block.parcel`, for example `01.12.08.037.135`. Zone `01` is Tbilisi. A unit inside a building adds `.building.unit`: `01.11.12.002.013.01.036` is flat 36 in building 01 on parcel 013.

Scripts live in `scripts/` at the repository root (in a flat skills-directory install: inside the `tbilisi-property-research` skill folder).

## Steps

Take the first route that applies. Every route ends with the same confirmation.

1. **Listing page.** korter.ge project pages print "Cadastral number" under project characteristics, and carry `"lat"` / `"lng"` in the page source. Developer sites sometimes print it in the footer or the documents section.

2. **Registry search by address.** Open `https://naprweb.reestri.gov.ge/_dea/#/search` and fill "უძრავი ნივთის მისამართი" the way the registry writes addresses:
   - microdistrict blocks: `გლდანის 4 მ/რ, კორპ N12, ბინა N5`
   - streets: `ერისთავის ქ. N40`
   Each result row shows address and applicant; opening one shows the full code. Try a shorter string when nothing comes back: the search matches substrings, and spelling of "მ/რ", "კორპ", "N" varies.

3. **Map.** When the address search fails:
   - `python -I scripts/geocode.py <number> --place <district or street>` finds the building in OpenStreetMap by its house or block number and prints coordinates. Georgian letters in numbers matter (`109ბ`).
   - `python -I scripts/parcel_map.py <lat> <lon> map.png` renders the registry map around that point: parcel codes in bold, buildings hatched and labelled `<building no> (<floors>)`, a red cross at the point. Read the image and take the code of the parcel under the cross.
   - A flat's code is usually `<parcel>.<building, 2 digits>.<flat, 3 digits>`. Treat that as a guess until confirmed.

4. **Confirm.** Search the code in the registry (`tbilisi-registry-extract` step 1). The result must show the expected address. For a parcel, `parcel_map.py <lat> <lon> out.png --code <code>` must paint the parcel you mean.

## Traps

- **Merged and split parcels.** New developments are assembled from older parcels and renumbered. Old permit filings stay under the old codes; the first decision on the new code names its predecessors.
- **One building, several parcels.** A complex sold under one name often sits on several parcels, one per block or phase. Collect all of them.
- **Courtyard co-ownership.** Soviet-era blocks share one parcel with garages and annexes; the parcel is "თანასაკუთრება" of all flat owners.
- **Nominatim** knows streets but rarely microdistrict block numbers. Use it for street addresses, Overpass for block numbers.

Done when a code is stated together with how it was confirmed (registry address match, map highlight, or both), or the reply says plainly that it is unconfirmed and why.
