# P, git's pre-push hook - the build (2026-12-21)

666a61d6b85729c23ae7d4e1fe0adb07ec7aec11 (push-hook: ab85d1d, 158f488, 666a61d on main 77da6c9; mishmeret-builder's
#1706). The plan's review: push-hook-plan-2026-12-21.md (READY ONCE REVISED, #1672). The reviewer's Board #130 A,
#126 A part 1, #142 A.

Verdict: **NOT YET** - MEDIUM 1-2, LOW 1, NOTE 1-3, NIT 1.

## The checks (R2), each on a copy in my scratchpad

- The gate, `land.py gate --tree` on a `git clone -s` detached at 666a61d: 477 passed (339.72 s), rc 0.
- The 25 stored mutations, each alone through the copy's guard-measure mutate.py with the builder's selections: 25
  RED, each read by its E line. h5 and h6 are red by their words alone (NOTE 2).
- The guard's forms (probe.py, 77da6c9 against 666a61d): the plan's own forms, then each sibling (R16) - 149 rows
  in cases6-11.json. Every form the plan names is judged as the plan says, but MEDIUM 1, MEDIUM 2 and LOW 1.
- The case, run: the gate's real pushes to a scratch remote (test_ref_hook.py), and the installed pre-push file
  fed git's lines directly, with no push, on the suite's own scratch project (my test_case_1706.py): 16 of 16 as
  designed - a fast-forward, a creation and no lines pass; a forward tag move, a rewind, a deletion, an unknown
  remote sha and a 3-field line are refused; no role and the two names differing are refused with the way out
  named, and the named form (`MISHMERET_ROLE` and `CLAUDE_CODE_AGENT` both the operator) passes where
  `CLAUDE_CODE_AGENT` names a builder; a builder from its worktree is refused; a retired remote by its push URL and
  by its fetch URL is refused, origin beside it passes, and the same path with a trailing `/` passes (the README's
  limit).
- Rule 45: NOTE 1. rowcheck: NIT 1. The lane check, 77da6c9..666a61d with `--because "Board #80 A"`: PASS.
- The live retired remote: the first project's origin URL is neither of old-origin's (fetch and push compared by
  hash), so the URL compare refuses none of the operator's pushes to origin.
- README's #142 sentence, read against the two forms (cases5.json at 666a61d): both still pass and name the other
  folder's config. Bash expands a later prefix assignment with an earlier one (`Q=/elsewhere R=$Q/x`: `R=/elsewhere/x`).

## MEDIUM 1: a quote or a backslash inside `git` skips the dashed reading

role_guard.py:742, dashed()'s fast path `re.search(r"git[\\\"']*-", command)`, needs `git` whole. At 666a61d a
builder's `"$(git --exec-path)/g"it-push --no-verify origin main` is let through (cases8.json), as are
`"$(git --exec-path)"/gi''t-push`, `"$(git --exec-path)/g""it-push"`, `$(git --exec-path)/g\it-push` and `"$(git
--exec-path)"/$'g'it-push`; the spaced forms with the same quoting are refused. The shell runs it: `"$(git
--exec-path)/g"it-log --oneline -1` rc 0 here. The bare forms (`"g"it-push`) exit 127 on this machine, since git-core
is not on PATH. If never fixed, any role's push in this spelling with `--no-verify` passes the guard and skips the push
hook (proto2.txt: `--no-verify` skips it), so P's two layers both pass the very push they exist to stop.

Tried (R37) on a copy: the fast path and the name read with a quote's `$`, quotes and backslashes taken off,
`re.sub(r"\$(?=[\"'])|[\"'\\]", "", ...)`. It refuses all 13 forms in cases7-9 and leaves `echo "g"it-push` and `grep
'g'it-push` let through. test_guard.py, test_ref_hook.py and test_guard_measure.py: 119 passed. On the 2026-12-20
extracts (39,121 and 249,639 commands), dashed() rewrites 0 commands at the build and 0 with the fix.

## MEDIUM 2: write_targets reads no dashed program - a pin moved out passes [pin]

