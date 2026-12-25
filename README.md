# tbilisi-property-research

An agent skill for looking up official records on any property or construction project in Tbilisi, Georgia, from public sources:

- **Cadastral code** from an address, a listing page or the registry map
- **Public registry**: owner, area, basis document, mortgage, seizure
- **Parcel map** with cadastral codes and building footprints
- **Building permits**: every filing on a parcel or a whole block, with decision PDFs (height, areas, K1/K2/K3, customer, term)
- **One filing in depth** (tas.ge): every decision round, the signed applications, defect notices and agency letters
- **Surroundings**: what is approved nearby, with distance and direction

## Use

Copy the folder into your skills directory (for Claude Code: `~/.claude/skills/tbilisi-property-research/`). The workflow is in `SKILL.md`, endpoints and field names in `reference.md`.

The scripts also work on their own:

```
pip install pymupdf pillow numpy

# parcel map, 160 m around a point, one parcel highlighted
python scripts/parcel_map.py 41.75054 44.78690 out.png --code 01.12.08.037.135

# where is a parcel, relative to a point
python scripts/parcel_map.py --locate 01.12.08.037.096 --near 41.75054 44.78690

# permit decision by AR number
python scripts/decision.py AR11111510
```

`scripts/sweep.js` runs inside the permit database page (browser console or Playwright) and returns every filing for a list of codes or whole blocks.

`scripts/filing.js` runs on one filing's public page (`https://docs.tbilisi.gov.ge/architect/public.html?docId=<id>`, the page tas.ge embeds) and returns its header, decisions, signed applications and correspondence. Save the result and download everything it lists:

```
python scripts/fetch_files.py filing.json --out files --text
```

## Sources

naprweb.reestri.gov.ge, nv.napr.gov.ge, docs.tbilisi.gov.ge, tas.ge. All data is public; the site structure can change without notice.

Not legal advice. Get a fresh registry extract before signing anything.
