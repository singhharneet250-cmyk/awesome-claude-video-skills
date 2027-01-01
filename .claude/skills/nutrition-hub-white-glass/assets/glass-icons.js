/* Glass Icons (2027-01-01, owner: "check these icons style in glass style and also colour combinations", IMG_1313-1316).
   Two layers, as in the references: a bright solid shape behind, frosted glass in front that blurs it, a thin light rim.
   All drawn here (no icon set, no brand). No drop shadow and no glow: house rule 3.
   glassIcon(name, combo, size) -> an SVG string, see-through, sharp at any size. */
(() => {
  // back: top and bottom of the solid shape; glass: its tint; a: how milky; rim: top edge; mark: the small drawing on the glass
  const COMBOS = {
    sunrise: { label: "Orange + ice blue", back: ["#FFB000", "#FF5C01"], glass: "#CFE4FF", a: .5, rim: "#F2FDFF", mark: "#1F5FD0" },   // IMG_1316
    blue:    { label: "Blue + white",      back: ["#5FB0FF", "#3369FD"], glass: "#EEF1F8", a: .5, rim: "#FFFFFF", mark: "#2456E6" },   // IMG_1315
    sky:     { label: "Sky + sky glass",   back: ["#6CC0F8", "#3E9CE8"], glass: "#8CC8F2", a: .5, rim: "#EAF6FF", mark: "#FFFFFF", paper: "#F3F4F8" },  // IMG_1314
    deep:    { label: "Sky + deep blue",   back: ["#46B4F4", "#2B93E0"], glass: "#1F66EE", a: .66, rim: "#9CC8FF", mark: "#FFFFFF", paper: "#FFF8F2" },  // IMG_1313
    redblue: { label: "Red + ice blue",    back: ["#FF5A3C", "#D30204"], glass: "#CBE6FF", a: .46, rim: "#F4FCFF", mark: "#C40205" },
    bluered: { label: "Blue + red",        back: ["#2FD0FF", "#0A86F0"], glass: "#F0281C", a: .5, glow: "#FFA9B8", rim: "#FFC4B8", mark: "#FFFFFF" },
    lime:    { label: "Yellow + green",    back: ["#FFE23A", "#FFB400"], glass: "#28B463", a: .56, rim: "#D6FFE0", mark: "#FFFFFF" },
    berry:   { label: "Pink + violet",     back: ["#FF7AB0", "#F0246E"], glass: "#7A5CF5", a: .54, rim: "#E4DBFF", mark: "#FFFFFF" },
  };
  const R = (x, y, w, h, r, t = "") => `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${r}"${t && ` transform="${t}"`} §/>`;
  const P = (d, t = "") => `<path d="${d}"${t && ` transform="${t}"`} §/>`, C = (x, y, r) => `<circle cx="${x}" cy="${y}" r="${r}" §/>`;
  const line = (d, w = 13) => `<path d="${d}" fill="none" stroke="M" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round"/>`;
  const DROP = "M0 -92 C10 -70 66 -14 66 30 A66 66 0 0 1 -66 30 C-66 -14 -10 -70 0 -92Z";
  const ICONS = {
    tub: { b: R(66, 20, 124, 42, 14) + R(54, 54, 148, 178, 30), f: R(26, 108, 204, 92, 26), m: line("M62 140H150M62 168H116") },
    scoop: { b: C(104, 96, 60) + R(150, 112, 96, 26, 13), f: P("M44 104H166Q190 104 186 126L172 206Q168 230 144 230H66Q42 230 38 206L24 126Q20 104 44 104Z"), m: line("M66 150H144M72 182H138") },
    capsule: { b: R(84, 8, 88, 150, 44, "rotate(42 128 128)"), f: R(76, 104, 104, 146, 52, "rotate(42 128 128)"), m: "" },
    dumbbell: { b: R(10, 113, 236, 30, 15, "rotate(-32 128 128)") + R(32, 72, 52, 112, 20, "rotate(-32 128 128)") + R(172, 72, 52, 112, 20, "rotate(-32 128 128)"),
      f: P("M78 44H94Q114 44 114 64V192Q114 212 94 212H78Q58 212 58 192V64Q58 44 78 44ZM162 44H178Q198 44 198 64V192Q198 212 178 212H162Q142 212 142 192V64Q142 44 162 44Z", "rotate(-32 128 128)"), m: "" },
    water: { b: P(DROP, "translate(164 110) scale(.98)"), f: P(DROP, "translate(98 152) scale(.94)"), m: line("M66 182Q70 204 92 210", 12) },
    genuine: { b: C(170, 88, 68), f: P("M108 58Q116 54 124 58C146 72 168 78 190 80Q202 81 202 94V142C202 190 166 222 122 238Q116 240 110 238C66 222 30 190 30 142V94Q30 81 42 80C64 78 86 72 108 58Z"), m: line("M80 148L106 174L154 122", 16) },
    label: { b: `<path d="M150 30a66 66 0 1 0 0 132a66 66 0 1 0 0 -132ZM150 64a32 32 0 1 1 0 64a32 32 0 1 1 0 -64Z" fill-rule="evenodd" §/>` + R(186, 136, 40, 84, 20, "rotate(-45 206 156)"),
      f: R(18, 96, 154, 120, 26), m: line("M48 128H110M48 156H138M48 184H92", 12) },
    report: { b: P("M27 66Q27 38 55 38H102Q116 38 124 50L134 64H201Q229 64 229 92V150H27Z"), p: [R(66, 70, 62, 110, 10, "rotate(-12 97 125)"), R(98, 62, 66, 120, 10, "rotate(3 131 122)"), R(134, 72, 62, 110, 10, "rotate(17 165 127)")],
      f: P("M50 116H134Q146 116 154 107L160 101Q167 94 178 94H206Q232 94 232 120V192Q232 222 202 222H54Q24 222 24 192V142Q24 116 50 116Z"), m: line("M56 190H112", 12) },
    winter: { b: C(172, 96, 66), f: P("M66 214A46 46 0 0 1 62 122A52 52 0 0 1 158 104A42 42 0 0 1 196 124A45 45 0 0 1 198 214Z"), m: "" },
    timing: { b: C(166, 92, 70), f: C(106, 148, 86), m: line("M106 100V150L138 172", 15) },
    diet: { b: C(102, 100, 50) + C(154, 100, 50) + P("M128 54C120 26 140 8 168 6C170 34 154 52 128 54Z"), f: P("M36 118H220Q236 118 234 134C228 196 186 232 128 232S28 196 22 134Q20 118 36 118Z"), m: line("M66 158Q80 190 112 202", 13) },
    question: { b: P("M122 20H206Q238 20 238 52V112Q238 144 206 144H122Q90 144 90 112V52Q90 20 122 20Z"), f: P("M50 76H150Q182 76 182 108V172Q182 204 150 204H100L64 232Q52 240 52 226V204H50Q18 204 18 172V108Q18 76 50 76Z"),
      m: line("M80 124Q82 106 101 106T120 124C120 138 100 138 100 154", 14) + `<circle cx="100" cy="177" r="9" fill="M"/>` },
  };
  let n = 0;
  function glassIcon(name, combo = "blue", size = 256) {
    const I = ICONS[name], K = COMBOS[combo];
    if (!I || !K) throw new Error(`glass icon "${name}:${combo}"? icons: ${Object.keys(ICONS).join(" ")}; colours: ${Object.keys(COMBOS).join(" ")}`);
    const u = `gi${n++}`, as = (s, a) => s.replaceAll("§", a), paper = K.paper || "#FFFFFF";
    const back = as(I.b, `fill="url(#${u}b)"`) + (I.p || []).map((p, i) => as(p, `fill="${paper}" fill-opacity="${[.72, .86, 1][i]}"`)).join("");
    const g = (id, a, b, x = "") => `<linearGradient id="${u}${id}" gradientUnits="userSpaceOnUse" x1="128" y1="20" x2="128" y2="236"><stop stop-color="${a}"/><stop offset="1" stop-color="${b}"${x}/></linearGradient>`;
    return `<svg xmlns="http://www.w3.org/2000/svg" width="${size}" height="${size}" viewBox="0 0 256 256" style="display:block;overflow:visible"><defs>
      ${g("b", ...K.back)}${g("r", K.rim, K.rim, ' stop-opacity=".35"')}
      <clipPath id="${u}c">${as(I.f, "")}</clipPath>
      <mask id="${u}m" maskUnits="userSpaceOnUse" x="-20" y="-20" width="296" height="296"><rect x="-20" y="-20" width="296" height="296" fill="#fff"/>${as(I.f, 'fill="#000"')}</mask>
      <filter id="${u}f" filterUnits="userSpaceOnUse" x="-60" y="-60" width="376" height="376"><feGaussianBlur stdDeviation="11"/></filter>
      <filter id="${u}e" filterUnits="userSpaceOnUse" x="-60" y="-60" width="376" height="376"><feGaussianBlur stdDeviation="6"/></filter></defs>
      <g mask="url(#${u}m)">${as(I.b, `fill="none" stroke="${K.back[0]}" stroke-width="4"`)}${back}</g>
      <g clip-path="url(#${u}c)">${as(I.f, `fill="${K.glass}" fill-opacity=".86"`)}<g filter="url(#${u}f)">${K.glow ? as(I.b, `fill="${K.glow}"`) : back}</g>${as(I.f, `fill="${K.glass}" fill-opacity="${K.a}"`)}
        <g filter="url(#${u}e)">${as(I.f, 'fill="none" stroke="#fff" stroke-opacity=".6" stroke-width="15"')}</g>${as(I.f, `fill="none" stroke="url(#${u}r)" stroke-width="6"`)}</g>
      ${I.m.replaceAll('"M"', `"${K.mark}"`)}</svg>`;
  }
  window.glassIcon = glassIcon; window.GLASS_ICONS = Object.keys(ICONS); window.GLASS_COMBOS = COMBOS;
})();
