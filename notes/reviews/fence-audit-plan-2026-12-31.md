# The fence's five small changes: the plan's review (#3086)

mishmeret-verifier, 2026-12-31. notes/PLAN-FENCE-AUDIT.md at main 838a84a9. **READY ONCE REVISED**: two MEDIUM, five LOW, five NOTES. This repository is
public, so what concerns how the fence was passed is in a private file on this machine, whose path went to the builder; here it is named by its number
there (P1 to P9) and its weight.

The case: the audit's private report, read whole. It was shown there step by step on scratch files, and each of its seven findings that the plan names is
closed by the change that the plan gives it, with what is below. Nothing is built yet; no line of code was checked.

## Findings

- **MEDIUM 1, change 4: the question is put too widely, and is answered "unsound" when nothing is.** `git fsck` with no commit named also reads every branch,
  log and index of every worktree. When another role commits or adds a file while it reads, it reports the new object missing: exit 2.
  - Run on a scratch repository of 25,000 objects: beside a role that commits once a second, 18 of 294 answers were bad; beside one that only adds
    files, 44 of 278; beside commits without a rest, 186 of 186. Each time the repository was sound after.
  - A worktree's log that names a commit since pruned gives exit 2 too, at every landing until the line expires.
  - On our record: of 1,466 landings whose own worktree is known, 25 have another worktree's logged move within 2 seconds of the merge, and 204 within 27,
    the time that the first project's repository takes. A `git add` leaves no log, so these are the least.
  - If never fixed: a landing is refused for another role's commit, or lands and is not pinned.
  - The mend, run: name the commit, `git fsck --no-dangling --no-progress <sha>`. It still reads every object of the store. Beside the same three roles, 0
    bad of 592. An unsound object of the commit 3, a missing one 2, an unsound object of another branch 1, a damaged commit graph 1, the stray file in refs/ 8,
    a sound repository 0. It takes as long: 1.6 s here, 31.6 s on the first project's (exit 8 on both). Asking again up to three times also clears the first
    two, not the third (80 bad of 81).
- **MEDIUM 2, change 2: its list of places is not whole.** Two more of the same kind (P1). They are past the words of Board #232, so they are asked there.
- **LOW 1, change 1**: the lock's open needs two more words than the plan's (P2).
- **LOW 2, change 2**: "there the record stays where it is" is decided by `fence.inside()` and by the config, never by a write that failed. Else an unfenced
  role whose state folder is missing falls back in silence to what the change is there to end. The folder is made where it is missing.
- **LOW 3, change 1**: a refused lock in `budget_notice` is an OSError that board_hook.py's `main` catches around all its lines, so the time line and the CPU
  line are lost with the budget's. `cpu_notice` has the pattern already: the error is taken there, and the other lines are said.
- **LOW 4, change 3**: `start` checks the two folders as `make_home` checks its own (P8).
- **LOW 5**: a form of write that the REQUEST says was not searched for (P7). Not for this piece; it is the reviewer's, or maintenance.
- NOTE 1 (**DON'T REINVENT THE WHEEL**). `tempfile.mkstemp(dir=, prefix=)` always makes a new file, and fence.py's `no_first_questions` uses it with
  `os.replace`. With it no leftover has to be taken away first. The prefix keeps the names that the fence opens (`usage.json.`). For the lock, slots.py's
  `_open` is nearly the function.
- NOTE 2, change 4: the plan does not say where in `land` the question stands, before the verdict's and the lane check's reads or after them. It matters (P5).
- NOTE 3, change 4: what it does not reach (P6), for the list of what is left.
- NOTE 4, change 3: when `sessions` is taken away while a fenced session runs, `record_session` fails inside (run: PermissionError) and the hook's lines are
  lost until the role's next start. Today it makes the folder again. One sentence in REFERENCE.md.
- NOTE 5: where the builder's private file is kept (P9).

## The REQUEST's four questions

1. The seven findings: closed, with MEDIUM 1, MEDIUM 2 and LOW 1. The count of five opens is right: board.py's `record_usage` one, `budget_notice` two,
   `record_session` two. cpu_watch.py has the same two in a file that no fence opens.
2. The bits: 8 is the refs' alone, by the table above. Every other bit is refused, a damaged commit graph's among them. Name the commit.
3. No other way: `record_session` alone makes the folder (searched in every .py, .sh and .ts of mishmeret/). NOTE 4 is the one change.
4. In the private file: P3 (yes, the same kind, and more than one word of work: ask the reviewer) and P4 (no log; LOW 3 instead).

## Change 3, tried as the plan writes it

Both folders opened by what is in them: a file made, renamed and removed inside; the folder itself put aside, renamed, taken away, its mode changed and
reached by another case of its name, each refused.

## Not run

The races, any built code, the whole suite (no code changed), Linux, another git than 2.98.0, sockets and devices at the names of change 1. The table of
forms that R65 asks for is in the private file, its rows from stat(2)'s kinds of file; the build's check goes on from it.
