/* Brand gradients on everything (owner, 2026-11-26: "gradient colour scheme in fonts as well as glass cards", then
 * "gradient colour scheme for overall things").
 * render.cjs adds this to every template and runs it after each __seek(t), so every template gets it without edits.
 * The brand's text colours become vertical gradients in the same family (top lighter, bottom deeper):
 *   ink    #46668C → #202B38 → #121922   headlines, labels, card copy
 *   red    #F23A24 → #D30204 → #9A0103   kickers, units, the accent word
 *   slate  #7C90A6 → #596879             body copy, sub-lines, source notes
 * Vertical, so a line animated word by word (or letter by letter) still reads as one ramp. Text on a pill, chip or
 * button (an element with its own background) keeps its solid colour, and any text in another colour (white on
 * red, mist placeholders) is left exactly as it is. Re-checked every frame, so a colour that animates follows.
 *
 * Fills: every solid fill becomes a soft diagonal gradient of itself, lighter at the top left (where the light is) and
 * deeper at the bottom right: red pills, toggles, bars and dots; ink buttons; ice tracks; white knobs, chips and
 * tiles (white to ice). Brand ink and orange use their exact ramps; any other colour (a toggle mid-way between ice
 * and orange) gets the same treatment from its own colour, so nothing pops while it animates.
 * SVG: orange and ink fills and strokes (rings, ticks, icons, cursor) take the same ramps through a shared <defs>.
 * Never on the logo (an <img>), photos or video.
 */
