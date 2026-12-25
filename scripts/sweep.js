// Paste into Playwright browser_evaluate on
// https://docs.tbilisi.gov.ge/architect/publicInformation.html
// Edit CODES (explicit list) or BLOCKS (enumerate parcels 1..max per block).
async () => {
  const CODES = ["01.12.08.037.135"];
  const BLOCKS = []; // e.g. [["01.12.08.037", 260], ["01.12.08.036", 260]]
  const SINCE = null; // e.g. "2024-01-01" keeps only filings created on or after
  const WORKERS = 16;

  const codes = CODES.slice();
  for (const [block, max] of BLOCKS)
    for (let i = 1; i <= max; i++) codes.push(block + "." + String(i).padStart(3, "0"));

  const query = (code) => new Promise((resolve) => {
    const timer = setTimeout(() => resolve({ error: "timeout" }), 30000);
    DocumentManager.getDocsForPublicInfo(
      { naprCadCode: code, fromDate: null, toDate: null, applicationId: 2,
        docStatusIds: [1, 2, 5, 6, 7, 9, 11, 12, 20, 21, 25, 26, 27, 28], start: 0, limit: 200 },
      { callback: (r) => { clearTimeout(timer); resolve(r); },
        errorHandler: (m) => { clearTimeout(timer); resolve({ error: String(m) }); } });
  });
  const strip = (html) => { const d = document.createElement("div"); d.innerHTML = html || ""; return d.textContent.replace(/\s+/g, " ").trim(); };
  const tag = (xml, name) => { const m = (xml || "").match(new RegExp("<" + name + ">([^<]*)</" + name + ">")); return m ? m[1] : ""; };
  const iso = (s) => { const m = (s || "").match(/(\d{2})\/(\d{2})\/(\d{4})/); return m ? m[3] + "-" + m[2] + "-" + m[1] : ""; };

  const docs = [], errors = [];
  let next = 0;
  const worker = async () => {
    while (next < codes.length) {
      const code = codes[next++];
      const r = await query(code);
      if (r.error) { errors.push([code, r.error]); continue; }
      for (const d of r.source || []) {
        if (SINCE && iso(d.createDateStr) < SINCE) continue;
        docs.push({ code, no: d.documentNo, id: d.documentId, status: d.documentStatusId,
          created: d.createDateStr, address: d.address,
          action: tag(d.cachedInfo, "actionName"), category: tag(d.cachedInfo, "categoryName"),
          cls: tag(d.cachedInfo, "className"),
          stages: (d.cachedInfo.match(/<stadiums>[^<]*/g) || []).map((s) => s.slice(10)).join("; "),
          text: strip(d.responseText).slice(0, 900) });
      }
    }
  };
  await Promise.all(Array.from({ length: Math.min(WORKERS, codes.length) }, worker));
  docs.sort((a, b) => a.id - b.id);
  return { queried: codes.length, found: docs.length, errors, docs };
}
