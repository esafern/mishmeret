# A git that gives the guard no answer is not a no: the plan and the build (#2982)

mishmeret-verifier, 2026-12-28. builder-2981 at ae5957ba302fc81e2a0352195009d6d973c28fb4, from main 60b823cc; notes/PLAN-GIT-UNANSWERED.md.
What passes, form by form, is on the Board alone until every pin has moved.

Verdict: **READY TO LAND**. Two LOWs and one NIT; none holds it.

- THE SUITE, in four parts at once: 882 passed, none skipped.
- THE CASE is a guard gap, so its reach is its case: main. Run with a git that sleeps 30 s, on a scratch project, in three forms: 8185ee87
  refuses, 4e82ced1 lets through, the build refuses. Two of the three again through the shim that the projects' hook runs: the same, and the
  build answers in 11.2 and 11.5 s of the hook's 15.
- MISHMERET'S OWN HOOK asks git once more, in its own shim, before the guard: 20.3 s with that git. That is past the 15 s, where the entry's
  `"onFailure": "block"` refuses the call; read in the settings and in README's Limits, not run in Claude Code. Not a hole.
- THE THREE QUESTIONS, the parent's guard against the build's, on 14 odd paths: one differs, a path of 2,000,000 characters, None before and
  an OSError now. No command that long can be started here (ARG_MAX is 1,048,576). A NUL raises at both.
- NOTHING ON THE WAY CATCHES IT: of role_guard.py's 27 `try`s, one that catches anything reaches the three questions, main()'s, which refuses.
- WHERE GIT ANSWERS it is asked as often as before: six commands with a counting git, the same questions and the same answer.
- THE REF HOOK takes the fault as a refusal, and gains by it: the case is on the Board. Its `refusal` was run; the push's two callers were read,
  under the same `try`. `--install` ends in a
  traceback that names the timeout, exit 1 as before, no hook written.
- NO OTHER STORED ROW LOST ITS LINE: the 721 rows of role_guard.py in the drill's manifest.
- THE OLD GUARD AGAINST THE NEW, 60b823cc against ae5957ba, on the 8,070 commands our own roles ran in two days, each as the role that ran it:
  0 changed, no fault. The rest of the record was not run: where git answers, the three functions are the same text.
- THE ROWS: u1 to u5 RED, each in the test of what it takes out.

LOW 1. A TEST THAT A STARVED MACHINE TURNS RED. test_a_folder_that_is_no_repository_is_still_none asks the real git, with the wait that the
`hook` fixture cuts to 1 s for every test. With each start of git late by 1.1 s it fails, by TimeoutExpired; by 0.3 s it passes. If never fixed,
a gate on a starved machine is red for no fault of the change, as main's was at b4b663fa. Run, on a copy: the cut moved from the
fixture into the test whose git hangs; all 5 pass at 0 and at 1.1 s, and u1 to u5 are RED still.

LOW 2. One more of git's silences read as a no, older than this piece, and the plan's reason for leaving it does not hold for every config: on
the Board alone, in the verdict.

NIT. "Cannot be started" is tested for a folder's repository alone: with OSError caught again in `_refs_there` or in `_tracked`, the tests pass.
Nothing is seen of it: the folder's repository is asked first, of the same git.
