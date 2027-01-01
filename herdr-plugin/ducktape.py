#!/usr/bin/env python3
"""ducktape — a Herdr plugin: F10 cycles Herdr-recognised agents.

Deliberately minimal: no tmux, no split, no new tabs, no state files.
Herdr owns agents, detection, persistence and session restore.
ducktape only picks the next agent in `herdr agent list` order.
"""

import json
import os
import shlex
import shutil
import subprocess
import sys


class HerdrError(RuntimeError):
    pass


def herdr_bin() -> str:
    return os.environ.get("HERDR_BIN_PATH") or shutil.which("herdr") or "herdr"


def herdr_run(args: list[str], timeout: int = 15) -> dict:
    cmd = [herdr_bin(), *args]
    if os.environ.get("DUCKTAPE_DRY_RUN") == "1":
        print("[dry-run]", " ".join(shlex.quote(a) for a in cmd))
        return {}
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    if proc.returncode != 0:
        raise HerdrError(f"herdr {' '.join(args)} failed ({proc.returncode}): {proc.stderr.strip() or proc.stdout.strip()}")
    try:
        return json.loads(proc.stdout) if proc.stdout.strip() else {}
    except json.JSONDecodeError as exc:
        raise HerdrError(f"herdr {' '.join(args)}: invalid JSON output") from exc


def notify(title: str, body: str = "") -> None:
    try:
        args = ["notification", "show", title]
        if body:
            args += ["--body", body]
        herdr_run(args, timeout=5)
    except Exception:
        pass


def list_agents() -> list[dict]:
    data = herdr_run(["agent", "list"])
    return data.get("result", {}).get("agents", [])


def current_pane_id() -> str:
    if os.environ.get("HERDR_PANE_ID"):
        return os.environ["HERDR_PANE_ID"]
    ctx_raw = os.environ.get("HERDR_PLUGIN_CONTEXT_JSON", "")
    if ctx_raw:
        try:
            ctx = json.loads(ctx_raw)
            for key in ("focused_pane_id", "pane_id", "focusedPaneId"):
                if ctx.get(key):
                    return str(ctx[key])
        except (json.JSONDecodeError, AttributeError):
            pass
    data = herdr_run(["pane", "current", "--current"])
    pane = data.get("result", {}).get("pane", {})
    if not pane.get("pane_id"):
        raise HerdrError("cannot determine current pane")
    return pane["pane_id"]


def next_agent_pane(agents: list[dict], current_pane_id: str | None) -> str | None:
    """Next Herdr-recognised agent in server order, wrapping around."""
    if not agents:
        return None
    ids = [a["pane_id"] for a in agents if a.get("pane_id")]
    if not ids:
        return None
    if current_pane_id in ids:
        return ids[(ids.index(current_pane_id) + 1) % len(ids)]
    return ids[0]


def cmd_cycle() -> int:
    agents = list_agents()
    if not agents:
        notify("ducktape", "no recognised agents")
        return 1
    target = next_agent_pane(agents, current_pane_id())
    if not target:
        return 1
    herdr_run(["agent", "focus", target])
    return 0


COMMANDS = {"cycle": cmd_cycle}


def main(argv: list[str]) -> int:
    if not argv or argv[0] not in COMMANDS:
        print("usage: ducktape.py cycle", file=sys.stderr)
        return 2
    try:
        return COMMANDS[argv[0]]()
    except HerdrError as exc:
        print(f"ducktape: {exc}", file=sys.stderr)
        return 1
    except subprocess.TimeoutExpired:
        print("ducktape: herdr command timed out", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
