# tbilisi-property-research

Agent skills for researching any property or construction project in Tbilisi, Georgia, from public records. Give the agent an address, a cadastral code, a listing link or a permit number, and it works out who owns the place, what is permitted there, how the project has changed, what is rising around it, and whether the records support buying it.

Everything comes from public sources: the public registry, the registry's parcel map, the Tbilisi Architecture Service permit database (the data behind tas.ge) and OpenStreetMap.

## Skills

| Skill | What it does |
|---|---|
| [tbilisi-property-research](skills/tbilisi-property-research/SKILL.md) | Entry point. Routes a question to the skills below and holds the shared rules. |
| [tbilisi-cadastral-code](skills/tbilisi-cadastral-code/SKILL.md) | Finds the cadastral code of a parcel, building or flat from an address, listing or map. |
| [tbilisi-registry-extract](skills/tbilisi-registry-extract/SKILL.md) | Reads the registry: owner, area, basis document, mortgage, lien, seizure, registration history. |
| [tbilisi-permit-sweep](skills/tbilisi-permit-sweep/SKILL.md) | Pulls every permit filing and decision for a parcel or a whole block and reads the version history. |
| [tbilisi-filing-file](skills/tbilisi-filing-file/SKILL.md) | Opens one filing in full through tas.ge: decision rounds, signed applications, defect notices, agency letters. |
| [tbilisi-surroundings](skills/tbilisi-surroundings/SKILL.md) | Finds what is approved or planned nearby, with distance, direction, height and effect. |
| [tbilisi-buy-check](skills/tbilisi-buy-check/SKILL.md) | Due-diligence verdict for an off-plan or resale purchase, with questions for the seller. |
| [tbilisi-report](skills/tbilisi-report/SKILL.md) | Writes it up: chat answer, notes file, or a one-page explainer with timeline, charts and map. |

## Reference

- [reference/sources.md](reference/sources.md): every endpoint, what it returns, what it refuses.
- [reference/permit-fields.md](reference/permit-fields.md): search API, status ids, decision fields, how to read a permit history.
- [reference/glossary.md](reference/glossary.md): Georgian registry and planning terms in plain words.

## Scripts

```
pip install pymupdf pillow numpy
```

| Script | Use |
|---|---|
| `scripts/geocode.py 109ბ --place გლდანი` | find a building by house or block number (OpenStreetMap) |
| `scripts/parcel_map.py 41.75054 44.78690 out.png --code 01.12.08.037.135` | registry parcel map around a point, one parcel highlighted |
| `scripts/parcel_map.py --locate 01.12.08.037.096 --near 41.75054 44.78690` | where a parcel is: centroid, distance, bearing |
| `scripts/geo.py 41.75054 44.78690 41.74458 44.78412` | distance and compass bearing between points |
| `scripts/extract.py "<GetBlob url>" --out dir` | save a registry extract, render pages, decode the legacy font |
| `scripts/decision.py AR11111510` | download a permit decision and print height, areas, K1/K2/K3, customer, term |
| `scripts/fetch_files.py filing.json --out dir --text` | download a filing's signed applications, messages and attachments |
| `scripts/sweep.js` | in the permit search page: every filing for a list of codes or whole blocks |
| `scripts/filing.js` | in one filing's public page: header, decisions, signed files, correspondence |

The two `.js` files run inside a browser page (console or a browser automation tool); each file's first lines say which page.

## Install

As a Claude Code plugin:

```
/plugin marketplace add DavitGamtenadze/tbilisi-property-research
/plugin install tbilisi-property-research@tbilisi-property-research
```

Or clone the repository and run `sh install.sh [skills-dir]` (default `~/.claude/skills`): it copies each skill and puts `scripts/` and `reference/` inside the `tbilisi-property-research` folder.

## Scope and limits

- Interior floor plans and signed drawings are not public. The registry and the permit database show everything else.
- The business registry, court records and paid fresh extracts are outside these sources.
- Site structure can change without notice. Each script fails loudly when a server stops answering as expected.
- Research support, not legal advice. Get a fresh registry extract and a lawyer's review before signing.
