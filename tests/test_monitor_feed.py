#!/usr/bin/env python3
"""Tests for how the monitoring tools handle the AWS What's New feed."""

import contextlib
import io
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import feedparser

sys.path.insert(0, str(Path(__file__).parent.parent))

from tools import monitor_aws_changes, propose_ontology_updates


class TestFeedOutage(unittest.TestCase):
    """An unreadable What's New feed must fail the run, not look like a quiet week."""

    RSS = "<rss version='2.0'><channel><title>What's New</title>{}</channel></rss>"
    OLD_ITEM = (
        "<item><title>Old news</title><link>https://example.com</link><description>d</description>"
        "<pubDate>Mon, 06 Jan 2020 09:00:00 GMT</pubDate></item>"
    )

    def run_tool(self, tool, feed, *args):
        """Run a tool's main() on a canned feed; return its exit code, stdout, stderr and logs."""
        parsed = feedparser.parse(feed)
        stdout, stderr = io.StringIO(), io.StringIO()
        with (
            tempfile.TemporaryDirectory() as tmp,
            contextlib.chdir(tmp),  # the tools write to ./monitoring
            mock.patch.object(tool, "setup_tool_logging"),  # it replaces the root log handlers
            mock.patch.object(monitor_aws_changes.feedparser, "parse", return_value=parsed),
            mock.patch.object(sys, "argv", ["tool", *args]),
            mock.patch.dict(os.environ, {"OPENAI_API_KEY": "unused", "GITHUB_OUTPUT": "out"}),
            self.assertLogs(level="INFO") as logs,
            contextlib.redirect_stdout(stdout),
            contextlib.redirect_stderr(stderr),
        ):
            code = tool.main()
            wrote = sorted(p.name for p in Path(tmp).iterdir() if p.is_file())
        return code, stdout.getvalue(), stderr.getvalue(), "\n".join(logs.output), wrote

    def test_unreadable_feed_fails_both_tools(self):
        # Connection refused, an error page, and a valid feed with nothing in it.
        for feed in ("http://127.0.0.1:1/", "<html><p>Unavailable</p></html>", self.RSS.format("")):
            with self.subTest(feed=feed, tool="monitor"):
                code, stdout, stderr, _, wrote = self.run_tool(
                    monitor_aws_changes, feed, "--output", "report.json"
                )
                self.assertEqual(code, 1)
                self.assertIn("Could not read", stderr)
                self.assertNotIn("No significant changes", stdout)
                self.assertEqual(wrote, [])
            with self.subTest(feed=feed, tool="propose"):
                code, _, _, logs, wrote = self.run_tool(propose_ontology_updates, feed)
                self.assertEqual(code, 1)
                self.assertIn("Could not read", logs)
                self.assertEqual(wrote, [])

    def test_quiet_week_still_succeeds(self):
        feed = self.RSS.format(self.OLD_ITEM)
        code, stdout, _, _, _ = self.run_tool(monitor_aws_changes, feed)
        self.assertEqual(code, 0)
        self.assertIn("No significant changes", stdout)
        code, _, _, _, wrote = self.run_tool(propose_ontology_updates, feed)
        self.assertEqual((code, wrote), (0, ["out"]))  # wrote findings=false for the workflow


if __name__ == "__main__":
    unittest.main(verbosity=2)
