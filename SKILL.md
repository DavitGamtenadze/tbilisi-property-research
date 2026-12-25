---
name: tbilisi-property-research
description: Find official records for any property, building or construction project in Tbilisi - cadastral code, owner and liens (public registry), parcel map, building permits and amendments (tas.ge / docs.tbilisi.gov.ge), and what is being built around it. Use when the user gives an address, a cadastral code, a developer site, a korter/myhome link or an AR number and asks for the "საკადასტრო", "ამონაწერი", "გეგმა", "ნებართვა", status, surroundings, who builds it or whether to buy.
---

# Tbilisi property research

Every question reduces to one key: the **cadastral code**. Get it first, then pull the three public sources, then write up. Endpoints, field names and status ids: `reference.md`. Scripts are in `scripts/`.

Done when the answer states the code, what each source says with its date, what could not be checked, and the files saved.

## 1. Get the cadastral code

Code shape: `zone.sector.block.parcel` (`01.12.08.037.135`); a flat adds `.building.unit` (`….01.036`).

Try in this order, stop at the first hit:
1. **Given** by the user, or printed on a korter.ge page ("Cadastral number", plus lat/lng in the page source).
2. **Registry search by address** (step 2 below): type the address the way the registry writes it (`გლდანის 4 მ/რ, კორპ N12, ბინა N5`). Returns the full flat code.
3. **Map**: geocode the building, render the registry map there and read the parcel label.
   - Geocode with Overpass (`addr:housenumber` inside a bbox) - Nominatim rarely knows microdistrict buildings. Use Python `urllib`, not curl, for Georgian text on Windows.
   - `python -I scripts/parcel_map.py <lat> <lon> out.png` draws parcels with their codes; add `--code <code>` to highlight one. Read the image.
   - Flat code is usually `<parcel>.01.<flat no, 3 digits>`; confirm it in the registry before stating it.

## 2. Public registry (owner, area, liens)

`https://naprweb.reestri.gov.ge/_dea/#/search` in a browser tool (Playwright). No login. Fill "საკადასტრო კოდი" (or address, or person/organisation) and submit; open the application; "მომზადებული დოკუმენტები" holds the extract PDF (opens `bs.napr.gov.ge/GetBlob?...`, fetch with `curl -g`).

- Older extracts use a legacy font: text extraction is gibberish. Render the page to PNG and read the image.
- Report: owner, area, basis document, registration date, mortgage, seizure, debtor registry.
- An extract is a snapshot of its date. The number of applications on the code tells you whether anything was registered later. Always say the extract date and advise a fresh one before signing.
- Interior floor plans are not public. The technical archive drawing can only be requested by the owner. Say so; offer the parcel plan, and for standard Soviet series look for the typical-series layout.
- The page shows personal ID numbers. Do not repeat them in a reply or send them to another service.

## 3. Permits (what is approved, what changed, violations)

`https://docs.tbilisi.gov.ge/architect/publicInformation.html` in a browser tool, then call the page's own API - exact cadastral code only:

1. One parcel: paste `scripts/sweep.js` into the page (Playwright `browser_evaluate`) with the code list; save big results to a file.
2. Surroundings: enumerate the whole block (`….037.001`-`.480`) and neighbouring blocks, 16-20 workers. Keep rows that have a decision.
3. Each decision: `python -I scripts/decision.py <documentId> [...]` downloads the decision PDF and prints height, areas, K1/K2/K3, customer, architect, term. `documentId` = AR number without the leading `AR1`. HTTP 500 = no decision published yet. Add `--full` to read refusals and defect notices, whose reasons are free text.
4. Read the status of each filing (ids in reference.md): approved, refused, defect notice, left unreviewed, in review.
5. One filing in depth - tas.ge "სამსახურის პასუხის მოძებნა". No login needed for what follows.
   - tas.ge is only a shell: its search page and each filing page are iframes of docs.tbilisi.gov.ge. Skip the shell and open `https://docs.tbilisi.gov.ge/architect/public.html?docId=<documentId>` directly.
   - Run `scripts/filing.js` in that page and save the result: header (filing date, due date, decision, applicant), class calculator (height, K2 area, depth, foundation type), parcels with owners, every decision number, signed applications, and the full correspondence with links.
   - `python -I scripts/fetch_files.py filing.json --out <dir> --text` downloads the signed applications, messages and attachments (plain HTTPS, no session).
   - What the files are: **signed applications** carry the applicant's own request text (what they say changed and why); **messages from the service** are the defect notices and deadlines; **attachments** are letters from other agencies (transport, environment, heritage). Read them in date order to see why a filing took months or was sent back.
   - The drawings themselves (floor plans, sections, facades, CAD) are form attachments that a guest does not see: the page lists the field names with no files. They open only for a signed-in party to the filing. Say that; do not promise plans from this source.

What to pull out of a permit history:
- **Agreed vs permitted.** "პროექტის შეთანხმება" approves drawings only; building rights start with "მშენებლობის ნებართვა". Compare what is sold with the last version that has a permit.
- **Drift.** Line up every version: height above ground, residential / office / parking area, K2, term end. Growth in flats with shrinking parking is the usual pattern.
- **Who.** Customer and tax id in the decision versus the brand that sells. Co-ownership ("თანასაკუთრება") of the land.
- **Trouble.** Defect notices citing work done against the approved project, fines, refusals, expired terms.

## 4. Surroundings

Locate each neighbouring parcel with `parcel_map.py --locate`, compute distance and bearing from the subject, and report only what matters to it: height, distance, direction, status, term. State when a location is approximate.

## 5. Write up

- Answer in the user's language; explain each Georgian planning term once, in plain words.
- Lead with the verdict, then a small table per source, then "not checked".
- Mark every estimate as an estimate (parking spaces from m², floor from flat number, view direction).
- Asking prices come from listings: say how many listings and that condition is unknown.
- Save evidence in a named folder: extract PDF, parcel plan PNG, sweep JSON, notes.

## Notes

- Fresh extracts and cadastral plans are paid registry services; the user orders them.
- WMS `GetFeatureInfo` and WFS return 403. Use `GetMap` labels and `CQL_FILTER`. One sweep, modest concurrency.
