#!/usr/bin/env node
/*
 * Contact sheet + house checks for a 3D UI scene (templates/ui-3d.html in the nutrition-hub-white-glass skill).
 * Run it on every scene before showing a plan: it is the preview still the owner sees (CLAUDE.md 7), and it
 * catches the mistakes that are easy to miss in one frame.
 *
 *   node ui3d_sheet.cjs "scene=flip&front=Bigger tub, better deal.&back=Compare the price per serving." --out flip-sheet.png
 *   node ui3d_sheet.cjs "scene=tilt&text=Protein per scoop." --transparent --bg plate.jpg --out tilt-sheet.png
 *   node ui3d_sheet.cjs --all --out-dir sheets/            # every scene with its example copy
 *
 * Options: --transparent (overlay over footage; full-screen beats refuse it)  --bg <image> (a still of the real
 *          footage behind an overlay; default a neutral plate)  --size 1080x1920 | 1920x1080  --n 6 (frames)
 *          --times 0.4,1.2,2.6 (exact frames)  --json report.json  --brand <nutrition-hub-white-glass dir>
 * Checks (exit code 1 on any FAIL):
 *   build      the page builds (no window.__error)
 *   length     2.4–7 s for one beat (WARN outside: a beat that runs long loses the viewer, a short one is not read)
 *   sfx        every cue names a sound in scripts/sfx.py's KIT and falls inside the scene
 *   safe-area  overlays: the whole graphic sits above y 1500 of 1920 (owner, 2026-12-03), or inside the blur band
 *              with ?slot=blur; no edge closer than 40 px to the frame side
 *   source     numbers carry a source: bars needs ?source=, and no EXAMPLE NUMBERS warning may be on screen
 *   small-text visible words under 28 px on the 1080 canvas (the brand's floor: sources 28, labels 30; 2026-12-13, was 24) are listed (phone-screen UI is exempt: it is sized
 *              like a real phone, and the phone itself is the subject)
 */
const { chromium } = require("playwright");
const path = require("node:path");
const fs = require("node:fs");
const { pathToFileURL } = require("node:url");

