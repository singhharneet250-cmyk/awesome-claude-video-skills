#!/usr/bin/env python3
"""
White Glass captions: word timings -> libass captions (and an optional .srt sidecar).

    python3 captions.py words.json --out captions.ass
    python3 captions.py words.json --out captions.ass --srt captions.srt --keywords creatine,protein
    python3 captions.py cues.srt   --out captions.ass            # sentence-level cues (less exact)

Then burn in:
    ffmpeg -i in.mp4 -vf "ass=captions.ass:fontsdir=<skill>/assets/fonts" -c:a copy out.mp4   (Inter from the system fonts)

Input (any of):
  - Whisper / faster-whisper JSON with word timestamps: {"segments": [{"words": [{"word", "start", "end"}]}]}
  - a flat list of words: [{"word" or "text", "start", "end"}] in seconds
  - Remotion captions: [{"text", "startMs", "endMs"}]
  - an .srt file (sentence-level; words are spread over each cue by length, so check the sync; a cue is never
    merged with the next, so hand-written cues keep their phrases)

Rules applied (SKILL.md section 6):
  - at most 2 lines, about 28 characters per line
  - each caption on screen 1-3 s; a new caption starts at a pause or a sentence end
  - one key word per caption goes Logo Red: a number with its unit first, then a word from
    --keywords; if neither is present the caption stays one colour (never a random word)
  - bare words, no box or pill: white with a soft shadow over footage (default), or ink with a
    soft white glow on light walls (--style ink); styles copied from reference/captions.ass
  - Glass UI captions (--style glass, decision 25, R30): white words tracked tight, the key word light red, each word
    typed in as it is spoken (--type-on), and an optional small lead line for a connector word (--lead sans|serif)
  - 3D captions (--d3; owner, 2026-12-12: "Use 3d", "Captains and ui", "Make used captions in 3d"): each caption
    swings in from a 3D turn (0.26 s, eased out) and rests turned toward the speaker, a caption beside the head facing
    the head and one over the middle leaning back, with a slow drift while it stays (libass \\frx / \\fry, which
    draw in perspective round the caption's own anchor)
"""
import argparse
import json
import re
import sys
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
STYLE_FILE = SKILL / "reference" / "captions.ass"

BLUR = r"{\blur6}"              # softens the shadow border; the words themselves stay sharp
ORANGE = r"{\c&H0402D3&}"
RESET = r"{\r\blur6}"          # back to the style colour; {\r} also clears blur, so re-apply it
STYLES = {"footage": "NH-Caption", "ink": "NH-Caption-Ink", "strong": "NH-Caption-Strong", "pill": "NH-Caption-Pill",
          "paper": "NH-Caption-Paper",   # Paper Pills (R26, 2026-12-10): ink words on a porcelain box, the key word Logo Red
          "glass": "NH-Caption-Glass"}   # Glass UI (R30, 2026-12-11): white, tight, typed in word by word, light red key word
GLASS_KEY = "#FC472D"  # the light red of the Glass UI room (glass-ui-room.css): Logo Red lifted for a dim room; never gold
# Type-on (Glass UI): each word fades in over TYPE_MS from TYPE_LEAD ms before it is spoken; hidden words keep their
# place, so the line never shifts while it builds.
TYPE_MS, TYPE_LEAD = 90, 30
D3_IN = 260            # 3D captions: the swing-in (ms)


def d3_tags(cx, n, dur_ms):
    """The 3D turn for one caption (--d3): its start pose, the eased swing to rest and a slow drift. A caption left of
    the head turns its inner edge away so it faces the speaker, one on the right the mirror; one over the middle
    leans back and turns a little, alternately left and right."""
    side = -1 if cx < 450 else 1 if cx > 630 else 0
    if side:
        rest_y, rest_x, from_y, from_x = 28 * side, 9, 88 * side, 16
    else:
        rest_y, rest_x = (12 if n % 2 else -12), 18
        from_y, from_x = rest_y, 72
    drift = rest_y - 5 * (side or (1 if n % 2 else -1))
    return (f"\\frx{from_x}\\fry{from_y}\\t(0,{D3_IN},0.5,\\frx{rest_x}\\fry{rest_y})"
            f"\\t({D3_IN},{max(D3_IN + 1, round(dur_ms))},\\fry{drift})")


def d3_line(line, tags):
    """Put the 3D tags in a Dialogue line's first override block and after every {\\r} (which clears them)."""
    head = line.split(",", 9)
    text = head[9]
    text = "{" + tags + text[1:] if text.startswith("{") else "{" + tags + "}" + text
    # every reset, whatever blur follows it (2026-12-18: the depth pass turns \blur6 into \blur1.2 first, so matching
    # "{\r\blur6" missed them and the words after a key word lost the 3D turn and depth: "Eh caloriesta")
    head[9] = re.sub(r"\{\\r(?![A-Za-z])", lambda m: "{\\r" + tags, text)
    return ",".join(head)


GLASS_FSP = -1.5       # Glass UI tracking at fs 62, set inline (\fsp): libass ignores the style's Spacing field
# Lead line (R30's small "and honestly" above the caption): a connector word at the start of a caption goes small on its
# own line above the main words. sans = Inter SemiBold 40 at 85 %, serif = Instrument Serif 48 (R30's own; it sets
# aside "no serif words in captions", decision 6, so only on the owner's pick).
LEAD_WORDS = {"and", "but", "so", "because", "honestly", "actually", "basically", "also", "then", "now",
              "te", "par", "pr", "ki", "ke", "ta", "tan", "taan", "vi", "fir", "phir", "aur", "lekin", "kyunki", "kyonki",
              "matlab", "agar", "jado", "jadon", "jab", "toh", "to", "ya", "ate", "ja"}
LEADS = {"sans": (r"\fnInter SemiBold\b0\i0\fs40", "26"),       # (font tags, fill alpha: 26 = 85 % white)
         "serif": (r"\fnInstrument Serif\b0\i0\fs48", "14")}
