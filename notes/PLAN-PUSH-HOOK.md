# Plan: git's pre-push hook - every push of the guarded repository judged by who pushes and what it moves (P)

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
2. A remote in `guard.retired_remotes`, by its name or by that remote's URL (`git remote get-url`), is refused.
3. Each line, for the operator: a deletion of a ref the remote has is refused (one it lacks moves nothing); a
   creation passes; a tag the remote has, moved, is refused; any other ref passes only when the remote sha is an
   ancestor of the local one. A remote sha not in this clone is refused, saying so: "fetch, then push again" (A WRONG
   VALUE IS WORSE THAN A "?"). The words of each refusal follow [push-force]'s, and name the reviewer's own way out.
4. THE PROJECT'S OWN CHECK (push-word's condition 6): `guard.push_check`, an optional key, a path from the main
   clone's top to an executable. Run after 1-3 pass, with the hook's two arguments and git's lines on its input, in
   the hook's environment; it missing or exiting non-zero refuses the push with its words. The key can only add a
   refusal. config.py takes it (GUARD, OPTIONAL). No project sets it in this piece.
5. The hook's own fault refuses, as the ref hook's does.

THE REVIEWER'S OWN PUSH: a `!` line in a pane carries that pane's role, so the hook judges it as that session's. Its
way out is the reviewer's alone: `! git push --no-verify ...` - the guard never reads a `!` line, and refuses
`--no-verify` to every session. Each refusal names it.

THE GUARD (condition 1.3, #126 A part 1, every role): [hooks-off] takes `git push` with `--no-verify` or a prefix of
it (`_long`, as PUSH_LONG). And `hook.` joins HOOK_KEYS (the architect's offer in push-word: a later git that follows
its documentation would let `-c hook.pre-push.enabled=false` switch the hook off). Both in the existing rule's
function, so rules.py's list does not change. A `--no-verify` in a form the guard does not read (Python's argv, the
dashed `git-push`, a script) is at the one-account bar, as `-c core.hooksPath` from a script is for the ref hook.

## What it closes, and what stays open

- Closed at the thing: every push from the guarded repository's clones and worktrees by a role, in any spelling git
  runs (M2-3's dashed form and subtree push; the audit's S3, a push from an interpreter).
- Open, named in README's Limits: a push with `--no-verify` in an unread form; a push from a fresh clone, or from
  outside the repository, which runs no hook of ours (the remote's own protection of main is the reviewer's option);
  a session's shell removing `.git/hooks/pre-push` (probe2.txt: `rm`, `cp` over it and `chmod -x` let through, for
  the ref hook's file too) - guard-reach item 2's class, its own piece; a role's environment naming another role
  (MISHMERET_ROLE set on the line), as for the ref hook.

## The cost

- The operator's pushes: the reflogs' forward (152 and 49) and created (2 and 2) pass; none was not-forward.
- The reviewer's own `!` pushes on the record (bang_pushes.py over both projects' Claude folders: 12 timed): 3 pass
  (Mishmeret's operator's two `push origin main`; a branch created by sha in the first project). 9 would be refused,
  each passing with `--no-verify`: 4 pushes of Mishmeret's main by sha from the first project's operator's pane
  (November, before Mishmeret had an operator of its own); 3 forced tags in the first project (refused where the tag
  was on origin); 2 dry-run deletes of a missing branch from its architect's pane. None since 2026-12-01.
- Rule 45 counts the guard's part (--no-verify, `hook.` keys) on both projects' records at the build.
- A pinning project gets the hook at its next pin move's reinstall (push-and-pin, step 7); the step's text names it.

## Files

- mishmeret/ref_hook.py: PUSH_HOOK's text and marker, `push_refusal`, `install` writing both, `main`'s `pre-push`.
- mishmeret/role_guard.py: [hooks-off] for `push --no-verify`; HOOK_KEYS gains `hook.`.
- mishmeret/config.py: `guard.push_check`.
- tests/test_ref_hook.py: a real scratch remote, the hook installed by `install`: each line rule above refused and
  passed (forward, creation, deletion, a missing-ref deletion, a moved tag, not-forward, unfetched, a retired remote
  by name and by URL, no role, another role, from a worktree, the project's check missing, refusing and passing, the
  shim missing, a foreign file refusing the install with neither written).
- tests/test_guard.py: `--no-verify` and its prefix refused for each role; `-c hook.x=...` refused.
- notes/push-hook/mutations.json, and its entry in .claude/skills/mutation-drill/manifest.json (Board #80 A).
- README.md (Limits, the ref hook's paragraph), docs/REFERENCE.md (the hook, `guard.push_check`),
  mishmeret/skills/mishmeret-push-and-pin/SKILL.md (step 7 installs both; the reviewer's `--no-verify`).

## Not in this piece

- #126 A part 2 (when a push needs the reviewer's word, per project): the skill's text, after this lands
  (push-word's condition 5).
- A gate check that the hook is installed; `board.py facts` naming it.
- Refusing a push to remote refs outside `refs/heads/` and `refs/tags/` (`--mirror`'s `refs/remotes/...`): its
  deletions and forces are refused by the line rules.
