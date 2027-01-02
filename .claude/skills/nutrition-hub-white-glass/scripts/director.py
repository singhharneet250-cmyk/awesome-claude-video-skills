#!/usr/bin/env python3
"""The Director's Picker (owner, 2026-12-22: "Add everything in your direction skills", "So you can make every video unique
in their own way"). It knows every piece in the kit by the job it does, remembers what each finished reel used, and gives
the next reel its own world and its own mix, line by line, from the words that are spoken.

    python3 director.py picks edit.json        # the world, a fresh piece per spoken line, and how unique the plan is now
    python3 director.py catalog                # every piece by job, with when it was last used
    python3 director.py log edit.json          # note a finished reel by hand (timeline.py render does it by itself)

The memory is reel-history.json in the private reels repo ($NH_REEL_HISTORY for another place). timeline.py direct and plan
print the picks too. They are proposals: a piece goes in a reel only through the plan, with a still, on the owner's OK."""
import datetime
import hashlib
import json
import os
import re
import sys
import urllib.parse
from pathlib import Path

HERE = Path(__file__).resolve().parent
HISTORY = Path(os.environ.get("NH_REEL_HISTORY", "/home/user/nutrition-hub-reels/reel-history.json"))
# The signature set (decision 39; owner, 2027-01-02: "Fix everything"): one fixed recipe for 10 reels, 1-2 fresh pieces each.
SIG = json.loads((HERE.parent / "assets" / "signature.json").read_text(encoding="utf-8"))


def signature(e):
    return e.get("preset") == "signature"


def piece_name(k):
    """A piece's name; the Colour Stack is in SIGNATURE, not in P, so it is named here."""
    return P[k][0] if k in P else {"fx:pro-colorstack": "Colour Stack"}.get(k, k)

# The parts that make a reel ours: the same in every reel, so they never count as a repeat.
SIGNATURE = {"camera-captions", "fx:pro-colorstack", "canvas:words", "canvas:lockup", "canvas:grid", "canvas:floor", "canvas:img",
             "canvas:halo", "reel-9x16"}

