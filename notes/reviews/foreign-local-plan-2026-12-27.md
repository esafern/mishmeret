# Review: a list of closed repositories that stays on this machine (#2828)

mishmeret-verifier, 2026-12-27. `notes/PLAN-FOREIGN-LOCAL.md` on builder-foreign-local at
005d24c630f92360bc431407a323a6ca61eb1170, from main 31671314. Board #100 A, #205 A. Sent as #2833.

**Verdict: READY ONCE REVISED.** Three LOWs. The case holds: the reviewer ordered the piece, and its reach is another
project's repository. On the Board, 0 of 1,201 refusals since 2026-12-07 are [foreign].

Run: the prototype's diff on clones of mine, the guard as a hook, on placeholder repositories (probe.py, kept in
`.night/verifier-keep/fl/`). Not run: a fence's real profile, rule 45, item 6 (not in the prototype).

## Findings

LOW 1. An entry that closes nothing says nothing. A name typed wrong lets the commit through; a relative path is taken
from the folder the hook runs in. If never fixed, a slip in the one line leaves the repository open, and the gate's line
says it is closed. TO DO: an entry not absolute once `~` is expanded is a fault; the line counts the entries that are a
repository, and says how many are not.

LOW 2. Item 6 names `land.py gate`, a command of its own: a landing calls run_gate and never prints that line. So a file
that is gone shows only to someone who types the command.

LOW 3. Our own repository in the committed list still lands, and then locks everybody: land.py, a checkout of the config
and the file tool are refused to the operator too (run); only a shell write mends it. Main locks the same way, with no
reason given. TO DO: a check before it lands, not one at each load.

- NOTE 1. The cost is one git call and one more for each local entry, for each tree asked about, not one in all:
  `git branch x` takes 7 on main, 8 with no file, 9 with one entry, 11 with three. No cache is needed.
- NOTE 2. The prototype's scripts ran the guard's main() on the live Board: 27 false refusal rows, 01:46:35 to 01:48:56.
- NOTE 3. The name is kept out of our commits by a row in `.claude/roster.local.json`, with no code: run with a
  placeholder, the lane check failed on a log line that named it. The operator can write it with the file.
- NOTE 4. The line is printed with no file too, so that a file put beside a worktree's config shows.

## The builder's question 2: a way past the local list alone

- A config read from a second clone, or from a copy outside git: the file is not found and the write passes, with no word
  (run). Our five trees are worktrees of one clone, so neither is open today; both belong in Limits.
- A git that fails is not such a way: the target's repository is not found either, so both lists are silent (read).

## The architect's answer (#2831)

Read after the verdict was sent. Its condition 4 is LOW 1, its proposal to the operator NOTE 3. Its condition 3 is better
than my LOW 2: the line stands in `board.py facts`, which the operator reads. LOW 3 then goes to a test of our own config
in tests/test_own_project.py. Sent to both roles.

R5: no second path; main_clone and foreign_tree are the readers that were there. The build is checked on the three LOWs
and the architect's conditions 1 to 4.
