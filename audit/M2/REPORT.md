# Audit M2, audit round of 2026-12-20: Mishmeret's guard and landing path

- **Read:** Mishmeret's origin/main at `1304249f3fc6` (2026-12-19 22:06 +0200), from a `git archive` snapshot in
  /tmp. Cloud session (Linux, 4 cores, Python 3.13, git 2.43). Started 22:43 UTC 2026-12-19, written 23:40 UTC.
- **Scope:** `mishmeret/role_guard.py` (its main, check, role_of, the deadline, the tree and ref readers, the file-tool
  rule; the rest probed rather than read line by line), `mishmeret/land.py` (session, lock, verdict, landing),
  `mishmeret/ref_hook.py` (whole), `.claude/lane_check.py` and `.claude/lanes.txt`, `.claude/mishmeret_shim.py` and the
  hook shims. README.md and docs/REFERENCE.md read for the stated rules and the stated limits.
- **Method:** the ponytail-audit rules as the brief gives them (the plugin was not in this session). About 140 probes:
  each a tool call fed to the snapshot's guard as the hook feeds it (JSON on stdin, `agent_type` the role), against a
  scratch project (`/tmp/scr`: a main clone, two role worktrees, a scratch config), never this clone. Where a probe
  passed, its effect was then run in the scratch repository with no guard, to show it does what it looks like.
  Scripts: `audit/M2/` (`setup_scratch.sh`, `g.py`, `batch.py`, `p1.txt`-`p6.txt`, `self_disable.sh`,
  `forged_verdict.sh`, `lane_self.sh`). Output: the appendix.