# id: (name, the jobs it does, kit). Jobs: hook question number label warning answer list compare time people product cta ending
P = {
 # around the speaker
 "fx:behind": ("Word Behind", "hook answer", "speaker"), "fx:blend-behind": ("Blend Behind", "hook warning", "blend"),
 "fx:escape": ("Frame Escape", "hook product", "speaker"), "fx:scatter": ("Depth Scatter", "hook", "speaker"),
 "fx:orbit": ("Orbit", "list product", "speaker"), "fx:outline": ("Sticker Outline", "hook people", "speaker"),
 "fx:colorpop": ("Colour Pop", "hook answer", "speaker"), "fx:spotlight": ("Spotlight Beam", "answer", "speaker"),
 "fx:ribbon": ("Ribbon Behind", "answer list", "speaker"), "fx:bignum": ("Big Number Behind", "number", "speaker"),
 "fx:iconpop": ("Icon Pop", "list product", "speaker"), "fx:across": ("Words Across", "hook warning", "speaker"),
 "fx:panel": ("Side Panel", "answer list", "speaker"), "fx:pro-stack": ("Tall Stack", "hook warning", "pro"),
 "fx:pro-bgsplit": ("Split Background", "compare", "pro"), "fx:pro-bgcard": ("Card Behind", "product", "pro"),
 "fx:pro-inset": ("Viewfinder Inset", "product people", "pro"), "fx:pro-circle": ("Shrink to Circle", "answer list", "pro"),
 "fx:pro-cardstage": ("Speaker Card", "number hook answer", "metaphor"), "fx:pro-neon": ("Neon Echo Pass", "warning hook", "pro"), "fx:pro-statcard": ("Stat Card", "number", "r33"),
 "fx:pro-doodle": ("Line Doodle", "answer people", "r33"), "fx:pro-pointer": ("Pointer Arrow", "question cta", "r33"),
 "fx:radio": ("Radio Hook", "hook", "speaker"), "fx:pro-headline": ("Decode Headline", "label hook", "pro"), "fx:dust": ("Dust Out", "warning", "speaker"),
 "fx:sticky": ("Sticky Text", "list label", "speaker"), "fx:frames": ("Photo Frames", "people product", "speaker"), "fx:textbody": ("Text Inside Body", "hook people", "speaker"),
 # glass over the speaker
 "glass-ui:label": ("Label Card", "label", "glass"), "glass-ui:stack": ("Glass Stack", "list", "glass"),
 "glass-ui:hook": ("Hook Pill", "hook question", "glass"), "glass-ui:fill": ("Fill Card", "answer", "glass"),
 "glass-ui:connect": ("Connect Card", "compare list", "glass"), "glass-ui:cta": ("Comment Pill", "cta", "glass"),
 "glass-ui:word": ("Sand Word", "warning", "glass"), "glass-ui:float": ("Icon Float", "product list", "glass"),
 "glass-ui:notify": ("Notify Stack", "people warning", "glass"),
 "motion-kit:toggle": ("Toggle List", "list answer", "motion"), "motion-kit:meter": ("Level Meter", "number", "motion"),
 "motion-kit:dose": ("Dose Picker", "number", "motion"), "motion-kit:week": ("Week Strip", "time", "motion"),
 "motion-kit:steps": ("Steps", "list", "motion"), "motion-kit:receipt": ("Receipt", "label list", "motion"),
 "motion-kit:badge": ("Comment Badge", "cta", "motion"), "motion-kit:cta": ("Comment CTA card", "cta", "motion"),
 "motion-kit:countdown": ("Countdown Chip", "time", "motion"), "motion-kit:number": ("Number Slam", "number hook", "motion"),
 "motion-kit:bracket": ("Bracket Open", "number answer", "motion"), "motion-kit:lens": ("Glass Lens", "label", "motion"),
 "motion-kit:highlight": ("Highlighter Sweep", "answer label", "motion"), "motion-kit:panels3": ("Three Panels", "compare list", "motion"),
 "motion-kit:wheel": ("Word Wheel", "question", "motion"), "motion-kit:menu": ("Menu Switch", "compare", "motion"),
 "motion-kit:echo": ("Echo Stack", "warning", "motion"), "motion-kit:scroll": ("Big Scroll", "hook", "motion"),
 "motion-kit:panels": ("Spatial Panels", "list", "motion"), "motion-kit:fan": ("Card Fan", "product", "motion"), "motion-kit:icons": ("Icon Row", "list product", "motion"),
 "motion-kit:halo": ("Glass Halo", "hook", "motion"), "motion-kit:follow": ("Follow Button", "cta", "motion"), "motion-kit:select": ("Selection Frame", "product people", "motion"),
 "headline-wall": ("Headline Wall", "hook people", "speaker"), "chat-takeover": ("Chat Takeover", "people question", "speaker"),
 "ui-3d:tilt": ("Tilt Card", "answer", "3d"), "ui-3d:flip": ("Flip Card", "compare warning", "3d"), "ui-3d:phone": ("3D Phone", "question", "3d"),
 "ui-3d:fold": ("Fold Reveal", "list", "3d"), "ui-3d:stack": ("Layer Stack", "list product", "3d"), "ui-3d:carousel": ("Card Carousel", "product", "3d"),
 "ui-3d:bars": ("3D Bars", "number compare", "3d"), "ui-3d:prism": ("Word Prism", "hook", "3d"),
 # pro editor, blend and paper
 "pro-kit:chat": ("Chat Bubbles", "question people", "pro"), "pro-kit:chips": ("Emoji Chips", "product list", "pro"),
 "pro-kit:counter": ("Money Card", "number", "pro"), "pro-kit:question": ("Question Card", "question cta", "pro"),
 "pro-kit:tags": ("Selection Tags", "list", "pro"), "pro-kit:tiles": ("Mosaic Tiles", "question", "pro"),
 "pro-kit:orbit": ("Orbit Map", "product list", "pro"), "pro-kit:feature": ("Feature Card", "product answer", "pro"),
 "blend-kit:switch": ("Mode Switch", "compare", "blend"), "blend-kit:title": ("Stacked Title", "hook", "blend"),
 "blend-kit:doc": ("Doc Scroll", "label", "blend"), "blend-kit:comment": ("Comment page", "cta", "blend"),
 "paper-cut:tub": ("Tub Flip", "product label", "paper"), "paper-cut:scale": ("Scoop and Scale", "number", "paper"),
 "paper-cut:chain": ("Chain Cut", "answer", "paper"),
 "tub-steps": ("Plain to Real", "product list label", "3d"), "glass-ui:stepbar": ("Step Bar", "list", "glass"), "glass-ui:reply": ("Comment and DM", "cta", "glass"),
 "camera-kit:finder": ("Camera Frame", "hook", "canvas"), "camera-kit:bend": ("Bend Words", "hook question", "canvas"), "camera-kit:quality": ("Quality Slider", "compare", "canvas"), "glass-ui:ticklist": ("Tick List", "list label", "glass"),
 "studio-3d:cell": ("Water In", "answer", "3d"), "studio-3d:scoop": ("Scoop Drop", "product", "3d"), "molecule-3d": ("3D Molecule", "product answer", "3d"),
 # Canvas Story (R34, R35, R36)
 "canvas:box": ("Select Box", "answer label", "canvas"), "canvas:ring": ("Orbit Words", "list", "canvas"),
 "canvas:branch": ("Branch Lines", "list compare", "canvas"), "canvas:note": ("Pinned Note", "label", "canvas"),
 "canvas:ribbon": ("Ribbon Road", "time answer", "canvas"), "canvas:ghost": ("Ghost Word", "warning", "canvas"),
 "canvas:cta": ("Press Button", "cta", "canvas"), "canvas:dial": ("Clock Hand", "time list", "canvas"),
 "canvas:people": ("People Row", "people", "canvas"), "canvas:frame": ("Focus Frame", "question warning", "canvas"),
 "canvas:timer": ("Timer Ring", "time number", "canvas"), "canvas:hex": ("Hexagon Callouts", "list product", "canvas"),
 "canvas:pills": ("Sliding Pills", "list compare", "canvas"), "canvas:loop": ("Drawn Loop", "answer", "canvas"),
 "canvas:chapter": ("Silver Number", "list", "collage"), "canvas:pointer": ("Dashed Pointer", "label question", "collage"),
 "canvas:sheet": ("Label Spotlight", "label number", "collage"), "canvas:breakout": ("Photo Breakout", "hook people", "collage"),
 "canvas:panel": ("Red Panel", "warning answer", "collage"), "canvas:steps": ("Number Steps", "list", "chain"), "canvas:flow": ("Idea Chain", "answer time list", "chain"),
 "canvas:trace": ("Light Box", "warning answer question", "chain"), "canvas:tower": ("Tall Word Object", "product hook", "chain"),
 "canvas:gauge": ("Gauge Needle", "compare answer", "metaphor"), "canvas:ticket": ("Punched Ticket", "number product", "metaphor"),
 "canvas:tiles": ("Tile Fill", "number people", "metaphor"), "canvas:strike": ("Strike Out", "warning", "metaphor"),
 "canvas:merge": ("Merging Circles", "answer compare", "metaphor"), "canvas:glass": ("Hourglass", "time", "metaphor"),
 "canvas:wall": ("Same Wall and Eye", "question people warning", "metaphor"),
 "canvas:hub": ("Icon Hub", "list product", "uimotion"), "canvas:wire": ("Dotted Wire", "list", "uimotion"),
 "canvas:screen": ("3D Scroll Screen", "label", "uimotion"), "canvas:checks": ("Cross and Tick List", "list warning", "uimotion"),
 "canvas:meter": ("Bar Card", "answer number", "uimotion"), "canvas:shatter": ("Crack", "warning hook", "uimotion"),
 "canvas:tap": ("Tap Flood", "cut answer", "uimotion"), "canvas:build": ("Self-Building Page", "label", "uimotion"),
 "canvas:join": ("Three Into One", "list answer", "uimotion"), "canvas:seal": ("Rolling Seal", "answer cta", "uimotion"),
 "canvas:coins": ("Icon Flip", "list compare", "uimotion"),
 # Flow Kit (R40 to R42, 2026-12-24)
 "flow-kit:giant": ("Giant Word Pass", "hook question", "uimotion"), "flow-kit:fan": ("Tile Fan", "list label", "uimotion"),
 "flow-kit:read": ("Small Print Zoom", "label product warning", "metaphor"), "flow-kit:panels": ("Panel Stack", "list label", "glass"),
 "flow-kit:field": ("Word Depth Field", "product cta answer", "uimotion"), "fx:pro-rise": ("Rise from the White Page", "hook answer", "speaker"),
 "fx:pro-iconpeek": ("Icons from Behind", "hook product list", "speaker"), "fx:pro-iconword": ("Icon and Word", "answer product cta", "speaker"),
 "fx:pro-topicscene": ("Topic Scene", "hook question product", "speaker"), "fx:pro-bwscene": ("3D Black and White Scene", "warning compare hook", "speaker"),
 "canvas:iris": ("Oval Close", "ending", "collage"),
 # cuts
 "fx:pro-sweep": ("Pixel Sweep", "cut", "pro"), "fx:pro-xray": ("X-ray Flash", "cut", "pro"),
 "mv:whip": ("Whip Slide", "cut", "speaker"), "mv:aside": ("Slide Aside and Back", "answer", "speaker"), "mv:glitch": ("Glitch Cut", "cut", "glass"),
 "mv:flash": ("Light Wipe", "cut", "glass"), "fx:pro-streak": ("Streak Whip", "cut", "r33"), "fx:pro-zoomcut": ("Zoom Blur Cut", "cut", "r33"), "fx:pro-burn": ("Burn Change", "cut", "3d"),
}