PILL_KEY = "#FFD400"   # Black Pills (R25, owner 2026-12-10 "add these skills"): white words on a black box, the key word yellow
# vertical position: event MarginV (distance from the frame bottom to the caption bottom, on 1920)
POSITIONS = {"bottom": 520,   # §6 default: text bottom at y 1400 (73%)
             "mic": 731,      # R6 desk/mic shoots: caption centred about 58%, above a bottom blur band
             "chest": 885,    # R5 chest line: caption centred about 50%
             "top": 1590,     # text bottom at y 330, just under the top safe line: for edits where big words behind
                              # the head or a frame break fill the space around it (owner's IMG_0371 hook, 2026-11-27)
             "head": 1505,    # text bottom at y 415, clear above the turban of a seated speaker, while a card is up (2026-12-29, owner:
                              # "Give more distance for captions from the turban"; it was 1385, y 535, and touched it)
             "low": 428}      # text bottom at y 1492, just above the bottom safe line: under a chest print, inside a frame
                              # break. In an .srt a cue can pick its own position: start its text with {top} or {low}
# typeface accent (R6): one word per caption in Instrument Serif Italic, same colour as the caption
SERIF = r"{\fnInstrument Serif\b0\i1\fs80}"
SERIF_WORDS = set()

LINE_CHARS = 28
MAX_CHARS = 2 * LINE_CHARS
# The caption font (owner, 2026-12-11: "Make it flexible for different fonts use"): --font KEY from assets/fonts/fonts.json
# sets these; Inter keeps every number here, so its output is unchanged. BASE_FS is the size that looks like Inter 62.
FONT, MEAS, BASE_FS = None, {"scale": 1.0, "char_w": 0.56, "em": 2048 / 2478, "cap_top": 0.24, "bottom": 0.24}, 62
MIN_DUR, MAX_DUR = 1.0, 3.0
PAUSE_BREAK = 0.35   # a gap this long between words starts a new caption
BRIDGE_GAP = 0.30    # a gap this short between captions is bridged (no flicker)

UNITS = {
    "g", "gm", "gms", "gram", "grams", "mg", "mcg", "µg", "ug", "kg", "kgs", "lb", "lbs",
    "kcal", "cal", "calories", "%", "percent", "ml", "l", "litre", "litres", "liter", "liters",
    "iu", "x", "times", "min", "mins", "minutes", "sec", "seconds", "hours", "hrs", "days",
    "weeks", "months", "reps", "sets", "servings", "scoops", "scoop", "per", "a",
}
NUMBER_WORDS = {
    "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten",
    "eleven", "twelve", "fifteen", "twenty", "thirty", "forty", "fifty", "hundred", "thousand",
    "half", "double", "triple",
}
WEAK_ENDS = {"and", "or", "but", "the", "a", "an", "of", "to", "in", "on", "with", "for", "your", "is", "are"}
NUM_RE = re.compile(r"^[~≈<>]?\d[\d.,]*(?:[–\-/]\d[\d.,]*)?(?:%|g|mg|mcg|kg|ml|x|k)?$", re.I)


def load_words(path: Path):
    try:
        text = path.read_text(encoding="utf-8-sig")
    except FileNotFoundError:
        sys.exit(f"Input not found: {path}")
    except IsADirectoryError:
        sys.exit(f"Input is a folder, not a file: {path}")
    except UnicodeDecodeError:
        sys.exit(f"{path} is not UTF-8 text. Export the transcript as UTF-8 JSON or .srt.")
    if not text.strip():
        sys.exit(f"{path} is empty: no words to caption.")
    if path.suffix.lower() == ".srt":
        words = words_from_srt(text)
        if not words:
            sys.exit(f"No subtitle cues found in {path}. Each cue needs a '00:00:01,000 --> 00:00:02,500' line followed by text.")
        return words, True
    try:
        data = json.loads(text)
    except json.JSONDecodeError as e:
        sys.exit(f"{path} is not valid JSON (line {e.lineno}, column {e.colno}: {e.msg}). "
                 "Pass word timings as JSON, or a subtitle file ending in .srt.")
    if isinstance(data, dict):
        if "segments" in data:
            raw = [w for seg in data["segments"] for w in seg.get("words", [])]
        elif "words" in data:
            raw = data["words"]
        else:
            sys.exit("JSON has no 'segments' or 'words'. See the header of this script for accepted shapes.")
    else:
        raw = data
    if not isinstance(raw, list):
        sys.exit("Expected a list of words. See the header of this script for accepted shapes.")
    words = []
    for n, w in enumerate(raw, 1):
        if not isinstance(w, dict):
            sys.exit(f"Word {n} is not an object with text and timings: {w!r}")
        t = str(w.get("word") or w.get("text") or "").strip()
        if not t:
            continue
        try:
            if "startMs" in w:
                s, e = float(w["startMs"]) / 1000, float(w["endMs"]) / 1000
            else:
                s, e = float(w["start"]), float(w["end"])
        except (KeyError, TypeError, ValueError):
            sys.exit(f"Word {n} ({t!r}) needs numeric start and end times "
                     "('start'/'end' in seconds or 'startMs'/'endMs').")
        pos = w.get("pos")                       # a word's own place, as an .srt cue's {top}/{low} (2026-12-20: exact
        if pos is not None and pos not in POSITIONS:   # word times with a per-word place, for one-word captions)
            sys.exit(f"Word {n} ({t!r}): \"pos\" is one of {', '.join(sorted(POSITIONS))}.")
        words.append({"text": t, "start": s, "end": max(e, s + 0.05), **({"pos": pos} if pos else {})})
    if not words:
        sys.exit("No words found in the input.")
    words.sort(key=lambda w: w["start"])
    return words, False


def srt_time(t: str) -> float:
    h, m, rest = t.strip().replace(".", ",").split(":")
    s, ms = rest.split(",")
    return int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000