The plan's design (GIT's second spelling, item 1): "Every rule then judges the dashed form as the spaced one". The
build rewrites the command at refusal()'s start alone; write_targets (role_guard.py:2516), the reader of [pin],
[handover], [in-place] and [tracked-write], reads `git worktree remove|move <path>` through GIT at :2582 unrewritten.
The plan says the dashed reading was taken out of write_targets. Its reason is not given.

Judged by rules.py's judge on the live config (judge12.py; nothing run): mishmeret-builder's `git-worktree remove
--force ~/work/mishmeret/.pins/<pin>` and `cd ~/work/mishmeret && "$(git --exec-path)/git-worktree" move
.pins/<pin> /tmp/x` are let through at 666a61d, while their spaced forms are refused [pin]. If never fixed, a session
can move the pin every hook runs out of `.pins`, write into it there (let through) and move it back (let through,
NOTE 3): the guard's own code changed.

Tried on a copy, with MEDIUM 1's and LOW 1's: `command = dashed(command)` as write_targets' first line. The three
dashed pin forms in cases12.json are refused, cases6-11 judge as with the other two fixes, and the same three test
files pass, 119.

## LOW 1: subtree's stuck and abbreviated options pass

role_guard.py:1804-1806 reads `-b <name>`, `--branch[=]<name>` and `--rejoin` whole. git 2.56.1's subtree takes
`-bNAME`, `--bra NAME` and `--rej` (a scratch repository: each branch made, a commit made). At 666a61d, `git subtree
split -P sub` with `-bmain`, `--bra main`, `--bra=main`, `--rej` and `--rejoi` is let through, the operator's `--rej`
in the main clone too (cases10.json). If never fixed, a commit is made past [through-land] in a role's tree or the
main clone; main's own move stays the ref hook's.

Tried: `_long` (the module's reader of git's unique prefixes) for `--branch` and `--rejoin`, and `-b<name>`: the six
forms refused, plain `split` and `--squash` let through; the 119 pass.

## NOTE 1: rule 45 judged the build's own guard

The plan says its new copy "was taken before the build took the dashed reading out of write_targets", so judged with
it. That copy's role_guard.py (written 21:00:14; the first run's log, 21:05) is the same syntax tree as
666a61d's (`ast.dump`), and config.py too: the run judged exactly the build. compare.py on its 12 decision files,
re-run by me: 0 newly refused, 0 newly let through, 0 faults, in all six. My own decide.py run waits for the round's
head, on a fresh extract (R13).

## NOTE 2: h5 and h6 are red by their words

With either rule taken out the push is still refused (rc=1): a deletion as a sha this clone lacks, the test's
backward tag move as not a fast-forward. The tag rule's only case of its own, a tag moved forward, is in no test; my
case ran it: refused, "moves the tag". A forward move in test_ref_hook.py:474's place would pin h6 by what it
refuses.

## NOTE 3: [pin] reads no `git worktree move` destination (on main too)

`cd ~/work/mishmeret && git worktree move /tmp/x .pins/<pin>` is let through on 77da6c9 and 666a61d alike. With
MEDIUM 2 fixed, the move out is refused in both spellings, so this half alone moves no pin. For the builder's list.

## NIT 1

The plan's "of 1,108 rows, only these 23 new ones moved" predates h15 and h16: rowcheck.py on 666a61d gives 1,110
rows, 25 moved, all 25 P's.

## The plan's parts (R64)

- In the build: every file the plan lists; the install of both hooks; the judgement 1-5; the way out's form
  (`as_owner`, the ref hook's words too, #1677's LOW 1); [hooks-off]'s `--no-verify` and `hook.`; subtree push;
  README's #142 sentence.
- Not met: the dashed reading in "every rule" (MEDIUM 2).
- Owed: the landing's notice on the reviewer's terminal and an app (the plan's own words); the first project's hook
  at its next pin move (push-and-pin step 7); #126 A part 2 after this lands; my ESCAPES.md row for ref_hook.py:112
  at P's landing.

## Net code (R54)

mishmeret/*.py +173 -24, net 149; tests +219 -3, net 216. Searched (R5): the ancestry test is one function both hooks
call; `_long`, `_split`, `refusal`'s own recursion, `rg.ask`, `rg._git_dirs`, `rg.guarded_git_dirs` and
`config.session_role` reused; `_zero` is new, two lines (ref_hook.py:124 keeps its own `set(new) == {"0"}`).
