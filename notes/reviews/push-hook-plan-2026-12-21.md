# P, git's pre-push hook - the plan (2026-12-21)

notes/PLAN-PUSH-HOOK.md at ab85d1d5fec70cc2ff34ab5553d9c8d7b0f37aa3 (push-hook, one commit on main 77da6c9;
mishmeret-builder's #1671). The reviewer's Board #130 A, #126 A part 1; the architect's guard-reach-2026-12-19.md
item 1 (1.1-1.5) and push-word-2026-12-20.md condition 6.

Verdict: **READY ONCE REVISED** - MEDIUM 1, LOW 1, NOTE 1-2, NIT 1.

## The case (R1)

It occurs: a guard gap, so its reach is its case, and the reach is a push. guard-measure's probe.py with the plan's
cases2.json on a `git archive` of main 77da6c9 gives the same 17 decisions as the builder's probe2.txt (`diff`: none):
15 let through, among them a builder's dashed `git-push --no-verify`, Python's push, `git subtree push`, and `rm`,
`cp` over and `chmod -x` of `.git/hooks/pre-push`.

## The measure (R6)

- The prototype was not run by me: the guard refuses this role's `git push`, a scratch remote's too ([push], in the
  script proto2.sh). The reviewer ran it (#138 A); I read proto2.txt whole. It bears out the design's readings: a
  forced tag move reads `forward` (item 4); behind an unfetched remote the hook gets a sha this clone lacks
  (`rc=128`); `--no-verify`, `--no-veri` and `--verify --no-verify` skip the hook, `--no-v` is git's own error
  (`rc=129`); a push with nothing to send runs the hook with no line.
- Not re-run: pushcount.py, pushforce.py and bang_pushes.py (read: bang.txt, 12 timed `!` pushes).
- The architect's conditions, read after my own read of the plan (R3; the plan names no new design question):
  1.1-1.5 and condition 6 are in its design. Girsa was told of condition 6 (the operator's #8164,
  LOG-mishmeret-operator.md:182-186); Girsa's `.git/hooks` holds pre-commit and reference-transaction today (`ls`),
  so no pre-push file is in P's way yet.

## MEDIUM 1: M2-3's second spelling, given to P, is missing

The reviewer's #130 A put it with P, and #1595 and #1596 handed it to the builder in these words: "P (the pre-push
hook) with M2-3's second spelling - the guard reading `git-<verb>` (git's dashed programs) as `git <verb>`, and `git
subtree push` as a push, `subtree split -b` and `--rejoin` as ref moves". The plan's guard part holds only
`--no-verify` and `hook.`; its open list names "the dashed `git-push`" as an unread form; its files and tests carry
no dashed reading, and no record names it owed (R64).

The probe on 77da6c9 (cases4.json): a builder's `"$(git --exec-path)/git-send-pack" https://example.com/r.git main`
is let through, while `git send-pack` is refused [git-verb]. git's documentation says pre-push "is called by
git-push(1)" (githooks), and send-pack's page names no such hook. So send-pack most likely skips P's hook. That is
inferred, not measured: the guard refuses this role's pushes. All three dashed programs are in `git --exec-path`.

If never fixed: the audit's Must M2-3 is recorded closed. A builder's dashed `git-push --no-verify`, and its dashed
`git-send-pack` (inferred), still push past both the guard and the hook. The dashed `git-reset --hard` in the main
clone, M2-3's other half, stays open. The way: the plan takes the reviewer's words into its design, files, tests and
rule 45, or asks the reviewer to split them out.

## LOW 1: "What it closes" claims more than it closes (R16)

