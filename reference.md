# Reference

## Sources at a glance

| Need | Source | Access |
|---|---|---|
| Flat or parcel code, owner, area, liens | naprweb.reestri.gov.ge/_dea | public, no login |
| Parcel shapes and code labels | nv.napr.gov.ge/geoserver/ows (WMS GetMap) | public; GetFeatureInfo/WFS 403 |
| Permit filings and decisions | docs.tbilisi.gov.ge/architect/publicInformation.html | public, in-page API |
| Decision PDF | docs.tbilisi.gov.ge/ArchitectureResponseReport?documentId=<id> | public |
| Signed drawings | tas.ge/?p=publicpage&documentId=<id> | login (the user's own session) |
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

## tas.ge

Same documents with attachments. Search: `?p=searchdocument&menuItemId=7104`. Public page per filing: `?p=publicpage&documentId=<id>`. Signed files download only for a logged-in user; downloads run from the docs.tbilisi.gov.ge origin with that session, so work in the user's own browser tab.

## Geometry

- Distance/bearing between two lat/lon: equirectangular is fine under 3 km (`dx = dLon·111320·cos(lat)`, `dy = dLat·111320`, bearing from north clockwise).
- Flat number → floor: needs flats per floor per entrance; give the consistent options and call it a guess.
