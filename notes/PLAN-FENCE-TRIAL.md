# A fenced role's own trial of Claude Code, signed in

2026-12-25. The last part of the fence's Claude half (Board #177 A), after PLAN-FENCE-HOMES.md, whose NOT IN IT names
it; condition 39 as changed (notes/design/claude-homes-2026-12-25.md), the operator's #2630.

## The case

The builder and the verifier try what they build on Claude Code itself: five such trials for the homes alone, one of
which found the login that the program asked for beside its token (#2606). Outside a fence such a session runs on the
reviewer's login. A fenced role has its own folder, which no login signs in, and its token does not reach what its
shell starts (42: no shell command has the variable). So neither can be fenced without losing that check.

## The shape

`fence.py --token` looks at the token's file by the check that a start uses, token_file(), and prints its PATH, nothing
of what it holds. A trial is then a plain command:

    CLAUDE_CONFIG_DIR=<scratch>/c claude --settings "$(python3 <main>/mishmeret/fence.py --token)" -p "..."

NOT a verb that starts Claude Code itself, the architect's words in 39. Both shapes were judged by main's guard
(guard-measure's probe.py):

| the command | another role's name (`--agent ex-verifier`) |
|---|---|
| `fence.py --trial claude ...` | LET THROUGH: the guard does not read past fence.py |
| `claude --settings "$(fence.py --token)" ...` | refused [others-name], as today |

So the printed path needs no change to the guard, and the other would open Board #185 A's rule until the guard learned
it. A trial's settings are its own: where it needs others, a second `--settings` is not tried (below).

## What was run first

A placeholder project's Claude role, its real fence, Claude Code 2.1.358 begun from a shell inside it with a made-up
token by its path:
- the server's own answer, "401 Invalid bearer token", so the token is read and used; no warning; no mark of a version
  left, though the fence opens those of the role's own pid alone;
- with a CLAUDE_CONFIG_DIR of its own in the scratch, nothing new in the role's home;
- with none, it writes in the role's home (`projects/`, `session-env/`, `backups/`), whose folder the shell has. Its
  rows there count for nobody (46), but the files mix with the role's. So the documents say to name a folder.
- `--settings ""`, what a refused check would leave: "Not logged in", rc 1, in a folder with no login.

## Files

- mishmeret/fence.py: main() takes `--token`; the usage.
- docs/REFERENCE.md, the fence's part: the command, the folder of its own, and that a trial with a screen asks how to
  sign in unless that folder's `.claude.json` holds `hasCompletedOnboarding`.
- tests/test_fence.py, notes/fence/mutations-homes.json.

## Its tests

The path alone printed, not the token; a file open to others refused, nothing on the output, exit 1; inside the fence it
prints the same. The guard: a trial by the printed path under another role's name is refused.

## Not in it

- A FENCE INSIDE A FENCE: macOS refuses it (run: `sandbox_apply: Operation not permitted`), and tests/test_fence.py
  fails there by design (Board #174 A). PLAN-FENCE.md (M5) says who runs that file: a role not yet fenced, then the reviewer.
  It does not say how the gate passes that land.py runs in a fenced role's own shell, with that file in it. That is due
  before the builder or the verifier is fenced, as this is, and is asked below.
- The true token, tried so: the first fenced role's own trial shows it.

## Asked of the architect

1. Is a path printed, in place of the verb that reads the file itself (39), enough? Any program inside the fence can
   open that file today; `guard.sensitive_paths` closes it to the commands that name it, and this one does not.
2. How does a landing's gate pass from inside a fence, where tests/test_fence.py fails by design?
