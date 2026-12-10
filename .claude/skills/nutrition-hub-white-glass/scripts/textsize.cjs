// Small-text size check (owner, 2026-12-03: "SIZE CHECK OF SMALL TEXT. IF REQUIRE INCREASE SOME SIZE"): every visible text
// under 44 px on a template frame, as drawn on the 1080x1920 frame (font size x on-screen scale, after 3D and transforms).
// Floors (SKILL.md decision 17): source lines >= 28 px drawn; labels, notes, handles and kickers >= 30 px.
//   node scripts/textsize.cjs "motion-kit.html?scene=bracket&..." 1.86 [1 = transparent overlay]
const { chromium } = require("playwright");
const path = require("path");
(async () => {
  const [tpl, t, transparent] = process.argv.slice(2);
  const SK = path.join(__dirname, "..", "templates");
  const [page0, q] = tpl.split("?");
  const url = new URL("file://" + path.join(SK, page0)); url.search = q || "";
  if (transparent === "1") url.searchParams.set("transparent", "1");
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await p.goto(url.href, { waitUntil: "load" });
  await p.evaluate(() => Promise.race([document.fonts.ready, new Promise((r) => setTimeout(r, 4000))]));
  await p.waitForFunction(() => typeof window.__seek === "function" || window.__error, null, { timeout: 30000 });
  const err = await p.evaluate(() => window.__error);
  if (err) { console.error("textsize: " + err); await b.close(); process.exit(1); }   // say why at once (2026-12-10)
  await p.evaluate(async (t) => { await window.__seek(t); }, parseFloat(t));
  const rows = await p.evaluate(() => {
    const out = [];
    const walk = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
    while (walk.nextNode()) {
      const n = walk.currentNode, s = n.textContent.trim(); if (!s) continue;
      const e = n.parentElement, cs = getComputedStyle(e);
      let op = 1, a = e; while (a) { op *= parseFloat(getComputedStyle(a).opacity); a = a.parentElement; }
      if (op < 0.5 || cs.visibility === "hidden") continue;
      const r = document.createRange(); r.selectNodeContents(n); const bb = r.getBoundingClientRect();
      if (bb.width < 2 || bb.bottom < 0 || bb.top > 1920) continue;
      const fs = parseFloat(cs.fontSize), lines = Math.max(1, Math.round(bb.height / (parseFloat(cs.lineHeight) || fs * 1.2)));
      const shown = (bb.height / lines) / ((parseFloat(cs.lineHeight) || fs * 1.2) / fs);   // the drawn size, after transforms and 3D
      out.push({ text: s.slice(0, 44), font: cs.fontFamily.split(",")[0].replace(/"/g, ""), css: Math.round(fs), shown: Math.round(shown), y: Math.round(bb.top), w: Math.round(bb.width) });
    }
    return out;
  });
  rows.filter((r) => r.shown < 44).forEach((r) => console.log(`${String(r.shown).padStart(3)} px drawn (css ${r.css}) y ${String(r.y).padStart(4)}  ${r.font.padEnd(11)} ${r.text}`));
  await b.close();
})();