(() => {
  const INK = "linear-gradient(180deg, #46668C 0%, #202B38 62%, #121922 100%)";
  const ORANGE = "linear-gradient(180deg, #F23A24 0%, #D30204 55%, #9A0103 100%)";
  const SLATE = "linear-gradient(180deg, #7C90A6 0%, #596879 100%)";
  const MAP = {
    "rgb(32, 43, 56)": INK, "rgb(17, 17, 19)": INK,          // brand ink, charcoal-scheme ink
    "rgb(196, 2, 5)": ORANGE, "rgb(211, 2, 4)": ORANGE, // red text, Logo Red
    "rgb(89, 104, 121)": SLATE,
  };
  const ownText = (el) => {
    for (const n of el.childNodes) if (n.nodeType === 3 && n.textContent.trim()) return true;
    return false;
  };
  function clear(el) {
    el.style.backgroundImage = ""; el.style.webkitBackgroundClip = ""; el.style.backgroundClip = "";
    el.style.backgroundSize = ""; el.style.backgroundRepeat = ""; el.style.backgroundOrigin = "";
    delete el.dataset.nhG;
  }
  const typeGrad = (root) => {
    for (const el of root.querySelectorAll("*")) {
      if (!ownText(el) || el.closest("svg")) continue;
      const cs = getComputedStyle(el);
      const c = cs.color;                                 // our gradient never changes "color", so this stays true
      if (el.dataset.nhC === c) continue;                 // unchanged since the last frame: nothing to do
      el.dataset.nhC = c;
      const g = MAP[c];
      const ownBg = !el.dataset.nhG && (cs.backgroundImage !== "none" || cs.backgroundColor !== "rgba(0, 0, 0, 0)");
      if (g && !ownBg) {
        el.style.backgroundImage = g;
        el.style.webkitBackgroundClip = "text"; el.style.backgroundClip = "text";
        // one ramp per line, not one across a whole paragraph: repeat it every line height from the first line
        const lh = parseFloat(cs.lineHeight) || parseFloat(cs.fontSize) * 1.2;
        el.style.backgroundSize = `100% ${lh}px`; el.style.backgroundRepeat = "repeat-y"; el.style.backgroundOrigin = "content-box";
        el.style.webkitTextFillColor = "transparent";
        el.dataset.nhG = "1";
      } else {
        if (el.dataset.nhG) clear(el);
        el.style.webkitTextFillColor = "currentcolor";    // never inherit a gradient parent's transparent fill
      }
    }
  };

  // ---- fills -------------------------------------------------------------------------------------------------
  const ORANGE_FILL = "linear-gradient(150deg, #FC2B16 0%, #D30204 58%, #940102 100%)";
  const INK_FILL = "linear-gradient(150deg, #46668C 0%, #202B38 60%, #121922 100%)";
  const parse = (c) => { const m = c.match(/rgba?\(([^)]+)\)/); if (!m) return null;
    const v = m[1].split(",").map((x) => parseFloat(x)); return { r: v[0], g: v[1], b: v[2], a: v.length > 3 ? v[3] : 1 }; };
  const rgba = (r, g, b, a) => `rgba(${Math.round(r)}, ${Math.round(g)}, ${Math.round(b)}, ${a})`;
  function fillGrad(c) {
    const { r, g, b, a } = c;
    // brand red (and the old orange) and brand ink keep their own ramps; a see-through fill keeps its alpha (2026-12-10 fix:
    // rgba(32, 43, 56, .06) track backgrounds were turned into the solid ink ramp)
    if ((r === 240 && g === 120 && b === 43) || (r === 211 && g === 2 && b === 4))
      return a >= 1 ? ORANGE_FILL : `linear-gradient(150deg, ${rgba(252, 43, 22, a)} 0%, ${rgba(211, 2, 4, a)} 58%, ${rgba(148, 1, 2, a)} 100%)`;
    if (r === 32 && g === 43 && b === 56)
      return a >= 1 ? INK_FILL : `linear-gradient(150deg, ${rgba(70, 102, 140, a)} 0%, ${rgba(32, 43, 56, a)} 60%, ${rgba(18, 25, 34, a)} 100%)`;
    if (r > 245 && g > 245 && b > 245)                                                                // white: to ice
      return `linear-gradient(150deg, ${rgba(255, 255, 255, a)} 0%, ${rgba(255, 255, 255, a)} 40%, ${rgba(234, 240, 247, a)} 100%)`;
    const L = (k) => rgba(r + (255 - r) * k, g + (255 - g) * k, b + (255 - b) * k, a), D = (k) => rgba(r * (1 - k), g * (1 - k), b * (1 - k), a);
    return `linear-gradient(150deg, ${L(0.26)} 0%, ${rgba(r, g, b, a)} 58%, ${D(0.08)} 100%)`;
  }
  // In the Glass UI room (assets/looks/glass-ui-room.css sets --nh-room: 1) the white and ice surfaces keep their inline
  // colour, so the room's rules, which find them by it, turn them to clear glass on every frame (2026-12-11)
  const ROOM_SURF = /background(-color)?: rgb\((255, 255, 255|234, 240, 246|220, 229, 238)\)/;
  const fills = (root) => {
    const room = getComputedStyle(document.documentElement).getPropertyValue("--nh-room").trim() === "1";
    for (const el of root.querySelectorAll("*")) {
      if (el.closest("svg") || el.tagName === "IMG" || el.tagName === "VIDEO" || el.tagName === "CANVAS" || el.dataset.nhG) continue;
      if (room && ROOM_SURF.test(el.getAttribute("style") || "")) continue;
      const cs = getComputedStyle(el);
      const bg = cs.backgroundColor;
      if (el.dataset.nhF !== undefined) {                         // ours: keep it in step with an animating colour
        if (el.dataset.nhF === bg) continue;
      } else if (cs.backgroundImage !== "none") continue;         // the page's own gradient, glass, photo: leave it
      const c = parse(bg);
      if (!c || c.a < 0.05) { if (el.dataset.nhF !== undefined) { el.style.backgroundImage = ""; delete el.dataset.nhF; } continue; }
      el.style.backgroundImage = fillGrad(c);
      el.dataset.nhF = bg;
    }
  };
  // ---- SVG -----------------------------------------------------------------------------------------------------
  function defs() {
    if (document.getElementById("nhg-orange")) return;
    const ns = "http://www.w3.org/2000/svg", svg = document.createElementNS(ns, "svg");
    svg.setAttribute("width", "0"); svg.setAttribute("height", "0"); svg.style.position = "absolute";
    svg.innerHTML = `<defs>
      <linearGradient id="nhg-orange" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FC2B16"/><stop offset=".58" stop-color="#D30204"/><stop offset="1" stop-color="#940102"/></linearGradient>
      <linearGradient id="nhg-ink" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#46668C"/><stop offset=".6" stop-color="#202B38"/><stop offset="1" stop-color="#121922"/></linearGradient></defs>`;
    document.body.appendChild(svg);
  }
  const SVG_MAP = { "rgb(211, 2, 4)": "url(#nhg-orange)", "rgb(196, 2, 5)": "url(#nhg-orange)", "rgb(32, 43, 56)": "url(#nhg-ink)" };
  const svgs = (root) => {
    const shapes = root.querySelectorAll("svg path, svg circle, svg rect, svg ellipse, svg polygon, svg polyline");
    if (!shapes.length) return;
    defs();
    for (const el of shapes) {
      if (el.closest("defs")) continue;
      let box; try { box = el.getBBox(); } catch (e) { continue; }
      if (box.width < 2 || box.height < 2) continue;              // a flat line: a bounding-box gradient would vanish
      const cs = getComputedStyle(el);
      for (const prop of ["fill", "stroke"]) {
        const u = SVG_MAP[cs[prop]];
        if (u) el.style[prop] = u;
      }
    }
  };
  /* Sky Type (R26, owner 2026-12-10: "Adopt the colour grading of the typography used in the video. Behind the head and
   * other", "Typography"): with ?type=sky in the page URL, every display word (Anton or Bebas, or 800+ weight, at 7.2%
   * of the frame width or more) is set in Bebas Neue (R26's condensed face) and filled with R26's sky diagonal: deep sky
   * left, a pale glint band, bright sky right (measured from its frames). The red accent word and text on a pill or chip
   * stay as they are; small text, captions and the logo are never touched. */
  const SKY_ON = /[?&]type=sky(&|$)/.test(location.search);
  const SKY = "linear-gradient(100deg, #3896DE 0%, #5AB4E7 40%, #BEE6F8 58%, #70C4EE 72%, #96D6F3 100%)";
  const RED_RX = /211, 2, 4|252, 43, 22|242, 58, 36|196, 2, 5|148, 1, 2/;
  const skyType = (root) => {
    if (!SKY_ON) return;
    const big = window.innerWidth * 0.072;
    for (const el of root.querySelectorAll("*")) {
      if (el.dataset.nhSky === "0" || !ownText(el) || el.closest("svg")) continue;
      if (el.dataset.nhSky !== "1") {
        const cs = getComputedStyle(el), fs = parseFloat(cs.fontSize), cond = /Anton|Bebas/.test(cs.fontFamily);
        const disp = cond ? fs >= big * 0.7 : fs >= big && parseFloat(cs.fontWeight) >= 800;
        const force = !!el.closest("[data-sky]");                       // a title or stat the scene marks as sky
        const accent = !force && (RED_RX.test(cs.color) || RED_RX.test(cs.backgroundImage));
        const onPill = cs.backgroundColor !== "rgba(0, 0, 0, 0)" || (cs.backgroundImage !== "none" && cs.webkitBackgroundClip !== "text" && !el.dataset.nhG);
        if (disp && !onPill && /Anton/.test(cs.fontFamily)) el.style.fontFamily = '"Bebas Neue", "Anton", sans-serif';   // the red word too
        el.dataset.nhSky = disp && !accent && !onPill ? "1" : "0";
        if (el.dataset.nhSky === "0") continue;
      }
      if (el.style.backgroundImage !== SKY) {
        el.style.backgroundImage = SKY; el.style.backgroundSize = "100% 100%"; el.style.backgroundRepeat = "no-repeat";
        el.style.backgroundOrigin = "border-box"; el.style.webkitBackgroundClip = "text"; el.style.backgroundClip = "text";
        el.style.webkitTextFillColor = "transparent";
      }
    }
  };
  window.__nhGrad = (root = document.body) => { typeGrad(root); fills(root); svgs(root); skyType(root); };
  if (typeof window.__seek === "function" && !window.__seek.nhGrad) {
    const seek = window.__seek;
    window.__seek = (t) => { const r = seek(t); window.__nhGrad(); return r; };
    window.__seek.nhGrad = true;
  }
  window.__nhGrad();
})();
