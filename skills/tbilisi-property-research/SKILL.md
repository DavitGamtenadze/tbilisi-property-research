---
name: tbilisi-property-research
description: Entry point for any question about a property, building or construction project in Tbilisi, Georgia. Use when the user gives an address, a cadastral code, a developer or listing link, or an AR filing number and wants records, status, surroundings, or a buy decision, and it is unclear which tbilisi-* skill applies.
---

# Tbilisi property research

Every question reduces to one key, the **cadastral code**. Get the code, pull the public sources that the question needs, then report. Each stage is its own skill; this one routes.

## Route

| The user wants | Skill |
|---|---|
| The code for an address, building, flat or listing | `tbilisi-cadastral-code` |
| Owner, area, mortgage, seizure ("ამონაწერი") | `tbilisi-registry-extract` |
| What is permitted on a parcel, amendments, violations ("ნებართვა") | `tbilisi-permit-sweep` |
| Why one filing took months, defect notices, the correspondence (tas.ge) | `tbilisi-filing-file` |
| What is being built nearby, what will block the view | `tbilisi-surroundings` |
| "Should I buy this", new build or resale | `tbilisi-buy-check` |
| A written report or a Georgian explainer page | `tbilisi-report` |

A full check of one property runs them in that order. A narrow question runs only its row, plus `tbilisi-cadastral-code` first when no code is known.

## Shared material

Paths are relative to the repository root, two levels above this file. In a flat skills-directory install (`install.sh`), `scripts/` and `reference/` sit inside this skill's own folder.

- `scripts/`: `geocode.py`, `parcel_map.py`, `geo.py`, `extract.py`, `decision.py`, `fetch_files.py` (Python, run with `python -I`), and `sweep.js`, `filing.js` (run inside a browser page).
- `reference/sources.md`: every endpoint, what it returns, what it refuses.
- `reference/permit-fields.md`: status ids, decision fields, how to read a permit history.
- `reference/glossary.md`: Georgian planning and registry terms in plain words.

Python needs `pymupdf`, `pillow`, `numpy`. The browser steps need a tool that can run JavaScript in a page (Playwright MCP or similar).

## Ground rules for every tbilisi-* skill

- **Date every fact.** An extract or a sweep is a snapshot; state the date it was pulled.
- **Label estimates.** Floor from a flat number, parking spaces from square metres, view direction, distances from geocoding: say "estimate" and how it was made.
- **Name what was not checked.** Business registry, courts, a fresh paid extract, the commissioning act, interior drawings.
- **Keep personal numbers out.** Registry pages and signed applications show ID numbers and home addresses. Use names of owners and applicants only as far as the question needs.
- **Leave sign-in and payment to the user.** Fresh extracts, cadastral plans and drawings behind an account are theirs to order or open.
- **Be gentle with the servers.** One sweep per question, 16 to 20 parallel requests at most.

Done when the reply states the code, what each source says with its date, what could not be checked, and where the evidence files are.
