#!/bin/bash
# bpy.sh: run any of our Blender scripts with Blender as a Python module (free), from one shared setup (2027-01-02; owner:
# "make your workflow as smooth as well as quick as possible"). The first run builds the venv once (about a minute, 400 MB);
# every later run starts at once. It replaced a venv per script (bl/, v/) set up by hand.
#
#   scripts/bpy.sh glass_scene.py OUT.exr 56 100 main fade
#   scripts/bpy.sh light_rig.py cut.png OUT_DIR --lights red,blinds
#   scripts/bpy.sh paper3d.py pieces.json out.png 1080 64
#   scripts/bpy.sh bg_plant.py room.png
#   scripts/bpy.sh --check          (set up if needed, print the version, run nothing)
#
# NH_BPY=/path picks another venv folder (default ~/.cache/nh-bpy).
set -e
V="${NH_BPY:-$HOME/.cache/nh-bpy}"
PKGS="bpy==5.3.1 shapely pillow"
if ! "$V/bin/python" -c "import bpy" 2>/dev/null; then
  echo "bpy.sh: setting up Blender 5.3.1 as a Python module in $V (once, about 400 MB)" >&2
  if command -v uv >/dev/null; then
    uv venv -q --allow-existing --python 3.13 "$V" && uv pip install -q --python "$V/bin/python" $PKGS
  else
    python3.13 -m venv "$V" && "$V/bin/pip" install -q $PKGS
  fi
fi
if [ "$1" = "--check" ]; then exec "$V/bin/python" -c "import bpy; print('bpy', bpy.app.version_string, 'ready in $V')"; fi
S="$1"; shift
[ -f "$S" ] || S="$(cd "$(dirname "$0")" && pwd)/$S"
exec "$V/bin/python" "$S" "$@"