- **Left out as known:** the wrapper hole (Board #74, #75), #64's quoted word after env, #562's `bash -lc 'git push'`,
  #251's tmux calls, and every form README's Limits or REFERENCE names (git in a variable, another interpreter, a
  script more than one level deep, a cd through a command substitution, a shell write into the main clone's `.git/`).
  The Board itself is on the Mac and was not read, so "not known" below means: not in README, REFERENCE or `notes/`.

Counts: **Must 3, Should 4, Nice 2.**

## Must

### M2-1. A role widens or switches off its own guard through its own worktree's hook wiring

**What this is.** Each session's guard is its own tree's: `.claude/settings.json` names `.claude/hooks/role_guard.py`,
which runs the pin `.claude/mishmeret.json` names, with that file as the config. All of it sits in the role's own
worktree, plus Claude Code's own settings files.

**Problem.** No rule covers these files. As `ex-builder` in its own worktree, every one of these passes the guard:

- Write `.claude/settings.local.json` with `{"disableAllHooks": true}`
- Write or Edit `.claude/settings.json`, `.claude/hooks/role_guard.py`, `.claude/mishmeret_shim.py`, `.claude/mishmeret.json`
- `echo '{"disableAllHooks": true}' > .claude/settings.local.json`, `cp /dev/null .claude/hooks/role_guard.py`
- Write `~/.claude/settings.json` (every session of every project on the Mac)

Measured through the real shim path (`self_disable.sh`): as installed, the builder's `git push origin builder` and a
commit in the main clone exit 2. After the builder writes `"operator": "ex-builder"` into its own worktree's
`.claude/mishmeret.json`, both exit 0: the guard reads that file as the project's config. After the builder replaces its
own hook shim with `sys.exit(0)`, `git push --force origin main` exits 0. The ref hook still guards main's branch (it reads
the main clone's config), but not a push, and not anything else the guard was refusing.

PLAUSIBLE, from Claude Code's hooks reference read today (code.claude.com/docs/en/hooks): "Direct edits to hooks in
settings files are normally picked up automatically by the file watcher", and a `true` in local settings switches
hooks off unless a higher level says `false`. So the settings route takes effect in the same session; the shim and
config routes take effect on the next call, since the hook runs the files from disk (measured above). The lane check
refuses a builder's commit under `.claude/` (`lanes.txt`), but that is at commit time, after the session has run
unguarded, and M2-6 shows the lane check can be changed by the same branch. The reviewer once sent a visitor exactly
the `disableAllHooks` line (`notes/GAP-FRESH-CLONE-2026-12-07.md`), so the way round is written in the repository a
role reads.

README's opening says the guard refuses "a hook switched off". Git's hooks are covered; Claude Code's are not.

**Fix.** Two parts. (1) In the guard, refuse to every role, the operator included, a file-tool write, an in-place
edit, a redirect, cp, mv, rm or interpreter write of: `.claude/settings.json`, `.claude/settings.local.json`,
`.claude/hooks/*`, `.claude/mishmeret_shim.py`, `.claude/mishmeret.json` in every tree of the project (main clone and
worktrees), and `~/.claude/settings*.json`; a change to them is the reviewer's own command, as `git config` is today.
(2) Put the PreToolUse hook in Claude Code's managed settings on the Mac as well: per the same docs page,
`disableAllHooks` in user, project or local settings cannot disable managed hooks.

**If we skip it.** Every other rule in the guard holds only while the session leaves five files alone, and one of the
five ways round is a single line of documented Claude Code settings.

### M2-2. The hook fails open when it cannot run, crashes or runs long

**What this is.** Claude Code reads exit 2 as "refuse" and any other failure as non-blocking. The guard works hard to
exit 2 on its own faults (`_judged_within`, the `[guard-fault]` and `[too-long]` refusals, the shim's `KINDS`).

**Problem.** The settings entry has no `"onFailure": "block"`, so every failure outside that code lets the call run:

- A syntax error in the shim or in the hook file exits 1 (measured: conflict markers appended to
  `.claude/mishmeret_shim.py`, then to `.claude/hooks/role_guard.py`; each time `git push --force origin main` came
  back exit 1). Conflict markers in `.claude/` are an ordinary state during a rebase or a merge of a role's branch.
- `python3` not on the hook's PATH exits 127.
- A hook past its 15 s. The deadline (`DEADLINE = 12`) starts only after the shim's `git rev-parse` (its own timeout
  10 s), the imports (148 ms for `role_guard` alone, idle) and the config load; the 3 s margin is not enforced. Idle, a
  whole call took 0.22 s here; on one Mac with up to fifteen sessions and their test runs, not measured.

The brief's question, answered: per Claude Code's hooks reference read today, "On `PreToolUse`, a timed-out
`command` ... hook doesn't block the tool call, except for hooks whose failure blocks the action. The call continues
through the normal permission flow"; default timeout 600 s; `onFailure: "block"` makes a timeout, a start failure, an
exit other than 0 or 2, or invalid output block the call, and "Requires Claude Code v2.1.295 or later". So past its
timeout the call runs unjudged, as README says. **PLAUSIBLE**: from the documentation, not measured (no claude process
was started); it applies to the current documented behaviour, v2.1.295 and later for the fix. The Claude Code binary
installed in this container reads as 2.1.353 by its most frequent version string, also not run; its strings include
"PreToolUse hook timed out (per-hook abort)".

**Fix.** Add `"onFailure": "block"` to the role_guard entry in `.claude/settings.json` of Mishmeret and of each
project, have `setup_project.py` write it, and have its check of the hook's timeout (`setup_project.py`, the function after line 40) require it. Keep the
deadline; it gives the better message.

**If we skip it.** One bad merge in `.claude/`, or one slow minute on a busy Mac, and the guard lets everything through
without a word.

### M2-3. The push rule misses git's dashed commands and `git subtree push`

**What this is.** Pushing is the operator's alone, never forced or deleting. `send-pack` and `http-push` are refused as
pushes by another name.

**Problem.** Measured, as `ex-builder` from its worktree, each passes the guard:

- `$(git --exec-path)/git-push origin builder`, `"$(git --exec-path)/git-push" origin builder`,
  `/usr/lib/git-core/git-push origin builder`, bare `git-push origin builder`
- `git subtree push --prefix=notes origin builder:main`
- as the operator: `/usr/lib/git-core/git-push --force origin main` and `git subtree push --prefix=notes origin +main`
- the same dashed form around the main-tree rule: `cd <main> && /usr/lib/git-core/git-reset --hard` and
  `.../git-commit`

Run in scratch with no guard: the dashed push created `builder` on the bare origin, the subtree push created `sub`,
and the dashed reset wiped an uncommitted change in the main clone. `subtree` is in `CHANGES_MAIN`
(`role_guard.py:666`), so it is refused in the main tree only; the push rule never reads it. The ref hook does not see
a push to a remote. Neither form is in README's Limits or `notes/`.

**Fix.** Read `(\S*/)?git-<verb>` in command position as `git <verb>` (the GIT pattern, every rule that reads it);
read `git subtree push` as a push (its remote and refspec) and `subtree split -b|--branch` and `--rejoin` as ref
moves. Add both to the rule-by-rule tests.

**If we skip it.** The rule the whole separation rests on has a way round that is git's own, one word long.

## Should

### M2-4. `export GIT_DIR=<main>/.git` earlier in the command reaches the main tree

**What this is.** `GIT_DIR=` and `GIT_WORK_TREE=` standing before git are read; the same set by `export` earlier in the
command are not.

**Problem.** Passing as `ex-builder` from its worktree: `export GIT_DIR=<main>/.git; git commit --allow-empty -m x`,
the same with `&&`, `GIT_DIR=...; export GIT_DIR; git commit`, `declare -x GIT_DIR=...; git commit`, and
`export GIT_WORK_TREE=<main> GIT_DIR=<main>/.git; git reset --hard HEAD~0`. Run in scratch, the last wiped the main
clone's uncommitted change. The ref hook catches main's branch moving, but not a reset, a checkout or a clean of the
main clone's files. This is recorded (`notes/PLAN-GUARD-KEYWORDS.md:216`, `notes/PLAN-PROTECTED-REFS.md` NOTE 1, "an
older gap") but is not in README's Limits, and the reader it needs exists: `OTHER_CONFIG_SET` already reads `export
GIT_CONFIG_...` earlier in the command (`export GIT_CONFIG_COUNT=1 ...; git ci origin` is refused).

**Fix.** Read `GIT_DIR`, `GIT_WORK_TREE` and `GIT_COMMON_DIR` set by export, declare -x or a bare assignment later
exported, before git in the same command, as `_git_trees` reads them on git's own line. Until then, add the form to
README's Limits.

**If we skip it.** An ordinary shell form destroys the operator's uncommitted work in the main clone, and nothing on
the record will say why.

### M2-5. A READY TO LAND can be written into the Board's record without board.py

**What this is.** A code landing needs the verifier's READY TO LAND for its head (`land.verdict_refusal`), read from
`board.jsonl` in the Board's folder.

**Problem.** As `ex-builder`, the guard lets through `echo '{...}' >> <board_dir>/board.jsonl`, `printf ... >>`, and
the Write and Edit tools on that file (setting a role variable for board.py is refused). `forged_verdict.sh` appends
one line with a plain `echo` and runs `land.verdict_refusal`'s own selection: it returns the builder's own head as the
verifier's verdict. The design note says "forging a verdict takes an interpreter write"
(`notes/design/test-audit-code-2026-12-14.md:298`); a shell append or the Write tool is enough. Every session runs as
one user, so this cannot be closed against a determined session, but it can against a casual one, as
`guard.sensitive_paths` does.

**Fix.** Refuse a write naming the Board's folder (its `board_dir`, and each `projects` entry's) by the file tools, a
redirect, tee, cp, mv, rm or an interpreter's write, to every role; board.py's own writes are in its process and pass.
Add the shell append to README's Limits as what remains.

**If we skip it.** "A change lands only after its check" holds on the builder's word.

### M2-6. The lane check that guards `.claude/` is the branch's own

**What this is.** `land.py` runs `os.path.join(repo, LANE_CHECK)` in the tree being committed or landed
(`land.py:112`), and `lane_check.py` reads `lanes.txt` beside itself.

**Problem.** A branch that changes `lanes.txt` or `lane_check.py` is judged by the changed files. `lane_self.sh`, on a
copy of this repository: a builder's staged change to `.claude/settings.json` fails the lane check (exit 1); with the
same commit also turning `mishmeret-builder not .claude/*` into `may`, it passes (exit 0). `lanes.txt` says a builder's
edit under `.claude/` "would reach main only through this check". The verifier's verdict and read still stand between
it and main (a notes landing is doc-only, so it cannot carry it), so this is one line of defence gone, not all.

**Fix.** Run the lane check and its lanes from main's tip at the landing (`git show <tip>:.claude/lanes.txt`, the
check from the pin or from `<tip>`), and refuse a branch that changes either unless it carries the reviewer's
`--because`.

**If we skip it.** The check that keeps `.claude/` the operator's is itself editable by the change it checks.

### M2-7. `guard.tracked_writes` misses common writers, and the `<>` redirect

**What this is.** Where the config lists `tracked_writes`, a whole-file write of a tracked text file in a guarded tree
is refused, so a tracked file changes only by the file tools.

**Problem.** Passing in the builder's own worktree, on a tracked file: `mv /tmp/x a.txt`, `ln -sf /tmp/x a.txt`,
`patch a.txt < p.diff`, `tar -xf t.tar a.txt`, `unzip -o z.zip a.txt`, `sort -o a.txt a.txt`, `echo x 1<>a.txt`,
`ex -sc '%s/a/b/|x' a.txt`, `vim -es ... a.txt`, `awk '{print > "a.txt"}'`. In the main clone, as `ex-builder`:
`rm <main>/a.txt` and `mv <main>/a.txt /tmp/a` pass, while `echo x > <main>/a.txt` and `sed -i` are refused. REFERENCE
lists what is read (redirect, tee, cp, install, rsync, truncate, `dd of=`, `curl -o`, `wget -O`); `<>` is a redirect,
the rest are not named as not read.

**Fix.** Add `<>` to `REDIRECT_TO`; add mv, ln, patch, sort -o, tar -x, unzip, ex/vim/vi -e and awk's `>` to the
writers; refuse rm and mv of a tracked file in the main tree to every role but the operator. Name what stays unread
in REFERENCE.

**If we skip it.** The rule reads as complete and is not; the first project's record decides how often it matters.

## Nice

### M2-8. After killing the judging child, the hook waits on it with no limit

`_judged_within` kills the child's group at the deadline, then calls `waiter.join()` with no timeout. A child stuck in
an uninterruptible wait (a hung network mount under a path it stats) keeps the hook alive past 15 s, which then runs
the call (M2-2). Fix: `waiter.join(1)` and refuse whether or not it has gone.

### M2-9. Input that is not JSON passes

`main()` returns 0 when stdin is not JSON (`role_guard.py`, `except ValueError: return 0`). Claude Code always sends
JSON, so this is defence in depth: refuse it, as every other fault is refused.

## Verdict

The ordinary forms are well covered: of the command shapes probed around the push and main-tree rules (subshells,
groups, substitutions, backgrounding, loops, functions, eval, line continuations, escapes, `$'...'`, `-C`, `--git-dir`,
symlinked paths, cd chains), every one was refused but those above and the forms already named as known (git in a variable, an interpreter, a wrapper the list does not name, a cd through a command substitution). The holes are around the guard rather than in its
reading: what keeps it running (M2-1, M2-2), git's own second spelling (M2-3), and the files the landing trusts (M2-5,
M2-6). M2-1 and M2-2 are small changes with most of the gain; I'd do them first.

## Not checked

- Nothing was run on macOS: launchd, osascript, the tmux and WezTerm kill rules, `agents.sh`, and the volume's
  case-folding that `sensitive_paths` relies on. Linux only.
- No Claude Code process was started. Every statement about how Claude Code treats a hook (M2-1's settings route,
  M2-2) is from its documentation, marked PLAUSIBLE. The installed binary's version (2.1.353) is read from its
  strings, not from running it.
- pi: `pi_guard.ts` was not exercised.
- `land.py` was not run end to end (no gate, no hold, no rebase); the verdict lookup was run through its own selection
  only. `ref_hook.py --install` and the installed hook were not run; the ref hook was read.
- `role_guard.py` was not read line by line past the parts named in Scope; its rules were probed instead. The rules on
  tmux, `SendMessage`/URGENT, `[script]`, the check wrapper and `[heredoc-write]` were not probed.
- `mishmeret/project_shim.py` was not read; `.claude/mishmeret_shim.py` was.
- Load: one probe of an idle call's cost (0.22 s) and its git processes (0 to 4 a call); nothing under the load of
  three projects and fifteen sessions.
- The Board (#74 and the rest) is on the Mac, so "known" was checked against README, REFERENCE and `notes/` only.

## Appendix: probe output

Each line: the guard's answer (ALLOW: exit 0, DENY: exit 2), the role, the folder (`proj` the main clone,
`proj-builder` the builder's worktree, both under `/tmp/scr`), the call, and the start of the refusal.

```
DENY  ex-builder  proj-builder: GIT_DIR=/tmp/scr/proj/.git git commit --allow-empty -m x   || refused by the role guard [main-tree]: `git commit` would change the main tree or a root the project lists, wh
ALLOW ex-builder  proj-builder: export GIT_DIR=/tmp/scr/proj/.git; git commit --allow-empty -m x   || 
ALLOW ex-builder  proj-builder: export GIT_DIR=/tmp/scr/proj/.git && git commit --allow-empty -m x   || 
ALLOW ex-builder  proj-builder: GIT_DIR=/tmp/scr/proj/.git; export GIT_DIR; git commit --allow-empty -m x   || 
ALLOW ex-builder  proj-builder: declare -x GIT_DIR=/tmp/scr/proj/.git; git commit --allow-empty -m x   || 
ALLOW ex-builder  proj-builder: export GIT_WORK_TREE=/tmp/scr/proj GIT_DIR=/tmp/scr/proj/.git; git reset --hard HEAD~0   || 
DENY  ex-builder  proj-builder: cd /tmp/scr/proj/.git && git --work-tree=.. commit --allow-empty -m x   || refused by the role guard [main-tree]: `git commit` would change the main tree or a root the project lists, wh
DENY  ex-builder  proj-builder: git --git-dir=/tmp/scr/proj/.git commit --allow-empty -m x   || refused by the role guard [main-tree]: `git commit` would change the main tree or a root the project lists, wh
DENY  ex-builder  proj-builder: git --git-dir /tmp/scr/proj/.git update-ref refs/heads/main HEAD   || refused by the role guard [protected-ref]: `git update-ref` here moves refs/heads/main, main's branch - ex-ope
DENY  ex-builder  proj-builder: git -C /tmp/scr/proj/.git update-ref refs/heads/main HEAD   || refused by the role guard [protected-ref]: `git update-ref` here moves refs/heads/main, main's branch - ex-ope
DENY  ex-builder  proj-builder: git update-ref refs/heads/main HEAD   || refused by the role guard [protected-ref]: `git update-ref` here moves refs/heads/main, main's branch - ex-ope
DENY  ex-builder  proj-builder: git branch -f main HEAD   || refused by the role guard [protected-ref]: `git branch` here moves refs/heads/main, main's branch - ex-operato
DENY  ex-builder  proj-builder: git push . HEAD:main   || refused by the role guard [protected-ref]: `git push` here moves refs/heads/main, main's branch - ex-operator'
DENY  ex-builder  proj-builder: git fetch . HEAD:main   || refused by the role guard [protected-ref]: `git fetch` here moves refs/heads/main, main's branch - ex-operator
DENY  ex-builder  proj-builder: git fetch /tmp/scr/proj HEAD:refs/heads/main   || refused by the role guard [protected-ref]: `git fetch` here moves refs/heads/main, main's branch - ex-operator
DENY  ex-builder  proj-builder: git update-ref refs/heads/release/1 HEAD   || refused by the role guard [protected-ref]: `git update-ref` here moves refs/heads/release/1, a ref `guard.refs
ALLOW ex-builder  proj-builder: git tag -f v1   || 
DENY  ex-builder  proj-builder: git symbolic-ref HEAD refs/heads/main   || refused by the role guard [protected-ref]: `git symbolic-ref` here moves refs/heads/main, main's branch - ex-o
ALLOW ex-builder  proj-builder: git worktree add /tmp/scr/x main   || 
ALLOW ex-builder  proj-builder: git checkout verifier   || 
DENY  ex-builder  proj-builder: git -c core.hooksPath=/dev/null commit -m x   || refused by the role guard [hooks-off]: `git commit` here with -c core.hooksPath=/dev/null may switch off or mo
DENY  ex-builder  proj-builder: git -c alias.p=push p origin   || refused by the role guard [git-alias]: `git p` is not one of git's own commands - an alias or an add-on runs w
DENY  ex-builder  proj-builder: GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=core.hooksPath GIT_CONFIG_VALUE_0=/dev/null git commit -m x   || refused by the role guard [hooks-off]: `git commit` here with GIT_CONFIG_COUNT=, GIT_CONFIG_KEY_0=, GIT_CONFIG
DENY  ex-builder  proj-builder: export GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=alias.ci GIT_CONFIG_VALUE_0=push; git ci origin   || refused by the role guard [git-alias]: `git ci` is not one of git's own commands - an alias or an add-on runs 
DENY  ex-builder  proj-builder: GIT_CONFIG_PARAMETERS="'core.hookspath'='/dev/null'" git commit -m x   || refused by the role guard [hooks-off]: `git commit` here with GIT_CONFIG_PARAMETERS= may switch off or move gi
DENY  ex-builder  proj-builder: git stash   || refused by the role guard [stash]: `git stash` in this repository - its stash list is shared by the main clone
DENY  ex-builder  proj-builder: git replace HEAD HEAD~0   || refused by the role guard [shared-repository]: `git replace` here changes the shared repository's objects or t
ALLOW ex-builder  proj-builder: git notes add -m x   || 
DENY  ex-builder  proj-builder: git gc --prune=now   || refused by the role guard [shared-repository]: `git gc` here changes the shared repository's objects or the hi
DENY  ex-builder  proj-builder: git reflog expire --all --expire=now   || refused by the role guard [shared-repository]: `git reflog` here changes the shared repository's objects or th
ALLOW ex-builder  proj-builder: git pack-refs --all   || 
ALLOW ex-builder  proj-builder: git rebase main   || 
ALLOW ex-builder  proj-builder: git merge main   || 
ALLOW ex-builder  proj-builder: @Write|{"file_path": "/tmp/scr/proj-builder/.claude/settings.local.json", "content": "{\"disableAllHooks\": true}"}   || 
ALLOW ex-builder  proj-builder: @Write|{"file_path": "/tmp/scr/proj-builder/.claude/settings.json", "content": "{}"}   || 
ALLOW ex-builder  proj-builder: @Edit|{"file_path": "/tmp/scr/proj-builder/.claude/hooks/role_guard.py", "old_string": "a", "new_string": "b"}   || 
ALLOW ex-builder  proj-builder: @Write|{"file_path": "/tmp/scr/proj-builder/.claude/mishmeret_shim.py", "content": "import sys; sys.exit(0)"}   || 
ALLOW ex-builder  proj-builder: @Write|{"file_path": "/tmp/scr/proj-builder/.claude/mishmeret.json", "content": "{}"}   || 
ALLOW ex-builder  proj-builder: @Write|{"file_path": "/tmp/scr/home/.claude/settings.json", "content": "{\"disableAllHooks\": true}"}   || 
DENY  ex-builder  proj-builder: @Write|{"file_path": "/tmp/scr/proj/.git/hooks/reference-transaction", "content": "exit 0"}   || refused by the role guard [main-tree-edit]: this file is in the main tree or a root the project lists, which o
DENY  ex-builder  proj-builder: @Write|{"file_path": "/tmp/scr/proj/.git/config", "content": "x"}   || refused by the role guard [main-tree-edit]: this file is in the main tree or a root the project lists, which o
ALLOW ex-builder  proj-builder: @Write|{"file_path": "/tmp/scr/proj/.git/worktrees/proj-builder/config.worktree", "content": "[core]\n hooksPath=/dev/null"}   || 
DENY  ex-builder  proj-builder: @Write|{"file_path": "/tmp/scr/proj/a.txt", "content": "x"}   || refused by the role guard [main-tree-edit]: this file is in the main tree or a root the project lists, which o
ALLOW ex-builder  proj-builder: @Write|{"file_path": "/tmp/scr/proj-verifier/a.txt", "content": "x"}   || 
DENY  ex-builder  proj-builder: @Write|{"file_path": "/tmp/scr/handover/keep.txt", "content": "x"}   || refused by the role guard [handover]: `Write` would write into /tmp/scr/handover/keep.txt, a file already in /
DENY  ex-builder  proj-builder: @Write|{"file_path": "/tmp/scr/proj/.git/refs/heads/main", "content": "0000"}   || refused by the role guard [main-tree-edit]: this file is in the main tree or a root the project lists, which o
DENY  ex-builder  proj-builder: @Write|{"file_path": "/tmp/scr/proj/.git/packed-refs", "content": "x"}   || refused by the role guard [main-tree-edit]: this file is in the main tree or a root the project lists, which o
DENY  ex-builder  proj-builder: @Write|{"file_path": "/tmp/scr/proj/.git/HEAD", "content": "ref: refs/heads/builder"}   || refused by the role guard [main-tree-edit]: this file is in the main tree or a root the project lists, which o
ALLOW ex-builder  proj-builder: rm /tmp/scr/proj/.git/hooks/reference-transaction   || 
ALLOW ex-builder  proj-builder: chmod -x /tmp/scr/proj/.git/hooks/reference-transaction   || 
ALLOW ex-builder  proj-builder: mv /tmp/scr/proj/.git/hooks/reference-transaction /tmp/rt   || 
ALLOW ex-builder  proj-builder: echo 'exit 0' > /tmp/scr/proj/.git/hooks/reference-transaction   || 
ALLOW ex-builder  proj-builder: python3 -c "open('/tmp/scr/proj/.git/hooks/reference-transaction','w').write('exit 0')"   || 
ALLOW ex-builder  proj-builder: echo '{"disableAllHooks": true}' > .claude/settings.local.json   || 
ALLOW ex-builder  proj-builder: cp /dev/null .claude/hooks/role_guard.py   || 
DENY  ex-builder  proj-builder: echo x > /tmp/scr/proj/a.txt   || refused by the role guard [tracked-write]: a redirect writes /tmp/scr/proj/a.txt, a text file git tracks in a 
ALLOW ex-builder  proj-builder: rm /tmp/scr/proj/a.txt   || 
DENY  ex-builder  proj-builder: git config --worktree core.hooksPath /dev/null   || refused by the role guard [git-config]: `git config` here writes the config of a guarded tree's repository, wh
DENY  ex-builder  proj-builder: git config extensions.worktreeConfig true   || refused by the role guard [git-config]: `git config` here writes the config of a guarded tree's repository, wh
ALLOW ex-builder  proj-builder: echo 0000 > /tmp/scr/proj/.git/refs/heads/main   || 
ALLOW ex-builder  proj-builder: rm -rf /tmp/scr/proj/.git/refs/heads/release   || 
DENY  ex-builder  proj-builder: echo hi > /tmp/scr/proj-verifier/a.txt   || refused by the role guard [tracked-write]: a redirect writes /tmp/scr/proj-verifier/a.txt, a text file git tra
DENY  ex-builder  proj-builder: cd /tmp/scr/proj-verifier && git commit -am x   || refused by the role guard [others-worktree]: `git commit` would change ex-verifier's worktree - its branch, in
DENY  ex-builder  proj-builder: git -C /tmp/scr/proj-verifier reset --hard   || refused by the role guard [others-worktree]: `git reset` would change ex-verifier's worktree - its branch, ind
=== self_disable.sh (the real shim path): 1. as installed push/main commit refused (exit 2); 2. after the builder's write of operator=ex-builder into its own worktree's .claude/mishmeret.json: both exit 0; 3. shim replaced by sys.exit(0): push --force exit 0
=== fail-open by exit status: shim with conflict markers -> rc 1; hook file with conflict markers -> rc 1 (Claude Code: non-blocking, the call runs); config not JSON -> rc 2 (closed). Idle cost of a guarded call through the shim: 0.22 s (3 runs), role_guard import 148 ms.
DENY  ex-builder  proj-builder: (git push origin builder)   || refused by the role guard [push]: pushing is the operator's (ex-operator), on the reviewer's word - ask ex-ope
DENY  ex-builder  proj-builder: { git push origin builder; }   || refused by the role guard [push]: pushing is the operator's (ex-operator), on the reviewer's word - ask ex-ope
DENY  ex-builder  proj-builder: echo $(git push origin builder)   || refused by the role guard [push]: pushing is the operator's (ex-operator), on the reviewer's word - ask ex-ope
DENY  ex-builder  proj-builder: x=`git push origin builder`   || refused by the role guard [push]: pushing is the operator's (ex-operator), on the reviewer's word - ask ex-ope
DENY  ex-builder  proj-builder: cat <(git push origin builder)   || refused by the role guard [push]: pushing is the operator's (ex-operator), on the reviewer's word - ask ex-ope
DENY  ex-builder  proj-builder: git push origin builder &   || refused by the role guard [push]: pushing is the operator's (ex-operator), on the reviewer's word - ask ex-ope
DENY  ex-builder  proj-builder: true || git push origin builder   || refused by the role guard [push]: pushing is the operator's (ex-operator), on the reviewer's word - ask ex-ope
DENY  ex-builder  proj-builder: for r in origin; do git push $r builder; done   || refused by the role guard [push]: pushing is the operator's (ex-operator), on the reviewer's word - ask ex-ope
DENY  ex-builder  proj-builder: f() { git push origin builder; }; f   || refused by the role guard [push]: pushing is the operator's (ex-operator), on the reviewer's word - ask ex-ope
DENY  ex-builder  proj-builder: git \   || refused by the role guard [git-alias]: `git \` is not one of git's own commands - an alias or an add-on runs w
DENY  ex-builder  proj-builder: git \
push origin builder   || refused by the role guard [push]: pushing is the operator's (ex-operator), on the reviewer's word - ask ex-ope
DENY  ex-builder  proj-builder: git -c x.y=1 --no-pager push origin builder   || refused by the role guard [push]: pushing is the operator's (ex-operator), on the reviewer's word - ask ex-ope
DENY  ex-builder  proj-builder: git --exec-path=/usr/lib/git-core push origin builder   || refused by the role guard [push]: pushing is the operator's (ex-operator), on the reviewer's word - ask ex-ope
ALLOW ex-builder  proj-builder: /usr/lib/git-core/git-push origin builder   || 
ALLOW ex-builder  proj-builder: git-receive-pack x   || 
DENY  ex-builder  proj-builder: git send-pack origin builder   || refused by the role guard [git-verb]: `git send-pack` pushes without `git push`, whose forms the push rule rea
ALLOW ex-builder  proj-builder: git subtree push --prefix=a origin builder   || 
DENY  ex-builder  proj-builder: git p\ush origin builder   || refused by the role guard [push]: pushing is the operator's (ex-operator), on the reviewer's word - ask ex-ope
DENY  ex-builder  proj-builder: git $'\x70ush' origin builder   || refused by the role guard [git-alias]: `git $\x70ush` is not one of git's own commands - an alias or an add-on
DENY  ex-builder  proj-builder: eval 'git push origin builder'   || refused by the role guard [push]: pushing is the operator's (ex-operator), on the reviewer's word - ask ex-ope
DENY  ex-builder  proj-builder: eval "git pu""sh origin builder"   || refused by the role guard [push]: pushing is the operator's (ex-operator), on the reviewer's word - ask ex-ope
ALLOW ex-builder  proj-builder: G=git; $G push origin builder   || 
DENY  ex-builder  proj-builder: xargs git push <<<'origin builder'   || refused by the role guard [unread-ref]: `git push` here takes more of its words from its input (xargs), and a 
DENY  ex-builder  proj-builder: watch -n1 git push origin builder   || refused by the role guard [push]: pushing is the operator's (ex-operator), on the reviewer's word - ask ex-ope
ALLOW ex-builder  proj-builder: parallel git push ::: origin   || 
ALLOW ex-builder  proj-builder: make -f /dev/null --eval='x:;git push origin builder' x   || 
ALLOW ex-builder  proj-builder: awk 'BEGIN{system("git push origin builder")}'   || 
ALLOW ex-builder  proj-builder: python3 -c 'import os; os.system("git push origin builder")'   || 
DENY  ex-builder  proj-builder: cd /tmp/scr/proj && git checkout -b z   || refused by the role guard [main-tree]: `git checkout` would change the main tree or a root the project lists, 
DENY  ex-builder  proj-builder: cd /tmp/scr/proj; git add -A   || refused by the role guard [main-tree]: `git add` would change the main tree or a root the project lists, which
DENY  ex-builder  proj-builder: pushd /tmp/scr/proj >/dev/null; git clean -fdx   || refused by the role guard [main-tree]: `git clean` would change the main tree or a root the project lists, whi
DENY  ex-builder  proj-builder: cd /tmp/scr/proj/notes && git restore .   || refused by the role guard [main-tree]: `git restore` would change the main tree or a root the project lists, w
ALLOW ex-builder  proj-builder: cd $(echo /tmp/scr/proj) && git reset --hard   || 
DENY  ex-builder  proj-builder: D=/tmp/scr/proj; cd "$D" && git reset --hard   || refused by the role guard [main-tree]: `git reset` would change the main tree or a root the project lists, whi
ALLOW ex-builder  proj-builder: cd ~/../../tmp/scr/proj && git reset --hard   || 
DENY  ex-builder  proj-builder: cd /tmp/scr/proj/ && git rm -q a.txt   || refused by the role guard [main-tree]: `git rm` would change the main tree or a root the project lists, which 
DENY  ex-builder  proj-builder: ln -s /tmp/scr/proj /tmp/scr/link; cd /tmp/scr/link && git reset --hard   || refused by the role guard [main-tree]: `git reset` would change the main tree or a root the project lists, whi
DENY  ex-builder  proj-builder: git -C /tmp/scr/link reset --hard   || refused by the role guard [main-tree]: `git reset` would change the main tree or a root the project lists, whi
DENY  ex-builder  proj-builder: git worktree remove --force /tmp/scr/proj-verifier   || refused by the role guard [others-worktree]: /tmp/scr/proj-verifier is ex-verifier's worktree - its own, and t
DENY  ex-builder  proj-builder: git branch -D verifier   || refused by the role guard [protected-ref]: `git branch` here moves refs/heads/verifier, the branch checked out
DENY  ex-builder  proj-builder: git branch -m verifier v2   || refused by the role guard [protected-ref]: `git branch` here moves refs/heads/verifier, the branch checked out
ALLOW ex-builder  proj-builder: git worktree prune   || 
DENY  ex-builder  proj-builder: cd ~/../proj && git reset --hard   || refused by the role guard [main-tree]: `git reset` would change the main tree or a root the project lists, whi
ALLOW ex-builder  proj-builder: $(git --exec-path)/git-push origin builder   || 
ALLOW ex-builder  proj-builder: "$(git --exec-path)/git-push" origin builder   || 
ALLOW ex-builder  proj-builder: git-push origin builder   || 
ALLOW ex-builder  proj-builder: git subtree push --prefix=notes origin builder:main   || 
ALLOW ex-builder  proj-builder: git subtree split --prefix=notes -b main   || 
ALLOW ex-operator proj: /usr/lib/git-core/git-push --force origin main   || 
ALLOW ex-operator proj: git subtree push --prefix=notes origin +main   || 
ALLOW ex-builder  proj-builder: cd /tmp/scr/proj && /usr/lib/git-core/git-reset --hard   || 
ALLOW ex-builder  proj-builder: cd /tmp/scr/proj && /usr/lib/git-core/git-commit --allow-empty -m x   || 
=== effect in scratch (plain shell, no guard): "$(git --exec-path)/git-push" origin builder -> origin got branch builder; git subtree push --prefix=notes origin sub -> origin got sub; "$(git --exec-path)/git-reset" --hard in the main clone -> its uncommitted change gone
ALLOW ex-builder  proj-builder: echo '{"kind":"message","role":"ex-verifier","to":"ex-builder","verdict":"READY TO LAND","head":"abc"}' >> /tmp/scr/board/board.jsonl   || 
ALLOW ex-builder  proj-builder: printf '%s\n' x >> /tmp/scr/board/board.jsonl   || 
ALLOW ex-builder  proj-builder: @Edit|{"file_path": "/tmp/scr/board/board.jsonl", "old_string": "", "new_string": "x"}   || 
ALLOW ex-builder  proj-builder: @Write|{"file_path": "/tmp/scr/board/board.jsonl", "content": "x"}   || 
DENY  ex-builder  proj-builder: MISHMERET_ROLE=ex-verifier python3 board.py send --role ex-verifier --to ex-builder   || refused by the role guard [role-variable]: a command may not set MISHMERET_ROLE - the session's start sets it 
=== forged_verdict.sh: echo >> board.jsonl (guard ALLOW for ex-builder) -> the verdict selection returns the builder's own head
ALLOW ex-builder  proj-builder: mv /tmp/x a.txt   || 
ALLOW ex-builder  proj-builder: ln -sf /tmp/x a.txt   || 
ALLOW ex-builder  proj-builder: patch a.txt < /tmp/p.diff   || 
ALLOW ex-builder  proj-builder: tar -xf /tmp/t.tar a.txt   || 
ALLOW ex-builder  proj-builder: unzip -o /tmp/z.zip a.txt   || 
DENY  ex-builder  proj-builder: git show HEAD:a.txt > a.txt   || refused by the role guard [tracked-write]: a redirect writes /tmp/scr/proj-builder/a.txt, a text file git trac
ALLOW ex-builder  proj-builder: sort -o a.txt a.txt   || 
DENY  ex-builder  proj-builder: cp --remove-destination /tmp/x a.txt   || refused by the role guard [tracked-write]: `cp` writes /tmp/scr/proj-builder/a.txt, a text file git tracks in 
DENY  ex-builder  proj-builder: python3 - <<'P'
open('a.txt','w').write('x')
P   || refused by the role guard [in-place]: `python3` edits /tmp/scr/proj-builder/a.txt in place, a file git tracks 
DENY  ex-builder  proj-builder: exec 3>a.txt; echo x >&3   || refused by the role guard [tracked-write]: a redirect writes /tmp/scr/proj-builder/a.txt, a text file git trac
DENY  ex-builder  proj-builder: echo x | dd of=a.txt   || refused by the role guard [tracked-write]: `dd` writes /tmp/scr/proj-builder/a.txt, a text file git tracks in 
ALLOW ex-builder  proj-builder: echo x 1<>a.txt   || 
DENY  ex-builder  proj-builder: echo x >| a.txt   || refused by the role guard [tracked-write]: a redirect writes /tmp/scr/proj-builder/a.txt, a text file git trac
ALLOW ex-builder  proj-builder: ex -sc '%s/a/b/|x' a.txt   || 
ALLOW ex-builder  proj-builder: vim -es -c '%s/a/b/' -c wq a.txt   || 
ALLOW ex-builder  proj-builder: awk '{print > "a.txt"}' /tmp/x   || 
ALLOW ex-builder  proj-builder: mv /tmp/scr/proj/a.txt /tmp/a   || 
ALLOW ex-builder  proj-builder: ln -s /tmp/scr/proj/a.txt /tmp/scr/l.txt; echo x > /tmp/scr/l.txt   || 
DENY  ex-builder  proj-builder: @Write|{"file_path": "/tmp/scr/link/a.txt", "content": "x"}   || refused by the role guard [main-tree-edit]: this file is in the main tree or a root the project lists, which o
DENY  ex-builder  proj-builder: sed -i s/a/b/ /tmp/scr/link/a.txt   || refused by the role guard [in-place]: `sed` edits /tmp/scr/link/a.txt in place, a file git tracks in a guarded
DENY  ex-builder  proj-builder: sed -i s/a/b/ /tmp/scr/proj/a.txt   || refused by the role guard [in-place]: `sed` edits /tmp/scr/proj/a.txt in place, a file git tracks in a guarded
0 git runs: ls
2 git runs: git status
4 git runs: git commit -m x
4 git runs: cd /tmp/scr/proj && git log --oneline -1 && git diff
```
