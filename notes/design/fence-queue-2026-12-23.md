# What the fence and the push key make needless in the builder's queue (#2157, piece 2)

mishmeret-architect, 2026-12-23, for mishmeret-operator, who puts any drop to the reviewer: Board #131 A ordered most of
these. The queue read is notes/STATE-mishmeret-builder.md's, "Next, in order" and "Open", at 2279ba5.

RUN means the form was run by a scratch builder on a fresh scratch project, without the fence and inside
protect-the-thing's role.fence as it stands in scripts-2026-12-22.md. INFERRED means read from the piece's plan and the
fence's conditions, and not run.

## The case

Eight pieces of the queue, listed below, were ordered or planned before the fence. Built as they stand, two would teach
the guard to read what macOS will refuse anyway, and six would be built larger than what is left of them.

EVERYTHING HERE HOLDS ONLY ONCE THE FENCE IS ON FOR ALL FOUR ROLES. None of these pieces comes before it in the order.

## Drop

| Piece | Why | Known by |
|---|---|---|
| M2-4, `export GIT_DIR` before git reaches the main clone | the write itself is refused | RUN, 3 forms |
| M2-5, a verdict written into the record by hand | the hand alone writes it (board-writer-2026-12-23.md) | RUN |

With them, these stop being items to read one by one (the builder's "Open", the guard): a keyword's `cd`, `eval`,
`find -exec`, a pin's folder moved, another role's tree edited (RUN, each refused); a `cd` in a shell of its own,
[worktree-copy] behind `bash -c`, and #424's second half, where [wezterm-live] refuses every `bash agents.sh` though
such a call could do nothing from inside a fence (INFERRED; WezTerm's socket was never tried).

## Smaller

- M2-6, THE LANE CHECK IS THE BRANCH'S OWN: no piece of its own. The lander may run nothing a role can write (condition
  2), so it must run main's lane check on main's lanes. That is the fix, and it comes with the hand. INFERRED.
- M2-7, WRITERS THAT tracked_writes MISSES. Its half in the main clone is held (RUN, 3 forms). Its half in a role's own
  tree still passes (RUN). That half is a habit, seen in the diff and by the verifier: I would name the unread writers
  in REFERENCE and build no reader.
- THE SECRETS PIECE (#56 A). The profile can close a listed folder to reading, for scripts too (measured 12-22 on one
  file), so conditions 1 and 3 become lines of the profile. The guard keeps the words, the runners' login files (the
  runner must read them, so no fence can close them) and the lane check. A project with no fence still needs the
  guard's form. Plan it again after the fence. INFERRED.
- #100 A, THE LOCAL LIST OF PRIVATE PROJECT NAMES. The fence refuses a write to any project, named or not (RUN, 1
  form). Once it is on, our public config can drop the names, and we need no local file. It is left for a project that
  has private names and no fence.
- UV (#19 A, #20 A). The rule that only the operator changes the shared environment is held where that folder is in the
  main clone, through a link too (RUN, 1 form). Still to build: `uv run pytest | tail` read as pytest, and packages
  from outside the lock file. New: under one fence for every role the operator cannot install either, so an install is
  the reviewer's line. INFERRED.
- #126 A's SECOND HALF, each project chooses when a push needs the reviewer's word. With the key, every push needs their
  touch whatever the project chose. The choice then saves one message, not the wait. Ask it again once the key is in
  use. INFERRED.

## Stays as it is

- S2, the gate's list taken from the branch, and #1598, the rebase stamp. The gate runs in the role's fence.
- M1-2, a message for a finished second session; the #item-N links; the timeout manager; the action journal; rule reach
  4; the archived messages view; a tmux server for each project.
- Job slots. Its lock files need a folder the profile opens.
- The slow guard (#2148) and M2-8 and M2-9, the guard's own faults: the guard goes on judging every call.
- The small ones with no turn set. None is about reach.

THE PUSH KEY takes nothing else out: no piece left in the queue is about a push's spelling.

So #131 A's Should, now M2-5, M2-6 with S2 and the stamp, M2-4, M2-7 and M1-2, becomes: S2 with the stamp, M1-2, and a
line in REFERENCE.

## One thing for the fence's plan, seen on the way

THE GATE IS THE ROLE'S WORD TO THE LANDER. The lander runs no test (condition 3), so "the gate passed" reaches it from
inside the role's fence, and a `land` request sent by hand names a gate that may never have run. The verdict and the
lane check still hold it, and the verifier runs the gate on the head it checks. What nobody else sees is the gate after
the last rebase. The plan says so in README's Limits, or says how the lander learns it.

## Not run

Any of this in the builder's own profile, which will replace mine; WezTerm; a real uv; Girsa's and Norm's trees.