def words_from_srt(text: str):
    words = []
    for block in re.split(r"\n\s*\n", text.strip()):
        lines = [l for l in block.strip().splitlines() if l.strip()]
        timing = next((i for i, l in enumerate(lines) if "-->" in l), None)
        if timing is None:
            continue
        try:
            a, b = lines[timing].split("-->")
            start, end = srt_time(a), srt_time(b.split()[0])
        except (ValueError, IndexError):
            sys.exit(f"Bad .srt timing line: {lines[timing].strip()!r} "
                     "(expected '00:00:01,000 --> 00:00:02,500').")
        tokens = " ".join(lines[timing + 1:]).split()
        pos = None
        tag = re.match(r"\{(\w+)\}(.*)", tokens[0]) if tokens else None   # {top} / {low} / ...: this cue's own
        if tag:                                                # position, with or without a space after it (2026-12-10)
            pos = tag.group(1)
            tokens[0:1] = [tag.group(2)] if tag.group(2) else []
            if pos not in POSITIONS:
                sys.exit(f"Unknown caption position {{{pos}}} in the .srt (use {', '.join(sorted(POSITIONS))}).")
        if not tokens:
            continue
        total = sum(len(t) + 1 for t in tokens)
        t0 = start
        for tok in tokens:
            d = (end - start) * (len(tok) + 1) / total
            words.append({"text": tok, "start": t0, "end": t0 + d, **({"pos": pos} if pos else {})})
            t0 += d
        words[-1]["cue_end"] = True          # an .srt cue is a caption the author chose: never merged with the next
    return words


def ends_sentence(word: str) -> bool:
    return word.rstrip("\"')”’").endswith((".", "?", "!"))


def phrases(words):
    """Split at sentence ends and at pauses: a caption never spans either."""
    runs, cur = [], []
    for w in words:
        if cur and (w["start"] - cur[-1]["end"] >= PAUSE_BREAK or ends_sentence(cur[-1]["text"]) or cur[-1].get("cue_end")
                    or cur[-1].get("pos") != w.get("pos")):     # a caption never spans two places
            runs.append(cur)
            cur = []
        cur.append(w)
    if cur:
        runs.append(cur)
    return runs


def chunk_cost(ws, nxt=None):
    chars = len(" ".join(w["text"] for w in ws))
    dur = ws[-1]["end"] - ws[0]["start"]
    if len(ws) > 1 and (chars > MAX_CHARS or dur > MAX_DUR):
        return float("inf")
    cost = 10.0                                   # fewer captions is better
    if len(ws) == 1:
        cost += 15                                # no one-word orphans
    cost += max(0, 24 - chars) * 0.3              # balanced: avoid short stubs
    if dur < MIN_DUR:
        cost += 5
    if not ws[-1]["text"].rstrip("\"')”’").endswith((",", ";", ":", ".", "?", "!")):
        cost += 3                                 # prefer breaking after punctuation
    if ws[-1]["text"].lower() in WEAK_ENDS and nxt is not None:
        cost += 4                                 # don't leave "and", "the", "of" hanging
    if nxt is not None and is_number(ws[-1]["text"], nxt["text"]) and is_unit(nxt["text"]):
        cost += 50                                # never split "3 g" or "two grams" across captions
    return cost


def split_phrase(ws):
    """Best split of one phrase into captions (dynamic programming over break points)."""
    n = len(ws)
    best = [0.0] + [float("inf")] * n
    back = [0] * (n + 1)
    for j in range(1, n + 1):
        for i in range(max(0, j - 40), j):
            c = best[i] + chunk_cost(ws[i:j], ws[j] if j < n else None)
            if c < best[j]:
                best[j], back[j] = c, i
    out, j = [], n
    while j > 0:
        out.append(ws[back[j]:j])
        j = back[j]
    return out[::-1]


def group(words):
    """Captions of <= MAX_CHARS and <= MAX_DUR, balanced, never across a sentence end or pause."""
    return [c for run in phrases(words) for c in split_phrase(run)]


def split_words(cap, n):
    """Short captions (R5/R6 style): at most n words each, never splitting a number from its unit."""
    out, cur = [], []
    for k, w in enumerate(cap):
        cur.append(w)
        nxt = cap[k + 1]["text"] if k + 1 < len(cap) else ""
        if len(cur) >= n and not (is_number(w["text"], nxt) and is_unit(nxt)):
            out.append(cur); cur = []
    if cur:
        out.append(cur)
    return out


def fix_timing(caps, min_dur=MIN_DUR):
    """(start, end, words) per caption: at least min_dur on screen (1 s; 0.5 s for one-word captions, R33, 2026-12-20:
    a word held a full second after the speaker moved on), bridged over short gaps, never past the next one."""
    out = []
    for i, c in enumerate(caps):
        start, end = c[0]["start"], c[-1]["end"]
        nxt = caps[i + 1][0]["start"] if i + 1 < len(caps) else None
        if end - start < min_dur:
            end = start + min_dur
        if nxt is not None:
            if nxt - end <= BRIDGE_GAP:
                end = nxt
            end = min(end, nxt)
        out.append((start, end, c))
    return out


def is_number(tok: str, nxt: str = "") -> bool:
    core = tok.strip(".,!?;:\"'()“”’").lower()
    if NUM_RE.match(core):
        return True
    # a spelled-out number only counts with a unit after it ("two grams", not "one of the")
    return core in NUMBER_WORDS and is_unit(nxt) and nxt.lower().strip(".,") not in {"a", "per"}


def is_unit(tok: str) -> bool:
    return tok.strip(".,!?;:\"'()“”’").lower() in UNITS


