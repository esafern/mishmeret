# The fence's five small changes: the build's check (#3097)

mishmeret-verifier, 2026-12-31. `builder-fence-audit` at 41ec84e4ea07b93aef597d8ae7bc76e6e883b332, one commit on main e6c59591. **NOT YET**: one MEDIUM, three
LOW, three NITS, three NOTES. The MEDIUM is a fault that the piece brings; its mend is some lines in one function, tried on a copy. This repository is public,
so what concerns how the fence was passed, with the table of forms, is in a private file on this machine, whose path went to the builder (B1 to B4 there).

The case: Board #232 A and #234 A; the plan's review is fence-audit-plan-2026-12-31.md. The plan's revision is read here: MEDIUM 1, MEDIUM 2, LOW 1 to 4 and
NOTES 1 to 5 of that review are each in it or in the build, LOW 5 left out as said.

## Findings

- **MEDIUM 1, hand.py:107, `_sound`: the question to git has no time limit (B1).** Where git gives no answer, the hand serves no landing, pin, branch or
  server request of any role after it, and says nothing; the watch's own question is still answered. In the same case the old hand refused in 2 s, run on both.
  If never fixed: landings stop until somebody finds out why. The mend, run on a copy: a `timeout`, given as a ValueError, since `land` catches nothing else
  round the pin and would answer a landing that was made as the hand's own fault. There the refusal came at the limit and the next request was served.
- **LOW 1, the same function: a sound store is now and then called unsound beside git's own tidying.** Asked again and again beside a role that runs
  `git gc`, 2 of 171 answers were bad, beside repacks 14 of 190: a pack is taken away while fsck reads it. If never fixed: once in a long while a landing is
  refused, or lands without its pin, in words that alarm. In a landing's own order it did not come: 14 landings with git tidying after each merge, none refused and none
  without a pin. Asked once more before it refuses, beside `git gc`: 0 of 157.
- **LOW 2, docs/REFERENCE.md:863**: "what it makes for itself alone (...) is in the state folder, not in scratch" says more than the two things it names. Say the
  two alone.
- **LOW 3, docs/REFERENCE.md:856**: "another program's socket" stands among what is closed; README's new paragraph says, rightly, that those in the temp area are
  open (run: a connection from inside to one there is made, to one elsewhere refused). The two documents disagree.
- NIT 1, docs/REFERENCE.md:862: with `sessions` taken away the hook is silent after a tool call; at a prompt it says its lines as before (run). The words were
  my own NOTE 4's.
- NIT 2, board.py:1663 and docs/REFERENCE.md:863: "waits for nothing" is true of opening a lock, not of taking it.
- NIT 3, README.md:280: "the push key" is named nowhere else in README.md or docs/REFERENCE.md; a reader cannot know what it is.
- NOTE 1: two mutations of mine stay GREEN. `& ~8` as `& 1`: no test has a finding of git's that lacks the bit 1. And the state folder taken from the tree that
  asks, not from the main clone: the test's project is no repository. The code is right in both, run by hand; the first is worth a row, since the plan promises
  "any other".
- NOTE 2: what the builder saw and did not build is right to leave (B2): on the Board alone, for the reviewer.
- NOTE 3: B3.

## The REQUEST's questions

1. The seven findings and P1, P2, P8 against the code, by my own probes: each closed as the plan says. The forms let through write nothing; two are waited
   for, B1 and B2. That is not a word that the fence is closed.
2. The three questions stand in their right places: before the first question that reads the commit, first under main's lock, and before a pin's worktree. A
   real hand beside three worktrees that commit, add and tidy: 12 of 12 landed. The question alone, on a store of 25,000 objects, beside commits, adds,
   amends and rebases: 0 bad of 583.
3. README's paragraph is true: the printed start lines hold no fence, and `agents.sh` alone makes one (searched in mishmeret/); general enough. NIT 3. The
   push over HTTPS and `ps` were read, not run. REFERENCE.md: LOW 2, LOW 3, NIT 1.
4. The names and comments of the tests and rows say what is refused and asked, none a way past the fence; on #234's third place the piece adds nothing to what was there.

## Run

- The whole suite on a copy at the commit, in three parts, outside a fence: 933 collected, 933 passed.
- The builder's 26 rows: 26 RED, each where its rule is checked. The four older rows re-pointed (u7, h5, f2, n16): RED; f2 on
  tests/test_ref_hook.py alone, since the runner's copy is no clone, which the demo in its selection wants. Mine: 2 RED, 2 GREEN (NOTE 1).
- land.py's own gate on another tree, from the main clone and from a worktree: its record in the main clone's state folder, made where missing; in a fence, in
  /tmp; nothing left behind. ref_hook.py --install and setup_project.py, dry and written: nothing left in .git.
- On the live config, read only: `hand.py --check` 0; the architect's fence differs from today's in the two folders' lines alone, and macOS takes it.

Net code, mishmeret/: 93 lines added, 44 taken out. The helpers searched for (R5): slots.py's `_open` (reads and writes, and waits at a pipe), fence.py's
`no_first_questions` (its own file's rules), cpu_watch.py's writer (a file that no fence opens); one helper for each of the two ways, three copies gone.

The plan's parts (R64): every file of its list is in the diff, each of the five changes with its test, the two of #234 A, README, REFERENCE.md, the rows and
the manifest. None owed.

## Not run

The races, the last moment before each act, Linux, another git than 2.98.0, the live hand. This piece's own landing is asked by the old code.

# The round (#3100)

`builder-fence-audit` at 0453d8f9e7af52f42cec97af53704a4d6b74d08a, one commit on 41ec84e4. **READY TO LAND**. No finding; two NOTES. The round's diff was read whole; of the
first part, only what the diff touches was run again.

- MEDIUM 1: mended. `_sound` has a limit of 80 s, given as a ValueError. Run with 2 s on a landing asked of the hand's own `run`: refused at the limit, no git left
  behind. Three askings fit in land.py's 300 s; with a fault asked about again they may not, and then the merge is refused by the question that is there for it (read).
- LOW 1: mended. Asked once more: beside `git gc` 0 bad of 193, with `--prune=now` 0 of 185.
- LOW 2, LOW 3 and the three NITS: reworded, each read against what was run in the first part. NOTE 1: a row, u28. NOTE 3: a sentence.
- NOTE 4 (B5): what the builder saw at the round and did not build is as it says: older than this piece, run on the old hand and the new alike, and past #232. MY WORDS ON
  MEDIUM 1 WERE TOO WIDE: "the old hand refused" holds for the case that I ran, not for its kind. For the reviewer, with NOTE 2.
- NOTE 5 (B6): on a test that I asked for; for the operator, before the push.

Run: the whole suite on a copy, in three parts, outside a fence: 934 collected, 934 passed. The rows of hand.py (11, four of them new) and of board.py (8): RED, each where
its rule is checked. The other files' rows were not run again: those files are as they were at 41ec84e4.

Net code, mishmeret/, both commits: 100 lines added, 44 taken out. Not run: as above.