# A world is the reel's own look: how it is dressed. One per reel, never the last three.
WORLDS = {
 "light-room": ("Light Room", "a light photo room with the 3D camera, Canvas Story on the blurred room, 2D glass words", "inter-tight", "energy", ("canvas", "glass"), ("mv:flash", "fx:pro-streak")),
 "night-collage": ("Night Collage", "ink canvas scenes, stacked words, a one-colour photo breakout, oval close", "inter-tight", "drama", ("collage", "canvas"), ("mv:whip", "fx:pro-zoomcut")),
 "real-room": ("Real Room Colour", "the real room, Colour Stack in Blend Behind, stat cards and line doodles", "inter-tight", "energy", ("r33", "speaker"), ("fx:pro-streak", "fx:pro-zoomcut")),
 "glass-lab": ("Glass Lab", "smoked Glass UI, 3D glass UI, molecules and the scoop", "inter-display", "calm", ("glass", "3d"), ("mv:glitch", "mv:flash")),
 "paper-story": ("Paper Story", "paper-cut scenes at 12 fps between glass cards", "plus-jakarta", "calm", ("paper", "motion"), ("mv:whip",)),
 "pro-editor": ("Pro Editor", "tall stacks, chat bubbles, tags, viewfinder insets", "geist", "energy", ("pro", "blend"), ("fx:pro-streak", "mv:glitch")),
 "night-grid": ("Night Grid", "black scenes on a faint grid, number steps, an idea chain with dotted arrows, a light box", "inter-tight", "drama", ("chain", "3d"), ("mv:flash", "fx:pro-zoomcut")),
 "white-studio": ("White Studio", "the speaker as a card on a clean light wall, one drawn object for each idea, small-big words", "inter-tight", "calm", ("metaphor", "r33"), ("mv:whip", "mv:flash")),
 "ui-flow": ("UI Flow", "a light wall where chips, wires, 3D screens and bar cards build each idea, words climb in like stairs", "inter-display", "energy", ("uimotion", "glass"), ("fx:pro-streak", "mv:flash")),
 "check-steps": ("Check by Check", "a plain 3D tub becomes real one check at a time, burn changes, a step bar, a comment and DM ending", "inter-tight", "energy", ("3d", "r33"), ("fx:pro-burn", "mv:flash")),
 "clean-cards": ("Clean Cards", "calm kit cards beside the speaker, frame escape, depth scatter", "poppins", "drama", ("motion", "speaker"), ("mv:whip",)),
 "signature": ("Signature", "the real room, a Colour Stack hook, smoked Glass UI cards below the chest, stat card proof, whip joins, a comment pill to end (decision 39)", "inter-tight", "energy", ("glass", "r33"), ("mv:whip",)),
}

