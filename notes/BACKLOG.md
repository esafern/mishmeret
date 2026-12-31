# The backlog of 2026-12-31: seven items, none to be built before the freeze lifts

Filed by mishmeret-operator (O41) from the reviewer's list, pasted in its pane at 20:06. The audit's freeze (#232)
holds, and nothing here is built, planned or sent to a role before it lifts. THE TURNS, 2026-12-31 20:17: item 1's fix is
the first thing built then (#238 A); the rest go 4, 2, 3, 5, 7, 6 (#239 A), each with a plan and each asked again before
it is built. Until item 1 is built, its check is run in all three projects before each push and each pin move.

"Checked" says what I looked at on main acc2b3db and in the Board's record; the rest of each item is a proposal.

THE ORDER, the reviewer's: item 1 first. The fence for the roles still outside it (#154 A) stays ahead of items 3 to 7,
and ahead of new guard rules that only add another spelling of a command already refused. Items 3 to 5 come from other
tools: the ideas only, no code copied.

## 1. The hooks' install does not look at git's own off switch

- CASE. Since git 2.98, `hook.<event>.enabled=false` in git's config also switches off the files in `.git/hooks`.
  `ref_hook.py --install` refuses a set `core.hooksPath` (mishmeret/ref_hook.py:250) and does not read this key, so it
  would report hooks that git will not run.
- CHECKED, 2026-12-31. This Mac runs git 2.98.0. On a scratch repository with a refusing hook in each file: with no
  setting, the push and the ref update were refused; with the setting false in the repository's config, both passed
  and no hook ran. Git 2.56.1 still ran them (notes/design/push-word-2026-12-20.md). The main clones of Mishmeret and
  of the two projects that pin it, and their worktrees, hold no `hook.` key and no `core.hooksPath`.
- ALREADY THERE. The guard refuses a role the key on git's line, and a role's `git config` writes.
- PROPOSED. The install refuses when `hook.reference-transaction.enabled` or `hook.pre-push.enabled` is false; then
  hookoff.sh of that design file is run whole on 2.98, in a scratch repository. Its `-c` and GIT_CONFIG_COUNT forms are
  not run on 2.98 yet.
- WHAT IT LEAVES. The install reads the setting once; one made after it is not seen. The plan says whether a landing and
  the push read it too. docs/REFERENCE.md, "The push hook", then says what 2.98 does.

## 2. Windows (#950, #951)

- #951 WAITED FOR the tester's port, moved onto main. A branch that looks like it is public: `win32-on-main`, on the
  tester's fork, at 51f63848.
- CHECKED: the branch exists, by `git ls-remote`. NOT CHECKED, as told to me: that it holds two commits on our main of
  12-17, that it conflicts with main today, and that nobody here has run it.
- PROPOSED. When its turn comes the branch is read, then notes/PLAN-WINDOWS.md. Until then it is not read. It is not
  fetched into the main clone, run or merged.

## 3. Test the verifier itself

- CASE. Nothing measures how many faults the verifier catches. The mutation drill measures the tests;
  notes/reviews/ESCAPES.md holds only the faults somebody found later.
- CHECKED: not on the Board, main or the queue. The planted faults of the test audit test the gate, not the verifier
  (notes/design/test-audit-leftovers-2026-12-15.md).
- PROPOSED. About 20 known faults left unfixed and 10 clean changes, given to the verifier as ordinary reviews. Counted:
  the faults caught, and the clean changes wrongly stopped. On a copy without ESCAPES.md and the later history, so that
  no answer can be looked up. Run when the verifier's model or effort changes.
- WHO. mishmeret-architect designs it. The verifier does not see the list, so the list is never in this repository or
  on the Board.
- COST. About 30 reviews a run. The design brings an estimate to the reviewer before any run.

## 4. A test that lost checks

- CASE. The lane check refuses fewer test functions, a skip and a narrowed collection without the reviewer's words. It
  does not see a weakened assert or a test body cut to `return`: a known limit, written in .claude/lane_check.py and in
  notes/AUDIT-TEST-METHOD-2026-12-13.md.
- CHECKED: known, never queued, never turned down.
- PROPOSED. The lane check counts the assertions of each existing test before and after, and refuses a drop unless the
  commit carries the reviewer's words, as a removed test needs (`--because-tests`).
- WHAT IT LEAVES. An assert made weaker with the count unchanged.

## 5. New tests that also pass on the old code

- CHECKED: not on the Board, main or the queue. The builder often says a new test was red first; nothing lists the ones
  that were not.
- PROPOSED. A list for the verifier to read at a landing. Not a refusal: many such tests are legitimate.

## 6. The reviewer's Board answers

- CHECKED: not queued. One count was made by hand, on 2026-12-17 (~/work/decision-review-2026-12-17.md, outside this
  repository): 86 of 91 answers as recommended.
- PROPOSED. A report, by kind of question, of how often the answer was the recommended one.

## 7. The reviewer's own to-do list on the Board

- CHECKED: ALREADY ASKED, #948 of 2026-12-16, and lost. It was to be question 8 of the action journal's plan;
  notes/PLAN-ACTION-JOURNAL.md does not have it, and the journal was then turned down (#202 A). This item is #948 put
  back, not a second one. #228 is its case: four acts only the reviewer can do, which stood in a state file alone.
- PROPOSED. An entry for something only the reviewer can do, with an optional command that checks whether it is done.
- FOR ITS PLAN, from #948: who runs the command. The watch or the page's server would run it outside every role's guard.
