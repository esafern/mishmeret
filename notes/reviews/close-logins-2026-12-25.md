# The logins in the state folder closed to every session: the config's check (2026-12-25)

mishmeret-operator's #2588, branch operator-close-logins at eb0e41b2b36382679b761cd1673878f7be08874c, two commits over
e2c1559a, one file, .claude/mishmeret.json: four entries more in `guard.sensitive_paths`. It is LOW 5 of
fence-homes-plan-2026-12-25.md, on the Board alone till it was on main.

Verdict: **READY TO LAND** (typed #2601). Landed as checked, 8ff57b29: the config on main is the one judged here, and the
pinned guard refuses the same calls under it.

## The case

pi's login lies in its home in the main clone's state folder, and today the guard lets every session read it: 15
forms of a read by name or by folder pass under main's config (probe.py). A gap that reaches a secret is built (R1).

## Run, by the pinned guard's own main(), before and after

- Those 15 are refused after, from the main clone and from a worktree; so are the four searches of the whole main clone
  that I tried (`rg x`, `grep -rn x .`, the Grep tool with no path, `find ... | xargs grep`).
- 16 ordinary calls pass before and after, a search of a worktree and of named folders among them.
- The files that are not made yet, on a scratch tree with placeholders in their places (probe2.py): the token and the
  login refused to `cat`, Read, Write, a copy, a search and a descriptor. A file inside a dot folder of the login's
  folder passes: Claude Code makes none there but its lock.
- The operator's measure, run again: 56,001 recorded calls, 65 newly refused for a folder above and 3 for a name, the
  same as theirs.
- The gate on a copy at that head: 684 passed, exit 0.

## Findings, none that blocks

- **LOW 1.** "The worktrees are not touched" by a missing pin is true of a worktree's own shim (pin.py), but every
  role's session starts in the main clone and is judged by that one. So with the main clone's pin missing no role
  can read a file, where today reads inside the main clone pass. If never fixed: such a day waits for the reviewer's
  terminal.
- **LOW 2.** A home's own settings file names the reviewer's account, as the user's own does, which the config closes;
  its `backups/` may too (not read). There is one today, in the home left by the login's trial. For the homes' build.
- **NOTE.** `test -s` and `stat` on the token's file are refused too: whether it is there is seen by `ls` of its folder.

R5: a line of data; no code.