# What a spoken line does, from its words (Roman Punjabi, Hindi and English). The first match wins; the first line is the hook.
JOBS = [
 ("cta", r"\b(comments?|follow|save|share|dm|message|whatsapp|dasso|likho|visit)\b"),
 ("number", r"\d|\b(mg|gram|grams|gm|percent|litre|ml|calories?|amount)\b"),
 ("warning", r"\b(nahi|nahin|nai|galti|galtiya\w*|galat|mistakes?|hype|waste|nuksan|chhad\w*|chaddo|bina|sasta|saste|alert|kharab|problems?|weak|ghatt?|without|never|don'?t)\b"),
 ("label", r"\b(labels?|back side|packet|padho|serving|blend|mention|value|check)\b"),
 ("question", r"\?|\b(kya|kyu|kyon|kiwe|kiven|kaise|kinna|kinne|kinni|kaun|kaunsa|kehda|kehdi|sawaal|why|what|how|which)\b"),
 ("compare", r"\b(vs|versus|farak|fark|difference|better|zyada|than)\b"),
 ("time", r"\b(minutes?|mint|hours?|ghante|din|roz|daily|week|hafte|pehla\w+|baad|before|after|time|raat|subah|jaldi|season)\b"),
 ("answer", r"\b(sahi|vadhiya|changa|best|energy|pump|focus|strength|power|results?|faida|fayda|help|vadh\w*|increase|zaroor|proper|research)\b"),
 ("people", r"\b(log|lok|loki|saare lok|people|bande|doctor|beginners?)\b"),
 ("product", r"\b(pre-?workout|protein|whey|creatine|caffeine|citrulline|beta-?\w*|bcaa|fruits?|kaju|badaam|moongphali|water|paani|powder|supplements?|ingredients?)\b"),
 ("list", r"\b(pehla|dusra|teeja|first|second|third|te|atte|aur|and)\b.*\b(te|atte|aur|and)\b|,.*,"),
]


