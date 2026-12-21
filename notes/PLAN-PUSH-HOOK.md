# Plan: git's pre-push hook - every push of the guarded repository judged by who pushes and what it moves (P)

With it, as the reviewer's #130 A placed them (the operator's #1596, item 2b): M2-3's second spelling - the guard
reading git's dashed programs as `git <verb>`, `git subtree push` as a push, and subtree's commits and branch moves as
what they are - and #126 A part 1, `git push --no-verify` refused.

REVIEWED: mishmeret-verifier's #1672, READY ONCE REVISED (notes/reviews/push-hook-plan-2026-12-21.md). Taken here:
MEDIUM 1 (M2-3's second spelling, in the design, files, tests and rule 45), LOW 1 (what is closed, said exactly),
NOTE 1 (a `!` line's role, measured before the refusals' words), NIT 1 (how a retired remote's URL compares), and the
review's reuse (one ancestry test with the ref hook's).

BUILD CHECKED: mishmeret-verifier's #1707, NOT YET at 666a61d (notes/reviews/push-hook-build-2026-12-21.md). Taken in
one round: MEDIUM 1 (a quote or backslash inside `git` read as the shell joins it), MEDIUM 2 (write_targets reads the
dashed form, so [pin], [handover], [in-place] and [tracked-write] judge it), LOW 1 (subtree's options stuck or a
prefix), NOTE 1 and NIT 1 (the build's lines below), NOTE 2 (a tag moved forward, the tag rule's own case); NOTE 3 is
under "Not in this piece".

## The case

The guard's push rule reads a command's words (role_guard.py, [push] and [push-force]), so a push it cannot read goes
unjudged. The reach is a push: main rewound or deleted on origin, or any branch pushed by a role that may not push.
- WHAT PASSES TODAY (guard-measure's probe.py on main c1439d5, scratch probe-main.txt; again on 211d591, probe2.txt):
  for a builder, `python3 -c "...subprocess.run(['git','push',...])"`, `bash < push.sh`, `bash push`, `echo '...' |
  bash`, `find -exec`, `xargs`, `perl -e 'system(...)'`; git's dashed `git-push` and `git subtree push` (the cloud
  audit's M2-3); for the operator, a force from Python, a delete piped to bash, `--no-verify` (and its prefix
  `--no-veri`), `-c hook.pre-push.enabled=false`. The GIT_CONFIG_COUNT form of the same key is refused [hooks-off].
- THE RECORD (extract.py, 2026-12-20; pushcount.py): Mishmeret's 39,121 commands hold `git push` in 271 - the
  operator's 113 plain and 16 in code, the builder's 17 plain and 63 in code, 2 piped to a shell; the first project's
  249,639 hold it in 551. Most in code are tests' scratch pushes. The pushes that reached origin (pushforce.py, each
  remote-tracking ref's reflog): Mishmeret 152 forward and 2 created, the first project 49 and 2, none not-forward;
  deletions leave no reflog and are not counted.
- THE THING ITSELF (guard-reach-2026-12-19.md, item 1; push-word-2026-12-20.md, condition 6): git runs
  `.git/hooks/pre-push` for every push of the repository, however started. Measured by the architect: it stops the
  plain push, Python's, the one fed to bash, the dashed `git-push` and `git subtree push`; `hook.<event>.enabled=false`
  does not switch off the hooks folder's file on git 2.56.1.
- `.git/hooks` of Mishmeret holds `reference-transaction` alone; the first project's, `pre-commit` and
  `reference-transaction` (read 2026-12-21). No `pre-push` in either, so no file is in P's way yet.
- M2-3'S SECOND SPELLING (notes/design/audit-2026-12-20.md, M2-3, measured by the audit as a builder): the dashed
  `$(git --exec-path)/git-push`, `"$(git --exec-path)/git-push"`, `/usr/lib/git-core/git-push` and bare `git-push`
  pass the guard; so do `git subtree push` and, around the main-tree rule, a dashed `git-reset --hard` and
  `git-commit` in the main clone (run on scratch with no guard: the reset wiped an uncommitted change). The hook sees
  a push, never a reset. The verifier's probe on 77da6c9 (#1672): a builder's dashed `git-send-pack` is let through
  where `git send-pack` is refused [git-verb]; send-pack most likely skips pre-push (git-push alone calls it, by
  githooks - inferred, not measured).

## The prototype (P's measure; the reviewer ran pp/proto.sh and pp/proto2.sh, #138 A; git 2.56.1)

A scratch bare remote and a clone with a hook that records its arguments and lines, checks each remote sha's ancestry
and refuses (proto.txt, proto2.txt):
1. The hook's arguments: the remote's name and its URL; a push to a path or an unconfigured URL gives the URL twice.
2. Each line `<local ref> <local sha> <remote ref> <remote sha>`: a creation's remote sha is zeros; a deletion's
   local ref is `(delete)` and its sha zeros, its remote sha zeros when the remote lacks the ref. A sha pushed by name
   gives the sha as the local ref; a detached HEAD gives `HEAD`. `--mirror` adds a line for each `refs/remotes/...`
   and tag. A push with nothing to send runs the hook with no line.
3. A FORCE IS INVISIBLE: `--force`, `+main:main` and a plain push give the same line. The hook judges by ancestry
   alone: the remote sha not an ancestor of the local one. Behind the remote and unfetched, git still runs the hook,
   forced or not, with a remote sha this clone lacks (`merge-base --is-ancestor` exit 128); fetched, exit 1.
   `--force-with-lease` with a stale lease sends no line for the ref (git refuses it first).
4. A moved tag pushed with `+v1` read as forward (the new commit descends from the old): a tag move is no ancestry
   question, and is judged by its ref.
5. From a linked worktree, git sets GIT_DIR to the worktree's git dir; from the main clone it is unset and the folder
   is the tree's top. The ref hook's own reading (`GIT_DIR` else `.`) holds.
6. `--no-verify` skips the hook (rc 0, the branch on the remote); `--no-veri` too; `--no-v` is ambiguous with
   `--no-verbose` (rc 129, nothing sent); `--verify --no-verify` skips it, `--no-verify --verify` runs it.

## The design

ONE INSTALL, ONE SHIM (condition 1.1): `ref_hook.py --install` writes `pre-push` beside `reference-transaction`,
through the same shim (`.claude/hooks/ref_hook.py`) and the same environment rules: PATH and HOME as installed, `env
-i`, Python by path with `-I`, the shim's config. The shim missing, it refuses (fail closed). Both files are checked
before either is written: a file not Mishmeret's (its marker absent) in either place refuses the install and names it,
so no repository is left with one hook. No new shim, so setup_project.py and its printed install line do not change.

THE JUDGEMENT (condition 1.2), `ref_hook.push_refusal(role, remote, url, lines, where)`, run by `ref_hook.py pre-push
<remote> <url>` with git's lines on stdin; only in a guarded repository (`rg.guarded_git_dirs`, as `refusal`):
1. The role is `config.session_role()`. Anyone but the operator (`rg.OPERATOR`) is refused, a session with no role
   too: the guard's [push] rule, one reader of who pushes (`rg.ask(OPERATOR, ...)` in the message).
2. A remote in `guard.retired_remotes`, by its name or by that remote's URL, is refused - by the URL git hands the
   hook, which a push by the name gives too (the build: a check of the name beside it was never the one that refused,
   mutation h3 GREEN, so it was taken out). The URL compares as a
   string, exactly, with each URL `git remote get-url --all` and `--push --all` give for the retired name (the first
   project's old-origin has a DISABLED- push URL and a real fetch URL). The same repository spelled otherwise (no
   `.git`, a trailing `/`, ssh for https) does not match: named open.
3. Each line, for the operator: a deletion of a ref the remote has is refused (one it lacks moves nothing); a
   creation passes; a tag the remote has, moved, is refused; any other ref passes only when the remote sha is an
   ancestor of the local one - one ancestry test, shared with the ref hook's (ref_hook.py:99, made a function both
   call). A remote sha not in this clone is refused, saying so: "fetch, then push again" (A WRONG
   VALUE IS WORSE THAN A "?"). The words of each refusal follow [push-force]'s, and name the reviewer's own way out.
