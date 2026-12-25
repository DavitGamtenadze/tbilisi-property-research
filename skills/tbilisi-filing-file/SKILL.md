---
name: tbilisi-filing-file
description: Open one Tbilisi Architecture Service filing in full through tas.ge - every decision round, the signed applications with the applicant's own request text, defect notices, deadlines, and letters from other agencies. Use when the user asks what tas.ge says about a filing, why an approval took long or was returned, what exactly a developer asked for, or wants the documents of an AR number.
---

# Filing file (tas.ge)

tas.ge is a shell. Its search page ("სამსახურის პასუხის მოძებნა") and each filing page are iframes of docs.tbilisi.gov.ge, and scripts on tas.ge cannot read inside them. Work on the embedded page directly:

`https://docs.tbilisi.gov.ge/architect/public.html?docId=<documentId>`

`documentId` is the AR number without its leading `AR1` (AR11111510 becomes 1111510). Public, no sign-in. Find AR numbers with `tbilisi-permit-sweep`.

Scripts are in `scripts/` at the repository root (in a flat skills-directory install: inside the `tbilisi-property-research` skill folder). Link patterns: `reference/sources.md`.

## Steps

1. **Open the page** in a browser tool and run `scripts/filing.js`. Save the result as `filing.json`. It returns:
   - filing number, filing date, due date, decision, applicant
   - nomenclature: function, class, action, stages
   - class calculator: K2 area, height, depth below ground, longest span, foundation type, lifts
   - parcels with address, area and registered owner
   - `decisions`: one decision number and date per review round
   - `signed`: one e-signed application per submission
   - `messages`: the whole correspondence, each with sender, recipient, date, link and attachment

2. **Download.** `python -I scripts/fetch_files.py filing.json --out <dir> --text` saves every signed application, message and attachment and prints the first lines of each.

3. **Read in date order** and build the timeline:

   | File | What it tells you |
   |---|---|
   | signed application | the applicant's request in their own words: what is being built, what changed since the last version and why |
   | message from the service | defect notice, its deadline ("15 სამუშაო დღე"), or the final answer |
   | message from the applicant | their reply, requests for more time |
   | attachment | another agency's position: transport, environment, cultural heritage, utilities |

4. **Report** the number of rounds, what each defect notice demanded, which agencies weighed in and what they required, and how the request text changed between submissions.

## Reading it right

- **Rounds.** Eight decisions on one filing means seven returns before approval. Count them; it measures how contested the project was.
- **Request text is a claim.** "პროექტი არ შეცვლილა" in an application is the applicant's statement; the decision's figures are the record.
- **Calculator height** is the applicant's class input. Quote heights from the decision PDF (`decision.py`), which separates above and below ground.
- **Owner column.** The parcel table shows the registered landowner at filing time, which can differ from the customer in the decision and from the selling brand.
- **Agency letters** often carry the conditions that matter to neighbours: access roads, tree removal, parking counts.

## Limits of this source

- **Drawings.** Floor plans, sections, facades, the general plan and CAD files are form attachments. A guest sees the field names and no files. They open for a signed-in party to the filing; the user signs in and downloads them in their own browser.
- Signed applications show the applicant's personal number and home address. Leave both out of any write-up.

Done when `filing.json` and every listed file are saved, and the reply gives the timeline of rounds with what each one demanded.
