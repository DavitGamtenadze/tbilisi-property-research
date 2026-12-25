# Permit fields

The Architecture Service search API, its row fields and status ids, the fields of a decision PDF, and how to read a permit history.

## Search API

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

## Reading a permit history

A project's record is a chain of filings. The usual order:

1. Land-use conditions (გაპი) for the parcel, sometimes amended later to change the function.
2. Preliminary sketch (ესკიზი), optional.
3. Agreement of the architectural project, often filed together with the permit request.
4. Construction permit with a term.
5. Amendments: each is a new agreement, then a new permit. Between the two, the old permit is the only right to build.
6. Term extensions.
7. Commissioning, recorded elsewhere.

Side filings on the same parcel: demolition of what stood there, reconstruction of buildings that stay, piling or pit works, objections from neighbours, corrections of technical errors in earlier orders, change of the customer named in an order.

Build one table with a column per approved version and these rows: decision date, order number, height above ground, total area, residential, office, commercial, parking, K2, term end, customer. Read across each row:

| Pattern | Reading |
|---|---|
| height and residential area step up version by version | the project is being enlarged while it sells |
| office area collapses, residential jumps, function renamed | offices converted to flats after a change of land-use conditions |
| parking area falls while flats rise | parking was traded for sellable area |
| K2 above the zone's usual figure | approved by special agreement; expect the neighbours to ask for the same |
| newest version has agreement only | sales material may show something not yet buildable |
| filing returned asking for a violation act and a fine receipt | work was carried out against the approved project |
| status "left unreviewed" after a defect notice | the applicant let the deadline pass; the request must be refiled |
| term end moved more than once | the schedule slips; compare with promised handover |
| customer changes between versions | the project changed hands; check the new company |

