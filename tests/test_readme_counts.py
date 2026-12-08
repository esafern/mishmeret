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
