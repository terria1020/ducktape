#!/usr/bin/env python3
"""Idempotently add/remove the ducktape block in Herdr's config.toml.

Usage:
  merge_keybindings.py --add    <config.toml>
  merge_keybindings.py --remove <config.toml>

The block is delimited by `# ducktape` / `# /ducktape` markers.
--add is a no-op when the marker is present; --remove is a no-op when absent.
Only the marker block is touched; the rest of the file is preserved byte-wise
except for a single trailing newline normalisation on append.
"""

import re
import sys
from pathlib import Path

BLOCK = """\
# ducktape
[[keys.command]]
key = "f10"
type = "plugin_action"
command = "ducktape.cycle"
description = "ducktape: cycle recognised agents"
# /ducktape
"""

MARKER = re.compile(r"^# ducktape$", re.MULTILINE)


def add(path: Path) -> int:
    text = path.read_text(encoding="utf-8") if path.exists() else ""
    if MARKER.search(text):
        return 0
    if text and not text.endswith("\n"):
        text += "\n"
    if text:
        text += "\n"
    path.write_text(text + BLOCK, encoding="utf-8")
    return 0


def remove(path: Path) -> int:
    if not path.exists():
        return 0
    text = path.read_text(encoding="utf-8")
    if not MARKER.search(text):
        return 0
    pattern = re.compile(r"\n# ducktape\n.*?\n# /ducktape\n|^# ducktape\n.*?\n# /ducktape\n", re.DOTALL)
    new_text, count = pattern.subn("", text, count=1)
    if count == 0:
        return 0
    path.write_text(new_text, encoding="utf-8")
    return 0


def main(argv: list[str]) -> int:
    if len(argv) != 2 or argv[0] not in ("--add", "--remove"):
        print("usage: merge_keybindings.py --add|--remove <config.toml>", file=sys.stderr)
        return 2
    path = Path(argv[1])
    return add(path) if argv[0] == "--add" else remove(path)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