const args = process.argv.slice(2), opt = { n: 6, size: "1080x1920" }, pos = [];
for (let i = 0; i < args.length; i++) {
  const a = args[i];
  if (!a.startsWith("--")) { pos.push(a); continue; }
  const k = a.slice(2);
  if (k === "transparent" || k === "all") { opt[k] = true; continue; }
  opt[k] = args[++i];
}
const BRAND = path.resolve(opt.brand || path.join(__dirname, "..", "..", "nutrition-hub-white-glass"));
const PAGE = path.join(BRAND, "templates", "ui-3d.html");
if (!fs.existsSync(PAGE)) { console.error(`ui-3d.html not found at ${PAGE} (pass --brand <nutrition-hub-white-glass dir>)`); process.exit(2); }
const KIT = new Set([...fs.readFileSync(path.join(BRAND, "scripts", "sfx.py"), "utf8").matchAll(/^\s+"([a-z]+)": \(s_/gm)].map((m) => m[1]));
const SCENES = ["tilt", "flip", "phone", "fold", "stack", "carousel", "bars", "prism"];
const OVERLAYS = new Set(["tilt", "flip", "phone", "fold"]);

function query(q) {
  q = String(q || "").replace(/^.*ui-3d\.html\??/, "");
  if (!/(^|&)scene=/.test(q)) { const [name, ...rest] = q.split("&"); q = ["scene=" + (name || "tilt"), ...rest].join("&"); }
  return new URLSearchParams(q);
}

async function sheet(browser, params, out, transparent) {
  const [W, H] = opt.size.split("x").map(Number), S = Math.min(W, H) / 1080;
  const url = pathToFileURL(PAGE);
  params.forEach((v, k) => url.searchParams.set(k, v));
  if (transparent) url.searchParams.set("transparent", "1");
  const page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
  const report = { scene: params.get("scene"), params: Object.fromEntries(params), transparent: !!transparent, size: opt.size, checks: [] };
  const check = (name, level, msg) => { report.checks.push({ name, level, msg }); };
  await page.goto(url.href, { waitUntil: "load" });
  await page.waitForFunction(() => typeof window.__seek === "function" || window.__error, null, { timeout: 30000 }).catch(() => {});
  const err = await page.evaluate(() => window.__error);
  if (err) { check("build", "FAIL", err); await page.close(); return report; }
  check("build", "PASS", "page built");
  await page.addScriptTag({ content: fs.readFileSync(path.join(BRAND, "assets", "gradients.js"), "utf8") });
  const bg = opt.bg ? pathToFileURL(path.resolve(opt.bg)).href : null;
  if (transparent) await page.addStyleTag({ content: `html, body { background: ${bg ? `url("${bg}") center / cover no-repeat` :
    "linear-gradient(160deg, #6E7B88 0%, #3E4955 55%, #2A323B 100%)"} !important; }` });
  const info = await page.evaluate(() => ({ dur: window.__duration, scene: window.__scene, sfx: window.__sfx || [], place: window.__place || null }));
  report.duration = +info.dur.toFixed(2); report.sfx = info.sfx; report.place = info.place;
  const sd = info.scene.dur;
  check("length", sd >= 2.4 && sd <= 7 ? "PASS" : "WARN", `${sd.toFixed(2)} s of motion (+ hold and exit: ${info.dur.toFixed(2)} s)`);
  const bad = info.sfx.filter((c) => !KIT.has(c.sfx) || c.t < 0 || c.t > info.dur);
  check("sfx", bad.length ? "FAIL" : "PASS", bad.length ? "unknown or out-of-range cues: " + bad.map((c) => `${c.sfx}@${c.t}`).join(", ")
    : `${info.sfx.length} cues: ` + info.sfx.map((c) => `${c.sfx}@${(+c.t).toFixed(2)}`).join(" "));

  // the frame the viewer reads: the end of the motion, before any exit
  const audit = await page.evaluate(([t, S]) => {
    window.__seek(t);
    const vis = (e) => { for (let n = e; n && n.id !== "stage"; n = n.parentElement) { const cs = getComputedStyle(n);
      if (cs.visibility === "hidden" || cs.display === "none" || parseFloat(cs.opacity) < 0.05) return false; } return true; };
    let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity; const small = []; let text = "";
    for (const e of document.querySelectorAll("#stage *")) {
      if (!vis(e) || e.classList.contains("nh-orb") || e.classList.contains("u3-world") || e.closest(".u3-clip")) continue;   // the 3D world box fills the frame
      const r = e.getBoundingClientRect(); if (r.width < 2 || r.height < 2) continue;
      x0 = Math.min(x0, r.left); y0 = Math.min(y0, r.top); x1 = Math.max(x1, r.right); y1 = Math.max(y1, r.bottom);
      const own = [...e.childNodes].filter((c) => c.nodeType === 3).map((c) => c.textContent.trim()).join(" ").trim();
      if (own) { text += " " + own; const fs = parseFloat(getComputedStyle(e).fontSize);
        if (fs < 28 * S && !e.closest("[data-mock]")) small.push(`"${own.slice(0, 28)}" ${fs.toFixed(0)}px`); }
    }
    return { box: [x0, y0, x1, y1].map((v) => +v.toFixed(0)), small, text };
  }, [sd, S]);
  report.box = audit.box;
  if (transparent) {
    const slot = params.get("slot") || "", limit = slot === "blur" ? 0.85 * H : (1500 / 1920) * H;
    const [bx0, , bx1, by1] = audit.box;
    check("safe-area", by1 <= limit + 1 ? "PASS" : "FAIL", `graphic bottom at y ${by1} of ${H} (limit ${limit.toFixed(0)}${slot ? ", slot " + slot : ""})`);
    if (bx0 < 40 * S || bx1 > W - 40 * S) check("safe-area", "WARN", `graphic reaches x ${bx0}–${bx1} (keep 40 px from the sides)`);
  }
  const needsSource = report.scene === "bars" && !params.get("source");
  check("source", needsSource || /EXAMPLE NUMBERS/.test(audit.text) ? "FAIL" : "PASS",
    needsSource ? "bars shows numbers: add ?source= (a unit and a source on every number)" : "no unsourced numbers flagged");
  check("small-text", audit.small.length ? "WARN" : "PASS", audit.small.length ? "under 28 px: " + audit.small.slice(0, 6).join(", ") : "all words 28 px or larger");

  // frames: n moments through the motion, ending on the read frame
  const times = opt.times ? opt.times.split(",").map(Number) : Array.from({ length: +opt.n }, (_, i) => +((sd * (0.12 + (0.88 * i) / (+opt.n - 1)))).toFixed(2));
  const shots = [];
  for (const t of times) { await page.evaluate((t) => window.__seek(t), t); await page.evaluate(() => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r))));
    shots.push({ t, png: (await page.screenshot({ type: "png" })).toString("base64") }); }
  await page.close();

  // the sheet: a header with the checks, then the frames with their times and the sounds that land near them
  const fw = W > H ? 480 : 270, fh = Math.round((fw * H) / W), cols = Math.min(times.length, W > H ? 3 : 6);
  const col = { PASS: "#1E7B4F", WARN: "#B26B00", FAIL: "#C40205" };
  const cues = (t, i) => info.sfx.filter((c) => c.t <= t + 0.05 && c.t > (i ? times[i - 1] + 0.05 : -1)).map((c) => c.sfx).join(" · ");
  const html = `<!doctype html><html><head><meta charset="utf-8"><style>
    body{margin:0;padding:28px;background:#F4F7FA;font:500 15px/1.35 Inter,system-ui,sans-serif;color:#202B38;width:${cols * (fw + 16) + 40}px}
    h1{font:800 26px/1.1 Inter,sans-serif;margin:0 0 4px;letter-spacing:-.02em} .q{color:#596879;font-size:13px;word-break:break-all;margin-bottom:12px}
    .c{display:flex;gap:8px;margin:3px 0} .c b{width:88px;flex:none} .g{display:grid;grid-template-columns:repeat(${cols},${fw}px);gap:16px;margin-top:18px}
    .f img{width:${fw}px;height:${fh}px;display:block;border-radius:10px;box-shadow:0 0 0 1px rgba(32,43,56,.12)} .f div{margin-top:6px;font-size:13px;color:#596879}
  </style></head><body><h1>${report.scene} · ${transparent ? "overlay over footage" : "full screen"} · ${opt.size}</h1>
  <div class="q">${[...params].map(([k, v]) => `${k}=${v}`).join("&amp;").replace(/</g, "&lt;")}</div>
  ${report.checks.map((c) => `<div class="c"><b style="color:${col[c.level]}">${c.level}</b><span><b style="width:auto">${c.name}</b> · ${c.msg.replace(/</g, "&lt;")}</span></div>`).join("")}
  <div class="g">${shots.map((s, i) => `<div class="f"><img src="data:image/png;base64,${s.png}"><div>${s.t.toFixed(2)} s ${cues(s.t, i) ? "· " + cues(s.t, i) : ""}</div></div>`).join("")}</div></body></html>`;
  const sp = await browser.newPage({ viewport: { width: cols * (fw + 16) + 96, height: 400 }, deviceScaleFactor: 1 });
  await sp.setContent(html, { waitUntil: "load" });
  fs.mkdirSync(path.dirname(path.resolve(out)), { recursive: true });
  await sp.screenshot({ path: out, fullPage: true }); await sp.close();
  report.sheet = path.resolve(out);
  return report;
}

(async () => {
  const browser = await chromium.launch({ args: ["--allow-file-access-from-files"] });
  const jobs = opt.all ? SCENES.map((s) => [new URLSearchParams("scene=" + s), path.join(opt["out-dir"] || ".", `${s}-sheet.png`), OVERLAYS.has(s) && !!opt.transparent])
    : [[query(pos[0]), opt.out || `${query(pos[0]).get("scene")}-sheet.png`, !!opt.transparent]];
  const reports = [];
  for (const [p, out, tr] of jobs) {
    const r = await sheet(browser, p, out, tr); reports.push(r);
    console.log(`\n${r.scene}${tr ? " (overlay)" : ""} → ${r.sheet || "no sheet"}`);
    r.checks.forEach((c) => console.log(`  ${c.level.padEnd(4)} ${c.name.padEnd(10)} ${c.msg}`));
  }
  await browser.close();
  if (opt.json) fs.writeFileSync(opt.json, JSON.stringify(opt.all ? reports : reports[0], null, 2));
  process.exit(reports.some((r) => r.checks.some((c) => c.level === "FAIL")) ? 1 : 0);
})().catch((e) => { console.error(e); process.exit(2); });
