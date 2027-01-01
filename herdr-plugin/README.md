# ducktape — Herdr plugin

F10 cycles Herdr-recognised agents. That is the whole plugin.

- **No tmux, no split, no new tabs, no state files, no bindings, no default
  agent, no params.** The F2 toggle was tried in three shapes (split pane,
  new tab, per-tab pair) and dropped: none matched the original ducktape
  feel, and Herdr already owns agent detection, persistence and native
  session restore.
- Herdr owns agents, detection, persistence and session restore
  (`herdr integration install opencode hermes codex`); ducktape only picks
  the next agent in `herdr agent list` order, wrapping to the first.
  If the current pane is not an agent, F10 goes to the first recognised
  agent.

## Requirements

- Herdr `>= 0.9.0` (server running, `herdr` on `PATH`)
- `python3` on `PATH`
- At least one agent integration installed (see Settings)

## Install

```sh
cd herdr-plugin
./install.sh
```

`install.sh` is idempotent — safe to run twice:

1. Links the plugin once (`herdr plugin link .`) and enables it.
2. Adds the F10 keybinding to `~/.config/herdr/config.toml` inside a
   `# ducktape` / `# /ducktape` marker block (added only once) and reloads
   the config.

Agent integrations (`herdr integration install …`) are not installed here —
ducktape just uses whatever Herdr already recognises.

Verify:

```sh
herdr plugin list                       # ducktape, enabled
herdr plugin action list --plugin ducktape
grep -A5 '^# ducktape$' ~/.config/herdr/config.toml
```

## Key

| Key | Action |
|---|---|
| `F10` | Next Herdr-recognised agent in server order (wraps to the first) |

The binding is a `[[keys.command]]` entry with `type = "plugin_action"` and
`command = "ducktape.cycle"` in `~/.config/herdr/config.toml`, injected
idempotently by `install.sh`. No other keys are touched.

## Settings

There is no ducktape configuration file and no state directory. Everything
is Herdr's:

- **Which agents are recognised:** `herdr integration install <kind>` /
  `herdr integration status`. Supported kinds include `opencode`, `hermes`,
  `codex`, `claude`, `gemini`, `cursor`, and others. Agents are recognised
  by Herdr's per-agent state hooks, not by ducktape.
- **Cycle order:** the order of `herdr agent list` (server order). ducktape
  does not sort, filter by directory, or remember anything; closing an
  agent removes it from the next cycle.
- **Keybinding:** edit the `# ducktape` block in
  `~/.config/herdr/config.toml` directly, or re-run `./install.sh` after
  removing the block.

Manual invocation (same code path as F10):

```sh
herdr plugin action invoke ducktape.cycle
HERDR_BIN_PATH=$(command -v herdr) python3 ducktape.py cycle
```

## Uninstall

```sh
./uninstall.sh
```

Idempotent and residue-free:

- Disables and unlinks the plugin (`herdr plugin disable/unlink ducktape`).
- Removes the `# ducktape` keybinding block and reloads the config.
- Removes any `config`/`state` directories left by earlier, stateful
  versions of this package.

Integrations are shared with plain Herdr use and are left untouched. After
uninstall, `herdr plugin list` shows no plugins and `config.toml` is back
to its pre-install content.

## Tests

```sh
cd herdr-plugin
python3 -m unittest discover -s tests -v
python3 scripts/merge_keybindings.py --add /tmp/config.toml   # then --remove
```

## Layout

```text
herdr-plugin/
  herdr-plugin.toml       # manifest: single cycle action
  ducktape.py             # cycle only (HERDR_BIN_PATH CLI calls)
  install.sh / uninstall.sh
  scripts/merge_keybindings.py
  tests/test_ducktape.py
  README.md               # this file
```

## Limitations

- F10 is the only feature. Per-directory sessions, toggling between a shell
  and an agent, and bindings were intentionally removed.
- Plugin v1 has no runtime action registration, so the cycle action is
  declared in `herdr-plugin.toml` and keyed from the host `config.toml`.
