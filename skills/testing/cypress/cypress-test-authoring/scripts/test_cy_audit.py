import contextlib
import io
import json
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cy_audit as c  # noqa: E402

E2E = HERE / "fixtures" / "cypress" / "e2e"


def rules(name, source, config=False):
    return sorted({f["rule"] for f in c.audit_source(name, source, config)})


class Audit(unittest.TestCase):
    def test_bad_spec(self):
        self.assertEqual(rules("bad.cy.js", (E2E / "bad.cy.js").read_text(encoding="utf-8")),
                         ["absolute-url", "assigned-command", "brittle-selector", "fixed-wait", "focused-test",
                          "forced-action", "literal-password", "no-assertion", "removed-env", "removed-exec"])

    def test_good_spec_is_clean(self):
        self.assertEqual(rules("good.cy.js", (E2E / "good.cy.js").read_text(encoding="utf-8")), [])

    def test_removed_config(self):
        found = rules("cypress.config.js", "module.exports = { execTimeout: 1, // experimentalSourceRewriting: true\n}",
                      True)
        self.assertEqual(found, ["removed-config"])

    def test_text_inside_strings_does_not_break_test_bounds(self):
        source = 'it("a ) b", () => {\n  cy.get("[data-cy=x]").should("exist");\n});\n'
        self.assertEqual(rules("a.cy.js", source), [])


class Command(unittest.TestCase):
    def run_main(self, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            return c.main(list(args)), out.getvalue()

    def test_folder_and_exit_codes(self):
        code, out = self.run_main(str(HERE / "fixtures"), "--json")
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["files"], 2)
        self.assertEqual(self.run_main(str(HERE / "fixtures"), "--fail-on", "error")[0], 1)
        self.assertEqual(self.run_main(str(E2E / "good.cy.js"), "--fail-on", "warn")[0], 0)
        self.assertEqual(self.run_main("no-such-folder")[0], 2)


if __name__ == "__main__":
    unittest.main()