def key_span(tokens, keywords):
    """Indices [i, j) of the one word (or number + unit) to colour in the accent (Logo Red), or None."""
    for i, t in enumerate(tokens):
        if is_number(t, tokens[i + 1] if i + 1 < len(tokens) else ""):
            j = i + 1
            # take a following unit ("3–5 g", "20 grams a day" -> "20 grams")
            if j < len(tokens) and is_unit(tokens[j]) and tokens[j].lower().strip(".,") not in {"a", "per"}:
                j += 1
            return i, j
    # a keyword can be several words ("Vitamin D"), and a transcript may join them with a no-break space
    norm = lambda t: t.replace("\xa0", " ").strip(".,!?;:\"'()“”’").lower()
    for i in range(len(tokens)):
        for n in (3, 2, 1):
            if i + n <= len(tokens) and " ".join(norm(x) for x in tokens[i:i + n]) in keywords:
                return i, i + n
    return None


def wrap(tokens):
    """Balanced 1-2 lines; returns a list of token lists."""
    text = " ".join(tokens)
    if len(text) <= LINE_CHARS or len(tokens) == 1:
        return [tokens]
    best, best_score = None, None
    for k in range(1, len(tokens)):
        a, b = " ".join(tokens[:k]), " ".join(tokens[k:])
        over = max(0, len(a) - LINE_CHARS) + max(0, len(b) - LINE_CHARS)
        pair = is_number(tokens[k - 1], tokens[k]) and is_unit(tokens[k])   # keep "24 gram" on one line
        weak = tokens[k - 1].lower() in WEAK_ENDS
        score = (pair, over, abs(len(a) - len(b)) + 4 * weak)
        if best_score is None or score < best_score:
            best, best_score = k, score
    return [tokens[:best], tokens[best:]]


def ass_escape(s: str) -> str:
    return s.replace("\\", "＼").replace("{", "(").replace("}", ")")


# Gradient captions (owner, 2026-11-26: "gradient colour scheme for overall things"). Subtitles can't fill text with a
# gradient, so each caption is drawn in BANDS horizontal strips (\clip), each in the colour of the ramp at that height:
# together they make a true top-to-bottom gradient, and the shadow, drawn whole in every strip, stays seamless.
BANDS = 6
RAMPS = {"footage": ("#FFFFFF", "#FFFFFF", "#D6E3F2"),          # white to cool ice
         "strong": ("#FFFFFF", "#FFFFFF", "#D6E3F2"),
         "ink": ("#46668C", "#202B38", "#121922"),             # = the ink type gradient
         "pill": ("#FFFFFF", "#FFFFFF", "#FFFFFF"),            # Black Pills: flat white on the box
         "paper": ("#2E3B4A", "#202B38", "#121922"),           # Paper Pills: the ink ramp on the porcelain box
         "glass": ("#FFFFFF", "#FFFFFF", "#EEF2F6")}           # Glass UI: near-flat white, as the untinted glass
# Looks (owner, 2026-11-28: a reference's grading on the glass cards and captions; "use both and ask which one before
# final rendering"). Over footage the words run white -> warm paper instead of white -> ice; aura-rose also sets the key
# word to the reference's rose. Captions on light walls (ink) keep their colours in every look.
LOOKS = {"liquid": None,
         "aura-rose": {"base": ("#FFFFFF", "#FFFFFF", "#F2E6DD"), "accent": "#E8968F"},
         "aura-red": {"base": ("#FFFFFF", "#FFFFFF", "#F2E6DD"), "accent": None}}


def _rgb(h):
    return [int(h[i:i + 2], 16) for i in (1, 3, 5)]


def ramp_at(stops, k):
    """stops: 3 hex colours at 0, 0.55 and 1; k: 0 top … 1 bottom."""
    a, b, c = (_rgb(x) for x in stops)
    if k < 0.55:
        f, x, y = k / 0.55, a, b
    else:
        f, x, y = (k - 0.55) / 0.45, b, c
    return [round(x[i] + (y[i] - x[i]) * f) for i in range(3)]


def ass_colour(rgb):
    return "&H00%02X%02X%02X&" % (rgb[2], rgb[1], rgb[0])


def key_ramp(acc):
    r = _rgb(acc)
    light = "#%02X%02X%02X" % tuple(round(c + (255 - c) * 0.32) for c in r)
    deep = "#%02X%02X%02X" % tuple(round(c * 0.84) for c in r)
    return (light, acc, deep)


def gradient_events(start, end, style_name, margin_v, text, top, line_h, n_lines, base, key):
    """The caption as strips (\\clip), each in the colour of the ramp at its height. The ramp repeats on every line,
    like the gradient type in the graphics. Each strip is on its own layer at a fixed position: libass would otherwise
    stack same-time captions upward."""
    edges, ks = [0], []
    for j in range(n_lines):
        y0 = top + j * line_h + line_h * 0.12                   # the glyphs, not the line gap
        y1 = top + (j + 1) * line_h - line_h * 0.06
        for i in range(BANDS):
            if i or j:
                edges.append(round(y0 + (y1 - y0) * i / BANDS))   # a new line starts at its own glyph top: descenders above keep their colour
            ks.append((i + 0.5) / BANDS)
    edges.append(1920)
    out = []
    for i, k in enumerate(ks):
        bc, kc = ass_colour(ramp_at(base, k)), ass_colour(ramp_at(key, k))
        t = text.replace(ORANGE, "{\\c" + kc + "}")
        t = re.sub(r"\{\\r\\blur6", lambda m: "{\\r\\blur6\\1c" + bc, t)
        if style_name in (STYLES["pill"], STYLES["paper"]):    # Black and Paper Pills: the box is the legibility, no blur
            t = t.replace("\\blur6", "")                     # (it softened the box and the words; 2026-12-10)
        pin = "" if "\\pos(" in t else "\\an2\\pos(540," + str(1920 - margin_v) + ")"
        out.append(f"Dialogue: {i},{start},{end},{style_name},,0,0,{margin_v},,"
                   + "{" + pin + "\\clip(0," + str(edges[i]) + ",1080," + str(edges[i + 1]) + ")\\1c" + bc + "}" + t)
    return out


