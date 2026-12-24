/* Theme tokens (R31, 2026-12-17; owner: "Also make them flexible to use with any theme style").
   One source for the R31 tools: fx_pro.py (footage effects), templates/pro-kit.html (motion graphics) and
   templates/poster.html (posters) all read their colours and fonts from here, so one effect works in every style:
     reference the R31 reels exactly (default for the R31 tools since 2026-12-17, decision 30): solid white type at 96 %,
               the coral-red key #F95A5F, coral and ice sweeps, blue label pills, a bold Inter Display kicker
     white     the white scheme over footage (house default since 2026-12-10): white words, light red key words and numbers
     house     House Liquid Glass: rose-to-ice glass, ink words on cards, Logo Red key
     glass-ui  Glass UI (decision 25): clear glass, white words, light red #FC472D key, the speaker's blurred room
     red       a red room (aura-red look): white to warm paper words, blush key, deep red canvas
     ink       the ink studio (only when the owner asks for it, CLAUDE.md 2): navy canvas, white words, light red key
     sky       the R26/R31 sky look (cyan to azure key, ice and coral sweep); an option per video, never a default
     r33       the R33 colour type (owner, 2026-12-20: "Use same blue and red colour scheme for future reels", "Also the
               orange colour too"): white connectors, red #F91C00 for a problem, blue #01D0FE for the answer or a place,
               orange #FE6301 for the topic or question, yellow #FDCD01 for money (optional); Outfit in every role.
               The default of fx_pro.py since 2026-12-20. Optional role ramps: red, blue, orange, yellow (fx_pro.py
               colorstack / statcard / doodle / pointer / streak read them; --colors "red=#hex" recolours one)
   A ramp is top-to-bottom stops [position 0-1, "#hex"]. Everything between the { } below is strict JSON (Python reads
   it with json.loads after stripping this comment and the assignment): no comments or trailing commas inside it.
   fonts: stack = the tall behind-the-head lines (anton | bigshoulders), light = a light first line (league-gothic),
   kicker = the small line above (montserrat | inter-display), serif = Neon Echo Pass (serif-italic), ui = cards and chips, chipFill = filled label pills (optional),
   poster = the sports-poster title (anton-skew | barlow-italic). Override per run: --accent "#hex", --font KEY.
   R31 matched fonts (2026-12-17, measured against the reels' own letters): kicker geist-bold, caps = Neon Echo Pass
   beat 1 and R31 captions (saira-xcond), serif pt-serif-bold-italic, chip = the Emoji Chips' CSS family (Geist).
   One font everywhere (2026-12-24, owner: "Transform all the effects and ui motions graphics with same font"): every
   theme now sets house = NH Display Tight (Inter Display Bold, letters close) and house-medium; the faces above are only
   used when a video names one (--font). Posters keep their own title face.
   Optional keys (the reference theme sets them): neon = Neon Echo Pass outline colour (with a glow), hot / hotHalo =
   the stack's hot entry colour and halo, stackEnter = "hot" | "rise" (fx_pro.py --enter overrides). */
