#!/bin/sh
# ducktape (Herdr plugin) installer — idempotent. F10 only, no state.
set -eu

PLUGIN_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
HERDR_BIN=${HERDR_BIN:-herdr}
CONFIG_PATH=${HERDR_CONFIG_PATH:-"$HOME/.config/herdr/config.toml"}

command -v "$HERDR_BIN" >/dev/null 2>&1 || { echo "herdr not found on PATH" >&2; exit 1; }
command -v python3 >/dev/null 2>&1 || { echo "python3 not found on PATH" >&2; exit 1; }
[ -f "$PLUGIN_DIR/herdr-plugin.toml" ] || { echo "herdr-plugin.toml missing in $PLUGIN_DIR" >&2; exit 1; }

# Agent integrations make agents recognised by `herdr agent list`; install once.
for kind in opencode hermes codex; do
    if "$HERDR_BIN" integration status 2>/dev/null | grep -q "^${kind}: current"; then
        echo "integration $kind: already current"
    else
        "$HERDR_BIN" integration install "$kind"
    fi
done

if "$HERDR_BIN" plugin list 2>/dev/null | grep -q ducktape; then
    echo "plugin ducktape: already linked"
else
    "$HERDR_BIN" plugin link "$PLUGIN_DIR"
fi
"$HERDR_BIN" plugin enable ducktape >/dev/null 2>&1 || true

mkdir -p "$(dirname -- "$CONFIG_PATH")"
python3 "$PLUGIN_DIR/scripts/merge_keybindings.py" --add "$CONFIG_PATH"
"$HERDR_BIN" server reload-config >/dev/null 2>&1 || true

echo "ducktape installed (plugin id: ducktape)"
echo "  F10 -> cycle recognised agents"
