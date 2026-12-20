#!/usr/bin/env bash
# Installs the Star Wars layout into a Herdr home and switches to it.
# Needs the Power Tools mods already installed (github.com/stefanoginella/herdr-powertools).
# Anything it would replace is first moved to backups/star-wars-<time>/.
set -euo pipefail

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
HERDR_HOME="${HERDR_APP_HOME:-$HOME/.config/herdr-app}"
STAMP="$(date +%Y%m%d-%H%M%S)"
BACKUP="$HERDR_HOME/backups/star-wars-$STAMP"
LAYOUT="star-wars"
MODS=(hangar hangar-bay holonet-toast)
THEMES=(rebel empire)

fail() { echo "install.sh: $*" >&2; exit 1; }
command -v python3 >/dev/null || fail "python3 is needed to merge settings.json."
[ -d "$HERDR_HOME" ] || fail "no Herdr home at $HERDR_HOME. Open Herdr once, or set HERDR_APP_HOME."
for needed in spaces-sidebar mark-agents-unread file-explorer git-panel hide-names toast-names; do
  [ -d "$HERDR_HOME/mods/$needed" ] || fail "Power Tools is not installed (no mods/$needed). Install it first."
done

keep_aside() {
  if [ -e "$HERDR_HOME/$1" ]; then
    mkdir -p "$(dirname "$BACKUP/$1")"
    mv "$HERDR_HOME/$1" "$BACKUP/$1"
    echo "  moved the old $1 to backups/star-wars-$STAMP/"
  fi
}

echo "Installing into $HERDR_HOME"
mkdir -p "$HERDR_HOME/layouts" "$HERDR_HOME/themes" "$HERDR_HOME/mods" "$HERDR_HOME/backgrounds"
for mod in "${MODS[@]}"; do
  keep_aside "mods/$mod"
  # Staged, then renamed: Herdr sees the mod only once all its files are there.
  rm -rf "$HERDR_HOME/mods/.stage-$mod"
  cp -R "$REPO/mods/$mod" "$HERDR_HOME/mods/.stage-$mod"
  mv "$HERDR_HOME/mods/.stage-$mod" "$HERDR_HOME/mods/$mod"
done
for theme in "${THEMES[@]}"; do
  keep_aside "themes/$theme.json"
  cp "$REPO/themes/$theme.json" "$HERDR_HOME/themes/"
done
keep_aside "backgrounds/$LAYOUT"
cp -R "$REPO/backgrounds/$LAYOUT" "$HERDR_HOME/backgrounds/$LAYOUT"
keep_aside "layouts/$LAYOUT.png"
cp "$REPO/layouts/$LAYOUT.png" "$HERDR_HOME/layouts/"
keep_aside "layouts/$LAYOUT.json"
cp "$REPO/layouts/$LAYOUT.json" "$HERDR_HOME/layouts/"

# Sounds live in the person's settings, and the layout's options start as Power Tools' do.
target="$HERDR_HOME/settings.json"
if [ -e "$target" ]; then mkdir -p "$BACKUP" && cp "$target" "$BACKUP/settings.json"; fi
python3 - "$target" "$REPO/settings.snippet.json" "$LAYOUT" <<'PY'
import json, os, sys
target, snippet, layout = sys.argv[1:4]
def merge(base, extra):
    for k, v in extra.items():
        if isinstance(v, dict) and isinstance(base.get(k), dict):
            merge(base[k], v)
        else:
            base[k] = v
    return base
try:
    current = json.load(open(target)) if os.path.exists(target) else {}
except json.JSONDecodeError as e:
    sys.exit(f"install.sh: {target} is not valid JSON ({e}); fix it and run again.")
merge(current, json.load(open(snippet)))
layouts = current.setdefault("layouts", {})
if layout not in layouts and "herdr-powertools" in layouts:
    layouts[layout] = dict(layouts["herdr-powertools"])
with open(target, "w") as f:
    json.dump(current, f, indent=2)
    f.write("\n")
PY
echo "  merged sounds and layout options into settings.json"

if command -v herdr-app >/dev/null; then
  for mod in "${MODS[@]}"; do
    (cd "$HERDR_HOME" && herdr-app check "mods/$mod") || fail "mods/$mod did not load; see the message above."
  done
  herdr-app do layout.switch "{\"name\":\"$LAYOUT\"}" >/dev/null \
    || echo "Herdr isn't running: pick Star Wars with ctrl-shift-l when it opens."
fi

if [ "$(uname)" = "Darwin" ] && ! command -v terminal-notifier >/dev/null; then
  echo
  echo "Optional: banners with the character when Herdr is in the background:"
  echo "  brew install terminal-notifier && open \"\$(brew --prefix terminal-notifier)/terminal-notifier.app\""
fi
echo "Done. ctrl-shift-l switches layouts."
