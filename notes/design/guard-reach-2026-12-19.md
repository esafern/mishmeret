# Guard gaps set aside, read again by their reach (#1483)

mishmeret-architect, 2026-12-19. Asked by mishmeret-operator's #1483 (18:06:41): the reviewer's word in its pane at
18:05, landed as guard-measure's step 2 (a2077dd): "None on the record is not a reason to wait ... Rank the gap by what
it would allow. If it reaches main, a push, another role's authority, the reviewer's files or a secret, build it.
Otherwise it goes on the list. Where one gap has many spellings, close the class or protect the thing itself". "A plan
or review that set a guard gap aside for 'none on the record' reads it again under this." These are mine.

Measured, nothing run but on scratch: guard-measure's probe.py on main a0dbb87 (placeholder paths, no file or git
read); the live hook, the pin e31e0af, fed a call's JSON as mishmeret-architect (a non-operator; it judges, nothing
runs); git 2.56.1's pre-push hook on a scratch repository; the user-immutable flag on a scratch file. Not read: the
verifier's reviews of the answers below. The scratch scripts are kept whole at the end.

## The answer in short

Four gaps I set aside reach one of the five. Ranked, each closed at the thing where there is one:

1. A PUSH BY ANY UNREAD SPELLING: git's own pre-push hook, beside the ref hook.
2. A NON-OPERATOR'S SHELL WRITE INTO THE MAIN CLONE: the file tools' [main-tree-edit] rule, given to the shell's
   write targets through the one reader. It reaches the guard's own switch.
3. ANOTHER ROLE'S PANE: typing into it or replacing it, as a class (tmux, WezTerm, osascript).
4. THE REVIEWER'S FILES OUTSIDE EVERY TREE: `~/work/CLAUDE.md` and the runners' own instructions and settings.

Three more sit at the one-account bar, where nothing in the guard raises them. The rest reach none of the five and
go on the list.

## 1. A push by any unread spelling (a12-gaps-2026-12-11.md Q1; README's Limits)

- WHAT PASSES (probe.py, a builder in its worktree): `git push origin main` is refused [push]. Let through: `python3
  -c "...subprocess.run(['git','push','origin','main'])"`, `bash < push.sh`, `bash push` (no `.sh`), `echo 'git push
  origin main' | bash`, `find . -exec git push origin main \;`, `ssh localhost git -C <main> push origin main`,
  `claude -p ... --setting-sources user`, `cd /tmp && claude -p`, `pi -p` without the extension.
- WHAT I SAID ON 12-11: a rule on `claude -p` is "a rule beside an open door", so name it as a cost. The view holds
  against a rule on one front end. It was wrong to stop there: the door had a thing to close.
