#!/usr/bin/env python3
"""doctor.py: check the whole system in one run, before a job or when something fails (2027-01-02; owner: "Double check the
whole system", "make yourself as smooth and fast as much possible").

  python3 scripts/doctor.py           the check, about 10 s: PASS / WARN / FAIL per line, the fix beside each one
  python3 scripts/doctor.py --fix     also installs what is missing and free (Python modules, Blender as a module)
  python3 scripts/doctor.py --quick   skips the browser launch and the Blender check (about 2 s)

What it checks:
  tools      ffmpeg with libass, x264, zimg, freetype, rubberband; node; Playwright's Chromium (it launches it)
  python     every module the skill's scripts import, found or not (names mapped to their pip packages)
  fonts      Inter and Inter Display on the system (the default faces); the bundled faces in assets/fonts
  logo       the original logo file, sha256 as in reference/look.md (decision 1)
  docs       every scripts/, templates/ or assets/ path the docs name exists
  blender    scripts/bpy.sh's Blender-as-a-module venv (needed only for glass_scene, light_rig, paper3d, bg_plant)
  places     the private reels repo (the owner's footage, brand-private.json, the glass plates), free disk space
"""
import ast, hashlib, importlib.util, os, re, shutil, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent; SKILL = HERE.parent; REPO = SKILL.parents[2]
REELS = Path(os.environ.get("NH_REELS", "/home/user/nutrition-hub-reels"))
LOGO_SHA = "1ceaeb7a9ca284fa859de4009237dc52d1827656518150a81f4de6922c20e28d"
PIP = {"cv2": "opencv-python-headless", "PIL": "pillow", "yaml": "pyyaml", "sklearn": "scikit-learn", "skimage": "scikit-image",
       "faster_whisper": "faster-whisper", "huggingface_hub": "huggingface_hub", "soundfile": "soundfile", "onnxruntime": "onnxruntime"}
LOCAL_ONLY = {"bpy", "mathutils", "bmesh", "shapely"}          # run inside bpy.sh's venv, not the system Python
out = {"PASS": 0, "WARN": 0, "FAIL": 0}


def say(level, what, detail="", fix=""):
    out[level] += 1
    print(f"{level:4s}  {what:10s} {detail}" + (f"\n            fix: {fix}" if fix and level != "PASS" else ""))


def run(cmd, timeout=60):
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    except (OSError, subprocess.TimeoutExpired) as e:
        return subprocess.CompletedProcess(cmd, 1, "", str(e))


def tools(quick):
    if not shutil.which("ffmpeg"):
        return say("FAIL", "ffmpeg", "not found", "apt-get install -y ffmpeg")
    conf = run(["ffmpeg", "-hide_banner", "-buildconf"]).stdout
    ver = run(["ffmpeg", "-hide_banner", "-version"]).stdout.split("\n")[0].split(" ")[2]
    miss = [x for x in ("libass", "libx264", "libzimg", "libfreetype", "librubberband") if f"enable-{x}" not in conf]
    say("FAIL" if miss else "PASS", "ffmpeg", f"{ver}" + (f", missing {', '.join(miss)}" if miss else ", libass x264 zimg freetype rubberband"),
        "a full ffmpeg build (apt-get install -y ffmpeg)")
    node = run(["node", "--version"]).stdout.strip()
    say("PASS" if node else "FAIL", "node", node or "not found", "install Node 20 or newer")
    if node and not quick:
        js = "const {chromium}=require('playwright');chromium.launch().then(async b=>{console.log(b.version());await b.close()}).catch(e=>{console.error(e.message);process.exit(1)})"
        r = run(["node", "-e", js], 90)
        say("PASS" if r.returncode == 0 else "FAIL", "chromium", r.stdout.strip() or r.stderr.strip()[:160],
            "npm i -g playwright (the browser in /opt/pw-browsers is used; never run playwright install)")


def python(fix):
    std = set(sys.stdlib_module_names); need = {}
    for f in sorted((HERE).glob("*.py")):
        try:
            tree = ast.parse(f.read_text(errors="ignore"))
        except SyntaxError as e:
            say("FAIL", "python", f"{f.name} does not parse: {e}")
            continue
        for n in ast.walk(tree):
            mods = [a.name for a in n.names] if isinstance(n, ast.Import) else ([n.module] if isinstance(n, ast.ImportFrom) and n.module and n.level == 0 else [])
            for m in mods:
                top = m.split(".")[0]
                if top in std or top in LOCAL_ONLY or (HERE / f"{top}.py").exists():
                    continue
                need.setdefault(top, set()).add(f.name)
    miss = sorted(m for m in need if importlib.util.find_spec(m) is None)
    if miss and fix:
        pk = [PIP.get(m, m) for m in miss]; print(f"      installing {' '.join(pk)}")
        run([sys.executable, "-m", "pip", "install", "-q", *pk], 900)
        importlib.invalidate_caches(); miss = [m for m in miss if importlib.util.find_spec(m) is None]
    if miss:
        say("WARN", "python", f"{len(need) - len(miss)} of {len(need)} modules; missing " + ", ".join(f"{m} ({', '.join(sorted(need[m])[:2])})" for m in miss),
            f"python3 scripts/doctor.py --fix  (pip install {' '.join(PIP.get(m, m) for m in miss)})")
    else:
        say("PASS", "python", f"all {len(need)} modules the scripts import")


