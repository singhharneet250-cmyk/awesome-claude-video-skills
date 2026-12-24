#!/usr/bin/env node
/*
 * Render a White Glass HTML composition to video or a still.
 *
 *   node render.cjs <page.html> --out out.mp4            # H.264 MP4 (opaque)
 *   node render.cjs <page.html> --out overlay.mov --transparent   # ProRes 4444 with alpha
 *   node render.cjs <page.html> --out overlay.webm --transparent  # VP9 with alpha
 *   node render.cjs <page.html> --out frame.png --still 5.2       # one frame (QA, thumbnails)
 *
 *   node render.cjs <page.html> --out endcard.mp4 --from 8         # only t=8s → end
 *
 *   node render.cjs <page.html> --out reel.mp4 --blur 4             # motion blur: 4 sub-frames per frame
 *
 *   Real glass over footage (scripts/glass.py bends, frosts and lights the footage under each glass panel):
 *   node render.cjs <page.html> --transparent --real-glass --out content.mov   # words and icons, panels left clear
 *   node render.cjs <page.html> --transparent --glass-mask --out mask.mov      # only the panel shapes, solid white
 *   Type, fills and icons are drawn in brand gradients (assets/gradients.js); --flat keeps solid colours.
 *
 * Options: --fps 30  --size 1080x1920  --from <s> (start, default 0)
 *          --blur <n> sub-frames blended per frame over a half-frame shutter (180°): real motion blur on fast
 *          moves, nothing changes on still frames. 3-4 is plenty; render time grows n times. Default 1 (off).
 *          --duration <s> (default: page's window.__duration minus --from)
 *          --logo <path>  (original logo file, if not at assets/logo/)  --crf 4
 *          --font <key>   the cards' font from assets/fonts/fonts.json (python3 scripts/fonts.py lists them; default Inter)
 *          --ss <n>       supersampling (2026-12-17; owner: "Always go for the high quality ui effects"): the page is
 *          drawn at n x the pixels (deviceScaleFactor n) and scaled back to --size with Lanczos, so thin rims, small
 *          type, rings and icon strokes come out smooth. 2 is the setting for UI pieces; render time grows about n².
 *          --keep-ss keeps a still at the drawn size (2160x3840 for --ss 2) instead of scaling it back.
 *
 * The page must expose window.__seek(t) and window.__duration (see templates/).
 * Video renders also write <out>.sfx.json, the sound-effect cue sheet for scripts/sfx.py (SKILL.md §5).
 * The render FAILS if the original logo did not load: there is no fallback mark.
 */
const { chromium } = require("playwright");
const { spawn } = require("node:child_process");
const path = require("node:path");
const fs = require("node:fs");
const { pathToFileURL } = require("node:url");

function parseArgs(argv) {
  const o = { fps: 30, size: "1080x1920", crf: 4, transparent: false };   // maximum quality (owner, 2026-11-27)
  const pos = [];
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (!a.startsWith("--")) { pos.push(a); continue; }
    const key = a.slice(2);
    if (key === "transparent") { o.transparent = true; continue; }
    if (key === "real-glass" || key === "glass-mask" || key === "flat-type" || key === "flat") { o[key] = true; continue; }
    o[key] = argv[++i];
  }
  o.page = pos[0];
  return o;
}

