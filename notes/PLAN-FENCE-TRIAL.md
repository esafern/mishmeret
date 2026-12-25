# A fenced role's own trial of Claude Code, signed in

2026-12-25, revised after the verifier's review (#2648, READY ONCE REVISED at 9a0e1377) and the architect's condition 50
(#2637). The last part of the fence's Claude half (Board #177 A), after PLAN-FENCE-HOMES.md, whose NOT IN IT names it;
condition 39 as changed (notes/design/claude-homes-2026-12-25.md), the operator's #2630.

## The case

The builder and the verifier try what they build on Claude Code itself; one such trial of the homes found the login
that the program asked for beside its token (#2606). The verifier counts 27 of the builder's commands on the record that
begin `claude -p`, some of them quoted text only (#2648). Outside a fence such a session runs on the reviewer's login. A
fenced role has its own folder, which no login signs in, and its token does not reach what its shell starts (42). So
neither can be fenced without losing that check.

## The shape

    MISHMERET_CONFIG=<the role's project's> CLAUDE_CONFIG_DIR=<a folder in its scratch> \
      python3 <pin>/mishmeret/fence.py --trial CLAUDE'S OWN WORDS

It becomes `claude --settings <the token's file> WORDS`, by an exec, in the current folder.
- THE ROLE'S PROJECT IS NAMED, since a trial's own is most often a placeholder in the scratch, and fence.py goes by
  the current folder where nothing is named (the verifier's MEDIUM 1 of the build, #2662). The trial gets neither that
  variable nor the others that no new session of ours inherits (background.dropped, term.sh's TERM_DROP: the role's
  door, its name, its pane): its hooks would take them for their own, and one on the role's own project could close
  the role (the architect's #2665, read).
- CLAUDE CODE AND NO OTHER PROGRAM (50): given `cat`, it would print the token.
- THE TOKEN'S FILE by token_file(), the check that a start uses. It stands FIRST: of two `--settings` the last is taken,
  and after a `--` none is read (the verifier's LOW 1, run). The caller's own is refused in both forms; its place is
  `settings.json` in the trial's folder.
- WHAT THE GUARD REFUSES OF `claude` IS REFUSED HERE, by the guard's own function on the words as they came,
  role_guard.session_refusal (the verifier's MEDIUM 2): the guard does not read past fence.py in a command, and let
  another role's name through behind it (probe.py on main). Nothing in role_guard.py changes. It is asked with no role,
  so the caller's own name is refused as well, by which our readers would list the trial as the role. `-c` is refused
  with them: a trial goes on by `--resume <its id>`.
- THE FOLDER IS THE CALLER'S, passed on as it is; refused where it is unset or lies in the roles' homes, links, `..`
  and other letters read through. In a role's shell the variable is the role's home, so that is the ordinary slip, and
  such a trial rewrites the role's `.claude.json` (the verifier, run).

NOT THE PATH PRINTED, `claude --settings "$(fence.py --token)"`, this plan's first shape. The guard reads that one as it
does any `claude`, but `cat "$(fence.py --token)"` would put a key good for a year in a role's record, and main's guard
lets it through (the verifier's MEDIUM 1, run).

## What was run

A placeholder project's Claude role, its real fence, Claude Code 2.1.358 begun from a shell inside it by `--trial` with
a made-up token:
- the server's own answer, "401 Invalid bearer token", so the token is read and used; no warning; no mark of a version
  left, though the fence opens those of the role's own pid alone; nothing new in the role's home;
- with the role's home as the folder: refused, nothing written there.

## Files

- mishmeret/fence.py: trial(), main(), the usage.
- docs/REFERENCE.md, the fence's part.
- tests/test_fence.py; notes/fence/mutations-homes.json, rows t1 to t10.

## Its tests

A stand-in `claude`, in the fence and out: the token's file first and the caller's words after it, unchanged, a
program's name among them; its exit status; the caller's folder. Refused, with the stand-in never started and the token
in no output: another role's name and the caller's own, another role's session, `-c`, a second `--settings` in both
forms, no folder and each way to a role's home, a file open to others. One row for each rule.

## Not in it

- A FENCE INSIDE A FENCE: macOS refuses it (run: `sandbox_apply: Operation not permitted`), and tests/test_fence.py
  fails there by design (Board #174 A); of three test files run there, 103 tests were red (the verifier's #2646). So a
  fenced role's own gate is red whatever its branch. Due before the builder or the verifier is fenced; the architect is
  asked (#2642).
- The true token, tried so: the first fenced role's own trial shows it. The true list of sessions, asked from inside a
  fence, for `--resume` and `stop`: not run.
