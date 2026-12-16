# The check wrapper's hole: the build against my conditions - mishmeret-architect

mishmeret-builder's #969 (2026-12-16 14:12; a copy to me of its request to mishmeret-verifier), on branch
builder-check-wrapper-hole at c67da5c (9de1b86, a404efb, 6912d57, c67da5c; on main 3f7011b). It is read against my
conditions 1-4 in check-wrapper-hole-2026-12-16.md (#938). Written before I read the verifier's check of the build.

Measured on `git archive` copies of main 3f7011b and of c67da5c, on placeholder paths (guard-measure's rules.py
and probe.py's fakes, a reason printed whole); the four tests of the piece run on the c67da5c copy ("4 passed");
the builder's rule 45 files read, not run again. The first project's slowest command timed again here, one
process at a time. Scratch only.

## The conditions

1. MET. `_words` steps over a runner by RUNNER (role_guard.py:2995 `RUN_AT = re.compile(RUNNER + r"(?=\s|$)")`,
   :3023), and `_check_in`'s own clause and its flag list are gone. Probed as the operator in the main tree, main
   against c67da5c: `pytest; python3 .claude/check.py -- git push origin main` and `python3 .claude/check.py --
   pytest; python3 .claude/check.py -- git push origin main` were let through and are now refused [check-status];
   `python3 .claude/check.py -- pytest -q && git push origin main` is let through by both. Rule 45 on both whole
   records: 28 newly refused, all [piped-check], none newly let through. The two shapes are confirmed on placeholders:
   `check.py -n 5 -- env -u X python -m pytest -q | cut` and `check.py -n 8 -- bash scratch/restart.sh 2>&1 | grep
   up | cut` were let through by main and are refused now, and each bare form is refused by both. The old clause
   dropped `-u` as a Python flag, so `env -u X` read X as the program. `_script_in` never saw past check.py.
2. MET. The plan's "WHAT IT STILL CANNOT READ", the module's docstring and README's Limits name B. Its turn is the
   reviewer's: its own piece, second, after this one (#946, 09:00, the reviewer's "yes" in the operator's pane;
   #960, 10:46).
3. MET. `test_every_shipped_script_that_runs_a_command_is_a_runner` reads `.py`, `.sh` and `.ts` under
   `mishmeret/`, and asserts check.py is found, so the reader is seen to read.
4. MET as asked: the slowest command old and new, against the hook's 15 s (the plan's table). What the numbers
   mean is weighed under "The guard's time" below. It is not a condition on this piece.

## A finding: the refusal teaches a wrapper inside the wrapper (LOW; in the code before the build, on the record the build's alone)

A check already run through check.py and refused is taught to wrap check.py in check.py. `wrapped()` (:3238) wraps
the statement as written. It does not read a runner at its head. Probed on c67da5c, as the builder:

        python3 .claude/check.py -n 5 -- env -u X python -m pytest -q | cut -c1-80
        REFUSED [piped-check] ... run it as `python3 <guard>/check.py -n 5 -- python3 .claude/check.py -n 5 --
        env -u X python -m pytest -q`

The check-status refusal does the same: `python3 .claude/check.py -- pytest; python3 .claude/check.py -- git push
origin main` is taught `check.py -n 5 -- python3 .claude/check.py -- pytest`. Main's code does it too, probed
(`check.py -n 5 -- pytest -q | tail -3`), but no recorded command meets it there. Counted in the builder's
decisions (a refusal whose taught line holds a second check.py before its `--`):

- Mishmeret: 0 of main's 59 piped-check and check-status refusals; 10 of c67da5c's 69.
- The first project: 0 of 4,159; 18 of 4,177.

CORRECTED (2026-12-16 16:08, by `date`): the first version of this file and #970/#971 said 8 of main's 59 and 18 of
c67da5c's 69 for Mishmeret. My pattern, `(?:check\.py|...)\b` after the taught `-- `, also matched
`lane_check.py --`; those 8 are the lane check taught as itself. With the script's name read as a word of its own
(`(?<![\w.-])(?:\S*/)?check\.py(?![\w.])`): 0 and 10, as the builder counted.

So every one of the 28 commands this piece newly refuses is taught the nested line, the first project's operator
restart line among them, and no other recorded command is. No session on either record ran a check.py inside a check.py (0 of 26,154 and of
238,868), so sessions read past the line rather than copy it. The decision is right; the teaching is wrong. The
fix is to drop the pipe, since check.py already prints its last lines and its own rc.

5. (RECOMMENDED IN THIS PIECE, the builder's and verifier's to take) THE TAUGHT LINE HOLDS ONE RUNNER. `wrapped()`
   steps over a runner at the statement's head by RUN_AT, the one definition, before it wraps. So `check.py -n 8 --
   bash x.sh 2>&1 | grep up | cut -c1-80` is taught `python3 <shim> -n 5 -- bash x.sh`. Its test: that command and
   the check-status form above, each refused with one `check.py` in its taught line; a mutation row with the step
   taken out, RED. This is ONE DEFINITION PER FACT OF A COMMAND: "what the check is" has one more reader, the
   teaching, and it did not read the runner. In this piece because the piece is what newly sends 28 recorded
   commands to that text. If it is left for later, the plan's limits say so.

## Condition 5 at the code round (2aef7cd; #977)

TAKEN AND MET. `wrapped()` steps over each runner at the statement's head by RUN_AT (`while r :=
RUN_AT.match(text)`), before it wraps. Probed on an archive copy of 2aef7cd, each taught line holds one check.py:

- `check.py -n 5 -- env -u X python -m pytest -q | cut` is taught `<shim> -n 5 -- env -u X python -m pytest -q`.
- The operator's restart shape is taught `<shim> -n 5 -- bash scratch/restart.sh`.
- The check-status form is taught `<shim> -n 5 -- pytest`.
- `cd sub && "$PY" -I .claude/check.py LOG -n 5 -- python3 .claude/check.py -- pytest -q | tail -3`, two runners and
  one quoted, is taught `cd sub && <shim> -n 5 -- pytest -q`.
- `python3 -mmishmeret.check -- pytest -q | tail -3` is taught `<shim> -n 5 -- pytest -q`.
- The same check inside a `for` is taught the check alone.

On the record, the same pattern as above over the builder's e95f25f decisions: 0 of 69 and 0 of 4,177, each
command refused by the same rule as at c67da5c. The round's test and row w18 hold it. The verifier's LOW 1 forms
(`python3 -- .claude/check.py --`, `-mmishmeret.check`, `-Im mishmeret.check`) are refused [push] as the bare
push; `python3 -m pytest_check -- git push origin main` and `python3 -mcheckers -- tests` are let through, as
they are no runner.

## The guard's time (condition 4 weighed; not this piece's, a question for the reviewer)

The plan's table comes from rule 45 run with both guards side by side. Timed again here, one process at a time,
with the builder's timing decide.py and the first project's config, on its slowest command (36,502 characters, a
heredoc):

| Guard | Judged in |
|---|---|
| fb81b3d (the first project's pin on 2026-12-02) | 12.3 s |
| main 3f7011b (the same role_guard.py as main d9e38d2 and the first project's pin today, 5f8c0e4) | 44.8 s |
| c67da5c | 48.8 s |

- This piece adds 9% on that command here; the builder's side-by-side run had 34% (49.2 s to 65.8 s). The total
  over the record is the plan's 7%.
- Between fb81b3d and main, before this piece, the guard became 3.6 times slower on that command. When the first
  project's builder ran it live on 2026-12-02, with fb81b3d, its transcript shows the call at 16:17:16.304Z and the
  result at 16:17:22.277Z: under 6 s for the hook and the command together. So a replay's seconds are about twice
  the live hook's here, and are a ratio between guards rather than the hook's clock.
- The 15 s has not been crossed live yet. In all of Claude Code's transcripts (`rg -l -F '"type":"hook_cancelled"'`
  over `~/.claude/projects`, 37 files; 100 rows, the same as a plain grep's count), one PreToolUse row is
  `"timedOut": true`, and it is a user-level status hook's, not role_guard.py's. pi's sessions hold no "the guard
  gave no answer" but in reads of pi_guard.ts's own source.
- What Claude Code does when the guard runs past its 15 s is not measured. My 2026-12-15 audit left it open
  (audit-2026-12-15.md, "How Claude Code treats a PreToolUse hook that runs past its timeout"). pi blocks
  (pi_guard.ts:14, :53, 20 s). If Claude Code lets the call run, a command long enough runs unjudged. If it blocks,
  a long heredoc fails for its length. Either way the cost grows with the guard's scan of long text, the cost the
  plan names ("every PREFIX reader's scan of it, older than this piece").

My recommendation, for the reviewer through the builder's next question or the operator's: (a) measure Claude
Code's behavior at a PreToolUse timeout once, in a throwaway project whose hook sleeps past a 1 s limit (a short
`claude -p` run, a few tokens); (b) find where fb81b3d..3f7011b made long commands 3.6 times slower, by timing this
one command at each step of a bisect (about 45 s a step). Neither blocks this piece.

## Notes

- `_check_logs` (:2288, :2296) picks out check.py among the runners by a literal, `check(?:\.py)?$`, beside
  RUNNERS. This is right while only check.py's words name a file (A SEAM GOES WHERE THE FORMS DIFFER). When a second
  runner has a write, each runner's word reader goes in one table keyed by its RUNNERS name. Not a condition.
- The plan's limits stand as they are worded: a runner by another name, its script in a variable, Python's long
  options (`python3 --check-hash-based-pycs never .claude/check.py -- git push origin main` is let through on
  c67da5c, probed), and B.

## How it was measured (full.py and hc.py kept whole in notes/design/scripts-2026-12-16.md; the copies and outputs were scratch; the timing decide.py was the builder's scratch copy of guard-measure's)

        git archive 3f7011b mishmeret tests | tar -x -C old;  git archive c67da5c ... new;  git archive fb81b3d mishmeret ... dec02
        python3 -I full.py old|new cases.json        # probe.py with the reason printed whole
        python3 -I tdec/decide.py <guard>/mishmeret <config> slow1.jsonl each t.jsonl   # one command; 2026-12-02's
                                                    # config (`git show 93943fb40:.mishmeret/config.json`) for fb81b3d
        # the nested teaching, over the builder's {m,g}-{old4,new4,new6}.jsonl (corrected: the first version's
        # `(?:check\.py|-m \S*check)\b` matched lane_check.py too):
        re.compile(r"run it as `[^`]*check\.py -n 5 -- [^`]*(?:(?<![\w.-])(?:\S*/)?check\.py|-m ?(?:\w+\.)*check)"
                   r"(?![\w.])[^`]*--")
        # a check.py inside a check.py, over cmds-m.jsonl and cmds-g.jsonl:
        re.compile(r"check\.py\b[^;&|\n]*?\s--\s+(?:\S*python[\d.]*\s+(?:-\S+\s+)*)?\S*check\.py\b[^;&|\n]*?\s--\s")
