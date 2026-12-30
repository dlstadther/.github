"""Check a pull request title and description against the shared format.

Reads PR_TITLE and PR_BODY from the environment. Prints one line for each problem and exits 1 if there are any.
"""

import os
import re
import sys

TEMPLATE_URL = "https://github.com/dlstadther/.github/blob/main/.github/PULL_REQUEST_TEMPLATE.md"
EXAMPLE_TITLE = "feat(auth): add login flow"

ALLOWED_TYPES = ("feat", "fix", "docs", "chore", "refactor", "test", "ci", "build", "perf", "style", "revert")
# The accepted headings of each section, the current one first. The old headings stay valid because open pull requests
# and some repositories still use them.
REQUIRED_SECTIONS = (
    ("Motivation", "Why"),
    ("Risk and Mitigation", "Risk"),
    ("What changed",),
    ("Testing",),
    ("Review focus",),
)

TITLE_PATTERN = re.compile(rf"(?:{'|'.join(ALLOWED_TYPES)})(?:\([a-z0-9][a-z0-9._/-]*\))?!?: \S.*")

# One pattern for all three constructs, because the leftmost one wins: a comment marker in code is text, and a code
# fence in a comment is hidden. GitHub treats an unclosed fence or comment as open to the end, so \Z closes both.
CODE_OR_COMMENT_PATTERN = re.compile(
    r"""
      ^[ ]{0,3}(?P<fence>`{3,}(?=[^`\n]*$)|~{3,})[^\n]*$
        .*?
        (?:^[ ]{0,3}(?P=fence)[`~]*[ \t]*$|\Z)
    | (?P<inline_code>`[^`\n]+`)
    | <!--.*?(?:-->|\Z)
    """,
    re.DOTALL | re.MULTILINE | re.VERBOSE,
)
FENCED_CODE_PLACEHOLDER = "[code block]"

SECTION_BOUNDARY_PATTERN = re.compile(r"^ {0,3}#{1,2}[ \t]+(?P<name>.*?)(?:[ \t]+#+)?[ \t]*$", re.MULTILINE)


def is_valid_title(title: str) -> bool:
    return TITLE_PATTERN.fullmatch(title) is not None


def to_visible_text(body: str) -> str:
    """Remove HTML comments, and replace fenced code so that its lines cannot look like headings."""

    def to_replacement(match: re.Match[str]) -> str:
        if match["fence"]:
            return FENCED_CODE_PLACEHOLDER
        return match["inline_code"] or ""

    return CODE_OR_COMMENT_PATTERN.sub(to_replacement, body.replace("\r\n", "\n"))


def get_section_texts(body: str) -> dict[str, str]:
    """Map each heading name to the text below it. Text under a repeated heading is joined."""
    visible_text = to_visible_text(body)
    boundaries = list(SECTION_BOUNDARY_PATTERN.finditer(visible_text))
    section_ends = [boundary.start() for boundary in boundaries[1:]] + [len(visible_text)]
    sections: dict[str, str] = {}
    for boundary, section_end in zip(boundaries, section_ends):
        if not boundary[0].lstrip().startswith("##"):
            continue
        name = boundary["name"]
        sections[name] = sections.get(name, "") + visible_text[boundary.end() : section_end].strip()
    return sections


def find_problems(*, title: str, body: str) -> list[str]:
    problems = []
    if not is_valid_title(title):
        problems.append(
            "The PR title is not a Conventional Commit. Change it to `type(scope): message`, for example "
            f"`{EXAMPLE_TITLE}`. The scope is optional and lowercase. Put `!` before the colon for a breaking change. "
            f"Types: {', '.join(ALLOWED_TYPES)}."
        )
    sections = get_section_texts(body)
    for accepted_names in REQUIRED_SECTIONS:
        present_names = [name for name in accepted_names if name in sections]
        if not present_names:
            problems.append(
                f"The PR description has no `## {accepted_names[0]}` section. "
                f"Add that exact heading with text below it. "
                f"Template: {TEMPLATE_URL}"
            )
        elif not any(sections[name] for name in present_names):
            problems.append(
                f"The `## {present_names[0]}` section is empty. "
                f"Write text below the heading. HTML comments do not count. "
                f"Template: {TEMPLATE_URL}"
            )
    return problems


def main() -> int:
    problems = find_problems(title=os.environ["PR_TITLE"], body=os.environ["PR_BODY"])
    if not problems:
        print("The PR title and description follow the shared format.")
        return 0
    for problem in problems:
        # The ::error:: prefix makes GitHub show the message on the pull request.
        print(f"::error title=PR format::{problem}")
    print(
        "Edit the PR title or description to fix this. The edit starts a new check. "
        "Do not re-run this job, because a re-run reads the old title and description."
    )
    return 1


if __name__ == "__main__":
    sys.exit(main())
