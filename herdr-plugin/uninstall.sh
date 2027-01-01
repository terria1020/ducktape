#!/bin/sh
# ducktape (Herdr plugin) uninstaller — idempotent, leaves no residue.
# ducktape keeps no state of its own; integrations are shared and left alone.
set -eu

PLUGIN_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
HERDR_BIN=${HERDR_BIN:-herdr}
CONFIG_PATH=${HERDR_CONFIG_PATH:-"$HOME/.config/herdr/config.toml"}

"$HERDR_BIN" plugin disable ducktape >/dev/null 2>&1 || true
"$HERDR_BIN" plugin unlink ducktape >/dev/null 2>&1 || true

python3 "$PLUGIN_DIR/scripts/merge_keybindings.py" --remove "$CONFIG_PATH"
"$HERDR_BIN" server reload-config >/dev/null 2>&1 || true

# Drop directories left by earlier, stateful versions.
rm -rf "${XDG_CONFIG_HOME:-$HOME/.config}/herdr/plugins/config/ducktape" \
       "${XDG_STATE_HOME:-$HOME/.local/state}/herdr/plugins/ducktape" \
       "${XDG_CONFIG_HOME:-$HOME/.config}/ducktape-herdr" \
       "${XDG_STATE_HOME:-$HOME/.local/state}/ducktape-herdr" 2>/dev/null || true

echo "ducktape uninstalled (integrations left untouched)"