window.NH_THEMES = {
  "reference": {
    "name": "R31 reference (exact)",
    "word": [[0, "#FFFFFF"], [1, "#F4F4F4"]],
    "key": [[0, "#FB777C"], [0.5, "#F95A5F"], [1, "#E5464D"]],
    "kicker": "#FFFFFF", "glow": "#F95A5F", "neon": "#3699AE", "hot": "#4EE2F4", "hotHalo": "#43A4B4", "stackEnter": "hot", "sweep": ["#FE6C71", "#DCEBF7"], "xray": "#9FD3FF",
    "bracket": "#FFFFFF",
    "canvas": [[0, "#FFFFFF"], [1, "#F2F3F5"]],
    "card": "glass", "cardText": "#111111", "cardKey": "#F95A5F", "chip": "#FFFFFF", "chipFill": "#2E9AF7",
    "opacity": 0.96,
    "fonts": {"stack": "house", "light": "house-medium", "kicker": "house", "caps": "house", "serif": "house", "ui": "Inter Display", "chip": "Inter Display", "poster": "anton-skew", "kinetic": "inter-tight"}
  },
  "white": {
    "name": "White scheme",
    "word": [[0, "#FFFFFF"], [1, "#E4ECF5"]],
    "key": [[0, "#FC7E62"], [0.25, "#FC472D"], [0.5, "#FC2416"], [0.75, "#FB0E0A"], [1, "#EC0206"]],
    "kicker": "#FFFFFF", "glow": "#FC472D", "sweep": ["#FC472D", "#FFFFFF"], "xray": "#FC472D",
    "bracket": "#FFFFFF", "canvas": [[0, "#FFFFFF"], [1, "#EAF0F6"]], "card": "glass", "cardText": "#202B38",
    "cardKey": "#D30204", "chip": "#FFFFFF", "opacity": 0.7,
    "fonts": {"stack": "house", "light": "house-medium", "kicker": "house", "caps": "house", "serif": "house", "ui": "Inter Display", "chip": "Inter Display", "poster": "anton-skew", "kinetic": "inter-tight"}
  },
  "house": {
    "name": "House Liquid Glass",
    "word": [[0, "#FFFFFF"], [1, "#E4ECF5"]],
    "key": [[0, "#FC2B16"], [0.55, "#D30204"], [1, "#940102"]],
    "kicker": "#FFFFFF", "glow": "#FC2B16", "sweep": ["#D30204", "#EAF0F6"], "xray": "#D30204",
    "bracket": "#FFFFFF", "canvas": [[0, "#FFFFFF"], [1, "#EAF0F6"]], "card": "liquid", "cardText": "#202B38",
    "cardKey": "#D30204", "chip": "#202B38", "opacity": 1.0,
    "fonts": {"stack": "house", "light": "house-medium", "kicker": "house", "caps": "house", "serif": "house", "ui": "Inter Display", "chip": "Inter Display", "poster": "anton-skew", "kinetic": "inter-tight"}
  },
  "glass-ui": {
    "name": "Glass UI",
    "word": [[0, "#FFFFFF"], [1, "#F2F5FA"]],
    "key": [[0, "#FD8A72"], [0.5, "#FC472D"], [1, "#E8260E"]],
    "kicker": "#FFFFFF", "glow": "#FC472D", "sweep": ["#FC472D", "#FFFFFF"], "xray": "#FC472D",
    "bracket": "#FFFFFF", "canvas": "room", "card": "clear", "cardText": "#FFFFFF",
    "cardKey": "#FC472D", "chip": "#FFFFFF", "opacity": 0.85,
    "fonts": {"stack": "house", "light": "house-medium", "kicker": "house", "caps": "house", "serif": "house", "ui": "Inter Display", "chip": "Inter Display", "poster": "barlow-italic", "kinetic": "inter-tight"}
  },
  "red": {
    "name": "Red room",
    "word": [[0, "#FFFFFF"], [1, "#F2E6DD"]],
    "key": [[0, "#FFE0D8"], [0.5, "#FDB4A2"], [1, "#FC8A70"]],
    "kicker": "#FFFFFF", "glow": "#FDB4A2", "sweep": ["#FFFFFF", "#FC8A70"], "xray": "#FDB4A2",
    "bracket": "#FFFFFF", "canvas": [[0, "#D30204"], [1, "#940102"]], "card": "red", "cardText": "#FFFFFF",
    "cardKey": "#FFE0D8", "chip": "#FFFFFF", "opacity": 0.8,
    "fonts": {"stack": "house", "light": "house-medium", "kicker": "house", "caps": "house", "serif": "house", "ui": "Inter Display", "chip": "Inter Display", "poster": "barlow-italic", "kinetic": "inter-tight"}
  },
  "ink": {
    "name": "Ink studio",
    "word": [[0, "#FFFFFF"], [1, "#DCE4EE"]],
    "key": [[0, "#FC7E62"], [0.5, "#FC2416"], [1, "#D30204"]],
    "kicker": "#C9D3DF", "glow": "#FC472D", "sweep": ["#FC472D", "#46668C"], "xray": "#FC472D",
    "bracket": "#FFFFFF", "canvas": [[0, "#202B38"], [1, "#121922"]], "card": "ink", "cardText": "#FFFFFF",
    "cardKey": "#FC472D", "chip": "#FFFFFF", "opacity": 0.85,
    "fonts": {"stack": "house", "light": "house-medium", "kicker": "house", "caps": "house", "serif": "house", "ui": "Inter Display", "chip": "Inter Display", "poster": "barlow-italic", "kinetic": "inter-tight"}
  },
  "r33": {
    "name": "R33 colour type (default since 2026-12-20)",
    "word": [[0, "#FFFFFF"], [1, "#F2F4F7"]],
    "key": [[0, "#FF5A3C"], [0.5, "#F91C00"], [1, "#C81600"]],
    "red": [[0, "#FF5A3C"], [0.5, "#F91C00"], [1, "#C81600"]],
    "blue": [[0, "#01EEFE"], [0.5, "#01D0FE"], [1, "#0190FF"]],
    "orange": [[0, "#FE8F0C"], [0.5, "#FE6301"], [1, "#E05200"]],
    "yellow": [[0, "#FFE14A"], [0.5, "#FDCD01"], [1, "#E3AE00"]],
    "kicker": "#FFFFFF", "glow": "#01D0FE", "sweep": ["#F91C00", "#01D0FE"], "xray": "#01D0FE",
    "bracket": "#FFFFFF", "canvas": [[0, "#1A1D23"], [1, "#0C0E12"]], "card": "ink", "cardText": "#FFFFFF",
    "cardKey": "#F91C00", "chip": "#FFFFFF", "chipFill": "#01D0FE", "opacity": 1.0,
    "fonts": {"stack": "house", "light": "house-medium", "kicker": "house", "caps": "house", "serif": "house", "ui": "Inter Display", "chip": "Inter Display", "poster": "anton-skew", "kinetic": "inter-tight"}
  },
  "sky": {
    "name": "Sky (R26/R31 look)",
    "word": [[0, "#FFFFFF"], [1, "#E6F2FF"]],
    "key": [[0, "#7FD3FF"], [0.5, "#4FB0FF"], [1, "#2E8BFF"]],
    "kicker": "#FFFFFF", "glow": "#6FD8FF", "sweep": ["#F0657A", "#9FD8FF"], "xray": "#4FB0FF",
    "bracket": "#FFFFFF", "canvas": [[0, "#F4F6FB"], [1, "#E4E8F6"]], "card": "glass", "cardText": "#1B2230",
    "cardKey": "#2E8BFF", "chip": "#FFFFFF", "opacity": 0.9,
    "fonts": {"stack": "house", "light": "house-medium", "kicker": "house", "caps": "house", "serif": "house", "ui": "Inter Display", "chip": "Inter Display", "poster": "barlow-italic", "kinetic": "inter-tight"}
  }
};
