# Plan: a rebase's stamp is its own branch's (#1598; Board #131 A, #168 A)

## The case

land.py keeps a stamp of a landing's last rebase in the worktree's git folder, so that a conflict resolved by hand is
checked at the next landing. The stamp named no branch. The first project's builder, 2026-12-20 (#1597): a landing of
one branch was rebased and then refused; the worktree switched to a second branch, and its landing was refused against
the first one's stamp. The refusal's advice, `git reset --hard <commit>`, would have put the second branch on the first
one's commit. They landed it with `--accept dropped:<commit>`. Reproduced on a placeholder repository, the same words.

## The design

One stamp a branch: `land-rebase-<branch>.json`, the name percent-encoded. At a stopped rebase HEAD names no branch, so
`check-conflict` reads git's own record of the branch being rebased (`rebase-merge/head-name`).

NOT THE FIX THE FINDING PROPOSED, to drop a stamp of another branch: a branch whose conflict was resolved wrongly would
then land unchecked once another branch had landed from the same worktree. The test holds that case too.

A stamp under the old name is read no more: a landing refused before the pin moves, with a conflict resolved by hand, is
not checked again after it. A stamp of a deleted branch stays in the git folder, a few hundred bytes.

NOT BUILT, S2, the gate's list taken from the branch: covered elsewhere, and asked of the reviewer (Board #171).

## Files

mishmeret/land.py, tests/test_guard.py, notes/rebase-stamp/mutations.json,
.claude/skills/mutation-drill/manifest.json.

## The tests

test_a_rebases_stamp_is_its_own_branchs, seen to fail on main's land.py with the finding's own refusal. 3 mutations,
each RED.
