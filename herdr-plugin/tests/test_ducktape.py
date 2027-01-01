#!/usr/bin/env python3
"""Unit tests for ducktape F10 cycle logic. No Herdr server needed."""

import importlib.util
import os
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("ducktape", ROOT / "ducktape.py")
ducktape = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ducktape)


class TestCycle(unittest.TestCase):
    def test_next_wraps_and_defaults_to_first(self):
        agents = [{"pane_id": "p1"}, {"pane_id": "p2"}, {"pane_id": "p3"}]
        self.assertEqual(ducktape.next_agent_pane(agents, "p2"), "p3")
        self.assertEqual(ducktape.next_agent_pane(agents, "p3"), "p1")
        self.assertEqual(ducktape.next_agent_pane(agents, "shell"), "p1")
        self.assertEqual(ducktape.next_agent_pane(agents, None), "p1")
        self.assertIsNone(ducktape.next_agent_pane([], "p1"))
        self.assertIsNone(ducktape.next_agent_pane([{"agent": "x"}], "p1"))

    def test_dry_run_does_not_call_subprocess(self):
        os.environ["DUCKTAPE_DRY_RUN"] = "1"
        try:
            with mock.patch.object(ducktape.subprocess, "run") as run:
                ducktape.herdr_run(["agent", "list"])
                run.assert_not_called()
        finally:
            os.environ.pop("DUCKTAPE_DRY_RUN", None)


if __name__ == "__main__":
    unittest.main()
