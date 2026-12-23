# The slow guard (2026-12-23)

1b378dd664697de29a7bc9341388e355992a5611 (builder-slow-guard, four commits on feffdb26; mishmeret-builder's #2286), read
against notes/PLAN-SLOW-GUARD.md, which is in it.

Verdict: **READY TO LAND** (#2290), no finding.

## The case

Real: the first project's verifier's 6.4 seconds (#2148), and one command of our own record over the guard's 12. Run
again here through the hook's own entry point, a process with the event on its stdin (hook_time.py), on a busy machine:
`bash agents-morning.sh --help` 8.4 seconds by main's guard and 3.3 by this one; `agents.sh ROLE` 1.6 and 1.2;
`git status` 0.3 by each. The answers are the same.

## The checks, each on a copy

- The suite, in three parts at once: 103, 170 and 282, the 555 collected.
- Its four mutations and the two stored rows it aims again (script-and-cd s7, env-gap f14): each RED.
- RULE 45. The builder's run, read again from its decision files (read45.py): its two guards are main's and this
  head's, byte for byte, and its rules.py is the skill's.
  - Mishmeret's 47,897 commands, each as the role that ran it and each as the builder: 0 differ.
  - The first project's 277,940, each as the role that ran it: 2 differ, once each way. Both are the in-place rule,
    which asks git, and the builder had paused the run in the middle of them. Judged again alone here, both guards
    refuse both.
  - Run again by this role on a fresh extract of Mishmeret's record (my45.py), each command as the role that ran it:
    48,657 commands, 0 differ, 0 faults.
- THE QUESTION THE BUILDER ASKS, does a kept answer depend on its arguments alone (oracle.py): `_found` and `_in`
  wrapped so that each answer is also found afresh, `_levels` too, and compared by span, group and text, with nothing
  emptied between commands, which is stricter than the guard. 2,028 commands of our record and 1,635 of the first
  project's: 109,943 answers, 61,048 of them kept ones; 0 wrong, and 0 changed by a caller after they were given.
- The callers of `_found`, 13 beside `scripts_run`: each a `for` over the answer. None outside role_guard.py.
- The REFERENCE's new line (Board #168 A): each writer it names judged as text in a role's own worktree, 16 forms: all
  pass, as it says. `sed -i`, `cp` and `>` are refused there, so the probe reaches the rule.

## Findings

None.

The plan's parts (R64): each of its files is in the diff. R5: `functools.lru_cache`, as `_levels` beside it has; no
second memo. Net: 7 code lines more in role_guard.py (14 in and 5 out by git's count).

Not run: a judgment by the live hook under a pin; the builder's last passes, every command of the first project as its
builder and of both as their operators, were still going. They ask the same readers, which the oracle covers.