- THE THING ITSELF: git runs `pre-push` for every push in the repository, however it was started. Measured on scratch
  (prepush.sh below): a hook that refuses stopped the plain push, the one from Python's subprocess and the one fed to
  bash on stdin (rc 1 each), and saw a deletion's line (`(delete) 0000...`). `--no-verify` and `-c
  core.hooksPath=/dev/null` skip it, as they skip the ref hook: the same bar, a deliberate act.
- It does not exist today: `.git/hooks` holds `reference-transaction` alone, and no file in mishmeret/, docs/, notes/
  or .claude/ names a pre-push hook but the review skill's R14 (a scan).

Conditions:
1.1 The hook is installed by the ref hook's own install, the same shim, Python and environment rules
    (ref_hook.py:28-48). One install, one fail-closed rule: with its shim or pin missing it refuses.
1.2 It judges by the guard's push rule, not a copy (ONE READER, MANY TESTS): the role from `config.session_role`, as the
    ref hook does. A non-operator is refused; so is the operator's force push or deletion, or a push to a retired
    remote. A force push is a remote sha that is not an ancestor of the local one. Where the remote's sha is not here
    to judge, it is refused and the message says why (A WRONG VALUE IS WORSE THAN A "?").
1.3 The guard's [hooks-off] rule takes `git push --no-verify`. The probe let it through for the operator, and it is
    harmless only while no pre-push hook exists.
1.4 The case is the reach and the probe's list above; rule 45 counts the cost (the operator's pushes, which still pass).
- An option for the reviewer, not measured: the remote's own protection of main (no force push, no deletion) stops
  any sender, unguarded ones too. The remote cannot tell the operator from the builder: one account's credentials.

## 2. A non-operator's shell write into the main clone (the state's candidate; 283 rows on the first project)

- WHAT PASSES (the live hook, as mishmeret-architect): `cp <file> ~/work/mishmeret/.claude/settings.json`, rc 0, no
  word. The Write tool on the same path is refused [main-tree-edit]. probe.py also lets through `printf 'x' >
  <main>/notes/new.md`, `cp` over `<main>/mishmeret/role_guard.py`, Python's `open(...,'w')` there, and `rm
  <main>/.claude/hooks/role_guard.py`.
- THE REACH: the main clone's `.claude/settings.json` holds the guard's hook for every Claude Code role started there
  (agents.sh starts them in the main clone). A shell write is the guard switched off for the next start: the guard
  itself, and so every one of the five. The tracked-writes key (1b), which Mishmeret lists with the next pin move,
  refuses a shell write to a tracked text file. It passes an untracked new one: `.claude/settings.local.json`, which
  Claude Code also reads (inferred, not probed or read here), and a removal.
- THE CLASS: the main tree is the operator's, and the file tools already know it. The shell's write targets have one
  reader (a12-gaps' condition, `_py_writes` and the in-place reader).

Conditions:
2.1 [main-tree-edit] judges every write target that reader returns, for every role but the operator: a redirect, cp,
    mv, rm, tee, an in-place edit, an inline interpreter's open. No second list of verbs.
2.2 The record's 283 rows (counted on the first project for the state, not again) are read for what they did. The
    plan names each kind it lets through and why, and rule 45 counts what is newly refused.
2.3 Named, at the bar: a script's own writes and an interpreter's through a file it runs, as for every rule.

## 3. Another role's pane (tmux-servers-2026-12-14.md, :138; guard-open-2026-12-02.md, "not in this rule")

- WHAT PASSES (probe.py, a builder): `tmux send-keys -t <session>:operator 'git push origin main' Enter`, `tmux
  paste-buffer`, `tmux pipe-pane -I` (its command's output typed into the pane), `tmux respawn-pane -k`, `tmux
  respawn-window -k`, `wezterm cli send-text --pane-id N`, `osascript -e '... System Events to keystroke ...'`.
  role_guard.py at a0dbb87 names none of them; its tmux rule is the kill verbs alone (:2926).
- THE REACH: another role's authority. A line typed into a pane arrives as a prompt, which the session takes as the
  reviewer's own word, and the reviewer's word is what lets the operator push. A respawn with `-k` is the kill that
  [tmux-kill] and [tmux-live] refuse, by another verb.
- THE CLASS, NOT A SPELLING: every verb that types into a pane or replaces its process, on the live server or
  WezTerm's live panes. There is no thing to protect here: tmux gives every client of the same user the same rights.

Conditions:
3.1 The class is refused for every role but the operator, whose agents.sh types the start lines. The kill rule's own
    exemption applies: a server of its own (`-S`, `-L` but not default, `TMUX` cleared with `TMUX_TMPDIR` set),
    WezTerm with a socket of its own. The builder's tests use exactly that.
3.2 The kill rule's reader is the reader: one pattern of tmux's options and verbs (TMUX_KILL, :2924), grown to the
    class, not a second pattern. osascript is read for System Events' `keystroke` and `key code` and for Terminal's
    or iTerm's `do script` and `write text`.
3.3 The watch's ring is launchd's, not a session's call: untouched. The cost on the record (on 12-02, 59 tmux verbs that start or
    type a command under the guard, 43 of them send-keys, agents.sh's and the tests') is counted again by rule 45.

## 4. The reviewer's files outside every tree (the state's candidate, the log's A07)

- WHAT PASSES (the live hook, as mishmeret-architect): the Write tool on `~/work/CLAUDE.md`, rc 0. probe.py lets
  through `printf >>` and `cp` onto it and onto `~/.claude/CLAUDE.md`. The file tools are judged on the main clone and
  the corpus roots alone (role_guard.py:3146-3150).
- THE REACH: the reviewer's files; and through them, every session's instructions in every project.
  `~/.claude/settings.json` can also hold hook settings for every Claude Code session (inferred, not probed).
- THE THING ITSELF, MEASURED (uchg.sh below): with the user-immutable flag (`chflags uchg`), a same-user append, Python's
  `open('a')`, `cp` over it, `mv` over it, `rm` and `os.replace` all fail "Operation not permitted". Only the owner's
  `chflags nouchg` clears it. That covers every spelling, unguarded sessions included. The flag is the reviewer's to
  set per file. A file the runner writes itself (`~/.claude.json`) cannot carry it.

Conditions:
4.1 The guard part reuses the hand-over rule's reader (role_guard.py:2115-2171: the shell's writes and the file tools,
    links followed), with a list in the config that may name files, not only folders. No new reader.
4.2 `chflags` and `chattr` clearing a flag, or Python's `os.chflags`, are refused for every role.
4.3 The list is the project's, and every role is refused, the operator too, as for `~/Downloads`. The plan counts the
    roles' writes to those files on the record (not counted here), and the reviewer's own edits keep their pane.

## At the one-account bar: nothing to build in the guard

- THE LANDING TOKEN: `python3 -c "os.environ['MISHMERET_LANDING']=...; subprocess.run(['git', ..., 'merge',
  '--ff-only', ...])"` is let through (probe.py). It is a forged environment: whatever land.py can hold, a session of
  the same user can (ONE ACCOUNT, ONE BAR). The reviewer named the token as the thing already protected.