def fonts():
    fam = run(["fc-list", ":", "family"]).stdout
    have = {x for x in ("Inter Display", "Inter") if re.search(rf"(^|,){x}(,|$)", fam, re.M)}
    say("PASS" if len(have) == 2 else "FAIL", "fonts", "Inter and Inter Display on the system" if len(have) == 2 else f"missing {', '.join({'Inter', 'Inter Display'} - have)}",
        "install Inter 4 (rsms.me/inter, OFL) into ~/.local/share/fonts, then fc-cache -f")
    bundled = list((SKILL / "assets/fonts").glob("*.[to]tf")) + list((SKILL / "assets/fonts").glob("*.woff2"))
    say("PASS" if bundled else "WARN", "fonts", f"{len(bundled)} bundled faces in assets/fonts")


def logo():
    p = SKILL / "assets/logo/nutrition-hub-logo.png"
    ok = p.exists() and hashlib.sha256(p.read_bytes()).hexdigest() == LOGO_SHA
    say("PASS" if ok else "FAIL", "logo", "original file intact (sha256 matches)" if ok else "missing or changed",
        "git checkout -- assets/logo/nutrition-hub-logo.png (never redraw it)")


def docs():
    files = [SKILL / "SKILL.md", *sorted((SKILL / "reference").glob("*.md")), REPO / "CLAUDE.md"]
    bad, seen = [], set()
    for d in files:
        if not d.exists():
            continue
        for m in re.findall(r"(?<![\w./-])(?:scripts|templates|assets)/[A-Za-z0-9_./-]+\.(?:py|cjs|html|css|json|js|sh)(?![\w.])", d.read_text()):
            if m in seen:
                continue
            seen.add(m)
            if not (SKILL / m).exists() and not any(SKILL.parent.glob(f"*/{m}")) and "ghost-editor" not in d.name:          # ghost-editor.md names an outside skill's files
                bad.append(f"{m} ({d.name})")
    say("WARN" if bad else "PASS", "docs", f"{len(seen)} paths named, " + (f"{len(bad)} not found: {', '.join(bad[:6])}" if bad else "all found"),
        "correct the path in that doc, or note that the file lives in another skill")


def blender(fix, quick):
    v = Path(os.environ.get("NH_BPY", Path.home() / ".cache/nh-bpy"))
    if (v / "bin/python").exists() and quick:
        return say("PASS", "blender", f"venv present in {v} (not loaded in --quick)")
    if (v / "bin/python").exists():
        r = run([str(v / "bin/python"), "-c", "import bpy; print(bpy.app.version_string)"], 120)
        if r.returncode == 0:
            return say("PASS", "blender", f"bpy {r.stdout.strip()} in {v} (scripts/bpy.sh)")
    if fix:
        r = run([str(HERE / "bpy.sh"), "--check"], 1800)
        return say("PASS" if r.returncode == 0 else "FAIL", "blender", (r.stdout or r.stderr).strip()[-160:], "scripts/bpy.sh --check")
    say("WARN", "blender", "not set up (only the ray-traced glass, light rig, paper 3D and plant scenes need it)",
        "scripts/bpy.sh --check  (once, about 400 MB, 1 minute)")


def places():
    if REELS.exists():
        priv = (REELS / "brand-private.json").exists(); plates = (REELS / "Backgrounds/Real-Glass/plates.json").exists()
        say("PASS" if priv and plates else "WARN", "reels repo", f"{REELS}: brand-private.json {'yes' if priv else 'NO'}, glass plates {'yes' if plates else 'NO'}",
            "pull the private reels repo; the owner's handle and phone live only there")
    else:
        say("WARN", "reels repo", f"not here ({REELS}): the owner's footage, brand-private.json and the glass plates live in it",
            "attach the private reels repo to the session (add_repo), then clone it to /home/user/nutrition-hub-reels")
    free = shutil.disk_usage(str(SKILL)).free / 2**30
    say("PASS" if free > 8 else "WARN", "disk", f"{free:.0f} GB free", "delete old timeline_work/ folders and scratch renders")


def main():
    fix, quick = "--fix" in sys.argv, "--quick" in sys.argv
    print(f"doctor: {SKILL.name}{' (fix)' if fix else ''}")
    tools(quick); python(fix); fonts(); logo(); docs(); blender(fix, quick); places()
    print(f"\n{out['PASS']} pass, {out['WARN']} warn, {out['FAIL']} fail")
    sys.exit(1 if out["FAIL"] else 0)


if __name__ == "__main__":
    main()
