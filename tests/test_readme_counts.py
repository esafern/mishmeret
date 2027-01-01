"""The counts the README and the reference give match the files they count (the reviewer's "you do all 7",
2026-12-09: a count typed by hand beside the files goes stale in silence - LESSONS.md, "a README's table of commands is
typed by hand")."""
import os
import re

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORDS = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight", 9: "nine", 10: "ten"}


def read(*path):
    with open(os.path.join(ROOT, *path), encoding="utf-8") as fh:
        return fh.read()


def check(readme, reference):
    """The lessons, the shipped skills and the review skill's rules, counted in the files and found in the two texts.
    A rule is counted by its definition line, so a retired rule's id left as a gap (SKILL.md: never reused) counts
    nothing."""
    lessons = len(re.findall(r"^- \*\*[A-Z]", read("LESSONS.md"), re.M))
    folder = os.path.join(ROOT, "mishmeret", "skills")
    skills = sum(os.path.isfile(os.path.join(folder, d, "SKILL.md")) for d in os.listdir(folder))
    rules = len(re.findall(r"^- \(R\d+\)", read("mishmeret", "skills", "mishmeret-review", "SKILL.md"), re.M))
    says = lambda text, pattern: re.search(pattern.replace(" ", r"\s+"), text, re.I)  # a line may wrap at a space
    assert says(readme, rf"\b{lessons} named rules"), f"LESSONS.md holds {lessons} lessons; the README differs"
    assert says(readme, rf"\*\*{WORDS[skills]} shipped skills\*\*"), f"{skills} skills ship; the README differs"
    assert says(readme, rf"\({rules} numbered rules"), f"the review skill has {rules} rules; the README differs"
    assert says(reference, rf"holds {WORDS[skills]} Claude Code skills"), f"{skills} skills ship; the reference differs"


def test_the_counts_match_the_files():
    check(read("README.md"), read("docs", "REFERENCE.md"))


STALE = {"lessons": ("readme", r"\d+ named rules", "1 named rules"),
         "skills": ("readme", r"\*\*\w+ shipped skills\*\*", "**One shipped skills**"),
         "rules": ("readme", r"\(\d+(\s+)numbered", r"(1\1numbered"),
         "the reference's skills": ("reference", r"holds \w+ Claude Code skills", "holds one Claude Code skills")}


@pytest.mark.parametrize("count", sorted(STALE))
def test_a_stale_count_fails(count):
    texts = {"readme": read("README.md"), "reference": read("docs", "REFERENCE.md")}
    which, pattern, stale = STALE[count]
    changed = re.sub(pattern, stale, texts[which])
    assert changed != texts[which]
    texts[which] = changed
    with pytest.raises(AssertionError):
        check(texts["readme"], texts["reference"])


def test_mishmeret_has_one_version_number_and_the_readme_says_where():
    """Board #244 A: 1.0 needs a version number, in one place, and the README's rule for raising it."""
    assert re.fullmatch(r"\d+\.\d+\.\d+\n", read("VERSION"))
    part = read("README.md").split("\n## The version\n")[1].split("\n## ")[0]
    assert "[VERSION](VERSION)" in part and read("VERSION").strip() not in read("README.md"), "no second copy to go stale"


def named(section):
    """The functions (`name()`) and tests (`test_...`) a section of the reference names in backticks, and those not
    defined in mishmeret/, .claude/ or tests/."""
    names = set(re.findall(r"`(\w+)\(\)`", section)) | set(re.findall(r"`(test_\w+)`", section))
    defined = set()
    for top in ("mishmeret", ".claude", "tests"):
        for folder, _, files in os.walk(os.path.join(ROOT, top)):
            for f in files:
                if f.endswith(".py"):
                    defined |= set(re.findall(r"^\s*def (\w+)\(", read(folder, f), re.M))
    return names, names - defined


def test_the_checks_table_names_functions_and_tests_that_exist():
    """notes/PLAN-TEST-AUDIT-CODE.md item 9 (mishmeret-architect's condition 15): "How a change is checked" names the
    code and the tests behind each control; a name renamed or removed fails here, not in a reader's hands. A name
    made up is caught (the control)."""
    section = read("docs", "REFERENCE.md").split("## How a change is checked", 1)[1].split("\n## ", 1)[0]
    names, missing = named(section)
    assert len(names) >= 10 and not missing, (len(names), missing)
    assert named(section + " `no_such_function()` `test_no_such_test`")[1] == {"no_such_function", "test_no_such_test"}