4. THE PROJECT'S OWN CHECK (push-word's condition 6): `guard.push_check`, an optional key, a path from the main
   clone's top to an executable. Run after 1-3 pass, with the hook's two arguments and git's lines on its input, in
   the hook's environment; it missing or exiting non-zero refuses the push with its words. The key can only add a
   refusal. config.py takes it (GUARD, OPTIONAL). No project sets it in this piece.
5. The hook's own fault refuses, as the ref hook's does.

THE REVIEWER'S OWN PUSH: whether a `!` line carries its pane's role was measured both ways, for the verifier's NOTE 1
on 2026-12-21: the reviewer's `! echo "${CLAUDE_CODE_AGENT-unset} ${MISHMERET_ROLE-unset}"` in mishmeret-builder's
pane printed `mishmeret-builder unset`; the operator's #1676 relays the reviewer's `! echo "${CLAUDE_CODE_AGENT-unset}"`
printing `unset`, the pane unnamed. So the words name a form that works in any pane or terminal (the verifier's #1677,
taken): both role names set to the owner, `! MISHMERET_ROLE=<operator> CLAUDE_CODE_AGENT=<operator> git push ...` -
which keeps the line rules - for a push refused by its role; `! git push --no-verify ...` only for what the line
rules refuse. The same form replaces the ref hook's no-role words ("run it in <owner>'s pane, as `! git ...`",
ref_hook.py:112 at c9bd423, which sent the reviewer to a form refused again: the verifier's LOW 1 on #1675, in landed
code). A test runs each form as the refusal names it, from no role and from another role's pane. The reviewer's own
terminal and an app's push button read as no role, are refused, and are on no record: the landing's notice says so.

