#!/usr/bin/env python3
"""
Media Picker (R45, owner 2027-01-02: "Add these skills"): a picture for every line that needs one. It reads the spoken lines and
suggests, per line, our own scene, a free PNG or icon, and the shot to film, in that order of speed. It only suggests: the
Director's picks and the plan decide, and nothing is downloaded or bought.

    python3 scripts/media_pick.py edit.json                 # the spoken lines (a *.words.json beside it, else its captions)
    python3 scripts/media_pick.py lines.srt                 # or any .srt, or a .txt script (one line per row)
    python3 scripts/media_pick.py edit.json --out picks.md --sheet icons.png    # also the PNG options as a picture (png_kit.py)

Words are matched as whole words, in Roman Punjabi and English. A line with no match is listed as "speaker on camera":
that is a good answer too. Never two picks in a row of the same kind when another fits (--all shows every option).
"""
import argparse, json, re, subprocess, sys
from pathlib import Path
# topic: (spoken words, our scene, PNG searches, what to film)
T = {
 "scale/serving": ("gram grams g matra serving dose scoop chamach kinna kinni", "Scoop and Scale (paper-cut tub scale)", ["balance scale", "spoon"], "a scoop levelled off, then tipped on a kitchen scale showing the grams"),
 "protein food": ("protein paneer ande anda eggs egg chicken daal daalan dal dahi doodh milk soya", "Food board (paper-cut.html?scene=board)", ["egg", "cooking", "glass of milk"], "the food on a plate from above, then a hand picks it up"),
 "powder": ("powder whey shake shaker", "Scoop Drop (studio-3d.html?scene=scoop)", ["cup with straw"], "a scoop going into a shaker, then shaking it, filmed close"),
 "label": ("label ingredients ingredient likhya likheya padho", "Label Card (glass-ui.html?scene=label)", ["label", "magnifying glass"], "the back label up close, a finger moving along the line being said"),
 "genuine check": ("asli nakli genuine fake seal batch expiry fssai importer sticker qr", "Plain to Real (tub-steps.html) or Tick List (glass-ui.html?scene=ticklist)", ["shield", "check mark"], "hands turning a sealed tub: seal, batch number, expiry"),
 "water": ("paani pani water hydration glass", "Water In (studio-3d.html?scene=cell)", ["droplet", "glass"], "water poured into a clear glass, side light, close"),
 "gym": ("gym workout exercise kasrat training sets reps dumbbell", "Paper-cut gym (paper-cast.html)", ["flexed biceps", "person lifting weights"], "one set from the side, slow and controlled, face not needed"),
 "muscle": ("muscle muscles taakat strength recovery patthe", "3D Molecule or Water In (molecule-3d.html, studio-3d.html)", ["flexed biceps"], "a hand closing round a dumbbell handle, close"),
 "money": ("paise paisa rupaye price mehnga sasta offer kharcha", "Money Card (pro-kit.html?scene=counter)", ["money bag"], "the counter: a tub being handed over, no cash in shot"),
 "time": ("raat savere shaam mahina hafta ghante minute kado", "Clock Hand (canvas-kit.html, Canvas Story dial)", ["alarm clock", "calendar"], "a wall clock or a phone alarm, then the tub beside the bed"),
 "people": ("bachche parents buzurg customers lok dost family maa papa", "Paper-cut friends (paper-cast.html)", ["family", "people"], "a customer's hands and the tub across the counter (ask before filming a face)"),
 "cold/winter": ("thand sardi rajai winter dhup", "Paper-cut rajai room (paper-cast.html)", ["snowflake", "sun"], "a quilt thrown off, feet on the floor"),
 "doctor": ("doctor kidney bp sugar dawai pregnancy bimari", "a bare caption, no picture: keep it serious", ["stethoscope"], "the speaker looking straight into the lens"),
 "problem": ("galti galtiyan nuksan problem warning kamzori thakavat", "Colour Stack in red behind the head", ["warning"], "the speaker shaking their head, one step closer to the camera"),
 "question": ("kyon kyu kiven question sawaal", "the word big behind the head, or Bend Words (camera-kit.html?scene=bend)", ["question mark"], "the speaker leaning in"),
 "call to action": ("comment save share follow dm bhejo tag", "Comment and DM (glass-ui.html?scene=reply)", ["speech balloon", "bookmark"], "the speaker pointing down to the comments"),
}
def secs(s): h, m, x = s.replace(",", ".").split(":"); return int(h) * 3600 + int(m) * 60 + float(x)
def lines(p):
    if p.suffix == ".json":
        d = json.loads(p.read_text())
        if isinstance(d, dict): w = next((x.name for x in sorted(p.parent.glob("*.words.json"))), None) or d.get("words"); return lines(p.parent / w) if isinstance(w, str) else sys.exit('no "words" file in this edit.json: give the .srt instead')
        out, cur = [], []
        for i, w in enumerate(d):
            cur.append(w)
            if i + 1 == len(d) or d[i + 1]["start"] - w["end"] > .35 or len(cur) >= 9: out.append((cur[0]["start"], cur[-1]["end"], " ".join(c["word"].strip() for c in cur))); cur = []
        return out
    s = p.read_text(encoding="utf-8-sig")
    if p.suffix == ".srt":
        cues = [(secs(a), secs(b), re.sub(r"\{[^}]*\}|<[^>]+>", "", " ".join(t.split())).strip()) for a, b, t in re.findall(r"(\d+:\d+:\d+[,.]\d+)\s*-->\s*(\d+:\d+:\d+[,.]\d+)[^\n]*\n(.*?)(?:\n\s*\n|\Z)", s, re.S)]
        out = []          # short caption cues joined back into spoken lines
        for c in cues:
            if out and c[0] - out[-1][1] < .3 and len((out[-1][2] + " " + c[2]).split()) <= 9: out[-1] = (out[-1][0], c[1], out[-1][2] + " " + c[2])
            else: out.append(c)
        return out
    return [(None, None, x.strip()) for x in s.splitlines() if x.strip()]
