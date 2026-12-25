# Sources

Every endpoint the tbilisi-* skills use, what it returns and what it refuses. Permit field names and status ids: `permit-fields.md`.

## Sources at a glance

| Need | Source | Access |
|---|---|---|
| Flat or parcel code, owner, area, liens | naprweb.reestri.gov.ge/_dea | public, no login |
| Parcel shapes and code labels | nv.napr.gov.ge/geoserver/ows (WMS GetMap) | public; GetFeatureInfo/WFS 403 |
| Permit filings and decisions | docs.tbilisi.gov.ge/architect/publicInformation.html | public, in-page API |
| Decision PDF | docs.tbilisi.gov.ge/ArchitectureResponseReport?documentId=<id> | public |
| One filing: decisions, signed applications, correspondence | docs.tbilisi.gov.ge/architect/public.html?docId=<id> (what tas.ge embeds) | public |
| Drawings (plans, sections, facades) | same page, form attachments | signed-in party to the filing only |
| Project facts, coordinates, code | korter.ge listing page | public |
| Building footprint, house numbers | Overpass API | public |
| Asking prices, rents | korter.ge, myhome.ge, ss.ge | public |

Outside these sources: the business registry (who owns a company), court records, a fresh paid extract, the technical inventory archive (interior drawings).

## Registry (naprweb)

- Search page fields: application number (12 digits, 88…), date range, person/organisation (name or id), address, cadastral code.
- Result opens `#/view/<appId>`; documents list has the extract ("ამონაწერი საჯარო რეესტრიდან") and status documents.
- Extract layout: header with code; "საკუთრების განყოფილება" (address, parcel ownership type, parcel area, buildings); "მესაკუთრეები" (basis document, owner, unit, area); "იპოთეკა"; "ვალდებულება" (ყადაღა/აკრძალვა, მოვალეთა რეესტრი). "რეგისტრირებული არ არის" = nothing registered.
- Render: `pymupdf.open(f)[0].get_pixmap(dpi=110).save(png)`.

## Registry map (WMS)

```
https://nv.napr.gov.ge/geoserver/ows?SERVICE=WMS&VERSION=1.1.1&REQUEST=GetMap
  &LAYERS=cite:LR_PARCELS,cite:LR_BUILDINGS&STYLES=&SRS=EPSG:4326
  &BBOX=<lon0>,<lat0>,<lon1>,<lat1>&WIDTH=<w>&HEIGHT=<h>&FORMAT=image/png&TRANSPARENT=false
```

- Highlight or locate one parcel: `LAYERS=cite:LR_PARCELS&TRANSPARENT=true&CQL_FILTER=CADCODE='<code>'` (URL-encode). Non-transparent pixels are the parcel; their centroid gives lat/lon.
- Labels: parcel codes in bold; buildings as `<no> (<floors>)`.
- Keep pixels square: width/height = (dLon · cos(lat)) / dLat. About 0.1 m/px reads well for one parcel.
- Needs a browser-like User-Agent. `maps.napr.gov.ge` has a broken certificate; do not use it.

## tas.ge (one filing in depth)

tas.ge is a thin shell around docs.tbilisi.gov.ge:

| tas.ge page | What it really loads |
|---|---|
| `?p=searchdocument&menuItemId=7104` ("სამსახურის პასუხის მოძებნა") | iframe of `docs.tbilisi.gov.ge/architect/publicInformation.html` - the same search and the same `DocumentManager.getDocsForPublicInfo` call as above |
| `?p=publicpage&documentId=<id>` | iframe of `docs.tbilisi.gov.ge/architect/public.html?docId=<id>` |

Cross-origin rules stop scripts on tas.ge from reading the iframe, so always open the docs.tbilisi.gov.ge URL itself. The search form sits inside the iframe; calling the API by cadastral code is faster than driving the form.

Public filing page, visible to a guest:

| Section | Content | Link pattern |
|---|---|---|
| პასუხები | decision numbers with dates, one per round | the final one matches the decision PDF (`ArchitectureResponseReport?documentId=<id>`) |
| ხელმოწერილი ფაილები | the application as e-signed at each submission (1 page: parcel, owner, nomenclature, stages, applicant, request text) | `esign.tbilisi.gov.ge/api/signature/download/file?fileId=<hex>` |
| შეტყობინებები | every message between the service and the applicant | `docs.tbilisi.gov.ge/ArchitectureViewMessage?messageId=<n>` (number inside `AR<n>MS` minus the leading 1) |
| თანდართული ფაილი | letters attached to a message, mostly other agencies' positions | `docs.tbilisi.gov.ge/DownloadServlet?downloadCase=2&attachedFileId=<n>` |
| სატიტულო ინფორმაცია | filing number and dates, decision, applicant, nomenclature, class calculator (K2 area, height, depth below ground, longest span, foundation type), parcel table with owner | text only |
| form fields below | names of the required attachments (general plan, floor plans, sections, facades, CAD, technical-economic table) | empty for a guest |

- All three link types download with a plain GET, no cookies. Drop the `_rnd` parameter.
- Several signed files = several submissions; each resubmission after a defect notice is signed again. The count of rounds is a quick measure of how hard the approval was.
- A message from the service that sets "15 სამუშაო დღე" is a defect notice; the reasons are in that PDF or in the matching decision.
- The calculator's "შენობის სიმაღლე" is the applicant's class input and can differ from the decision's "0.00 ნიშნულის ზევით". Quote the decision.
- Signed applications contain the applicant's personal number and home address. Do not copy those into a write-up.
- Drawings need a signed-in account that is party to the filing; the user logs in themselves and downloads from their own browser.

## OpenStreetMap (Overpass)

- `scripts/geocode.py` queries `addr:housenumber` inside a bounding box and filters by street or place text. Microdistrict blocks are tagged with `addr:place` (for example `გლდანი IV მ/რ`), streets with `addr:street`.
- Two public servers are tried in turn; either may refuse a request, so a failure on the first is normal.
- Building outlines and `building:levels` come from volunteers: treat floor counts as hints. The registry map's `<no> (<floors>)` label is the better source.

## Geometry

- Distance/bearing between two lat/lon: equirectangular is fine under 3 km (`dx = dLon·111320·cos(lat)`, `dy = dLat·111320`, bearing from north clockwise).
- Flat number → floor: needs flats per floor per entrance; give the consistent options and call it a guess.