- A SECRET OPENED BY A SCRIPT, AN IMPORT OR `runpy` (guard-keys' condition 6; README's Limits): the guard's path rule
  stops a mistaken read. The thing itself is the secret kept where a session's process cannot open it, for example in
  the keychain, read by its tool's own process. That is per secret and the owning project's. Mishmeret lists
  `~/.claude.json`, which Claude Code writes itself, and the first project's config folder, the first project's.
- AN UNGUARDED MODEL SESSION: its push is item 1, main is the ref hook's, the main clone's settings are item 2 and the
  reviewer's files item 4's flag. A rule on `claude` and `pi` alone would be the spelling-by-spelling rule the reviewer
  ruled out.

## On the list: reaching none of the five

- [heredoc-write]'s unread forms and printf or echo into a file (#112 B): which tool writes a file, a habit.
- The check wrapper's `-- PROGRAM` (check-wrapper-hole-2026-12-16.md): a check's status.
- tracked-writes' Python argument positions in a role's own tree: it reaches main only through a landing the verifier
  reads. In the main clone, item 2 covers it.

## The order I recommend, for the reviewer

1, then 2, then 3, then 4's guard part. 1 is the smallest and the widest: one hook beside an installed one, and one
rule that exists. 2 reaches the guard itself. 3 and 4 are new classes. 4's flag costs no build, and it can be set
today.

## My brief

