# Reference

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

Not checked by this skill unless asked: business registry (who owns a company), court cases, fresh paid extract.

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

## Permit database (docs.tbilisi.gov.ge)

```js
DocumentManager.getDocsForPublicInfo(
  { naprCadCode, fromDate: null, toDate: null, applicationId: 2,
    docStatusIds: [1,2,5,6,7,9,11,12,20,21,25,26,27,28], start: 0, limit: 200 },
  { callback: (r) => r.source, errorHandler })
```

Row fields: `documentNo` (AR…), `documentId`, `documentStatusId`, `createDateStr`, `address`, `responseText` (HTML), `cachedInfo` (XML with `actionName`, `categoryName`, `className`, `stadiums`).

Status ids seen: 1 approved · 2 refused · 5 in review · 7 defect notice (შუალედური) · 11 left unreviewed · 6, 9 unknown (9 seen on a filing awaiting decision).

Stages (`stadiums`): პროექტის შეთანხმება = drawings agreed; მშენებლობის ნებართვა = permit. A row with only the first gives no right to build.

Decision PDF fields: შედეგი, გაცემის თარიღი, ფუნქციური დანიშნულება, ორგანიზაცია + საიდენტიფიკაციო კოდი (customer, designer), მთავარი არქიტექტორი, მიწის ნაკვეთის ფართობი, საერთო / საცხოვრებელი / საოფისე / კომერციული / საზაფხულო / ავტოსადგომის ფართობი, სამშენებლო მოცულობა, კონსტრუქციული სიმაღლე, 0.00 ნიშნულის ზევით / ქვევით, კ1, კ2, კ3, მშენებლობის ვადა.

- Constructive height includes the underground part. Compare buildings on "0.00 ნიშნულის ზევით".
- K1 footprint share, K2 floor area ÷ parcel area, K3 green share.
- Floor and flat counts are not in decisions. Parking spaces ≈ parking m² ÷ 28-30 (estimate; say so).
- Parcels get merged and renumbered: a project's history may sit under predecessor codes named in the first decision. Old filings keep the old code.
- Commissioning acts are not in this database.

## tas.ge (one filing in depth)

tas.ge is a thin shell around docs.tbilisi.gov.ge:

| tas.ge page | What it really loads |
|---|---|
| `?p=searchdocument&menuItemId=7104` ("სამსახურის პასუხის მოძებნა") | iframe of `docs.tbilisi.gov.ge/architect/publicInformation.html` - the same search and the same `DocumentManager.getDocsForPublicInfo` call as above |
| `?p=publicpage&documentId=<id>` | iframe of `docs.tbilisi.gov.ge/architect/public.html?docId=<id>` |

Cross-origin rules stop scripts on tas.ge from reading the iframe, so always open the docs.tbilisi.gov.ge URL itself. The search form (inside the iframe) takes filing number, date range, cadastral code, address and status; searching by cadastral code through the API is faster than driving the form.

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

## Geometry

- Distance/bearing between two lat/lon: equirectangular is fine under 3 km (`dx = dLon·111320·cos(lat)`, `dy = dLat·111320`, bearing from north clockwise).
- Flat number → floor: needs flats per floor per entrance; give the consistent options and call it a guess.
