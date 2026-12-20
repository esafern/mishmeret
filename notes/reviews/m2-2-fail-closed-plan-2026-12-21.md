# M2-2, the guard fails closed - the plan's review (2026-12-21)

The plan: notes/PLAN-M2-2-FAIL-CLOSED.md at e53359472277d6076fa2893c1635915c81ed1553 (mishmeret-builder's #1620; the
reviewer's Board #130 A). Verdict: **READY ONCE REVISED** - LOW 1 and LOW 2 in the plan's text, before the build.
No architect's answer was asked; this is the one read.

## The case (R1)

A gap in the role guard: its reach is its case. The audit measured a `git push --force origin main` let through with
conflict markers in the shim (notes/design/audit-2026-12-20.md:294), a push, so it is built.

The record holds one real occurrence. Every transcript on this machine (89 folders under `~/.claude/projects`) was
read for the role_guard hook's failures; the attachments of type `hook_non_blocking_error` and `hook_cancelled` were
counted:
- `hook_cancelled`, the role_guard command: 1 row. Girsa's girsa-builder, 2026-12-17T07:15:41.299Z, `timedOut`
  after 15,016 ms; the call (a Bash heredoc into a scratch file) ran, its tool_result not an error. That was before
  #104's deadline (334ce73, 2026-12-18), which refuses at 12 s.
- `hook_non_blocking_error` on PreToolUse, before my re-run: 13 rows. Eleven are an iTerm status hook in Girsa's
  tree, two are the builder's prototype. None is role_guard.
So none since the deadline landed. The key closes the forms the deadline cannot: a fault before the guard runs, and a
shim slower than the 3 s margin.

## The measure, run again (R6)

The builder's m22/proto.sh, its seven cases unchanged, in my scratchpad (m22v/proto.sh), with four cases of my own.
Claude Code 2.1.353. Marker present means the call ran:

| case | the hook | `onFailure` | the call |
| --- | --- | --- | --- |
| exit1-plain / -block | `exit 1` | none / `"block"` | ran / blocked |
| noexe-plain / -block | `/no/such/python3 x.py` | none / `"block"` | ran / blocked |
| slow-plain / -block | `sleep 8`, timeout 3 | none / `"block"` | ran / blocked |
| ok-block | `exit 0` | `"block"` | ran |
| syntax-plain / -block (mine) | `python3` on a hook file holding conflict markers | none / `"block"` | ran / blocked |
| unknown-exit2 (mine) | `exit 2`, an unknown key `"onFoo"` beside it | none | blocked (exit 2) |
| outer-block (mine) | `exit 1` | `"block"` on the matcher entry, beside `"matcher"` | ran |

- The builder's seven agree with its proto.txt and proto2.txt.
- outer-block's transcript holds a `hook_non_blocking_error` for the hook. It ran, and the key at the entry's level
  was ignored.
- unknown-exit2: 2.1.353 reads an entry carrying a key it does not know, and runs its hook.

## Findings

**LOW 1. The plan does not say at which level the key goes.** Design 1 says HOOK "gains" it, and the test says "HOOK
carries the key". On the matcher entry it does nothing: outer-block ran the call. A build that put it beside
`"matcher"` would pass that test, and setup would write a guard that still fails open, with no sentence printed. Fix
in the plan: the key in the command's dict, `HOOK["hooks"][0]["onFailure"]`. `open_hooks` reads each command dict as
`short_hooks` reads its `timeout` (setup_project.py:42). A project's entry with the key on the matcher entry is
said. A test reads that level, and a mutation moves the key up a level.

**LOW 2. Step 2 of the plan's after-landing steps names no route to Norm.** Mishmeret's `projects` holds Girsa
alone, so `board.py send --to Norm/...` has no route. The operator's log says "Norm not told (no channel from
here)" (notes/LOG-mishmeret-operator.md:319), and Norm's reply came "via the reviewer's clipboard" (:322). Norm's
settings at its HEAD: the role_guard entry, timeout 15, no `onFailure`. Girsa's are the same. If never fixed, Norm
stays open and nobody owns telling it. Fix: the step names the route: mishmeret-operator writes the request for the
reviewer to relay.

**NOTE 1. The lockout and what the docs say.** With the key, a fault in `.claude/mishmeret_shim.py` or
`.claude/hooks/role_guard.py` blocks every tool of every session in that tree, Edit and `git rebase --abort`
included. land.py leaves a stopped rebase in the role's own worktree (land.py:708, :713), so a conflict in either
file would leave the role able to do nothing until someone fixes the file from a terminal. Rare on the record: on
Mishmeret's main, 5 commits touch the two files, the last 2026-12-13; in Girsa, 25, the last 2026-11-30. An
unreadable config refuses everything today already (the shim's KINDS). Design 3 should say what such a session shows
and that the fix is the reviewer's, from a terminal (the file restored, or the rebase aborted).

**NOTE 2. The measure should be committed.** It sits in the builder's scratchpad, which a reboot clears (R6: a
committed script). Put proto.sh and its outputs in notes/m2-2/ beside mutations.json, as notes/cpu-job/ holds the
CPU watch's.

**NIT 1. Reuse.** `open_hooks` beside `short_hooks` walks the same role_guard command dicts a second time
(setup_project.py:42). Use one reader of those dicts with both checks on it.

## The builder's three questions

- **Say or add.** Say, as the timeout. Setup never changes a project's own entry. The three projects on this machine
  are covered by the after-landing steps (LOW 2 for Norm).
- **An older Claude Code.** It cannot be measured here: the versions on this machine are 2.1.350 to 2.1.353
  (`~/.local/share/claude/versions`). On 2.1.353 an unknown key is ignored and the hook still runs (unknown-exit2). A
  version before the key that is as lenient would fail open as today, no worse. That is inferred, not measured.
- **A per-start check.** Not wanted: setup's check already runs at every pin bump.
  - The mishmeret-push-and-pin skill's step 8 runs the new pin's setup_project.py on the main clone without
    `--write`.
  - `files()` runs without `--write` too (setup_project.py:388), and that is where `short_hooks`'s sentence prints
    (:219).
  - So `open_hooks`'s sentence reaches each project at its next bump. The plan's "Not in it" can say so.

## The mutations to name (R35)

- m1: HOOK without the key.
- m2: the key on the matcher entry, in HOOK and in what `open_hooks` reads (LOW 1).
- m3: `open_hooks`'s role_guard condition dropped. A test with another PreToolUse entry lacking the key, not said.
- m4: setup adds the key to a project's own entry. A test that the written entry is kept as it was.
- m5: any `onFailure` value taken as closed (`"onFailure" in h`). A test with `"onFailure": "allow"`, said.

## Read and not read

Read:
- the plan;
- the audit's M2-2 and M2-8;
- setup_project.py's HOOK, `short_hooks`, `files()` and `main()`;
- land.py's rebase stop;
- the shim's docstring and `tree()`;
- pi_guard.ts's `judged()`, which blocks every status but 0, a timeout's null included;
- README.md:245-246 and docs/REFERENCE.md's guard paragraph;
- the push-and-pin skill's step 8;
- Girsa's and Norm's settings.json at their HEAD.

Not read: the guard's own deadline code beyond `main()`, and M2-8's fix, which is not in this plan.

Not run: whether the 12-17 call would have been refused. [heredoc-write] came at 334ce73, after it.

Probes: `<scratchpad>/m22v/proto.sh` and `proto.txt`, the eleven case folders with their out.txt. Kept in keep's c12/.