def match(text):
    w = re.findall(r"[a-z]+", text.lower()); hit = [(sum(x in v[0].split() for x in w), -min(w.index(x) for x in w if x in v[0].split()), k) for k, v in T.items() if any(x in v[0].split() for x in w)]
    return [k for _, _, k in sorted(hit, reverse=True)]
def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument("src", type=Path); a.add_argument("--out", type=Path); a.add_argument("--sheet", type=Path); a.add_argument("--all", action="store_true"); o = a.parse_args()
    if not o.src.is_file(): sys.exit(f"{o.src}: no such file")
    L = lines(o.src); rows, last, png = [], None, []
    if not L: sys.exit(f"{o.src}: no spoken lines found")
    for s, e, t in L:
        m = match(t); pick = next((k for k in m if k != last), m[0] if m else None); last = pick
        when = f"{s:.1f}-{e:.1f}" if s is not None else ""
        for k in (m if o.all else [pick] if pick else []): rows.append((when, t, k, T[k][1], ", ".join(T[k][2]), T[k][3])); png += [x for x in T[k][2] if x not in png]
        if not m: rows.append((when, t, "", "speaker on camera", "", ""))
    txt = "| Time (s) | Line | About | Our scene (ready now) | Free PNG | Or film this |\n|---|---|---|---|---|---|\n" + "\n".join("| " + " | ".join(r) + " |" for r in rows) + "\n"
    (o.out.write_text(txt) if o.out else print(txt)); n = sum(1 for r in rows if r[2]); print(f"{len(L)} lines, {n} picks" + (f", wrote {o.out}" if o.out else ""))
    if o.sheet and png: subprocess.run([sys.executable, str(Path(__file__).with_name("png_kit.py")), "sheet", ", ".join(png[:12]), "--out", str(o.sheet)], check=True)
if __name__ == "__main__": main()
