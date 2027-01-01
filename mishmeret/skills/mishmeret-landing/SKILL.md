---
name: mishmeret-landing
description: Mishmeret's general procedure for committing and landing work through land.py - commit, land, check-conflict, the gate, the Board's hold, the lane check and --because - for any role of a project run with Mishmeret; the project's own skill, if it has one, holds its particulars (its paths, its gate's files, its roles).
---

Shipped with Mishmeret (`mishmeret/skills/`), linked into the project's `.claude/skills/` by `link_skills.py` from the
commit the project pins: it describes that commit's `land.py`. Its options are the script's own: run
`<the project's Python> .claude/land.py --help`, and a subcommand's after it - this skill lists none of them.

**Why one script:** every commit and every landing runs the same steps, each read by its return code: the lane check,
the tests or the gate, the Board's hold released on every exit. The role guard lets a role run `land.py` only as itself,
and refuses a `git commit` in the project's repository, and a landing `git merge` in its main tree, done any other way.

**The steps:**
1. COMMIT, in your worktree: `land.py commit ROLE notes|code -F MESSAGE NAME...`. Name every file; the index must be
   empty first. `notes` is for documents only (the lane check's `--doc-only`); `code` runs the tests the change
   touches (`--tests`, pytest's own arguments, files and options in one `--tests`; a second `--tests` adds files to
   the same run; at least one test must pass), or `none` where no test can, said in
   the message. In the main tree (the config's `operator`
   alone) a code commit runs the landing gate under the hold; if its release fails, `MAIN IS STILL HELD` is said and
   the commit is not made: run `board.py release --role ROLE`, then commit again.
2. OUTSIDE YOUR LANE: only on the reviewer's words, given with `--because "<their words>"`, which the commit message
   then carries. The lane check reports the paths, and refuses them without it.
   A TEST SKIPPED, RENAMED OR TAKEN OUT is another question, with words of its own: `--because-tests "<their words>"`,
   on the commit and on the landing. Neither option answers for the other, and neither word is given for what the
   reviewer was not asked. A project whose lane check does not read MISHMERET_BECAUSE_TESTS yet, and refuses such a
   test, needs both options there.
3. LAND, from your worktree, your branch checked out: `land.py land ROLE notes|code`. The role named in the config's
   `land.planned` names its plan with `--plan`. The script takes the hold, rebases as a step of its own, checks the
   range's lanes, runs the gate on a copy of your worktree with main's beside it, or after it on a machine under
   pressure, which takes up to one suite longer and is said (code: you may edit meanwhile, not commit), merges with `--ff-only`, then runs the gate again on a frozen copy of the main tree, and releases the hold.
   A branch that passes fewer tests than main, or skips, xfails, deselects or no longer collects one that passed there
   (a test removed or renamed included), is refused unless `--because-tests` carries the reviewer's words. A code
   landing collects the tests before it takes the hold (the branch's head, its base, main's tip), and refuses a test
   the branch removed there, in seconds, on the same words. A release that fails is said, `MAIN IS STILL HELD`, and
   land.py exits non-zero though the branch is LANDED: do not land it again - run `board.py release --role ROLE`.
4. A STOPPED REBASE: resolve, then `land.py check-conflict FILE...` before `git add` and `git rebase --continue`, each a
   command of its own; then land again.
5. THE GATE ALONE: `land.py gate`, a set from the config's `land.gate_sets`, `--tree` for a copy.
6. WITH A DOOR TO THE HAND (`MISHMERET_DOOR`, on the start line of a role that the config's `fence.hand` names): the
   same commands. land.py asks the hand for the merge, and the hand asks each question of the landing again, on main's
   own code. `--because`, and `--because-tests`, then begins with an item of the Board and the reviewer's answer to it,
   `Board #N X`, given on the page: words typed in a pane, or an answer that a role relayed, are refused. Where the reviewer gave the word in
   your pane, ask it as an item (`board.py ask`), so that they give it on the page, and land after their answer. Ask it
   with options (`--option A=...`): an answer in free words has no letter to name. An
   operator with a door commits in a worktree and lands from it, as every role does, its code with the verifier's
   READY TO LAND.

**The rules:**
- A check's own exit status decides the next step: land.py's output to a file, its status read with `echo "rc=$?"`,
  then the file read - never through a pipe.
- A red after a landing is the lander's: read the red against what the main tree holds uncommitted before it is yours.
- Holding main is a flag on the Board (`board.py hold`, `board.py release`), never a message; a hold another role
  holds is waited for. A hold you took by hand before land.py stays yours: land.py neither takes it again nor
  releases it - release it yourself when done.
- The gate runs pytest under the config's `python` (from the main clone) where it names one, else under the Python
  that started land.py, with Mishmeret's plugin `pytest_record` recording each test's outcome, and is killed after
  the config's `land.gate_timeout` seconds (1,800 when absent).
- A landing goes to the config's `land.verifier` first; its findings are fixed in one round. A code landing needs
  its READY TO LAND typed on the Board (`board.py send --verdict "READY TO LAND" --head <full sha>`), naming the
  branch's head or a commit under it with only documents after it; a code change after the verdict goes back to it.
  Its newest word on the change counts, whatever sha it names: a NOT YET takes the READY TO LAND back.
  Its own code landing, and a code commit in the main tree, take the reviewer's words (`--because`) instead.
  `land.verdict: false` turns the check off.
- A landing is a moment of the role's corner (`board.py status`): land.py shows the corner when it was set before the
  landing began - set it again then.
