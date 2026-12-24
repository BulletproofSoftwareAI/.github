"""Tests of actions/release-notes/release_notes.py; no network."""
import datetime as dt
import importlib.util
import pathlib
import unittest
from unittest import mock

PATH = pathlib.Path(__file__).parents[2] / "actions/release-notes/release_notes.py"
spec = importlib.util.spec_from_file_location("release_notes", PATH)
rn = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rn)

LOG = """# Changelog

## Unreleased
- next

## 1.1.30 — 2026-12-07
- thirty

## 1.1.3 — 2026-11-06 a short title
See [the doc](docs/a.md), [web](https://example.com/x) and [below](#old).
```
## 9.9.9 — 2026-01-01
[code](docs/b.md)
```

## [1.0.0] — 2026-04-16
- first

## 0.1.0.dev1 — 2026-10-29
- dev one

## 0.0.9
- undated
"""
NOW = dt.datetime(2026, 12, 24, 12, tzinfo=dt.timezone.utc)


def day(text):
    return dt.datetime.fromisoformat(text + "T00:00:00+00:00")


class Sections(unittest.TestCase):
    def test_versions_do_not_match_by_prefix(self):
        self.assertIn("a short title", rn.section(LOG, "1.1.3")[1])
        self.assertEqual(rn.section(LOG, "1.1.30")[2], "- thirty")
        self.assertIsNone(rn.section(LOG, "0.1.0"))
        self.assertIsNone(rn.section(LOG, "0.1.0.dev12"))
        self.assertEqual(rn.section(LOG, "0.1.0.dev1")[2], "- dev one")
        self.assertEqual(rn.section(LOG, "1.0.0")[0], "2026-04-16")

    def test_a_heading_in_a_code_block_is_text(self):
        self.assertIsNone(rn.section(LOG, "9.9.9"))

    def test_order(self):
        rising = ["0.1.0.dev8", "0.1.0.dev10", "0.1.0", "0.2.9", "0.2.10", "1.0.0-rc.1", "1.0.0"]
        self.assertEqual(sorted(reversed(rising), key=rn.order), rising)


class Notes(unittest.TestCase):
    def test_section_date_title_and_links(self):
        date, body = rn.notes(LOG, "o/r", "v1.1.3", "2026-11-09", "2026-12-24", lambda: "never")
        self.assertEqual(date, "2026-11-06")
        self.assertTrue(body.startswith("Released 2026-11-06. This page was added on 2026-12-24"))
        self.assertIn("**a short title**", body)
        self.assertIn("(https://github.com/o/r/blob/v1.1.3/docs/a.md)", body)
        self.assertIn("(https://example.com/x)", body)
        self.assertIn("blob/v1.1.3/CHANGELOG.md#old)", body)
        self.assertIn("[code](docs/b.md)", body)

    def test_fallbacks(self):
        date, body = rn.notes(LOG, "o/r", "p--v2.0.0", "2026-11-09", None, lambda: "* a PR")
        self.assertEqual((date, body), ("2026-11-09", "Released 2026-11-09.\n\n* a PR\n"))
        self.assertEqual(rn.notes(LOG, "o/r", "v0.0.9", "2026-01-02", None, None)[0], "2026-01-02")


class Backfill(unittest.TestCase):
    def run_it(self, tags, releases, builder=None, only=""):
        made = []

        def fake(*args, data=None):
            made.append(data)

        with mock.patch.object(rn, "gh", fake), \
                mock.patch.object(rn, "pages", lambda _: releases), \
                mock.patch.object(rn, "tag_dates", lambda: {t: day(d) for t, d in tags.items()}), \
                mock.patch.object(rn, "builds_on_release", lambda: builder), \
                mock.patch.object(rn, "read_changelog", lambda: LOG):
            code = rn.backfill("o/r", 24, only, False, now=NOW)
        return code, made

    def test_only_missing_old_tags_and_never_latest(self):
        code, made = self.run_it(
            {"v1.0.0": "2026-04-16", "v1.1.3": "2026-11-06", "v1.1.30": "2026-12-07",
             "v0.1.0.dev1": "2026-10-29", "nightly": "2026-10-01", "v1.1.31": "2026-12-24"},
            [{"tag_name": "v1.1.30", "draft": False}, {"tag_name": "v1.0.0", "draft": True}],
            "release.yml")
        self.assertEqual(code, 0)
        self.assertEqual([m["tag_name"] for m in made], ["v0.1.0.dev1", "v1.1.3"])
        self.assertEqual({m["make_latest"] for m in made}, {"false"})
        self.assertEqual([m["prerelease"] for m in made], [True, False])
        self.assertEqual(made[1]["name"], "v1.1.3 (2026-11-06)")

    def test_a_newest_tag_that_needs_a_build_is_reported_not_made(self):
        tags = {"v1.1.30": "2026-12-07"}
        old = [{"tag_name": "v1.1.3", "draft": False}]
        self.assertEqual(self.run_it(tags, old, "release.yml"), (1, []))
        code, made = self.run_it(tags, old)
        self.assertEqual((code, made[0]["make_latest"]), (0, "legacy"))

    def test_only(self):
        self.assertEqual(self.run_it({"v1.0.0": "2026-04-16"}, [], only="v1.1.3"), (0, []))


class Fill(unittest.TestCase):
    def run_it(self, body):
        calls = []

        def fake(*args, data=None):
            calls.append(data)
            return {"id": 1, "body": body, "published_at": "2026-12-08T00:00:00Z"}

        with mock.patch.object(rn, "gh", fake), mock.patch.object(rn, "tag_dates", lambda: {}), \
                mock.patch.object(rn, "read_changelog", lambda: LOG):
            rn.fill("o/r", "v1.1.30")
        return [c for c in calls if c]

    def test_written_notes_are_never_replaced(self):
        self.assertEqual(self.run_it("by hand"), [])
        self.assertIn("- thirty", self.run_it(" \n")[0]["body"])


class Check(unittest.TestCase):
    def ask(self, before, after, log=LOG):
        return rn.problems("v.json", f'"version": "{before}"', f'"version": "{after}"', log, ["v.json"])

    def test_versioned(self):
        self.assertEqual(self.ask("1.1.3", "1.1.3"), [])
        self.assertEqual(self.ask("1.1.3", "1.1.30"), [])
        self.assertIn("has no '## 1.1.4", self.ask("1.1.3", "1.1.4")[0])
        self.assertIn("no date", self.ask("0.0.8", "0.0.9")[0])
        self.assertIn("is empty", self.ask("1.0.0", "2.0.0", "## 2.0.0 — 2026-12-24\n")[0])

    def test_where_a_version_is_read(self):
        self.assertEqual(rn.version_in('PROTOCOL = 1\n__version__ = "1.4.1"  # source\n'), "1.4.1")
        self.assertEqual(rn.version_in('[project]\nversion = "0.3.0"\n'), "0.3.0")
        self.assertEqual(rn.version_in('{"name": "x", "version": "2.0.0"}'), "2.0.0")
        self.assertIsNone(rn.version_in('dynamic = ["version"]\nrequires-python = ">=3.12.0"\n'))

    def test_unversioned(self):
        self.assertEqual(rn.problems("", None, None, LOG, ["a.py", "CHANGELOG.md"]), [])
        self.assertEqual(len(rn.problems("", None, None, LOG, ["a.py"])), 1)


if __name__ == "__main__":
    unittest.main()
