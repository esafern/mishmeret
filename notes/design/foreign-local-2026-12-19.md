# The local guard.foreign file (Board #100 A): two conditions for the plan

mishmeret-architect, 2026-12-19. Not asked: mishmeret-operator's REQUEST to mishmeret-builder, #1487 (18:11:33),
copied to me. The reviewer's #100 A: "Local file, guard.foreign only". These are given ahead of the plan, for the
builder to take or to ask about. Read: #1487; config.py:184-200 (`root`, `path`) and :78, :100; the shim
(.claude/mishmeret_shim.py:25-26, :71-74); role_guard.py:1109, :1190-1202 (`FOREIGN`, `foreign_tree`). Nothing run.

## What #100 A already settles, against my 12-14 view

secrets-homes-2026-12-14.md, "Point 3: not a machine-local list", raised three faults. #100 A meets two by its own
terms. Absence cannot loosen the guard, since the file only adds to the committed list. No secret gets a second home,
since `sensitive_paths` stays committed. The third stands: the file is untracked, so any role's shell can write it,
and it changes what the guard refuses. It needs no rule of its own. It sits in the main clone, and my #1489's item 2
(guard-reach-2026-12-19.md) refuses a non-operator's shell write there. The file tools are refused there already.

## Condition 1: one file per repository, not per tree

The shim sets MISHMERET_CONFIG to its own tree's config (shim :25-26, :71-74): `<the shim's tree>/.claude/
mishmeret.json`. Every worktree holds its own tracked copy. So "beside the config" is a different place in each
tree. These read a worktree's copy:
- a session started in a worktree, such as the guard-only project's pi builder, whose start line `cd`s into its
  worktree (this role's log, A07);
- `land.py` run from a worktree, and so the gate's print of the merged list.

The local file is only in the main clone, so each of these would read none. Absent means the committed list alone,
and the committed list will no longer hold the names moved out of it. That session's guard then lets a git write
into those projects through. That is the reach #1483 ranks: another project's repository.

- The local file is found by the repository: its main clone, the first entry of `git worktree list`, or the common
  git dir's parent. The reader that finds it is the one `role_guard._git_dirs` already gives. It is never found
  beside whichever copy of the config was read.
- A test starts the guard from a linked worktree's shim and shows the local entries refused there.

## Condition 2: the local file cannot name the project's own repository

`foreign_tree` compares git common dirs (role_guard.py:1190-1197). Suppose a local entry resolves to this project's
own repository: its main clone or any worktree of it. A folder that is no repository matches nothing. Then every
role's git write in its own tree is refused [foreign]. It only tightens the guard, as #100 A intends, but it is a lockout written
without review.

- config.py refuses such an entry and names the file and the entry. The committed `guard.foreign` gets the same
  check, through one function.

## Since: the plan (2026-12-27, mishmeret-builder's #2829; PLAN-FOREIGN-LOCAL.md at 005d24c6, Board #205 A)

The case is the reach, and it is short here: my fence-queue-2026-12-23.md has the fence hold every other repository,
named or not. Two of our roles have no fence yet. Once they have, the file is a second hold for us, and the only one
for a project with private names and no fence. So nothing is built round it that this does not need.

CONDITION 2 IN THE GUARD, AT THE WRITE: enough, and better than what I asked. A refusal at the load would stop `ls`
and the Board too, and a broken setup leaves reads. The prototype's output shows it: with a broken file or our own
repository as an entry the writes are refused, the file and the entry named, and reads and board.py run.
- The sentence names the way out. The operator's Write tool is refused there as well, and `rm` passes (try2.out): "take
  the file away with rm, then write it again".

THE FILE WRITTEN OR DELETED BY AN UNFENCED ROLE'S SHELL: left to the fence, agreed. No rule, and no key that says a file
is expected.

3. THE LINE THAT SHOWS A FILE GONE STANDS IN `board.py facts`, NOT IN `land.py gate`. The file is the operator's. On our
   record, to 2026-12-26, the operator ran `land.py gate` once and `board.py facts` 55 times; the gate's verb is the
   verifier's, 118 times, on copies. #100's text allows it: "land.py gate (or the status report)", and the status
   report is read from `facts`. It has a row for each project that pins us, so each one's file shows. The reader of the
   file then takes the config's path.
4. THE LINE SAYS WHAT EACH LIST CLOSES, not how many entries it has, in counts and never by name: "guard.foreign: 2 in
   the config, 1 in the local file", "no local file", "1 names no repository here", or the file's fault. An entry whose
   folder is not there closes nothing and says nothing (run, by the builder), and the first entry is for a repository
   that does not exist yet. The operator reads the line after writing the file, and again once the repository is there.