def type_tag(ms, alphas, fill="00"):
    """Override tags that hide a word, then fade it in from ms (relative to the caption start) to its style alphas."""
    t0 = max(0, round(ms) - TYPE_LEAD)
    oa, ba = alphas
    return (f"\\1a&HFF&\\3a&HFF&\\4a&HFF&\\t({t0},{t0 + TYPE_MS},"
            f"\\1a&H{fill}&\\3a&H{oa}&\\4a&H{ba}&)")


def style_alphas():
    """{style name: (outline alpha, shadow alpha)} from reference/captions.ass, for the type-on fade's end values."""
    out = {}
    for line in STYLE_FILE.read_text(encoding="utf-8").splitlines():
        if line.startswith("Style:"):
            f = [x.strip() for x in line[6:].split(",")]
            out[f[0]] = (f[5][2:4], f[6][2:4])          # OutlineColour, BackColour: &HAA...
    return out


def line_width(text, fs, spacing=-1.5):
    """Width in pixels of one caption line as libass draws it (the caption font, Inter Bold by default; libass sizes a
    font so its win ascent + descent fill fs: 2478 units for Inter's 2048 em), or None when the font file isn't found."""
    if "file" not in MEAS:
        from fonts import metrics
        MEAS.update(metrics(FONT["key"] if FONT else None))
    if not MEAS["file"]:
        return None
    from PIL import ImageFont
    return ImageFont.truetype(MEAS["file"], fs * MEAS["em"]).getlength(text) + spacing * len(text)


def render_ass_text(tokens, span, lines=None, fs=None, times=None, alphas=None, fsp=0.0):
    """times: per token, ms after the caption start when it is spoken (type-on); alphas: the style's (outline, shadow);
    fsp: letter spacing in pixels at fs 62 (Glass UI), kept after every {\\r}."""
    lines = lines or wrap(tokens)
    fs = fs or BASE_FS
    sp = f"\\fsp{fsp * fs / 62:g}" if fsp else ""
    reset = (RESET if fs == BASE_FS else RESET[:-1] + f"\\fs{fs}}}")[:-1] + sp + "}"
    ifs = fs / MEAS["scale"]                    # the Inter size this matches: the serif accent is sized against Inter
    serif = SERIF if ifs == 62 else SERIF.replace("\\fs80", f"\\fs{round(ifs * 1.3)}")
    out_lines, idx, serif_used = [], 0, False
    for line in lines:
        parts = []
        for t in line:
            word = ass_escape(t)
            typed = "{" + type_tag(times[idx], alphas) + "}" if times else ""
            if span and idx == span[0]:
                word = ORANGE + word
            if span and idx == span[1] - 1:
                core = word.rstrip(".,!?;:\"')”’")
                word = core + (reset[:-1] + typed[1:] if typed else reset) + word[len(core):]   # {\r} clears the fade too
            elif not (span and span[0] <= idx < span[1]) and not serif_used and \
                    t.lower().strip(".,!?;:\"'()”’") in SERIF_WORDS:
                core = word.rstrip(".,!?;:\"')”’")
                word = serif + core + (reset[:-1] + typed[1:] if typed else reset) + word[len(core):]
                serif_used = True
            parts.append(typed + word)
            idx += 1
        out_lines.append(" ".join(parts))
    return (BLUR if fs == BASE_FS else BLUR[:-1] + f"\\fs{fs}}}")[:-1] + sp + "}" + r"\N".join(out_lines)


