"""Tests for skill/agents-sync/agents_sync.py. Run: scripts/ci.sh"""

import contextlib
import io
import json
import pathlib
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "skill" / "agents-sync"))
import agents_sync  # noqa: E402

SOURCE = """## Pull requests
- Keep PRs focused.

## Commits
- Imperative mood in the subject line.
"""


def make_repo(parent: pathlib.Path, name: str = "repo") -> pathlib.Path:
    repo = parent / name
    (repo / ".git").mkdir(parents=True)  # a bare marker is enough for the check
    return repo


class SyncTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = pathlib.Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def run_sync(self, repo, dry_run=False, origin=None):
        return agents_sync.sync_target(repo, SOURCE, dry_run, origin)

    def test_creates_agents_when_absent(self):
        repo = make_repo(self.tmp)
        report = self.run_sync(repo)
        text = (repo / "AGENTS.md").read_text()
        self.assertEqual(report["agents_md"], "created")
        self.assertIn(agents_sync.BEGIN_PREFIX, text)
        self.assertIn("## Pull requests", text)
        self.assertIn("## Project-specific", text)
        self.assertEqual(sorted(p.name for p in repo.iterdir()), [".git", "AGENTS.md"])

    def test_origin_is_named_in_marker(self):
        repo = make_repo(self.tmp)
        origin = agents_sync.Origin("https://github.com/autonomouslogic/AGENTS.md",
                                    "2026-12-17T09:58:59Z")
        self.run_sync(repo, origin=origin)
        text = (repo / "AGENTS.md").read_text()
        self.assertIn("synced from https://github.com/autonomouslogic/AGENTS.md, "
                      "latest commit 2026-12-17T09:58:59Z", text)

    def test_new_origin_date_updates_marker(self):
        repo = make_repo(self.tmp)
        self.run_sync(repo, origin=agents_sync.Origin("https://example.test/a", "2026-01-01T00:00:00Z"))
        report = self.run_sync(repo, origin=agents_sync.Origin("https://example.test/a", "2026-02-01T00:00:00Z"))
        text = (repo / "AGENTS.md").read_text()
        self.assertEqual(report["agents_md"], "updated")
        self.assertIn("2026-02-01T00:00:00Z", text)
        self.assertNotIn("2026-01-01T00:00:00Z", text)
        self.assertEqual(text.count(agents_sync.BEGIN_PREFIX), 1)

    def test_plain_marker_is_replaced_by_origin_marker(self):
        repo = make_repo(self.tmp)
        self.run_sync(repo)
        report = self.run_sync(repo, origin=agents_sync.Origin("https://example.test/a", "2026-02-01T00:00:00Z"))
        self.assertEqual(report["agents_md"], "updated")
        self.assertIn("2026-02-01T00:00:00Z", (repo / "AGENTS.md").read_text())

    def test_second_run_is_unchanged(self):
        repo = make_repo(self.tmp)
        self.run_sync(repo)
        report = self.run_sync(repo)
        self.assertEqual(report["agents_md"], "unchanged")

    def test_source_change_replaces_block_and_keeps_project_section(self):
        repo = make_repo(self.tmp)
        self.run_sync(repo)
        (repo / "AGENTS.md").write_text(
            (repo / "AGENTS.md").read_text().replace("## Project-specific\n",
                                                     "## Project-specific\n- Test: make test\n")
        )
        new_source = SOURCE.replace("Keep PRs focused.", "Keep PRs small.")
        report = agents_sync.sync_target(repo, new_source, False, None)
        text = (repo / "AGENTS.md").read_text()
        self.assertEqual(report["agents_md"], "updated")
        self.assertIn("Keep PRs small.", text)
        self.assertNotIn("Keep PRs focused.", text)
        self.assertIn("- Test: make test", text)

    def test_overlap_detected_between_project_and_shared(self):
        repo = make_repo(self.tmp)
        (repo / "AGENTS.md").write_text("## Pull requests\n- Always squash merge.\n")
        report = self.run_sync(repo)
        self.assertEqual(report["overlaps"], ["Pull requests"])
        self.assertEqual(report["agents_md"], "updated")
        text = (repo / "AGENTS.md").read_text()
        # Existing unmarked content is kept below the block, not lost.
        self.assertIn("- Always squash merge.", text)
        self.assertLess(text.index(agents_sync.END), text.index("- Always squash merge."))

    def test_dry_run_writes_nothing(self):
        repo = make_repo(self.tmp)
        report = self.run_sync(repo, dry_run=True)
        self.assertEqual(report["agents_md"], "created")
        self.assertFalse((repo / "AGENTS.md").exists())

    def test_non_git_directory_is_an_error(self):
        plain = self.tmp / "plain"
        plain.mkdir()
        with self.assertRaises(ValueError):
            self.run_sync(plain)

    def test_cli_json_output_and_exit_code(self):
        repo = make_repo(self.tmp)
        source = self.tmp / "AGENTS.md"
        source.write_text(SOURCE)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = agents_sync.main(["--source", str(source), "--json", str(repo)])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(buf.getvalue())[0]["agents_md"], "created")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = agents_sync.main(["--source", str(source), "--json", str(self.tmp)])
        self.assertEqual(code, 1)


if __name__ == "__main__":
    unittest.main()
