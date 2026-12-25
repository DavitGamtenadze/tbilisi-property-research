---
name: tbilisi-registry-extract
description: Read the public registry record of a property in Georgia from its cadastral code, an address or an owner name - who owns it, area, basis document, mortgage, tax lien, seizure, and the history of registrations. Use when the user asks for the "ამონაწერი", the owner, whether a flat is mortgaged or seized, or what changed on a title.
---

# Registry extract

Source: the National Agency of Public Registry's application book, `https://naprweb.reestri.gov.ge/_dea/#/search`. Public, no sign-in. It lists every registration application ever filed on a property; each finished application carries the extract it produced.

## Steps

1. **Search.** Fill one field and submit:
   - "საკადასტრო კოდი": exact code. Best.
   - "უძრავი ნივთის მისამართი": substring of the address.
   - "პიროვნება / ორგანიზაცია": person or company name, or its ID number.
   The header reads "მოიძებნა N განცხადება". Record N and list every row: number, date, service type, status, interested party.

2. **Read the history before any single extract.** Each row is one event, named by its service type: an ownership registration ("საკუთრების უფლების რეგისტრაცია …"), a mortgage placed or lifted ("იპოთეკა"), a seizure or prohibition ("ყადაღა", "აკრძალვა"), or a request for a fresh extract. The newest finished row is the current state. One lone row from years ago means nothing has been registered since.

3. **Open the newest finished application.** Under "მომზადებული დოკუმენტები" click "ამონაწერი საჯარო რეესტრიდან"; it opens a `https://bs.napr.gov.ge/GetBlob?...` PDF in a new tab.

4. **Read it.** `python -I scripts/extract.py "<GetBlob url>" --out <dir>` saves the PDF, renders each page to PNG, and prints the text. Older extracts use a legacy font; the script decodes it, and the PNG is the fallback. Sections:

   | Section | Read |
   |---|---|
   | header | cadastral code, application number, preparation date |
   | საკუთრების განყოფილება | address, parcel ownership type, parcel area, buildings on the parcel |
   | მესაკუთრეები | basis document (sale, gift, inheritance, privatisation), owner, unit, area, share |
   | იპოთეკა | mortgage and tax lien ("საგადასახადო გირავნობა") |
   | ვალდებულება | seizure or prohibition ("ყადაღა/აკრძალვა"), debtor registry ("მოვალეთა რეესტრი") |

   "რეგისტრირებული არ არის" means nothing is registered in that section.

5. **Report**: owner, area, basis document and its date, registration date, each encumbrance or its absence, the extract's date, the number of applications on the code.

## Reading it right

- **Area.** Old registrations often record living area only, taken from a 1990s contract; a flat listed at 55 m² can measure 80 m² in total. Compare with the listing and say which figure is which.
- **Basis document date versus registration date.** A 1998 contract registered in 2016 is normal: registration became routine later.
- **Shares.** Several owners with fractions means every one of them signs a sale.
- **Company owner.** The registry gives the company's ID; who stands behind it is in the business registry, a separate lookup.
- **Snapshot.** Even with no later applications, advise a fresh extract on the day of signing. It is a paid service the buyer or owner orders.

## Limits of this source

- Interior drawings are held in the technical inventory archive; the owner requests them. For standard Soviet series, the typical-series layout is the public substitute.
- The application page shows the interested party's personal number. Keep it out of replies and out of any other service.
- Opening the extract may show a CAPTCHA dialog on some sessions. That is the user's to complete.

Done when the reply gives the current owner and every encumbrance section with the extract date, and the PDF and page images are saved.
