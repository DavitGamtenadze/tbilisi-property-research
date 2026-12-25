---
name: tbilisi-permit-sweep
description: Pull every building-permit filing and decision for a parcel, a project or a whole cadastral block from the Tbilisi Architecture Service database, and read the history - what is permitted, each amendment, height and area drift, defect notices, violations, who the customer is. Use when the user asks about a "ნებართვა", whether a building is legal or approved, what changed in a project, or gives an AR number.
---

# Permit sweep

Source: `https://docs.tbilisi.gov.ge/architect/publicInformation.html`, the Architecture Service's public search. Public, no sign-in. The page's own API answers exact cadastral codes only, so a sweep is a list of codes.

Field names, status ids and the reading guide: `reference/permit-fields.md`, at the repository root (in a flat skills-directory install: inside the `tbilisi-property-research` skill folder).

## Steps

1. **List the codes.** The subject parcel, every sibling parcel of the same project, and predecessor codes if known. For a neighbourhood, whole blocks: every parcel `…<block>.001` to `.480`.

2. **Sweep.** Open the search page in a browser tool. Paste `scripts/sweep.js` into the page with `CODES` or `BLOCKS` edited, and save the result to a JSON file. A whole block takes about ten seconds. Check `errors` in the result and re-run those codes.

3. **Order the filings by date** and write one line each: AR number, date, action (new construction, amendment, demolition, reconstruction, term extension), stages requested, status.

4. **Read every decision.** `python -I scripts/decision.py <AR number or documentId> [...] --out <dir>` downloads each decision PDF and prints height, areas, K1/K2/K3, customer, architect and term. `--full` prints the whole text: use it for refusals and defect notices, where the reason is prose. "no decision available" means none is published yet.

5. **Build the version table.** One column per approved version, rows: height above ground, total area, residential, office, commercial, parking, K2, term end, customer. This table is the finding.

6. **State the current right to build**: the newest version whose stages include "მშენებლობის ნებართვა" with status approved, and its term end. Anything newer that has only "პროექტის შეთანხმება", or is still in review, is not buildable yet.

## What to look for

- **Agreed versus permitted.** Drawings can be agreed months before the permit. Sales material usually shows the newest drawings.
- **Drift.** Residential area up, office or parking down, height up, K2 up. Each step is legal on its own; the sum is what the buyer gets.
- **Function change.** "მრავალფუნქციური" turning into "მრავალბინიანი საცხოვრებელი" after a change of land-use conditions converts offices to flats.
- **Customer.** The company or person named in each decision, with tax ID, against the brand on the sales site. A change of customer between versions is a handover of the project.
- **Defect notices and violations.** A decision that returns the filing and asks for a violation act, a fine receipt or an expert conclusion means work was done against the approved project.
- **Terms.** A term that has ended with no extension filing, or repeated extensions.
- **Left unreviewed.** The applicant did not fix defects in time; the request is dead and must be refiled.
- **Objections.** Neighbours can file as interested parties; these appear as notices on the parcel.

## Limits of this source

- Floor counts and flat counts are absent. Estimate floors from height and say so.
- The commissioning act ("ექსპლუატაციაში მიღება") is not here; the registry shows the result when flats get individual registrations.
- Filings stay under the code they were filed on. A project with a thin history has probably been renumbered.

Done when every filing on the codes is listed with its status, every decision is read, the version table is built, and the current right to build is stated with its term.