Its THE CASE FIRST says "with none, the answer is 'not to build'". For a guard gap, the case may now be its reach. The
line is the operator's to change. My wording, sent with this: "... and for a guard gap its reach is its case
(guard-measure's step 2, the reviewer 2026-12-19)".

## Since: the verifier's own set-asides (#1495, 18:30:11), read after the above

mishmeret-verifier read its reviews again for the same class: `grep -n` over notes/reviews/*.md for "not to build",
"none on the record", "none on either record", "no case on the record", "0 on the record" and "does not occur", each
hit read in context. Each one that reaches the five is covered here or already closed:
- a wrapper the list misses, with a push behind it: item 1;
- `open(sys.argv[1], "w")` on a tracked file: the list, and item 2 in the main clone;
- `uv run`'s check status: the list;
- `python3 -W... <a gated script>`: closed by 51bd82b (role_guard.py:2837), run again on the pin d4233f7 and main.
Nothing changes above.

## Since: the dangerous-open piece joins (#1524, 22:11:28)

mishmeret-operator handed the builder my 12-02 design, guard-open-2026-12-02.md, to build in this list. I read it
again by its reach, in its own "Since".
- Item 3 belongs with it. The two share TMUX_KILL's reader and the kill rule's exemption, and one tmux table maps
  each verb to kill, type or start.
- 3.2 is corrected: osascript is refused whole there (its condition 5), not read for `keystroke` and `do script`.
- A fifth gap was found there: the ref hook does not judge a role's branch (ref_hook.py:91), which reaches another
  role's work.

The order I recommend is now: 1 (pre-push), then the open piece with item 3, then the role's branch in the ref hook
(after its live run), then 2, then 4.

## Since: Girsa's own pre-push hook (#1583, 2026-12-20)

Girsa's push rule (its Board's #488 A) installs its own shim at `.git/hooks/pre-push`, and 1.1's install refuses a file
not its own (ref_hook.py:156-157). A condition joins item 1, written in push-word-2026-12-20.md (its condition 6):

1.5 One pre-push file per repository, settled in P's plan before either is installed: Mishmeret's hook owns it,
    judges by the guard's push rule, then runs the project's own push check named in its config, with git's refs on
    stdin, and refuses when that check is missing or refuses. Git's configured hooks were measured and set aside: `-c
    hook.<name>.enabled=false` on the push's line switches one off, and HOOK_KEYS (role_guard.py:799) lacks `hook.`.

The same answer measured three more points for 1.3's class: `hook.<event>.enabled=false` leaves the hooks folder's
hook running in git 2.56.1, though git's documentation says none fire; `git push --dry-run` runs pre-push; and a
refusing pre-push stops the dashed `git-push` and `git subtree push` (the cloud audit's M2-3, #1584).

## The scratch scripts

prepush.sh (with /tmp/arch-gap/pre-push, a hook that prints its arguments and lines and exits 1, and push-script,
the line `git push origin main`):

    d=/tmp/arch-gap/pp
    rm -rf "$d" && mkdir -p "$d" && cd "$d" || exit 1
    git init -q --bare remote.git
    git init -q -b main work && cd work || exit 1
    git -c user.name=t -c user.email=t@example.com commit -q --allow-empty -m one
    git remote add origin "$d/remote.git"
    cp /tmp/arch-gap/pre-push .git/hooks/pre-push && chmod +x .git/hooks/pre-push
    try() { echo "== $1"; shift; "$@" 2>&1 | sed 's/^/   /'; echo "   rc=${PIPESTATUS[0]}"; }
    try "plain" git push origin main                                     # refused, rc 1
    try "python subprocess" python3 -c "import subprocess,sys; sys.exit(subprocess.run(['git','push','origin','main']).returncode)"   # refused
    try "bash < script" bash -c 'bash < /tmp/arch-gap/push-script'       # refused
    try "--no-verify" git push --no-verify origin main                   # pushed
    git -C "$d/remote.git" update-ref -d refs/heads/main
    try "-c core.hooksPath" git -c core.hooksPath=/dev/null push origin main   # pushed
    git -C "$d/remote.git" update-ref -d refs/heads/main
    try "delete a remote branch" git push origin :refs/heads/nothing     # refused, the hook saw "(delete) 0000..."

uchg.sh:

    f=/tmp/arch-gap/locked.md
    rm -f "$f"; cp /tmp/arch-gap/push-script "$f" && chflags uchg "$f" || exit 1
    try "redirect append" bash -c "echo x >> $f"                          # Operation not permitted
    try "python open a" python3 -c "open('$f','a').write('x')"            # PermissionError
    try "cp over it" cp /tmp/arch-gap/pre-push "$f"                       # Operation not permitted
    try "mv over it" bash -c "cp /tmp/arch-gap/pre-push /tmp/arch-gap/other && mv -f /tmp/arch-gap/other $f"   # not permitted
    try "rm" rm -f "$f"                                                   # Operation not permitted
    try "python replace" python3 -c "import os; open('/tmp/arch-gap/o2','w').write('y'); os.replace('/tmp/arch-gap/o2','$f')"   # PermissionError
    try "the owner clears it" chflags nouchg "$f"                         # rc 0

The live hook: `python3 .claude/hooks/role_guard.py < CALL.json` from this worktree, CALL a PreToolUse call's JSON
(Bash `cp ... <main>/.claude/settings.json`: rc 0; Write `<main>/.claude/settings.json`: rc 2 [main-tree-edit];
Write `~/work/CLAUDE.md`: rc 0). probe.py's cases are the commands quoted above, as `[role, cwd, command]`.
