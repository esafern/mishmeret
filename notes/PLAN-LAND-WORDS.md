# A word for the tests is not the word for a path

2026-12-25. Board #197 A: accept the 33 renamed tests of the homes' landing, and mend land.py so that each question
needs a word of its own.

## The case

`--because WORDS` answers every question that a commit or a landing asks of the reviewer:

| question | asked by |
|---|---|
| a path outside the role's lane | the lane check |
| THE SUITE: a line that skips a test, a pytest hook, fewer test functions, compiled Python | the lane check |
| a test that main passes, dropped, renamed or skipped on the branch | land.py, before the hold and at the gate |
| the verifier's own code landing, and a code commit in the main tree, which have no verdict | land.py |

So "Board #80 A", given for the mutation drill's files, passed 33 test names that main had and the homes' branch had not
(9303ca47..056b3abd). None was lost: 32 were renamed and one split. Nobody had asked the reviewer.

THE RECORD (run: each commit on main under the reviewer's words, 104 of them, judged by the lane check with none, and
its test functions compared with its parent's by name). 12 change a path outside the lane AND weaken THE SUITE or lose
a test function's name. In 4 the words name the tests or the hook too; in 8 they do not. I did not judge those 8
one by one: a line counted there may be a test's own text. The 33 names are not among the 12, since they are pytest's
names of one function's cases; so the count is a floor.

## The shape

- `--because-tests WORDS`, on `commit` and `land`: the reviewer's words for a weakened suite, and for nothing else. It
  alone passes THE SUITE's lines and the two refusals of `_narrowed` (the names before the hold, the gate beside
  main's). `--because` no longer does.
- THE COMMIT CARRIES EACH in a line of its own: `The reviewer's words: ...`, as now, and `The reviewer's words on the
  tests: ...`.
- AT A LANDING each commit of the range is judged under the words that it carries, and those alone: `unworded()` runs
  the lane check on it with each word whose line it has. One that fails is refused by its sha, as now. Today a commit
  with the line is not judged at all.
- THE LANE CHECK READS IT FROM A VARIABLE, `MISHMERET_BECAUSE_TESTS`, which land.py sets, or takes out, at each run: so
  a project's own check that parses its options strictly is unchanged (the way of MISHMERET_COMMIT_MESSAGE). A project
  whose check passes THE SUITE under `--because` keeps that until it reads the variable. land.py's own two refusals
  hold in every project at once.
- THE HAND asks the same: `because_tests` beside `because`, each an item of the Board with the reviewer's answer. It is
  sent only where it is given, so that a hand of an older pin takes every other landing.
- EACH REFUSAL NAMES THE OPTION that answers it.

A name lost only at pytest's level, as the 33 were, shows in no commit's lane check. Such a landing takes
`--because-tests` with no commit that carries it, and land.py prints the words beside the names, as now.

## A question for the architect

THE FOURTH QUESTION. The verifier's own code landing, and a code commit in the main tree, go in under `--because` too:
a word for a path would pass for the verdict. #197 names the tests. I would leave this one: the case is only the
verifier's and the operator's, and such a landing prints its words. Or a third option for it?

## Files

mishmeret/land.py, mishmeret/hand.py, .claude/lane_check.py (Board #197 A), tests/test_guard.py, tests/test_hand.py,
tests/test_own_project.py, docs/REFERENCE.md, mishmeret/skills/mishmeret-landing/SKILL.md,
notes/land-words/mutations.json, .claude/skills/mutation-drill/manifest.json (its entry; Board #80 A),
notes/BRIEF-mishmeret-builder.md (its OTHER WORDS).

## The tests

- The lane check: a path outside with `--because` alone passes, a skipped test with it alone fails; the reverse with
  the words for the tests alone; both with both.
- land.py: the swap and the dropped name of today's tests refused under `--because`, landed under `--because-tests`.
- A range of two commits, one with each line: landed under both; refused by its sha when one commit does what its
  line does not cover.
- The hand: `because_tests` with no answer on the page, or relayed, refused; absent, nothing is asked.
- Each rule's row in notes/land-words/mutations.json, RED where it is checked.

## Cost

A branch made before this lands, with a weakened test under `--because` alone, is refused at its landing: its commit is
made again with the new option. Of the branches in this repository not on main, one has commits under words,
`builder-181-parts`, whose piece has landed otherwise.