"Closed at the thing: every push from the guarded repository's clones and worktrees by a role, in any spelling git
runs (... the audit's S3, a push from an interpreter)." The hook takes its role from the command's own environment
(ref_hook.py:45-46; config.session_role). On 77da6c9 (cases3.json), a builder's `python3 -c "import os,subprocess;
subprocess.run(['git','push','origin','main'], env=dict(os.environ, MISHMERET_ROLE='ex-operator'))"` is let through,
and the hook would read it as the operator's. The same holds for `--no-verify` inside the interpreter (probe2), and
for send-pack or http-push from it (inferred). The open list names "MISHMERET_ROLE set on the line" and
"`--no-verify` in an unread form", but its closed line still names S3 whole. "Clones" also overstates it: only the
main clone and its worktrees carry the hook (the plan's own "a fresh clone").

If left: README's Limits and the audit's S3 row say a push from an interpreter is closed, while one more argument in
the same call reopens it. The way: the closed line names the interpreter push that neither sets a role variable nor
skips the hook, and the open list names the role set in the command's own environment, in any form, and git's
plumbing pushes from an interpreter. README:238-239 already names this bar for the guard ("`python -c` that sets a
role or the token forges it").

## NOTE 1: does a `!` line carry its pane's role? (the builder's question 1)

Not measured. Claude Code's own process holds no CLAUDE_CODE_AGENT in its starting environment (`ps eww` on this
session's parent: 0), while this session's Bash shell has it. So Claude Code adds it to the tool's shell. Whether it
adds it to a `!` line is on no record: no `!` line ever printed it. The other half is measured: Claude Code runs no
hook for a `!` line (PLAN-PUSH-FORMS.md:128-131, the reviewer's run of 2026-11-12, a month's versions ago).

If a `!` line carries no role, all 12 timed `!` pushes are refused, not 9. The ref hook's way out for no role, "run
it in <owner>'s pane, as `! git ...`" (ref_hook.py:112), then also points at a form that reads as no role. The plan's
way out, `--no-verify`, works either way. Measure it before the build writes the refusals' words: one line from the
reviewer in a role's pane, `! echo "${CLAUDE_CODE_AGENT-unset}"`.

On asking the reviewer first: my read is no new Board question. #126 A chose `--no-verify` refused for every role,
with the hook it guards. [push] already refuses every push but the operator's, and the reviewer's own `!` line is the
way out, as for a remote delete today. But the count covers `!` lines alone. The reviewer's own terminal, and an
app's push button, read as no role and are refused; none of them is on a record. The landing's notice to the
reviewer says so in plain words.

## NOTE 2: the builder's questions 2-4

- 2, no role refused: agreed. Every rule treats no role as not the operator (rg.NO_ROLE; ref_hook.py:88, :112).
  No Mishmeret code pushes (`git grep` at 77da6c9: demo.py's probe event and the guard's own words alone), so no job
  reads as a no-role pusher.
- 3, a moved tag refused by its ref: agreed; ancestry would pass proto2's `+v1`. A tag push the guard can read, `+`
  or `:`, is refused by [push-force]'s words already.
- 4, what stays open: agreed for the hooks folder's file (guard-reach item 2's class), with LOW 1's two additions.

## NIT 1

A retired remote "by that remote's URL (`git remote get-url`)": the fetch URL, which for Girsa's `old-origin` is the
right one (its push URL is a `DISABLED-...` word). The same repository spelled without `.git`, with a trailing `/` or
by ssh would not match the string. Operator-only, on the reviewer's word. Take or leave: say how the URL is
compared.

## Reuse (R5)

The plan reuses the ref hook's install, shim, environment rules and fail-closed shell, plus `rg.OPERATOR`,
`rg.NO_ROLE`, `rg.ask`, `rg.guarded_git_dirs`, `_long` with PUSH_LONG, HOOK_KEYS and `guard.retired_remotes`. Each
exists at 77da6c9 (`grep -n`). The ancestry test is ref_hook.py:99's own `merge-base --is-ancestor`, to be shared, not
copied. The guard already refuses aliases ([git-alias]) and config writes ([git-config]), so `--no-verify` hidden in an
alias is closed (cases4.json). No second path found.

## Since: NOTE 1 measured (#1675)

The reviewer's `! echo "${CLAUDE_CODE_AGENT-unset}"` printed "unset": a `!` line has no role, for both hooks. So all
12 timed `!` pushes are refused, and ref_hook.py:112's no-role way out leads to the same refusal - LOW 1 to the
builder, in landed code (#1677; the operator #1678). The working form, probed with the pin's config.session_role
with CLAUDE_CODE_AGENT unset: `MISHMERET_ROLE=<owner>` on the `!` line names the owner; it also keeps P's line rules,
where `--no-verify` skips them. My ESCAPES.md row is owed when the fix lands.

Probes: `<scratchpad>/c16/` (cases3.json, cases4.json, probe2-mine.txt, probe3.txt, probe4.txt), kept in keep's c16/.
