# Plan: a wrapper before a command never hides it (message #67)

mishmeret-operator's message #67, the reviewer's order in the operator's pane (2026-12-07): "Next, before #29". Found by
mishmeret-architect's probe; confirmed by the operator on the live guard (pin 8334e4a): as mishmeret-builder,
`git push origin main` is refused [push], but `timeout 60 git push origin main` and `nohup git push origin main >
/dev/null 2>&1 &` pass (rc 0). origin/main was the operator's own push, so nothing went out that way. Built on the
guard-measure skill's steps, with one round to mishmeret-verifier at the build (the order's own procedure; no plan
review before it).

THE BUILD'S RUN OF RULE 45 (decide.py and compare.py; old: `git archive` of a837611, new: a copy of the build's
`mishmeret/`, each frozen for the run). Mishmeret, 9,285 commands, as mishmeret-builder, as mishmeret-operator and as
each command's own role: no decision changed. Girsa, 200,898 commands, as each command's own role and as
girsa-operator: 4 newly refused, each a check behind `/usr/bin/time -p` piped into another command (`<check> 2>&1 |
tail -4`, `pytest ... | grep ... | tr '\n' ' '`) - the piped-check rule's own case, missed before behind that
wrapper. As girsa-builder: those 4 and one more, girsa-verifier's `/usr/bin/time -p git reset -q` in its own
worktree, refused [others-worktree] when a builder runs it - the rule as meant (as its own role, it runs). Newly let
through: 0. Faults: 0.

## The case

### The hole, before any change (probe.py on main a837611)

250 cases, as a builder in its worktree: 41 wrapper forms x 6 commands, and 10 more forms. Refused: 7 - the four bare
commands the guard refuses (`git push`, a main-tree `git commit`, `git branch -D` of another's branch, `tmux
kill-server`), `git push ... &`, and `bash -c`/`sh -c` behind a wrapper (the guard reads `-c`'s argument). Every one
of the 41 wrappers let all four through: timeout in five forms (`-s KILL`, `--foreground`, `-k 5`, `1m`), gtimeout,
nohup, stdbuf, caffeinate, ionice, taskpolicy, setsid, flock FILE, arch, script -q FILE, unbuffer, chronic, doas,
watch -n, chrt, `time -p`, `/usr/bin/time`, `/usr/bin/nohup`, `/usr/bin/timeout`, and each combined with env, nice,
command, exec, sudo, xargs or an assignment. The guard read only env, time, command, exec, nice, sudo and xargs, bare,
before git (PREFIX), and a second copy of that list before tmux, pkill and wezterm (TMUX_PREFIX).
The siblings: the piped-check rule (`_words`) skipped `timeout N` and env alone - `nohup pytest | tail`, `stdbuf -oL
pytest | tail`, `caffeinate -i ...`, `/usr/bin/time -p ...`, `nice -n 5 ...` and `timeout -k 5 600 ...` passed it; the
copy rule (CP) and the in-place rule (INPLACE) read PREFIX, so they had the same hole (`nohup cp -R <a worktree>` passed).
Girsa's pin 93798aa: the same 250 decisions as main (7 refused).

### On the record

extract.py over each project's Claude Code and pi transcripts: Mishmeret 9,285 distinct commands (74 transcripts),
Girsa 200,898 (1,270). A wrapper from the list before git, tmux, pkill, killall or wezterm in command position: 6 and
11. Read one by one: no wrapped push ever ran. Every wrapped push on the record is a probe of this hole or a message
quoting it (the builder's and the operator's probes, the operator's message to girsa-operator). The wrapped git that
ran: girsa-operator's `timeout 20 git ls-remote` (3) and `timeout 120 git log` (2), girsa-verifier's `/usr/bin/time -p
git reset -q` in its worktree (1) - each one the guard lets through after the change too, for the role that ran it.

## What changes

1. ONE LIST OF WRAPPERS (role_guard.py, `WRAP`): env, time, command, exec, nice, sudo, doas, xargs, nohup, setsid,
   stdbuf, caffeinate, ionice, taskpolicy, arch, unbuffer, chronic, watch - each with its options, an option's word
   argument too; timeout, gtimeout and chrt with a number or duration after their options; flock and script with a
   file. Bare or by a path. PREFIX is assignments and wrappers; TMUX_PREFIX is PREFIX (the second copy gone - an open
   item of the builder's state). So git, cp, the in-place editors, tmux, pkill/killall/taskkill and wezterm are read
   behind every wrapper.
2. THE PIPED-CHECK RULE reads the same wrappers (`_words`): the shortest wrapper whose next word is no option and no
   number. With no program to anchor it, an option's word argument (`sudo -u NAME pytest | tail`) is read as the
   program and let through - a known limit, said in the code.

## Not in this piece

- A wrapper the list does not name (a new tool, a shell function, an alias): the guard is a guard on the ordinary
  forms, not a sandbox (role_guard.py's head). A command in a variable, another interpreter, a deeper script: as before.
  Named by mishmeret-verifier (V55 NOTE 3), none before a push on the record: xcrun, `uv run` (nearest, with the uv
  plan), `find -exec ... \;`, parallel, `env -S '...'` (a command as its argument, as `bash -c`'s), and an escaped or
  quoted wrapper (`\nohup`, `'nohup'`).

## Files

- `mishmeret/role_guard.py`; `tests/test_guard.py` (`test_a_wrapper_before_a_command_never_hides_it`: 32 wrapper forms
  before a push, a main-tree commit, `tmux kill-server` and `pkill tmux`; the nohup form of the message; 9 before a
  piped check; six that still run; the round's cases below); this plan; `notes/guard-wrappers/mutations.json` (14
  rows, each RED).

## The round (mishmeret-verifier's V55 on 7f50d2f: NOT LANDED-READY, MEDIUM 1)

- MEDIUM 1, taken: an option's optional argument could also be read as the next wrapper or an assignment, so
  `stdbuf -oL ` or `env -i A=1 ` repeated parsed two ways per repeat - the verifier's 20.5 s at 22 repeats, past the
  hook's 15 s, with a later rule's refusal (tmux kill-server) waiting behind it. Now an option's argument, a duration
  and a file (`_ARG`) is never an option, an assignment or a wrapper: one parse. Measured on the round's guard, a
  command judged by refusal() and tmux_refusal() together: 0.004 s at 10, 22 and 100 repeats, 0.006 s at 400, both
  forms. The test judges 40 repeats of four forms in a child process with a 10 s limit (w11, w12: the limit expires).
- LOW 1, taken: timeout's and chrt's duration is any such word - `$T`, `"$T"`, `${T:-600}`, `inf` - and `_words`
  no longer splits a parameter's `${`.
- LOW 2, taken: `time -p` and `command -p` before a piped check are read (`command -v`, a lookup, still is not).
- NOTE 3: in "Not in this piece" above. NIT 4: the head's line wrapped.
- The 250 probe cases: the same decisions as 7f50d2f (170 refused). Mutations: 14 rows, each RED. Rule 45 again, old
  a837611 against the round (a frozen copy): Mishmeret's 9,285 unchanged as builder, operator and each; Girsa's 200,898
  the same 4 newly refused (5 as girsa-builder) as at 7f50d2f, the same commands; 0 newly let through; 0 faults.
  Suite: 323 passed.