THE GUARD (condition 1.3, #126 A part 1, every role): [hooks-off] takes `git push` with `--no-verify` or a prefix of
it (`_long`, as PUSH_LONG). And `hook.` joins HOOK_KEYS (the architect's offer in push-word: a later git that follows
its documentation would let `-c hook.pre-push.enabled=false` switch the hook off). Both in the existing rule's
function, so rules.py's list does not change. A `--no-verify` in a form the guard does not read (Python's argv, a
script) is at the one-account bar, as `-c core.hooksPath` from a script is for the ref hook.

THE GUARD'S SECOND SPELLING (M2-3, #130 A; the audit's fix):
1. GIT, the one pattern every git rule reads, reads `(\S*/)?git-<name>` in command position as `git <name>`, for a
   name of git's own (GIT_VERBS, REFUSED_VERBS among them) - the path given bare, absolute, or as a substitution or a
   quoted word ending in `/git-<name>` (`"$(git --exec-path)/git-push"`), its name read as the shell joins it (quotes,
   backslashes and a `$'...'`'s `$` inside it taken off: `"$(git --exec-path)/g"it-push`). A dashed program not git's
   own (an add-on such as `git-lfs`) is read as it is today. refusal() and write_targets() both read the command so
   rewritten, so every rule judges the dashed form as the spaced one: [push] and [push-force], [hooks-off] with
   `--no-verify`, [git-verb] for `git-send-pack` and `git-http-push`, the main-tree rules for `git-reset --hard` and
   `git-commit`, [pin] for `git-worktree remove|move`. No option of git's own stands before a dashed verb.
2. `git subtree push` is read as `git push`: its remote and refspec after `--prefix`, so [push] refuses it to all but
   the operator and [push-force] reads a `+` or `:` refspec.
3. Subtree's other writes are read as what they do: `split -b|--branch <name>` moves a branch, judged as `git branch
   -f <name>` is; `split --rejoin`, `add`, `merge` and `pull` make a commit, judged as `git commit` is
   ([through-land]). Each option also stuck (`-bmain`) or as a prefix (`--bra`, `--rej`), as git 2.56.1's subtree
   takes them. `split` without either only prints a sha, and passes.
The build places each in the rule that judges its spaced form; rules.py's list changes only if a new rule function
is added to check(), and its test says so.

## What it closes, and what stays open

- Closed at the thing: a `git push` (any spelling git runs it by: an interpreter's, a piped shell's, the dashed
  `git-push`, `git subtree push`) from the main clone or one of its worktrees, without `--no-verify`, in a role's
  own environment - judged by that role.
- Closed in the guard, by its words: the dashed forms and subtree's writes above (M2-3), `--no-verify` and `hook.`
  keys on a command it reads.
- Open, named in README's Limits (README:238-239 names this bar for the guard): a push with `--no-verify` in an
  unread form; a role set in the command's own environment, in any form (an interpreter's `env=` naming the
  operator: let through on 77da6c9 by the verifier's probe, and the hook would read it as the operator's); git's
  plumbing pushes (`send-pack`, `http-push`) from a form the guard does not read, which most likely run no pre-push
  hook (inferred); a push from a fresh clone, or from outside the repository, which runs no hook of ours (the
  remote's own protection of main is the reviewer's option); a session's shell removing `.git/hooks/pre-push`
  (probe2.txt: `rm`, `cp` over it and `chmod -x` let through, for the ref hook's file too) - guard-reach item 2's
  class, its own piece; a retired remote's repository by another spelling of its URL. The audit's S3 row (a push
  from an interpreter) is recorded closed with these named, not closed whole.

## The cost

- The operator's pushes: the reflogs' forward (152 and 49) and created (2 and 2) pass; none was not-forward.
- The reviewer's own `!` pushes on the record (bang_pushes.py over both projects' Claude folders: 12 timed): where a
  `!` line carries its pane's role, 3 pass (Mishmeret's operator's two `push origin main`; a branch created by sha in
  the first project) and 9 are refused; where it carries none, all 12 are refused. Each passes in the named form:
  the 9 or 12 by the role form but the 3 forced tags, which take `--no-verify`. The 9: 4 pushes of Mishmeret's main
  by sha from the first project's operator's pane (November, before Mishmeret had an operator of its own); 3 forced
  tags in the first project (refused where the tag was on origin); 2 dry-run deletes of a missing branch from its
  architect's pane. None since 2026-12-01.
- Rule 45 counts the guard's part (--no-verify, `hook.` keys, the dashed reading, subtree's) on both projects'
  records at the build, under `each` role; every newly refused command is read.
- A pinning project gets the hook at its next pin move's reinstall (push-and-pin, step 7); the step's text names it.

## Files

- mishmeret/ref_hook.py: PUSH_HOOK's text and marker, `push_refusal`, `install` writing both, `main`'s `pre-push`.
- mishmeret/role_guard.py: [hooks-off] for `push --no-verify`; HOOK_KEYS gains `hook.`; GIT reads the dashed form;
  `subtree push` read as a push, its other writes as a commit or a branch move.
- mishmeret/config.py: `guard.push_check`.
- tests/test_ref_hook.py: a real scratch remote, the hook installed by `install`: each line rule above refused and
  passed (forward, creation, deletion, a missing-ref deletion, a moved tag, not-forward, unfetched, a retired remote
  by name and by URL, no role, another role, from a worktree, the project's check missing, refusing and passing, the
  shim missing, a foreign file refusing the install with neither written).
- tests/test_guard.py: `--no-verify` and its prefix refused for each role; `-c hook.x=...` refused; the audit's four
  dashed `git-push` forms, dashed `git-send-pack`, `git-reset --hard` and `git-commit` in the main clone refused as
  their spaced forms, and a dashed read (`git-log`) and an add-on (`git-lfs`) let through as today; `subtree push`
  refused to a builder and with `+main` to the operator, `split -b`, `split --rejoin` and `add` judged as their
  counterparts, plain `split` let through; the round's quoted dashed forms and subtree's stuck and prefixed options;
  in the pin test, `git-worktree remove` and a quoted `git-worktree move` of a pin refused as their spaced forms.
  test_ref_hook.py also moves a tag forward, which ancestry would pass, so the tag rule alone refuses it.
- notes/push-hook/mutations.json (the hook's rows) and mutations-guard.json (the guard's), each with its entry in
  .claude/skills/mutation-drill/manifest.json (Board #80 A).
- README.md (Limits, the ref hook's paragraph), docs/REFERENCE.md (the hook, `guard.push_check`),
  mishmeret/skills/mishmeret-push-and-pin/SKILL.md (step 7 installs both; the reviewer's `--no-verify`).
- tests/test_config.py: the sample config carries `guard.push_check`, so the optional-fields test takes it out.
- README.md's Limits, apart from P: one sentence for the reviewer's Board #142 A (the verifier's #1683) - an unquoted
  `$PWD` the shell expanded after a `cd` elsewhere, or with `PWD=` on the line, names that folder's config to land.py
  and passes.

## The build

- THE GUARD'S FORMS, probed (guard-measure's probe.py on the build's tree, scratch cases3.json -> probe3.txt): the
  audit's four dashed `git-push` forms, `nohup git-push`, dashed send-pack and http-push, a dashed `git-reset --hard`
  and `git-commit` in the main clone, `subtree push`, `split -b`, `--rejoin` and `add`, `--no-verify` and `--no-veri`
  anywhere on the line, `-c hook.<x>` - each refused, by the rule of its spaced form; `git-log`, `git-lfs`, a
  `git-push` in an argument, the operator's `git-push origin main` and plain `split` let through. The first probe
  let `$(git --exec-path)/git-push` through: at a line's start BOUNDARY took `$(` and read `git` alone - DASHED tries
  the line's start first.
- EACH RULE RED WITH IT TAKEN OUT (guard-measure's mutate.py): mutations-guard.json's 17 rows RED, each at its own
  case (-- tests/test_guard.py -q -x -k 'ref_is_judged_by_the_repository or pin_is_kept'; g11-g17 the round's, g13
  at the pin test; scratch mut-guard2.txt); mutations.json's 15 RED, each at its own case (-- tests/test_ref_hook.py
  -q -x -k 'push_hook or way_out'; h15 and h16 the way out a refusal names, its test running each form as named,
  from no role and from another role's pane; scratch mut-hook5.txt). The first run's h3, a retired remote refused by
  its name, was GREEN: git hands the hook a named remote's URL, so the URL check refused it first - the name check was
  taken out (THE MUTATION THAT DID NOT FAIL). Its h4 and h12 were red at a later clone, not at their own case: h12's
  mutation (`[ -f / ]`) refused every push, and the test now asserts its first cases before that clone. In the round,
  h6 is red at the forward tag move (before, by its words alone: the ancestry branch refused too, the verifier's
  NOTE 2), and h4, a tag's creation refused, at its own case: the faults are asserted before the tag is reset.
- THE BUILD'S RUN OF RULE 45 (guard-measure's decide.py and compare.py from the worktree; old: `git archive` of main
  77da6c9's mishmeret/, new: a copy of the branch's; the extracts of 2026-12-20, cmds-mishmeret.jsonl and
  cmds-girsa.jsonl): Mishmeret's 39,121 commands as mishmeret-builder, as mishmeret-operator and as each command's
  own role, and the first project's 249,639 as girsa-builder, girsa-operator and each - newly refused 0, newly let
  through 0, faults 0, in all six. Why none, searched as text in the two extracts: `--no-verify` or a prefix after
  `push`, 0 and 0; `git subtree` or `git-subtree`, 0 and 0 (the word alone 3 and 12, each read: lists of git's
  verbs, a grep pattern, a page script's observer option); a `-c hook.` or `--config-env hook.` key, 0 and 0; a
  dashed `git-push`, `git-reset`, `git-commit`, `git-send-pack`, `git-http-push`, `git-tag`, `git-branch` or
  `git-update-ref`, 0 and 4 - the 4 all `man git-push`, an argument, not a command. The round's head was not run
  whole again: its changes read only a dashed program and subtree's options, and the round's dashed() rewrites 0 of
  the 39,121 and 0 of the 249,639 (scratch dashcount.py -> dashcount.txt), and no command is a `git subtree`.
  The verifier's run on the day's newer commands (#1711, NOTE 4): 2 newly refused, one command in two folders,
  `command -v git-push` - refused [push] to a non-operator, as the spaced `command -v git push` already was on main.
  A cost: a role asking where git's program is meets [push]; `type`, `which` and `hash git-push` pass.
- The drill's rows: each `old` counted on main 77da6c9's file and the branch's (a scratch rowcheck.py): of 1,117
  rows, only these 32 new ones moved (scratch rowcheck2.txt); the two shell rows files name none of the changed files.

## Not in this piece

- #126 A part 2 (when a push needs the reviewer's word, per project): the skill's text, after this lands
  (push-word's condition 5).
- A gate check that the hook is installed; `board.py facts` naming it.
- Refusing a push to remote refs outside `refs/heads/` and `refs/tags/` (`--mirror`'s `refs/remotes/...`): its
  deletions and forces are refused by the line rules.
- [pin] reading `git worktree move`'s destination (the verifier's NOTE 3 on #1707, on main too): `git worktree move
  /tmp/x .pins/<pin>` is let through. With the round's write_targets, the move out is refused in both spellings.
