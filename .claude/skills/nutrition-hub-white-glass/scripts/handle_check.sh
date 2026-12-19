#!/usr/bin/env bash
# Where is a Nutrition Hub username taken, and are there look-alike accounts? (owner, 2026-11-26: "Add sherlock")
# Sherlock (MIT, github.com/sherlock-project/sherlock, pinned 0.16.2) checks the brand's platforms only.
#
#   bash handle_check.sh                                   # dry run: what would be checked, nothing sent
#   bash handle_check.sh --online                          # the owner's handle (private settings) and its look-alikes
#   bash handle_check.sh --online somename_official
#   bash handle_check.sh --online somename --all-sites     # every site Sherlock knows (400+), on the owner's computer
#
# ONLINE ONLY ON THE OWNER'S ASK (2026-12-19): Sherlock sends each name to every site it checks, so the owner's
# handle leaves this machine. Without --online the script only prints the plan; never run it with --online as a
# "privacy check" or a test. The CSVs (named after the handle) go to a scratch folder outside every git checkout
# ($HANDLE_CHECK_DIR, default $TMPDIR/handle_check), never the current folder: on 2026-12-18 a run from the repo
# root left four of them in the public repo's working tree.
#
# Rule: only for Nutrition Hub's own handles and look-alikes of them (spotting impersonation, choosing a free handle);
# never to look up a private person. Results are "an account with this name exists", not who runs it: check by eye.
# This cloud environment only reaches allowed hosts, so most sites show "Proxy Error" here; run it on the owner's
# computer, or allow the platform hosts in the environment first.
set -euo pipefail
SITES=(Instagram YouTube TikTok threads Twitter Pinterest Snapchat LinkedIn Reddit Telegram GitHub)
names=()
all=0
online=0
for a in "$@"; do
  case "$a" in
    --all-sites) all=1 ;;
    --online) online=1 ;;
    -*) echo "unknown option $a (use --online, --all-sites)"; exit 2 ;;
    *) names+=("$a") ;;
  esac
done
own=0
if [ ${#names[@]} -eq 0 ]; then         # the owner's handle, from the private reels repo (2026-12-17)
  own=1
  h="$(python3 "$(dirname "$0")/private_brand.py" handle | sed 's/^@//')"
  [ -n "$h" ] || { echo "no handle: give one, or add brand-private.json to the reels repo"; exit 1; }
  names=("$h" "$(echo "$h" | sed 's/hub/hub{?}/')")
fi
out="${HANDLE_CHECK_DIR:-${TMPDIR:-/tmp}/handle_check}"
chk="$out"; while [ ! -d "$chk" ]; do chk="$(dirname "$chk")"; done      # checked before anything is made there
if git -C "$chk" rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  echo "refused: $out is inside a git checkout; the CSVs carry the handle in their names (set HANDLE_CHECK_DIR elsewhere)"
  exit 2
fi
mkdir -p "$out"
sites="$([ $all -eq 1 ] && echo "every site Sherlock knows (400+)" || echo "${SITES[*]}")"
if [ $online -eq 0 ]; then
  echo "dry run, nothing sent. With --online this would send $([ $own -eq 1 ] && echo "the owner's handle and 1 look-alike" || echo "${#names[@]} name(s)")"
  echo "to: $sites"
  echo "and write one CSV per name to $out. Run it with --online only when the owner asks for a handle check."
  exit 0
fi
VENV="${SHERLOCK_VENV:-$HOME/.local/sherlock}"
if [ ! -x "$VENV/bin/sherlock" ]; then
  # its own venv: the system pip can't build Sherlock's "stem" dependency on Debian Python
  python3 -m venv "$VENV"
  "$VENV/bin/pip" install -q --upgrade pip setuptools wheel
  "$VENV/bin/pip" install -q "sherlock-project==0.16.2"
fi
args=(--print-all --no-color --timeout 15 --local)
if [ $all -eq 0 ]; then for s in "${SITES[@]}"; do args+=(--site "$s"); done; fi
"$VENV/bin/sherlock" "${names[@]}" "${args[@]}" --csv --folderoutput "$out"
echo "CSV per name in $out (one row per site: found, not found, or error)"
