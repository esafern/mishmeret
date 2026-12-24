# Plan: mutate.py shipped to every project, and a row that says where it goes red (Board #176 A)

## The case

- The first project's roles wrote 462 mutation scripts by hand. Ours sat in `.claude/skills/guard-measure/`, which no
  project gets, and nothing told them of it (#2316, #2319). Their verifier ran ours on five rows, five RED, and keeps
  to it.
- 2026-12-24: a row of our own, notes/fence's f13, was RED at the wrong line of the right test. Only reading the line
  showed it (#2319).
- Which test failed was not printed, only its first `E ` line.

## The design

A SHIPPED SKILL OF ITS OWN, `mishmeret/skills/mishmeret-mutations/`: mutate.py, moved with git, and a SKILL.md of three
steps. It needs no config part, so a guard-only project gets it too, and a pi role through its --skill line.
Every role sees a skill's description at its start, and that is what was missing.
- Not in mishmeret-review, though that is the shorter change: by its description that skill is the verifier's alone,
  and other roles write mutations too. Its folder is also outside this role's lane.

WHICH TEST: each row's line names the tests that failed, read from pytest's last summary, then the first `E ` line.

WHERE IT MUST GO RED: an optional fifth element, a text - the test's name, or words of its failure. The row is RED only
when one test failed, alone, and its id or its first `E ` line holds the text. Else it is ELSEWHERE, and the exit is 1.
- A text and not a list of tests, as #2319 sketched it: f13 went red in its own test, so a test's name would have passed
  it.
- The fourth element may be null, for FILE. f13 names its words now. No other stored row changes.

WHAT IT DOES NOT DO:
- The drill does not read the fifth element. It runs with `-x` and keeps the failing test's id, as before.
- A text is found anywhere: `test_f` is also found in `test_f_too`.
- With `-x`, a second failing test is not seen.
- No faster rows (#2319's 5): not measured here.

ITS COST: one more skill's description, about 380 characters, in each session of every project.

## Files

- mishmeret/skills/mishmeret-mutations/mutate.py (moved from .claude/skills/guard-measure/) and SKILL.md (new)
- mishmeret/link_skills.py, README.md, docs/REFERENCE.md
- .claude/skills/guard-measure/SKILL.md and self-check.json, .claude/skills/mutation-drill/SKILL.md, drill.py and
  manifest.json (Board #176 A)
- tests/test_guard_measure.py, test_mutation_drill.py, test_sessions.py, test_setup_project.py, test_shipped_skills.py
- notes/fence/mutations.json, notes/PLAN-MUTATE-SHIPPED.md, notes/LOG.md, notes/STATE-mishmeret-builder.md