def pid(template):
    """A template's piece ids: motion-kit:bracket, or one per Canvas Story item."""
    page, _, q = template.partition("?")
    page = Path(page).name.replace(".html", "")
    a = urllib.parse.parse_qs(q)
    if page == "canvas-kit":
        try:
            d = json.loads(a["data"][0])
        except (KeyError, ValueError):
            return set()
        return {f"canvas:{i.get('type')}" for i in d.get("items", [])} | ({"canvas:iris"} if d.get("iris") else set())
    return {page + (":" + a["scene"][0] if a.get("scene") else "")}


def used(e):
    """Every piece an edit uses."""
    out = set()
    for x in e.get("overlays", []) + e.get("broll", []):
        if x.get("template"):
            out |= pid(x["template"])
    return out | {"fx:" + f["effect"] for f in e.get("effects", []) if f.get("effect")} | {"mv:" + m["move"] for m in e.get("moves", []) if m.get("move")}


def stem(e):
    return Path(e.get("out", "final.mp4")).stem


def history(path=None):
    try:
        return json.loads(Path(path or HISTORY).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []


def log(e, path=None, date=None):
    """Note a finished reel once; a patch or a re-render updates its pieces and keeps its date and place."""
    p = Path(path or HISTORY)
    if not p.parent.is_dir():
        return None
    h, name = history(p), stem(e)
    row = {"date": date or datetime.date.today().isoformat(), "reel": name, "world": e.get("world", ""), "font": e.get("font", ""),
           "music": (e["music"].get("mood", "") if isinstance(e.get("music"), dict) else ""), "preset": e.get("preset", ""), "pieces": sorted(used(e))}
    i = next((i for i, x in enumerate(h) if x["reel"] == name), None)
    if i is None:
        h.append(row)
    else:
        row["date"], row["world"] = h[i]["date"], row["world"] or h[i].get("world", "")
        h[i] = row
    p.write_text(json.dumps(h, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return row


def before(e, h=None):
    """The reels finished before this one, newest first."""
    h = history() if h is None else h
    i = next((i for i, x in enumerate(h) if x["reel"] == stem(e)), len(h))
    return h[:i][::-1]


def overlap(e, h=None):
    """(share of this reel's pieces that the last reel used too, that reel, the shared pieces). The signature is left out."""
    prev, mine = before(e, h), used(e) - SIGNATURE
    if not prev or not mine:
        return 0.0, "", []
    both = mine & set(prev[0]["pieces"])
    return len(both) / len(mine), prev[0]["reel"], sorted(both)


def spin(*a):
    return int(hashlib.md5("|".join(map(str, a)).encode()).hexdigest(), 16) % 1000 / 1000


def world(e, h=None):
    """The reel's world: its own "world", else the one unused for longest (the reel's name breaks a tie)."""
    if e.get("world") in WORLDS:
        return e["world"]
    if signature(e):
        return "signature"
    seen = [x.get("world") for x in before(e, h)]
    age = lambda k: seen.index(k) if k in seen else 99
    return max((k for k in WORLDS if k != "signature"), key=lambda k: (age(k), spin(stem(e), k)))


def freeze(e, h=None):
    """(this reel's number in the signature run, the run's length): the finished signature reels before it, plus one."""
    return sum(1 for x in before(e, h) if x.get("preset") == "signature") + 1, SIG["reels"]


def spoken(e):
    """The take's words with their times, or [] without word timings (an .srt has lines, not words)."""
    from captions import load_words
    best, src = [], Path(e.get("_src") or "x")                  # the caption words can miss the ones a card says: take the
    for p in [Path(e.get("_words") or "x"), *sorted(src.parent.glob("*.words.json"))]:      # fullest word file beside the take
        if p.is_file() and p.suffix.lower() == ".json":
            try:
                w = load_words(p)[0]
            except (SystemExit, Exception):
                continue
            best = w if len(w) > len(best) else best
    return best


def lines(words, longest=9):
    """Spoken lines: a new one at a pause of 0.35 s, after a sentence end, or past nine words."""
    out, cur = [], []
    for w in words:
        t = str(w.get("text") or w.get("word") or "")
        if cur and (w["start"] - cur[-1][2] > 0.35 or len(cur) >= longest or re.search(r"[.?!।]$|,$" if len(cur) > 3 else r"[.?!।]$", cur[-1][0])):
            out.append(cur); cur = []
        cur.append((t, w["start"], w["end"]))
    if cur:
        out.append(cur)
    return [(c[0][1], c[-1][2], " ".join(x[0] for x in c)) for c in out]


def job(text, first=False):
    return "hook" if first else next((j for j, rx in JOBS if re.search(rx, text.lower())), "")


def picks(e, words, h=None, gap=2.5):
    """(world key, [(start, end, line, job, piece id, spare id)]). A piece from the last reel is the last resort; the
    reel's world comes first; no piece twice; a line with no job, or too soon after the last pick, stays on the face."""
    h = history() if h is None else h
    prev, w = before(e, h), world(e, h)
    kits, taken, out, last = WORLDS[w][4], set(), [], -9.0

    def cost(k, j):
        ago = next((i for i, x in enumerate(prev) if k in x["pieces"]), 99)
        return ({0: 6, 1: 3, 2: 1.5}.get(ago, 0) - (2 if P[k][2] in kits else 0) + (0 if P[k][1].split()[0] == j else 0.6)
                + spin(stem(e), k) * 0.9)
    ln, sig, fresh = lines(words), signature(e), 0
    for i, (a, b, text) in enumerate(ln):
        j = job(text, i == 0)
        if not j or (a - last < gap and j != "cta"):
            continue
        if sig and j in SIG["roles"]:          # the signature piece for this job (decision 39), at most twice a reel: past that
            k = SIG["roles"][j][0]                              # the face carries the line
            if sum(1 for x in out if x[4] == k) >= SIG["most"].get(k, 2):
                continue
            last = a
            out.append((a, b, text, j, k, ""))
            continue
        if sig and (fresh >= SIG["fresh"] or j == "hook"):          # 1-2 fresh pieces a reel; the rest stays on the face
            continue
        c = sorted((k for k in P if j in P[k][1].split() and k not in taken), key=lambda k: cost(k, j))
        if not c:
            continue
        taken.add(c[0]); last = a; fresh += sig
        out.append((a, b, text, j, c[0], c[1] if len(c) > 1 else ""))
    return w, out


def table(e, words, h=None):
    """The Director's picks as markdown."""
    h = history() if h is None else h
    w, ps = picks(e, words, h)
    name, what, font, mood, _, cuts = WORLDS[w]
    share, reel, both = overlap(e, h)
    prev = before(e, h)
    md = ["## Director's picks: this reel's own mix", "",
          f"**World: {name}** ({what}). Font `{font}`, music `{mood}`, cuts: {', '.join(P[c][0] for c in cuts)}. "
          + ("Set in edit.json." if e.get("world") else f"Set `\"world\": \"{w}\"` to keep it.")
          + (" Last reels: " + ", ".join(WORLDS[x["world"]][0] for x in prev[:3] if x.get("world") in WORLDS) + "." if prev else ""), "",
          "| Time | Line | Job | Piece | Or |", "|---|---|---|---|---|"]
    for a, b, text, j, k, k2 in ps:
        need = " (unit and source on screen)" if j == "number" else ""
        md.append(f"| {a:.1f}-{b:.1f} | {text.replace('|', '/')} | {j} | {piece_name(k)}{need} | {piece_name(k2) if k2 else ''} |")
    if signature(e):          # the signature run: repeats are the point; count the fresh ones instead (decision 39)
        k, of = freeze(e, h); sp = sum(1 for x in ps if x[4] in {v for r in SIG["roles"].values() for v in r})
        md.insert(2, f"**Signature reel {k} of {of}** (decision 39, since {SIG['since']}): the recipe approves with the plan's OK. "
                     + ("The run is over: review saves, watch time and shares with the owner's numbers before the next reel (direction.md, the review)." if k > of else "Upgrades wait for the review after reel 10."))
        md.insert(3, "")
        md += ["", f"Signature pieces: {sp} of {len(ps)} picks ({sp / max(1, len(ps)):.0%}; target about 70 %). Fresh: {len(ps) - sp} (at most {SIG['fresh']}), each shown on a still first.",
               "The face carries every other line."]
        return md
    md += ["", (f"Shared with {reel}: {share:.0%} of this plan's pieces" + (f" ({', '.join(P[k][0] if k in P else k for k in both)})" if both else "")
                + ". Target: 35 % or less." if reel else "No earlier reel to compare with yet."),
           "Picks are proposals: 5-8 of them make a reel, the face carries the rest, and each new piece is shown on a still first."]
    return md


def main():
    a = sys.argv[1:]
    if a[:1] in (["-h"], ["--help"]):
        print(__doc__); return
    if a[:1] == ["catalog"]:
        h = history()[::-1]
        for j in dict.fromkeys(x for v in P.values() for x in v[1].split()):
            print(f"\n{j}")
            for k, v in P.items():
                if j in v[1].split():
                    print(f"  {v[0]:<22} {k:<22} {next((x['reel'] for x in h if k in x['pieces']), 'not used yet')}")
        return
    if len(a) < 2 or a[0] not in ("picks", "log"):
        sys.exit(__doc__)
    sys.path.insert(0, str(HERE))
    import timeline
    e = timeline.load(a[1])
    if a[0] == "log":
        print(log(e) or f"{HISTORY.parent} is missing: nothing noted")
        return
    words = spoken(e)
    if not words:
        sys.exit("picks needs the take's word timings (\"words\" in edit.json)")
    print("\n".join(table(e, words)))


if __name__ == "__main__":
    main()