def ass_time(t: float) -> str:
    cs = int(round(t * 100))
    h, cs = divmod(cs, 360000)
    m, cs = divmod(cs, 6000)
    s, cs = divmod(cs, 100)
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def srt_stamp(t: float) -> str:
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def style_header() -> str:
    text = STYLE_FILE.read_text(encoding="utf-8")
    head = text.split("[Events]")[0].rstrip()
    if FONT and (FONT["key"] != "inter" or MEAS.get("scale", 1.0) != 1.0):   # the chosen font and size, set like Inter's
        out = []
        for line in head.splitlines():
            if line.startswith("Style:"):
                f = line[6:].split(",")
                f[1], f[2] = FONT["caption"], str(round(float(f[2]) * MEAS["scale"]))
                f[7] = "-1" if FONT["bold"] else "0"
                line = "Style:" + ",".join(f)
            out.append(line)
        head = "\n".join(out)
    return head + "\n\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("input", type=Path)
    ap.add_argument("--out", type=Path, required=True, help="output .ass")
    ap.add_argument("--srt", type=Path, help="also write a plain .srt sidecar")
    ap.add_argument("--keywords", default="", help="comma-separated claim words to highlight when a caption has no number")
    ap.add_argument("--offset", type=float, default=0.0, help="shift every caption by this many seconds")
    ap.add_argument("--flat", action="store_true", help="solid caption colours (default: top-to-bottom brand gradients)")
    ap.add_argument("--look", choices=sorted(LOOKS), default="liquid",
                    help="liquid (default): white -> ice; aura-rose: white -> warm paper, rose key word (reference A); aura-red: white -> warm paper, Logo Red key word")
    ap.add_argument("--style", choices=sorted(STYLES), default=None,
                    help="footage: white words with a soft shadow (default); strong: white with a stronger shadow for busy light-and-dark backgrounds; ink: dark words for light walls and the white stage; pill: Black Pills (R25), white words on a black box, the key word yellow (--accent changes it); paper: Paper Pills (R26), ink words on a porcelain box, the key word Logo Red")
    ap.add_argument("--match", metavar="VIDEO", help="match the caption colours to this video: base white/ink from its caption zone, key-word colour from its own strongest colour (scripts/caption_colors.py)")
    ap.add_argument("--accent", metavar="#RRGGBB", help="key-word colour (overrides --match); default Logo Red: #FC2B16 over footage, #D30204 on light walls")
    ap.add_argument("--position", choices=sorted(POSITIONS) + ["auto"], default="bottom",
                    help="bottom (default, y about 73%%), mic (about 58%%, R6), chest (about 50%%, R5), or auto: the vacant space around the person in the --match video (left, right, above, chest or the bottom band; scripts/layout_plan.py)")
    ap.add_argument("--avoid", default="", metavar="T0-T1:X0,Y0,X1,Y1;...",
                    help="--position auto: areas (1080x1920 pixels) captions must not cover while overlays show; timeline.py fills it in")
    ap.add_argument("--prefer", choices=["left", "right", "top", "chest", "bottom"], default=None,
                    help="with --position auto: favour one slot when it fits, e.g. bottom to use the blur band for captions")
    ap.add_argument("--plan-out", type=Path, metavar="PLAN.json",
                    help="with --position auto: write where each caption went and when the bottom blur band is needed (for bottom_blur.py --plan)")
    ap.add_argument("--max-words", type=int, choices=[1, 2, 3], default=None,
                    help="short captions of 1-3 words on the voice (R5/R6 style); pairs well with --position auto, mic or chest")
    ap.add_argument("--serif-words", default="",
                    help="comma-separated words to set in Instrument Serif Italic in the caption colour (R6 typeface accent, at most one per caption)")
    ap.add_argument("--type-on", action=argparse.BooleanOptionalAction, default=None,
                    help="type each word in as it is spoken (default: on with --style glass, off otherwise)")
    ap.add_argument("--font", default=None, metavar="KEY",
                    help="caption font from assets/fonts/fonts.json (python3 scripts/fonts.py lists them): inter (default), "
                         "inter-display, poppins, outfit, plus-jakarta, montserrat, anton, bebas, instrument-serif; sized to "
                         "look like Inter 62")
    ap.add_argument("--lead", choices=["none", "sans", "serif"], default="none",
                    help="a connector word that starts a caption (and, but, te, ki, par, fir...) goes small on its own line "
                         "above it, as in R30: sans = Inter SemiBold (default look), serif = Instrument Serif (R30's own)")
    ap.add_argument("--size", type=float, default=1.0,
                    help="caption size, times the house size (owner, 2026-12-17: \"Increase captions size\"; 1.4 = 40 %% bigger)")
    ap.add_argument("--chest-y", type=int, metavar="PX", help="chest captions: the line's centre in pixels, to clear prints on clothes")
    ap.add_argument("--outline", action=argparse.BooleanOptionalAction, default=False,
                    help="with --depth: a thin dark outline round the letters (off since 2026-12-22, owner: \"donot use thin outline for captions\")")
    ap.add_argument("--track", type=float, default=None, metavar="EM", help="letter spacing in em, e.g. -0.06 (default: the font's own)")
    ap.add_argument("--depth", type=float, default=0.0,
                    help="3D depth: a solid extruded edge this many px deep under each word, in a deep shade of the key "
                         "colour (owner, 2026-12-17: \"add 3d effects for better visibility\"; 7 reads at 1080x1920)")
    ap.add_argument("--d3", action="store_true",
                    help="3D captions: each caption swings in from a 3D turn and rests turned toward the speaker (2026-12-12)")
    args = ap.parse_args()
    type_on = args.type_on if args.type_on is not None else args.style == "glass"
    alphas_of = style_alphas()
    LOOK = LOOKS[args.look]

    global ORANGE, SERIF_WORDS, FONT, BASE_FS, LINE_CHARS, GLASS_FSP
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import fonts
    import layout_plan
    FONT = fonts.get(args.font)
    layout_plan.CHEST_Y = args.chest_y
    if FONT["key"] != "inter":
        MEAS.update(fonts.metrics(FONT["key"]))
    if args.size != 1.0:                        # bigger (or smaller) captions: every size below follows the scale
        MEAS["scale"] = MEAS.get("scale", 1.0) * args.size
    if FONT["key"] != "inter" or args.size != 1.0:
        BASE_FS = round(62 * MEAS["scale"])
        LINE_CHARS = round(28 * 0.56 * 62 / (MEAS["char_w"] * BASE_FS))   # the same line width as Inter's 28
        GLASS_FSP = FONT["glass_fsp"]
        layout_plan.CHAR_W, layout_plan.FS_MAX, layout_plan.FS_MIN = MEAS["char_w"], BASE_FS, round(46 * MEAS["scale"])
        LEADS["sans"] = ((rf"\fn{FONT['lead']}\b0\i0\fs{round(40 * MEAS['scale'])}" if FONT["lead"] else LEADS["sans"][0]),
                         LEADS["sans"][1])
    SERIF_WORDS = {w.strip().lower() for w in args.serif_words.split(",") if w.strip()}
    for flag, val in (("--accent", args.accent),):
        if val and not re.fullmatch(r"#[0-9A-Fa-f]{6}", val):
            sys.exit(f"{flag} must look like #D30204, not {val!r}")
    scheme, person = None, None
    if args.position == "auto" and not args.match:
        sys.exit("--position auto needs --match VIDEO (the video the captions go on).")
    if args.match:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from caption_colors import analyse, is_light_at, is_busy_at, clashes_at
        zone = args.position
        import vsample, caption_colors, person_track, layout_plan as lp     # one read of the video for all three (2026-12-27)
        dur = caption_colors.duration(args.match)
        vsample.warm(args.match, [caption_colors.spec(dur)] + ([person_track.spec(dur), lp.spec(dur)] if args.position == "auto" else []))
        if args.position == "auto":
            from layout_plan import Planner
            avoid = []
            for part in filter(None, args.avoid.split(";")):
                tt, box = part.split(":")
                t0, t1 = (float(v) for v in tt.split("-"))
                avoid.append((t0, t1, *(float(v) for v in box.split(","))))
            person = Planner(args.match, prefer=args.prefer, avoid=avoid)
            if person.person.get("person"):
                zone = (0.30, 0.78)                       # captions can go anywhere around the person
            else:
                print("  note: no person found in the video, so captions use the fixed bottom position.")
                args.position, zone, person = "bottom", "bottom", None
        scheme = analyse(args.match, zone=zone)

    def pick(start, end):
        """(style key, key-word colour) for one caption."""
        if args.style == "glass":               # Glass UI: white words, but ink where the wall behind is light
            light = scheme is not None and (scheme["base"] == "ink" or
                                            (scheme["base"] == "mixed" and is_light_at(scheme, start, end)))
            style = "ink" if light else "glass"
        elif args.style:
            style = args.style
        elif scheme is None:
            style = "footage"
        elif scheme["base"] == "ink":
            style = "ink"
        elif scheme["base"] == "mixed" and is_light_at(scheme, start, end):
            style = "ink"                       # mixed video: follow what is behind this caption
        else:
            style = "strong" if is_busy_at(scheme, start, end) else "footage"
        if args.accent:
            acc = args.accent
        elif scheme and clashes_at(scheme, start, end):
            acc = "#D30204" if style == "ink" else "#FC2B16"     # its own colour is right behind it: use Logo Red
        elif scheme:
            acc = scheme["accent_deep"] if style == "ink" else scheme["accent_bright"]
        else:
            acc = "#D30204" if style == "ink" else "#FC2B16"
        if style == "pill" and not args.accent:
            acc = PILL_KEY
        if style == "glass" and not args.accent:
            acc = GLASS_KEY
        return style, acc.upper()

    keywords = {" ".join(k.replace("\xa0", " ").split()).lower() for k in args.keywords.split(",") if k.strip()}
    words, from_srt = load_words(args.input)
    groups = group(words)
    if args.max_words:
        groups = [c for g in groups for c in split_words(g, args.max_words)]
    caps = fix_timing(groups, 0.5 if args.max_words == 1 else MIN_DUR)

    events, srt_blocks, highlighted = [], [], 0
    own_schemes = {}
    used = {k: 0 for k in STYLES}; accents = set(); placed = []; leads, prev_lead = 0, False
    for n, (start, end, cap) in enumerate(caps, 1):
        full = [w["text"] for w in cap]
        # Lead line (R30): up to 2 connector words that start the caption go small above it, while 2 or more words stay
        # in the caption; never on two captions in a row
        k = 0
        if args.lead != "none" and not prev_lead:
            while k < 2 and len(cap) - (k + 1) >= 2 and full[k].strip(".,!?;:\"'()“”’").lower() in LEAD_WORDS:
                k += 1
        lead, cap = cap[:k], cap[k:]
        prev_lead = bool(lead); leads += bool(lead)
        tokens = [w["text"] for w in cap]
        span = key_span(tokens, keywords)
        highlighted += bool(span)
        s, e = max(0.0, start + args.offset), max(0.0, end + args.offset)
        own = cap[0].get("pos")
        style, acc = pick(s, e)
        if own and args.match and not args.style:          # colours from the band this cue sits in
            if own not in own_schemes:
                own_schemes[own] = analyse(args.match, zone=own)
            sc = own_schemes[own]
            style = "ink" if sc["base"] == "ink" or is_light_at(sc, s, e) else \
                "strong" if is_busy_at(sc, s, e) else "footage"
            if not args.accent:
                acc = ("#D30204" if style == "ink" else "#FC2B16") if clashes_at(sc, s, e) else \
                    (sc["accent_deep"] if style == "ink" else sc["accent_bright"])
                acc = acc.upper()
        slot = person.place(tokens, s, e) if person and not own else None
        if slot and args.style == "glass" and slot["light"]:
            style, acc = "ink", (args.accent or "#D30204").upper()      # Glass UI white words would vanish on a light wall
        if slot and not args.style:
            # the slot's own background decides the word colour: ink on light, strong shadow on busy
            style = "ink" if slot["light"] else "strong" if slot["busy"] else "footage"
            if not args.accent:
                if scheme and clashes_at(scheme, s, e):
                    acc = "#D30204" if style == "ink" else "#FC2B16"
                elif scheme:
                    acc = scheme["accent_deep"] if style == "ink" else scheme["accent_bright"]
                acc = acc.upper()
        ORANGE = "{\\c&H00" + acc[5:7] + acc[3:5] + acc[1:3] + "&}"
        used[style] += 1
        if span: accents.add(acc)
        margin_v = POSITIONS.get(own or args.position, POSITIONS["bottom"])
        alphas = alphas_of[STYLES[style]] if type_on else None
        if args.depth and alphas:               # the extruded edge stays solid as the word types in
            alphas = (alphas[0], "10")
        first_event = len(events)
        fsp = args.track * 62 if args.track is not None else FONT.get("cap_track", 0) * 62 or (GLASS_FSP if style == "glass" else 0.0)
        times = [(w["start"] - start) * 1000 for w in cap] if type_on else None
        if slot:
            text = "{\\an5\\pos(" + f"{slot['x']},{slot['y']}" + ")}" + render_ass_text(tokens, span, slot["lines"], slot["fs"], times, alphas, fsp)
            placed.append(slot)
            n_lines, fs_ = len(slot["lines"]), slot["fs"]
            top = slot["y"] - n_lines * fs_ * 1.2 / 2
        else:
            text = render_ass_text(tokens, span, fs=BASE_FS, times=times, alphas=alphas, fsp=fsp)   # the font's own size
            # (2026-12-17: a {low}/{top} caption was drawn at 62 whatever the font or --size)
            n_lines, fs_ = len(wrap(tokens)), BASE_FS
            top = 1920 - margin_v - n_lines * fs_ * 1.2
        if lead:                                # the small lead line, its letters typed in while it is spoken (R30)
            font, fill = LEADS[args.lead]
            lfs = round(int(font.rsplit("fs", 1)[1]) * fs_ / BASE_FS)
            own_lead = FONT["key"] != "inter" and args.lead == "sans" and FONT["lead"]
            lm = MEAS if own_lead else {"bottom": 0.24}          # the lead's own font: Inter SemiBold or the caption font's
            font = font.rsplit("fs", 1)[0] + f"fs{lfs}"
            chars = ass_escape(" ".join(w["text"] for w in lead))
            t0, t1 = (lead[0]["start"] - start) * 1000, (lead[-1]["end"] - start) * 1000
            body = "".join("{" + type_tag(t0 + (t1 - t0) * i / len(chars), alphas, fill) + "}" + ch
                           for i, ch in enumerate(chars)) if type_on else "{\\1a&H" + fill + "&}" + chars
            y = round(top + MEAS["cap_top"] * fs_ - 18 * fs_ / BASE_FS + lm["bottom"] * lfs)   # baseline 18 px above the cap height
            cx = slot["x"] if slot else 540
            w = line_width(" ".join((slot["lines"] if slot else wrap(tokens))[0]), fs_, fsp * fs_ / 62)
            pin = f"\\an1\\pos({round(cx - w / 2)},{y})" if w else f"\\an2\\pos({cx},{y})"   # starts where the first word does
            events.append(f"Dialogue: 20,{ass_time(s)},{ass_time(e)},{STYLES[style]},,0,0,0,,"
                          + "{" + pin + "\\blur6" + font + "}" + body)
        if args.flat:
            flat = text.replace("\\blur6", "") if style in ("pill", "paper") else text   # Black Pills: no blur on the box
            events.append(f"Dialogue: 0,{ass_time(s)},{ass_time(e)},{STYLES[style]},,0,0,{margin_v},,{flat}")
        else:                                   # the caption's text box, top to bottom, for the gradient strips
            events += gradient_events(ass_time(s), ass_time(e), STYLES[style], margin_v, text,
                                      top, fs_ * 1.2, n_lines,
                                      LOOK["base"] if LOOK and style not in ("ink", "pill", "paper") else RAMPS[style],
                                      key_ramp(LOOK["accent"] if LOOK and LOOK["accent"] and style not in ("ink", "pill", "paper") and not args.accent else acc))
        if args.depth:                          # 3D depth (2026-12-17): an offset, nearly opaque edge in a deep key shade
            dk = args.accent or "#3A0A0A"
            r_, g_, b_ = (int(dk[i:i + 2], 16) for i in (1, 3, 5))
            deep = "&H{:02X}{:02X}{:02X}&".format(round(b_ * .22), round(g_ * .22), round(r_ * .22))
            dtags = f"\\xshad{args.depth * .45:.1f}\\yshad{args.depth:.1f}\\4c{deep}\\4a&H10&\\bord{2.5 if args.outline else 0}"
            # a crisp edge reads as depth; the soft legibility blur would turn it into a dark plate
            events[first_event:] = [d3_line(x.replace("\\blur6", "\\blur1.2"), dtags) for x in events[first_event:]]
        if args.d3:                             # 3D captions: the same turn on the lead line and every gradient strip
            cx3 = slot["x"] if slot else 540                 # one pivot for the caption and its lead line: its centre
            tags = d3_tags(cx3, n, (e - s) * 1000) + f"\\org({cx3},{round(top + n_lines * fs_ * 1.2 / 2)})"
            events[first_event:] = [d3_line(x, tags) for x in events[first_event:]]
        srt_blocks.append(f"{n}\n{srt_stamp(s)} --> {srt_stamp(e)}\n" + "\n".join(" ".join(l) for l in wrap(full)))

    args.out.write_text(style_header() + "\n".join(events) + "\n", encoding="utf-8")
    if args.srt:
        args.srt.write_text("\n\n".join(srt_blocks) + "\n", encoding="utf-8")

    if type_on or leads:
        print("  Glass UI: " + ", ".join(x for x in ("words typed in as spoken" if type_on else "",
                                                     f"{leads} lead line(s) ({args.lead})" if leads else "") if x))
    longest = max((len(" ".join(w["text"] for w in c)) for _, _, c in caps), default=0)
    durs = [e - s for s, e, _ in caps]
    print(f"{len(caps)} captions → {args.out}" + (f" and {args.srt}" if args.srt else "")
          + (f" (font {FONT['name']} {BASE_FS} px, sized to look like Inter 62)" if FONT["key"] != "inter" else ""))
    print(f"  colours: {used['footage']} white, {used['strong']} white with a strong shadow, {used['ink']} ink"
          + (f", {used['glass']} Glass UI white" if used["glass"] else "") + f"; key word {', '.join(sorted(accents)) or '-'}"
          + (f" (matched to {Path(args.match).name}: {scheme['source']})" if scheme else ""))
    if placed:
        from collections import Counter
        c = Counter(p["slot"] for p in placed)
        print("  placement: " + ", ".join(f"{k} {v}" for k, v in c.most_common()) + " (vacant space around the person)")
        band = person.band_plan()
        if band["windows"]:
            print(f"  blur band needed: {len(band['windows'])} window(s), " + ", ".join(f"{a:.1f}–{b:.1f} s" for a, b in band["windows"]))
        else:
            print("  blur band: not needed (no caption sits on a busy bottom)")
        if args.plan_out:
            import json
            args.plan_out.write_text(json.dumps({**band, "captions": [{k: p[k] for k in ("slot", "x", "y", "fs", "blur")} for p in placed]}, indent=1))
            print(f"  plan → {args.plan_out} (use: bottom_blur.py in.mp4 out.mp4 --plan {args.plan_out})")
    elif args.plan_out:
        import json
        args.plan_out.write_text(json.dumps({"windows": [], "band_top": None, "captions": []}))
    print(f"  duration {min(durs):.2f}–{max(durs):.2f} s, longest {longest} chars, {highlighted} with a coloured key word")
    if from_srt:
        print("  note: input was sentence-level SRT, so word timing is estimated. Check the sync on a preview.")
    if highlighted < len(caps):
        print(f"  {len(caps) - highlighted} captions have no number or keyword: pass --keywords to highlight claim words.")


if __name__ == "__main__":
    main()
