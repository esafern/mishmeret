"""The README's counts match the files they count (the reviewer's "you do all 7", 2026-12-09: a count typed by hand
beside the files goes stale in silence - LESSONS.md, "a README's table of commands is typed by hand")."""
import os
import re

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORDS = {1: "One", 2: "Two", 3: "Three", 4: "Four", 5: "Five", 6: "Six", 7: "Seven", 8: "Eight", 9: "Nine", 10: "Ten"}


def read(*path):
    with open(os.path.join(ROOT, *path), encoding="utf-8") as fh:
        return fh.read()


def check(readme):
    """What the README counts, counted in the files: the lessons, the shipped skills, the review skill's rules."""
    lessons = len(re.findall(r"^- \*\*[A-Z]", read("LESSONS.md"), re.M))
    folder = os.path.join(ROOT, "mishmeret", "skills")
    skills = sum(os.path.isfile(os.path.join(folder, d, "SKILL.md")) for d in os.listdir(folder))
    rules = [int(r) for r in re.findall(r"^- \(R(\d+)\)", read("mishmeret", "skills", "mishmeret-review", "SKILL.md"),
                                        re.M)]
    assert rules == list(range(1, len(rules) + 1)), "the review skill's rules are not R1..RN in order"
    says = lambda pattern: re.search(pattern.replace(" ", r"\s+"), readme)     # a line may wrap between two words
    assert says(rf"\b{lessons} named rules"), f"LESSONS.md holds {lessons} lessons; the README differs"
    assert says(rf"\*\*{WORDS[skills]} shipped skills\*\*"), f"mishmeret/skills/ ships {skills}; the README differs"
    assert says(rf"\({len(rules)} numbered rules"), f"the review skill has {len(rules)} rules; the README differs"


def test_readme_counts_match_the_files():
    check(read("README.md"))


@pytest.mark.parametrize("count", ["named rules", "shipped skills", "numbered"])
def test_a_stale_count_fails(count):
    readme = read("README.md")
    stale = {"named rules": lambda t: re.sub(r"\d+ named rules", "1 named rules", t),
             "shipped skills": lambda t: re.sub(r"\*\*\w+ shipped skills\*\*", "**One shipped skills**", t),
             "numbered": lambda t: re.sub(r"\(\d+(\s+)numbered", r"(1\1numbered", t)}[count](readme)
    assert stale != readme
    with pytest.raises(AssertionError):
        check(stale)