async function main() {
  const o = parseArgs(process.argv.slice(2));
  if (!o.page || !o.out) {
    console.error("usage: node render.cjs <page.html> --out <file.mp4|.mov|.webm|.png> [--still t] [--transparent]");
    process.exit(2);
  }
  const [W, H] = o.size.split("x").map(Number);
  const fps = Number(o.fps);
  // "page.html?molecule=caffeine" passes URL params; split at the FIRST "?" only, so a "?" inside on-screen copy
  // ("text=DAILY|ROUTINE?") is kept (it was cut off before, 2026-11-27)
  const qi = o.page.indexOf("?");
  const [pagePath, query] = qi < 0 ? [o.page, undefined] : [o.page.slice(0, qi), o.page.slice(qi + 1)];
  const url = pathToFileURL(path.resolve(pagePath));
  if (query) new URLSearchParams(query).forEach((v, k) => url.searchParams.set(k, v));
  if (o.transparent) url.searchParams.set("transparent", "1");
  if (o.logo) url.searchParams.set("logo", pathToFileURL(path.resolve(o.logo)).href);

  // --allow-file-access-from-files lets the 3D templates load three.js as ES modules from file://
  const browser = await chromium.launch({ args: ["--allow-file-access-from-files", "--ignore-gpu-blocklist", "--enable-unsafe-swiftshader"] });
  const SS = Math.max(1, Math.min(4, Number(o.ss ?? 1)));
  const page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: SS });
  page.on("console", (m) => { if (m.type() === "error") console.error("[page]", m.text()); });
  // the owner's handle and number, from the private reels repo (never in this public repo, 2026-12-17): templates read
  // window.NH_PRIVATE ({handle, phone, whatsapp}); without the file they leave them out
  try {
    const priv = JSON.parse(fs.readFileSync(process.env.NH_PRIVATE || "/home/user/nutrition-hub-reels/brand-private.json", "utf8"));
    await page.addInitScript((p) => { window.NH_PRIVATE = p; }, { handle: priv.handle || "", phone: priv.phone || "", whatsapp: priv.whatsapp || "" });
  } catch (e) { await page.addInitScript(() => { window.NH_PRIVATE = {}; }); }
  // --font KEY (owner, 2026-12-11: "Make it flexible for different fonts use"): the cards' words in another free font
  // from assets/fonts/fonts.json. It is set before the page builds (window.__nhFontReady), so the templates measure
  // their text in it; --nh-font is overridden with !important, so it also wins over ?pair=anton.
  if (o.font && o.font !== "inter") {
    const reg = JSON.parse(fs.readFileSync(path.join(__dirname, "..", "assets", "fonts", "fonts.json"), "utf8"));
    const F = reg.fonts[o.font];
    if (!F) { await browser.close(); throw new Error(`unknown --font ${o.font}: use one of ${Object.keys(reg.fonts).join(", ")}`); }
    if (!F.cards) console.warn(`--font ${o.font} is for captions only (${F.note}); the cards stay in Inter`);
    else {
      const files = F.files || [];
      const variable = files.some((f) => /-Variable\.ttf$/.test(f));
      const faces = files.filter((f) => !variable || /-(Variable|Italic)\.ttf$/.test(f)).map((f) => {
        const k = f.replace(/\.ttf$/, "").split("-").pop();
        const weight = { Variable: "100 900", Regular: "400", Italic: "400", Medium: "500", SemiBold: "600", Bold: "700", ExtraBold: "800" }[k] || "400";
        return [pathToFileURL(path.join(__dirname, "..", "assets", "fonts", f)).href, weight, k === "Italic" ? "italic" : "normal"];
      });
      await page.addInitScript(({ fam, faces, plain, track }) => {
        window.__nhFont = fam; window.__nhTrack = track;
        window.__nhFontReady = Promise.all(faces.map(([url, weight, style]) => {
          const ff = new FontFace(fam, `url("${url}")`, { weight, style }); document.fonts.add(ff); return ff.load().catch(() => null);
        })).then(() => null);
        // Inter's stylistic sets (ss01, cv11) would switch on another face's alternate letters: plain letters for it
        const css = `:root { --nh-font: "${fam}", "Inter", ui-sans-serif, system-ui, sans-serif !important; }` +
          (plain ? " *, *::before, *::after { font-feature-settings: normal !important; }" : "");
        const add = () => { const st = document.createElement("style"); st.textContent = css; (document.head || document.documentElement).appendChild(st); };
        if (document.documentElement) add();
        else new MutationObserver((_, ob) => { if (document.documentElement) { ob.disconnect(); add(); } }).observe(document, { childList: true });
        // the templates' tight tracking is set for Inter (-.03em): a face whose letters sit closer gets "track" em back,
        // never past 0, on every inline negative letter-spacing (tracked capitals, positive, are left as they are)
        if (track) {
          const fix = (el) => {
            const ls = el.style && el.style.letterSpacing;
            if (!ls || ls === el.__nhLs) return;
            const m = /^(-[\d.]+)em$/.exec(ls);
            if (!m) return;
            el.__nhLs = `${Math.min(0, parseFloat(m[1]) + track).toFixed(4)}em`;
            el.style.letterSpacing = el.__nhLs;
          };
          new MutationObserver((ms) => { for (const m of ms) {
            if (m.type === "attributes") fix(m.target);
            else m.addedNodes.forEach((n) => { if (n.nodeType === 1) { fix(n); n.querySelectorAll("[style]").forEach(fix); } });
          } }).observe(document, { subtree: true, childList: true, attributes: true, attributeFilter: ["style"] });
        }
      }, { fam: F.css, faces, plain: !/^Inter/.test(F.css), track: F.track || 0 });
    }
  }
  await page.goto(url.href, { waitUntil: "load" });
  await page.evaluate(() => Promise.race([Promise.all([document.fonts.ready, window.__nhFontReady]), new Promise((r) => setTimeout(r, 4000))]));
  await page.waitForFunction(() => window.__logoStatus !== "loading", null, { timeout: 10000 }).catch(() => {});
  const logoStatus = await page.evaluate(() => window.__logoStatus ?? "none");
  // a page may check its own layout (product-post.html, 2026-12-24): what it found is printed, one line each
  for (const i of await page.evaluate(() => window.__issues || [])) console.log("[issue] " + i);
  if (logoStatus === "missing" || logoStatus === "loading") {
    await browser.close();
    throw new Error("Original Nutrition Hub logo did not load. Put it at assets/logo/nutrition-hub-logo.png or pass --logo <file>. Never substitute a redraw.");
  }
  // 3D pages build asynchronously (modules, data, textures): wait for __seek, or for the page's own error
  await page.waitForFunction(() => typeof window.__seek === "function" || window.__error, null, { timeout: 60000 }).catch(() => {});
  const pageError = await page.evaluate(() => window.__error);
  if (pageError) { await browser.close(); throw new Error(`Page failed to build: ${pageError}`); }
  const hasSeek = await page.evaluate(() => typeof window.__seek === "function");
  if (!hasSeek) { await browser.close(); throw new Error("Page has no window.__seek(t) — use a template from templates/."); }

  // --css look.css: a look for one video, added after the brand's own styles (owner, 2026-11-28: a reference's colours
  // on the glass cards). The mask pass still hides everything inside .nh-glass, so a colour layer on .nh-glass::after
  // tints the real glass without changing its shape. It goes in before the gradients, so their first pass already
  // sees the look's colours (the Glass UI room needs this, 2026-12-11).
  if (o.css) await page.addStyleTag({ content: fs.readFileSync(path.resolve(o.css), "utf8") });

  // Brand gradients on everything (owner, 2026-11-26): type, fills and SVG icons (assets/gradients.js), re-checked
  // after every seek. --flat keeps solid colours (--flat-type is the old name); a page can ask for it: window.__flat.
  if (!(await page.evaluate(() => window.__flat === true)) && o.flat === undefined && o["flat-type"] === undefined && o["glass-mask"] === undefined)
    await page.addScriptTag({ content: fs.readFileSync(path.join(__dirname, "..", "assets", "gradients.js"), "utf8") });

  // Real-glass passes (SKILL.md §4 A): the content pass leaves glass panels clear; the mask pass draws only them
  if (o["real-glass"] !== undefined) await page.addStyleTag({ content: `
    .nh-glass { background: transparent !important; -webkit-backdrop-filter: none !important; backdrop-filter: none !important;
      border-color: transparent !important; box-shadow: none !important; }` });   /* clear glass: no drop shadow */
  if (o["glass-mask"] !== undefined) await page.addStyleTag({ content: `
    html, body, .nh-stage { background: transparent !important; }
    body * { visibility: hidden !important; }
    .nh-glass { visibility: visible !important; background: #FFFFFF !important; border-color: #FFFFFF !important; box-shadow: none !important;
      -webkit-backdrop-filter: none !important; backdrop-filter: none !important; }
    .nh-glass::before, .nh-glass::after { display: none !important; }
    .nh-glass * { visibility: hidden !important; }
    /* glass parts on their own (.nh-lens, 2026-12-13): real glass under them too; their colour stays on top */
    .nh-lens { visibility: visible !important; background: #FFFFFF !important; box-shadow: none !important;
      -webkit-backdrop-filter: none !important; backdrop-filter: none !important; }
    .nh-lens * { visibility: hidden !important; }
    .nh-glass .nh-lens { visibility: hidden !important; }` });
  if (o["glass-mask"] !== undefined || o["real-glass"] !== undefined) await page.evaluate(() => window.__seek(0));
  const shot = () => page.screenshot({ type: "png", omitBackground: o.transparent });

  if (o.still !== undefined || o.out.endsWith(".png")) {
    const t = Number(o.still ?? 0);
    await page.evaluate((t) => window.__seek(t), t);
    const png = await shot();
    if (SS > 1 && o["keep-ss"] === undefined) {      // --ss: scale the drawn still back to --size with Lanczos
      const r = require("node:child_process").spawnSync("ffmpeg", ["-y", "-loglevel", "error", "-f", "image2pipe", "-c:v", "png", "-i", "-",
        "-vf", `scale=${W}:${H}:flags=lanczos`, "-frames:v", "1", o.out], { input: png });
      if (r.status !== 0) throw new Error("ffmpeg could not scale the still: " + String(r.stderr));
    } else fs.writeFileSync(o.out, png);
    await browser.close();
    console.log(`still @ ${t}s → ${o.out}`);
    return;
  }

  const from = Number(o.from ?? 0);
  const duration = Number(o.duration ?? (await page.evaluate(() => window.__duration)) - from);
  const frames = Math.round(duration * fps);
  const ext = path.extname(o.out).toLowerCase();

  // SFX cue sheet (SKILL.md §5 Sound) for scripts/sfx.py: read from the page's own animations,
  // or from window.__sfx = [{t, sfx, what}] when a page lists its cues itself
  const cues = await page.evaluate(() => {
    if (Array.isArray(window.__sfx)) return window.__sfx;
    const at = (el) => parseFloat(getComputedStyle(el).getPropertyValue("--at")) || 0;
    const name = (el) => (el.textContent || "").trim().replace(/\s+/g, " ").slice(0, 40);
    const out = [];
    // a slam is fully opaque and near full size 0.18 s into its 0.32 s entrance (measured): the thud lands there
    document.querySelectorAll(".nh-slam").forEach((el) => out.push({ t: at(el) + 0.18, sfx: "thud", what: "slam: " + name(el) }));
    document.querySelectorAll(".nh-reveal").forEach((el) => {
      if (el.matches(".nh-logo, :has(.nh-logo)")) {   // glass marks the logo reveal (end card), not a header logo there from the start
        if (at(el) >= 1.0) out.push({ t: at(el) + 0.1, sfx: "glass", what: "logo" });
      }
      else if (el.matches(".nh-chip, .nh-check, .fact")) out.push({ t: at(el) + 0.06, sfx: "tick", what: name(el) });
      else if (el.matches(".nh-glass, .nh-callout")) out.push({ t: at(el) + 0.06, sfx: "pop", what: "card: " + name(el) });
    });
    return out.sort((a, b) => a.t - b.t);
  });
  const inWindow = cues.filter((c) => c.t >= from && c.t < from + duration)
    .map((c) => ({ ...c, t: Math.round((c.t - from) * 1000) / 1000 }));
  if (inWindow.length) {
    const cueFile = o.out.replace(/\.[^.]+$/, "") + ".sfx.json";
    fs.writeFileSync(cueFile, JSON.stringify(inWindow, null, 2));
    console.log(`${inWindow.length} SFX cues → ${cueFile} (add them with scripts/sfx.py --cues)`);
  }
  let codec;
  if (o.transparent && ext === ".mov") codec = ["-c:v", "prores_ks", "-profile:v", "4444", "-pix_fmt", "yuva444p10le", "-vendor", "apl0"];
  else if (o.transparent && ext === ".webm") codec = ["-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-b:v", "0", "-crf", "24", "-row-mt", "1"];
  else if (o.transparent) throw new Error("--transparent needs a .mov or .webm output");
  else codec = ["-c:v", "libx264", "-preset", "slow", "-crf", String(o.crf), "-pix_fmt", "yuv420p", "-profile:v", "high", "-movflags", "+faststart"];

  // motion blur (learned from the prompt-motion build notes): n sub-frames per frame spread over a 180° shutter,
  // averaged by ffmpeg tmix; then one blended frame is kept per output frame
  const blur = Math.max(1, Math.round(Number(o.blur ?? 1)));
  const SHUTTER = 0.5;
  const vfs = [];
  if (blur > 1) vfs.push(`tmix=frames=${blur},select='eq(mod(n\\,${blur})\\,${blur - 1})',setpts=N/(${fps}*TB)`);
  if (SS > 1) vfs.push(`scale=${W}:${H}:flags=lanczos`);       // --ss: back to --size
  const blurVf = vfs.length ? ["-vf", vfs.join(",")] : [];
  const ff = spawn("ffmpeg", ["-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", String(fps * blur), "-c:v", "png", "-i", "-", ...blurVf, ...codec, "-r", String(fps), o.out], { stdio: ["pipe", "inherit", "inherit"] });
  const done = new Promise((res, rej) => ff.on("close", (c) => (c === 0 ? res() : rej(new Error("ffmpeg exited " + c)))));

  for (let f = 0; f < frames; f++) {
    for (let k = 0; k < blur; k++) {
      const dt = blur > 1 ? ((k + 0.5) / blur - 0.5) * SHUTTER / fps : 0;      // centred on the frame time
      await page.evaluate((t) => window.__seek(t), Math.max(0, from + f / fps + dt));
      const buf = await shot();
      if (!ff.stdin.write(buf)) await new Promise((r) => ff.stdin.once("drain", r));
    }
    if (f % fps === 0) process.stdout.write(`\r${f}/${frames} frames`);
  }
  ff.stdin.end();
  await done;
  await browser.close();
  console.log(`\r${frames}/${frames} frames → ${o.out}`);
}

main().catch((e) => { console.error(e.message || e); process.exit(1); });
