import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import spec  # noqa: E402

GOOD = """# Spec: Transfer limit

Status: approved
Domain: banking

## Problem

Customers can send more than their daily limit by splitting a transfer.

## Goals

- No customer exceeds the daily limit.

## Non-goals

- Changing the limit itself.

## Requirements

### REQ-001: Block over the limit

WHEN a transfer would take the day's total above the limit, the system SHALL reject it.

- Priority: must
- Source: ticket 12
- Acceptance:
  - REQ-001.1: Given a limit of 1000 and 900 sent, when 101 is sent, then it is rejected
  - REQ-001.2: Given a limit of 1000 and 900 sent, when 100 is sent, then it is accepted

### REQ-002: Explain the rejection

WHEN a transfer is rejected, the system SHALL show the amount still available today.

- Priority: should
- Source: support team
- Acceptance:
  - REQ-002.1: Given 100 left, when 101 is rejected, then the message shows 100

## Failure cases

- IF the ledger cannot be read, THEN the system SHALL reject the transfer.

## Constraints

- Performance: none

## Open questions

- [x] Does the day follow the customer's time zone? Yes.
"""

TASKS = """# Tasks
- [x] T1: Sum today's transfers (REQ-001)
  - Done when: `pytest tests/test_total.py` passes
- [ ] T2: Reject over the limit (REQ-001)
  - Done when: `pytest tests/test_limit.py` passes
  - Depends: T1
- [ ] T3: Show the amount left (REQ-002)
  - Done when: `pytest tests/test_message.py` passes
  - Depends: T2
"""


def run(*argv):
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        code = spec.main([str(a) for a in argv])
    return code, out.getvalue()


class Check(unittest.TestCase):
    def test_good_spec_has_no_findings(self):
        self.assertEqual(spec.check_spec(GOOD), ([], []))

    def test_new_file_is_a_draft_that_fails_until_filled_and_is_never_overwritten(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "a" / "spec.md"
            self.assertEqual(run("new", path, "--title", "X")[0], 0)
            code, out = run("check", path)
            self.assertEqual(code, 1)
            self.assertIn("placeholder left", out)
            self.assertEqual(run("new", path, "--title", "Y")[0], 2)
            self.assertIn("# Spec: X", path.read_text(encoding="utf-8"))

    def test_requirement_problems(self):
        bad = (GOOD.replace("SHALL reject it", "rejects it").replace("- Priority: should", "- Priority: high")
               .replace("  - REQ-002.1: Given 100 left, when 101 is rejected, then the message shows 100\n", ""))
        errors = "\n".join(spec.check_spec(bad)[0])
        self.assertIn("REQ-001: no 'SHALL'", errors)
        self.assertIn("REQ-002: priority", errors)
        self.assertIn("REQ-002: no acceptance criterion", errors)

    def test_vague_words_warn_unless_measured(self):
        vague = GOOD.replace("SHALL reject it.", "SHALL reject it quickly.")
        self.assertIn("'quickly'", spec.check_spec(vague)[1][0])
        self.assertEqual(spec.check_spec(GOOD.replace("SHALL reject it.", "SHALL reject it quickly, in 200 ms."))[1], [])

    def test_approved_spec_cannot_have_open_questions(self):
        self.assertIn("open question", spec.check_spec(GOOD.replace("- [x] Does", "- [ ] Does"))[0][0])

    def test_missing_failure_behaviour_warns(self):
        text = GOOD.replace("- IF the ledger cannot be read, THEN the system SHALL reject the transfer.", "none")
        self.assertIn("failure behaviour", spec.check_spec(text)[1][0])

    def test_duplicate_id(self):
        self.assertIn("used twice", spec.check_spec(GOOD.replace("### REQ-002", "### REQ-001"))[0][0])


class Tasks(unittest.TestCase):
    reqs = spec.parse_requirements(GOOD)

    def test_ready_follows_dependencies(self):
        tasks = spec.parse_tasks(TASKS)
        self.assertEqual(spec.check_tasks(tasks, self.reqs), ([], []))
        self.assertEqual([t["id"] for t in spec.ready(tasks)], ["T2"])

    def test_problems(self):
        text = (TASKS.replace("  - Done when: `pytest tests/test_total.py` passes\n", "  - Depends: T3\n")
                .replace("(REQ-002)", "(REQ-009)"))
        errors = "\n".join(spec.check_tasks(spec.parse_tasks(text), self.reqs)[0])
        for expected in ("T1: no 'Done when:'", "REQ-009 is not in the spec", "in a loop"):
            self.assertIn(expected, errors)

    def test_uncovered_must_is_an_error_and_should_is_a_warning(self):
        errors, warnings = spec.check_tasks(spec.parse_tasks("- [ ] T1: Set up\n  - Done when: it runs\n"), self.reqs)
        self.assertEqual(errors, ["REQ-001: no task implements it"])
        self.assertIn("REQ-002: no task implements it", warnings)


class Trace(unittest.TestCase):
    def test_ids_in_names_and_comments_count(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "spec.md").write_text(GOOD, encoding="utf-8")
            (root / "tests").mkdir()
            (root / "tests" / "test_limit.py").write_text(
                "def test_REQ_001_1_rejects(): ...\ndef test_old():  # REQ-007\n    ...\n", encoding="utf-8")
            code, out = run("trace", root / "spec.md", "--tests", root / "tests", "--out", root / "t.md")
            self.assertEqual(code, 0, out)
            self.assertIn("REQ-002: no test names it", out)
            self.assertIn("REQ-001: no test names REQ-001.2", out)
            self.assertIn("REQ-007 is named", out)
            self.assertIn("1/2", (root / "t.md").read_text(encoding="utf-8"))

    def test_untested_must_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "spec.md").write_text(GOOD, encoding="utf-8")
            (root / "tests").mkdir()
            code, out = run("trace", root / "spec.md", "--tests", root / "tests")
            self.assertEqual(code, 1)
            self.assertIn("ERROR REQ-001", out)

    def test_the_spec_itself_is_not_a_test(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "spec.md"
            path.write_text(GOOD, encoding="utf-8")
            self.assertEqual(run("trace", path, "--tests", tmp)[0], 1)


if __name__ == "__main__":
    unittest.main()
