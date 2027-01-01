/* Step Bar (R44, 2027-01-01): thin segments count the steps at the top (done = white, now = the accent, to come = faint),
   the step's name big under them and one small line. A line with no segment ("say") is the problem or the payoff.
   stepBar(parent, [{ title, sub, bar, at }], end, { y, accent, ink }) -> seek(t). No glass, no glow: bare words. */
window.stepBar = (parent, steps, end, { y = 262, accent = "#FDCD01", ink = "#FFFFFF" } = {}) => {
  const N = steps.filter((s) => s.bar).length, add = (p, css, txt) => { const e = document.createElement("div"); e.style.cssText = css; if (txt != null) e.textContent = txt; p.appendChild(e); return e; };
  const F = "font-family:'NHB',var(--nh-font);white-space:nowrap;text-align:center;position:absolute;left:0;width:1080px;color:" + ink + ";text-shadow:0 2px 14px rgba(8,10,20,.38);";
  const bar = add(parent, `position:absolute;left:290px;width:500px;top:${y}px;display:flex;gap:9px;opacity:0`);
  const seg = Array.from({ length: N }, () => { const o = add(bar, "flex:1;height:9px;border-radius:5px;background:rgba(255,255,255,.34);overflow:hidden;position:relative"); return add(o, "position:absolute;inset:0;border-radius:5px;transform-origin:0 50%"); });
  let k = 0; const items = steps.map((s) => { const g = add(parent, "position:absolute;inset:0;opacity:0"); s.n = s.bar ? k++ : -1;
    const fit = (txt, size, ls) => { const e = add(g, F + `font-size:${size}px;letter-spacing:${ls}em;line-height:1.1`, txt); e.style.width = "max-content"; const w = e.offsetWidth; e.style.width = "1080px"; if (w > 936) e.style.fontSize = size * 936 / w + "px"; return e; };
    const T = fit(s.title || "", 90, -.02), B = s.sub ? fit(s.sub, 46, -.02) : null; T.style.top = y + 30 + "px"; if (B) { B.style.top = y + 140 + "px"; B.style.fontFamily = "var(--nh-font)"; B.style.fontWeight = 600; } return g; });
  const c = (x) => Math.min(1, Math.max(0, x)), e3 = (x) => 1 - (1 - c(x)) ** 3;
  return (t) => { let now = -1; steps.forEach((s, i) => { if (t >= s.at) now = i; });
    const n = now < 0 ? -1 : steps[now].n, out = 1 - c((t - end + .25) / .25); let b = 0;
    items.forEach((g, i) => { const a = steps[i].at, z = i + 1 < steps.length ? steps[i + 1].at : end, u = e3((t - a - .06) / .28), v = c((t - z + .16) / .16);
      g.style.opacity = t < a ? 0 : u * (1 - v); g.style.transform = `translateY(${(1 - u) * 26}px)`; if (steps[i].bar) b = Math.max(b, t < a ? 0 : u * (1 - v), now > i && n >= 0 ? 1 : 0); });
    bar.style.opacity = n >= 0 ? b * out : 0;
    seg.forEach((s, i) => { s.style.background = i < n ? "#FFFFFF" : accent; s.style.transform = `scaleX(${i < n ? 1 : i === n ? e3((t - steps[now].at) / .5) : 0})`; }); };
};
