import os
import subprocess
import sys
import unittest
from pathlib import Path

REPOSITORY_ROOT = Path(__file__).resolve().parent.parent
SCRIPT_PATH = REPOSITORY_ROOT / "scripts" / "check_pr.py"
sys.path.insert(0, str(SCRIPT_PATH.parent))

from check_pr import EXAMPLE_TITLE, TEMPLATE_URL, find_problems, is_valid_title  # noqa: E402

VALID_BODY = """## Why
Users need it.

## What changed
Added a check.

## Review focus
The title pattern.

## Testing
Ran the unit tests.

## Risk
None
"""


def find_body_problems(body: str) -> list[str]:
    return find_problems(title=EXAMPLE_TITLE, body=body)


class TitleTest(unittest.TestCase):
    def test_conventional_titles_are_valid(self):
        for title in (
            "feat: add login",
            "fix(web): close the menu",
            "feat!: drop the old API",
            "refactor(abc-123)!: move the parser",
            "revert: feat: add login",
        ):
            with self.subTest(title=title):
                self.assertTrue(is_valid_title(title))

    def test_other_titles_are_invalid(self):
        for title in (
            "",
            "Add login",
            "feature: add login",
            "Feat: add login",
            "feat(Web): add login",
            "feat(): add login",
            "feat:add login",
            "feat: ",
            "feat (web): add login",
            "feat!(web): add login",
        ):
            with self.subTest(title=title):
                self.assertFalse(is_valid_title(title))


class BodyTest(unittest.TestCase):
    def test_complete_body_has_no_problems(self):
        self.assertEqual(find_body_problems(VALID_BODY), [])

    def test_crlf_body_has_no_problems(self):
        self.assertEqual(find_body_problems(VALID_BODY.replace("\n", "\r\n")), [])

    def test_extra_section_is_allowed(self):
        self.assertEqual(find_body_problems(VALID_BODY + "\n## Screenshots\n"), [])

    def test_missing_section_is_reported(self):
        problems = find_body_problems(VALID_BODY.replace("## Testing\n", ""))
        self.assertEqual(len(problems), 1)
        self.assertIn("no `## Testing` section", problems[0])

    def test_unedited_template_reports_every_section_as_empty(self):
        template = (REPOSITORY_ROOT / ".github" / "PULL_REQUEST_TEMPLATE.md").read_text()
        problems = find_body_problems(template)
        self.assertEqual(len(problems), 5)
        for problem in problems:
            self.assertIn("section is empty", problem)

    def test_multiline_comment_is_not_section_text(self):
        body = VALID_BODY.replace("None", "<!-- first line\nsecond line -->")
        self.assertIn("`## Risk` section is empty", find_body_problems(body)[0])

    def test_text_next_to_a_comment_is_section_text(self):
        self.assertEqual(find_body_problems(VALID_BODY.replace("None", "<!-- hint -->\nNone")), [])

    def test_heading_in_a_comment_is_not_a_section(self):
        body = VALID_BODY.replace("## Risk\nNone", "<!--\n## Risk\nNone\n-->")
        self.assertIn("no `## Risk` section", find_body_problems(body)[0])

    def test_heading_in_fenced_code_is_not_a_section(self):
        for fence in ("```", "~~~", "````"):
            with self.subTest(fence=fence):
                body = VALID_BODY.replace("## Risk\nNone", f"{fence}md\n## Risk\nNone\n{fence}")
                self.assertIn("no `## Risk` section", find_body_problems(body)[0])

    def test_shorter_fence_does_not_close_a_longer_fence(self):
        body = VALID_BODY.replace("## Risk\nNone", "````\n```\n## Risk\nNone\n```\n````")
        self.assertIn("no `## Risk` section", find_body_problems(body)[0])

    def test_fenced_code_is_section_text(self):
        body = VALID_BODY.replace("Ran the unit tests.", "```sh\n## a shell comment\nmake test\n```")
        self.assertEqual(find_body_problems(body), [])

    def test_comment_marker_in_code_does_not_hide_later_sections(self):
        for code in ("`<!--`", "```html\n<!--\n```"):
            with self.subTest(code=code):
                self.assertEqual(find_body_problems(VALID_BODY.replace("Users need it.", code)), [])


class ScriptTest(unittest.TestCase):
    def run_script(self, *, title: str, body: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(SCRIPT_PATH)],
            env={**os.environ, "PR_TITLE": title, "PR_BODY": body},
            capture_output=True,
            text=True,
            check=False,
        )

    def test_valid_pull_request_exits_zero(self):
        self.assertEqual(self.run_script(title=EXAMPLE_TITLE, body=VALID_BODY).returncode, 0)

    def test_all_problems_are_reported_in_one_run(self):
        result = self.run_script(title="Add login", body="")
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout.count("::error"), 6)
        self.assertIn(EXAMPLE_TITLE, result.stdout)
        self.assertIn(TEMPLATE_URL, result.stdout)


if __name__ == "__main__":
    unittest.main()
