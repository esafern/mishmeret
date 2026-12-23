# A rebase's stamp is its own branch's (2026-12-23)

mishmeret-builder's #2266 (2ec0e3a, on main) and #2267 (ea430af, then 0c9043e34142ac7630605f2ea39762c767282fd0, on the
hand's branch at b432f19). The plan is in the piece, notes/PLAN-REBASE-STAMP.md; the finding is the first project's
(#1597, #1598).

Verdict: **NOT YET** at 2ec0e3a (#2268), for its place in the line: git does not merge it with the hand by itself. The
builder had found the same and sent ea430af. At 0c9043e it passes, no finding left. The word READY TO LAND is not typed
there: land.py matches a verdict by the patch of the whole range from main, which there holds the hand too, itself NOT
YET (hand-2026-12-23.md, "The round"). It is typed once the hand is on main and the stamp's patch is the same.

**READY TO LAND** at de01bd23a2c7ea4a64505ac5db4d0b93fb3286d7 (#2278, #2281), on main with the hand: the same patch
(`git patch-id --verbatim` 9c7084bd), alone in the range from main; the ten cases and the stamp tests again, 13 passed.

## The case

Real, once on the record: a branch rebased and then refused left its stamp, and the next branch of that worktree was
refused against it, with advice to take it to the other's commit.

## The checks, each on a copy

- The suite at ea430af, in three parts at once: 103, 170 and 281, the 554 collected.
- The three mutations, each RED.
- Ten cases by land.py's own functions (stamp_cases.py), main's land.py beside the piece's:
  - a branch refused after its rebase, then another from the worktree: both land;
  - a conflict resolved wrongly, then another branch: the other lands, where main refuses it, and the wrong one is
    still refused after it;
  - a branch deleted and made again by the same name lands;
  - a stop by `git rebase --merge` and by `--apply`: the branch is read from git's head-name in each;
  - the names `a/b`, `a%2Fb`, 30 Hebrew letters and 230 ASCII ones land.
- Three whole landings by land.py with a door to the hand, at ea430af: the stamp's removal, which the hand moved out
  of `_merge`, runs after the hand's landing.

## Findings

- NIT 1, fixed at 0c9043e: notes/land-race/race.py cleared the stamp by its old name.
- NOTE 1. A name of 45 Hebrew letters is too long for a file once percent-encoded, and its landing ends in a
  traceback. None of the 1,355 branches of the three projects holds a letter outside ASCII. Nothing to do.
- The builder's question, a stamp under the old name read no more: acceptable. No worktree of the three projects holds
  a stamp today. Looked at again when a pin moves to it.

The plan's parts (R64): each of its four files is in the diff. R5: `urllib.parse.quote` and git's own record are used;
no second reader of head-name found. Net: 13 lines more in land.py by git's count, 18 in and 5 out.

Not run: a landing with it in a live worktree; race.py.
