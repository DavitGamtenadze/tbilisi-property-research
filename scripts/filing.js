// One filing's public page: header, decisions, signed applications, correspondence.
// Open https://docs.tbilisi.gov.ge/architect/public.html?docId=<documentId>
// (documentId = AR number without the leading "AR1"), then run this in the page.
async () => {
  const wait = (ms) => new Promise((r) => setTimeout(r, ms));
  for (let i = 0; i < 20 && !/სატიტულო ინფორმაცია/.test(document.body.innerText); i++) await wait(1000);

  const text = document.body.innerText.replace(/[ \t]+\n/g, "\n").replace(/\n{2,}/g, "\n");
  const between = (a, b) => { const i = text.indexOf(a); if (i < 0) return ""; const j = b ? text.indexOf(b, i + a.length) : -1; return text.slice(i + a.length, j < 0 ? i + 3000 : j).trim(); };
  const field = (label) => { const m = text.match(new RegExp(label + ":\\s*([^\\n]+)")); return m ? m[1].trim() : ""; };
  const clean = (u) => u.replace(/[?&]_rnd=[\d.]+/, "");

  const head = between("სატიტულო ინფორმაცია", ".მოთხოვნის შინაარსი.");
  const parcels = [...head.matchAll(/(\d{2}\.\d{2}\.\d{2}\.\d{3}\.\d{3})\n([^\n]+)\n([^\n]+)\n([\d.]+)\n([^\n]+)/g)]
    .map((m) => ({ code: m[1], address: m[2], use: m[3], area: Number(m[4]), owner: m[5] }));
  const calc = {};
  for (const m of between("კლასის განმსაზღვრელი კალკულატორი", "განსაზღვრეთ განაცხადის").matchAll(/([^\n]+):\n([^\n]+)/g)) calc[m[1].trim()] = m[2].trim();

  const decisions = [...between("პასუხები", "ხელმოწერილი ფაილები").matchAll(/\n(\d{2}\/\d{2}\/\d{4})\n(\d{6,8})/g)]
    .map((m) => ({ date: m[1], decisionNo: m[2] }));

  const signed = [], messages = [];
  for (const row of document.querySelectorAll("tr")) {
    if (row.querySelector("tr")) continue; // innermost rows only
    const links = [...row.querySelectorAll("a[href]")].map((a) => a.href);
    const cells = [...row.querySelectorAll("td")].map((c) => c.innerText.trim());
    const sig = links.find((h) => /esign\.tbilisi\.gov\.ge/.test(h));
    const view = links.find((h) => /ArchitectureViewMessage/.test(h));
    const att = links.find((h) => /DownloadServlet/.test(h));
    if (sig) signed.push({ signedAt: cells.find((c) => /^\d{2}\/\d{2}\/\d{4} \d{2}:\d{2}$/.test(c)) || "", url: clean(sig) });
    else if (view) {
      const no = cells.find((c) => /^AR\d+MS$/.test(c)) || "";
      const i = cells.indexOf(no);
      messages.push({ no, date: cells[i + 1] || "", from: cells[i + 2] || "", to: cells[i + 3] || "", url: clean(view), attachment: att ? clean(att) : null });
    }
  }

  return {
    filing: field("განაცხადის ნომერი"), filed: field("განაცხადის თარიღი"), due: field("პასუხის გაცემის ვადა"),
    decision: field("გადაწყვეტილება"), applicant: field("განმცხადებელი"),
    nomenclature: between("ნომენკლატურა", "კლასის განმსაზღვრელი კალკულატორი").split("\n").filter((s) => s && s !== "სტადიები:"),
    calculator: calc, parcels, decisions, signed, messages,
  };
}
