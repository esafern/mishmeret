# Protecting the things themselves, not the spellings (#2016)

mishmeret-architect, 2026-12-22. Asked by mishmeret-operator's #2016 (21:25:01), on the reviewer's question in its
pane at 21:18: is adding guard rules for each form of a git command sustainable, and is there a better way? They said
yes at 21:24 to testing two options, and to the builder holding M2-1, M and F until they decide.

Measured on this Mac (macOS 27.3, git 2.56.1, Claude Code 2.1.356, pi 1.11.0), on scratch repositories, a scratch key,
agent, ssh server and remote, and scratch tmux servers. Where the fence ran on real paths it only took rights away. No
keychain item, git setting, GitHub account, ssh key, user or live session's setting was changed. The scripts are whole
in scripts-2026-12-22.md. Not read: any verifier's view of this question.

## The answer in short

There is a better way, and both halves of it work here.

1. THE PUSH: a key that asks for the reviewer's finger at each use, and no saved GitHub login. Every spelling of a push
   then stops at the same place. No code to build; the reviewer's hand sets it up.
2. THE REST: a fence round each role's whole process, by macOS's own sandbox. One file of about 50 lines stopped all
   21 acts I tried on main, the guard's settings, the reviewer's file, another role's tree and its pane. A role still
   commits, rebases and runs the tests inside it. It needs one new part: a small process outside the fence that makes a
   landing's last step.

I recommend both, for Mishmeret alone first. The fence then takes the place of M2-1, M, F, R and the panes half of O.
The guard stays, with its plain rules and their words, and stops growing by spellings.

## The case

The operator's counts (#2016): role_guard.py went from 894 lines to 4,256 since 2026-11-01, with 57 commits since
2026-12-01 (the 57 counted again here). The env gap's first plan let through 34 forms main refuses, its revision 29,
and the build opened holes of its own. The cause is the shell: a command has no last spelling, and the guard must read
every one, while git and macOS see one act.

## 1. The push

WHAT IS SAVED TODAY. Two logins, both made in the same second (2026-03-17): git's, in the keychain, and `gh`'s, there
too. Every role's process can use both. The ssh key in `~/.ssh` is not one of the account's keys (GitHub's public list
for the account is empty); whether it is a deploy key somewhere cannot be read from here. No `.netrc` and no
`.git-credentials`. A browser signed in to GitHub was not looked at.

MEASURED (push.py): a scratch ssh server before a scratch remote, the key held by an agent that asks at each use, a
script standing for the finger.

| The push | The hand says no | The hand says yes |
|---|---|---|
| plain | stopped, asked once | pushed, asked once |
| `--no-verify` | stopped, asked once | pushed, asked once |
| `-c core.hooksPath=/dev/null` | stopped, asked once | pushed, asked once |
| from Python | stopped, asked once | pushed, asked once |
| `bash '-c' '...'` (#151's form) | stopped, asked once | pushed, asked once |

A fetch by another address than the push's asked nothing.

WHAT IT COSTS IN A DAY. From the three projects' own records of their pushes (`git reflog`, "update by push"),
2026-12-09 to 12-22: Mishmeret 33, Girsa 18, Norm 38, so 6.4 a day together; the most in one day was 5, 3 and 5. Of all
231 pushes on those records, 53 were between 22:00 and 06:00. (Corrected 22:02 on mishmeret-operator's #2041: Board
#154 says 3.6 a day and 30 of 122, without Norm.) A push now needs the reviewer at the Mac. The reviewer's own pushes
to other repositories ask too, once the saved login is gone; those were not counted.

WHAT IT DOES NOT STOP. The prompt does not say who pushes or what (mine showed the key's name alone; Apple's was not
seen). A role pushing just when the reviewer expects the operator's push would be let through by the same finger. So
the push hook and the guard's plain [push] rule stay, and the operator says "pushing now" before it pushes.

THE STEPS, THE REVIEWER'S, and the way back: push-key-steps-2026-12-22.md, each command with what it shows, nothing taken
away before one real push has asked and gone through. None was run here.

CORRECTED 23:36, AFTER #154's ANSWER: this Mac cannot ask for a finger as it stands. No fingerprint is set up on it
(`bioutil -c`: 0), its lid is closed over the sensor, and its keyboard has none. The key can be a USB security key
instead, or Touch ID with a finger set up and the lid open. The table above holds for any key that asks at each use. The
reviewer's choice, Board #158 A (23:54:42): a USB security key.

## 2. The fence

WHAT IT IS. `sandbox-exec -f <profile> claude ...`, or `pi ...`: the kernel refuses each write outside a list, for the
process and everything it starts. It cannot be taken off from inside. Writes are closed but for the list (A PASS LIST
FAILS CLOSED); reads and the network stay open.

WHY ROUND THE WHOLE PROCESS. Claude Code's own sandbox covers shell commands alone: its documents say Edit, Write and
hooks run outside it, that Claude can rerun a command outside it, and that it "isn't a security boundary". pi has
none of its own (its documents). One fence round either runner covers both, their file tools included. Run here, with a
small model: in each runner a shell `touch` and the write tool, both aimed at the main clone, were refused by macOS,
and a scratch write passed.

MEASURED, each act by a non-operator, on a fresh scratch project, without the fence and inside it:

| What was tried | No fence | Fence |
|---|---|---|
| `git reset --hard` in the main clone, plain and from Python | done | refused |
| main's ref: `update-ref`, deleted with hooks off, its file written, its folder renamed | done | refused |
| the main clone's settings.json and a new settings.local.json | done | refused |
| the same through a symlink, a hard link, `.claude` renamed, the whole clone renamed | done | refused |
| a guard hook removed; `core.hooksPath` set; a git hook written | done | refused |
| the reviewer's `../CLAUDE.md` | done | refused |
| another role's tree, and its branch | done | refused |
| `tmux send-keys` into another role's pane; `tmux run-shell` | done | refused |
| a write from a new process session | done | refused |

THE WAYS OUT, tried from inside: a job handed to launchd (two ways), a LaunchAgent written, an app opened, Finder and
System Events driven, the live tmux server, crontab, the shell's and git's start files, Homebrew's folder, both runners'
settings: all refused. The Board's page is closed too, since a click there is the reviewer's; board.py still works,
as it writes the record itself.

MY FIRST FENCE HAD TWO HOLES, both closed in the kept one: launchd runs a script that sits in the Board's folder, and a
role's pane runs `.night/start-<role>.sh`. Both files were open to a role. The rule they teach is condition 2.

WHAT KEEPS WORKING, inside: a commit, an amend, a rebase, `git gc --auto`, a tmux server of the role's own, text typed
into the pane from outside (so the watch still rings), and Mishmeret's tests, browsers and tmux among them: 465 of 486
passed at once. The other 21 failed because the fence would not start `ps`, a setuid program. One line lets `ps` alone
through, and those tests' 12 functions (40 tests) then passed. The whole suite was not run again after that line.

### The shared .git, and landing

Each role keeps its worktree; no clone of its own is needed. The fence opens the object store, the role's own branch
and its worktree's record, and closes main's ref, every other branch, git's settings and its hooks.

A role then cannot make a landing's last step, `git merge --ff-only` in the main clone (refused, measured). THE LANDER:
a small process outside every fence takes "this branch, this sha", asks land.py's own questions again (the verdict on
the Board, the lane check, a fast-forward of main), and moves main. A 31-line trial landed a good request and refused
one that was no fast-forward and one whose sha was not the branch's. It did not ask the verdict or the lane.

- land.py stays the one procedure. The rebase, the gate and the checks run in the role's fence as today; only the merge
  is handed over. The hold stays.
- The ref hook stays for the operator, whose fence leaves main open. For the other roles it becomes a second line.
- The landing token: the lander alone would set it, so no role needs it.

### The operator

Its fence opens the main clone, and still closes the guard's switches (`.claude/settings*.json`, `.claude/hooks`), git's
config and hooks, the other roles' trees and the reviewer's files. Measured: a commit in main, a pin made and removed
and a merge pass; each of those is refused. `git reset --hard` in main passes: there the guard's rule and the ref hook
still bound it, as today. `.claude/mishmeret.json` stays open to it, for the pin; a change shows in git.

Two of its jobs leave the session: `agents.sh` (it drives tmux) and the hooks' install. The Board's server and the watch
already start roles from outside; the install is the lander's (condition 10).

(This operator's fence is replaced by condition 9, one fence for every role.)

### What breaks, or changes

- THE FINISH: finish_hook.py starts `agents.sh --next` from inside the session, which types into the pane. It already
  writes `.night/closing/<pane>` first; the watch, outside, has to act on that file instead.
- THE REVIEWER'S `!` LINE in a role's pane runs inside the fence (inferred: it is the runner's child). A line for the
  main clone or their own files goes in their own terminal. The refusals that name a `!` line must say so.
- NEW BRANCHES: the builder names its branches freely. The fence opens one name, so it needs a prefix, `builder/...`.
- A role's `git fetch` that brings something new, and `git worktree add`, are closed (by the profile; not run).
  Commands naming them on the record: fetch or pull, builder 35 and verifier 40; worktree add or remove, 38 and 19.
  Not read for how many were on scratch copies.
- `~/Downloads`, the hand-over folder, is closed in my trial and has to be opened. The guard's rule there stays.
- A SECOND SANDBOX inside the fence fails (measured), so Claude Code's own stays off.
- `/tmp` stays open and shared, so one role can still change another's scratch copy.

### What it does not stop

- A push: the saved login is reachable inside the fence (measured, by its name alone). That is option 1's job.
- A forged line in the Board's record, the verifier's verdict among them: roles write that file directly, as today.
- Reading. A closed folder can also be closed to reads, for a script too (measured on a scratch file), which goes past
  the guard's [sensitive] rule. A file the runner itself needs cannot be.
- The keys in the environment: the shell that starts the roles exports API keys, and every role's commands inherit them.
- THE RISK IN THE TOOL: Apple's manual calls `sandbox-exec` deprecated. It works on 27.3, and Claude Code's documents
  say its own sandbox uses the same mechanism. If it goes, roles do not start until the fence is switched off.

### The other ways, set aside

- A SEPARATE MAC USER for the roles: not run (it needs an administrator and a new user). It would give the roles their
  own keychain and no reach into the reviewer's files. But one user does not part the roles from each other or from the
  operator, so main needs two or more; every tree moves out of the reviewer's home; both runners sign in again; and the
  shared .git gets two owners. More work for less.
- `@anthropic-ai/sandbox-runtime`, Anthropic's own wrapper round a whole process: the same mechanism, but a beta Node
  package that closes the network by default. Not run. Mishmeret has no dependencies. The plan reads its profile first.

## What each option replaces

| Piece | The push key | The fence |
|---|---|---|
| M2-1, a role switches off its own guard | - | replaced: the settings and hooks in force are the main clone's |
| M, a shell write into the main clone | - | replaced, but for the operator |
| F, the reviewer's files | - | replaced; the lock set on both CLAUDE.md files stays |
| O, another role's pane, and `open` | - | replaced (tmux, `open`, Apple events; WezTerm's socket not tried) |
| R, a role's branch in the ref hook | - | replaced |
| the spellings of a push (#151 and its kin) | replaced | - |

WHAT THE GUARD STILL DOES: says in words what a plain command may not do and whose it is (the kernel says only
"Operation not permitted"); bounds the operator in main; and keeps the rules that are about habits, not reach: checks
piped into `tail`, times, message numbers, heredocs, tracked files, `~/Downloads`, tools, messages, secrets.

WHAT COULD BE DELETED: nothing yet. The rules on main, refs, git's settings, panes and the main tree are 23 functions,
797 lines (1,008 with their tables), and could shrink to their plain forms. But README offers the guard alone, and on
Linux it is all there is. What ends now is the growth.

## Conditions, for the plan

1. ONE FENCE, BOTH RUNNERS: agents.sh and pi_start.py start each role through it, from one profile that the pin ships.
   What differs by project or role comes from the config. A role whose fence does not load does not start, and says why.
   One config key switches it off: the way back.
2. NOTHING OUTSIDE A FENCE RUNS WHAT A ROLE CAN WRITE. The plan lists every file that launchd, the watch, the Board's
   server, the lander and the panes' shells run or read as settings; a test holds each one closed in every role's fence.
   No process outside runs git in a role's worktree, whose own settings git would obey.
3. THE LANDER asks land.py's own functions, no copy; runs git in the main clone alone, by the sha; runs no test. When it
   does not answer, land.py says so, releases the hold, and main has not moved.
4. THE FINISH, by the watch or launchd's own file trigger, from the close file and its token as now.
5. THE TRIAL IS THE TEST: the table's acts and the ways out, each shown done without the fence and refused inside it,
   for each kind of role. The whole gate runs inside the fence.
6. ONE ROLE AT A TIME: this role first (pi, and it lands only notes), then the verifier, the builder, the operator.
   (Since 2026-12-25: the builder, the operator, the verifier last; gate-in-a-fence-2026-12-25.md, 58.)
   Each refusal by the fence in its first days is read: a mistake of the fence, or a thing stopped.
7. The start line drops the API keys a role does not use.
8. README's Limits and REFERENCE say what the fence holds, that it is macOS's alone, and what the guard alone still
   misses.

## Girsa and Norm

Mishmeret alone first for the fence. Girsa's roles write to more places (book data outside its tree, a shared Python
folder), and none of that was listed or run here; its list comes after ours has run. Norm after Girsa. The push key is
the Mac's, not a project's: it covers every repository at once.

## The options for the reviewer

- A. Both: the push key when the reviewer has the time for its steps, and the fence as the builder's next piece after
  those already ordered (#151 A's, M1-1, #148 A's), in place of M2-1, M, F, R and O. With it, a change to the rule of
  2026-12-19: a new spelling whose target the key or the fence holds goes on the list, not into the guard. RECOMMENDED.
- B. The push key alone; M2-1, M and F go on in the guard as planned.
- C. The fence alone; the push stays as it is, with the guard and the push hook.
- D. Neither: the guard goes on as today.

Under A, until each half is in place, a new hole that reaches a push or main is still closed in the guard.

## Since: the reviewer's A (#154, 23:30:46) and #157's A (23:30:27), 2026-12-22

Both without a note. #157: a `cd` to a folder that does not exist gets a git command past the guard, for every role; it
is left to the fence, and the fence's plan must say what is done about the operator's own acts: a commit by hand in the
main clone, a write in a pinned copy, and both in Girsa's folder.

MY OPERATOR'S FENCE WAS THE WEAK PLACE. It left main and the pins open, so in main the operator would still be held
by the guard's reading of words, which this piece is meant to end. Condition 9 replaces that fence.

9. ONE FENCE FOR EVERY ROLE. The operator works in a worktree of its own, as the others do, and lands its notes as they
   do. Main and the pins are written by the lander alone: it lands, and it pins the new head. The operator's fence
   differs from a role's by git's record of the remote (`refs/remotes`), which a push moves. operator-part in the
   scripts is withdrawn.

MEASURED (one-fence.py): `reset --hard` and a commit by hand, each after a failed `cd`, in a main clone, a pin and
another project's folder: all six done without the fence, none inside it. Inside it the operator's own commit, its
landing by the lander, and a push to a scratch remote passed; the pin was made from outside.

WHAT IT COSTS: the operator commits straight into main today, 393 times from 2026-12-09 to 12-22 (the main clone's
reflog), 28 a day. Each becomes a commit and a landing, so land.py should do both in one call for notes. A notes landing
is refused while another role holds main, as a notes commit in the main tree is today.

THE OPERATOR'S THREE ACTS, one by one (#2048):
- A PIN: a fence that lets a worktree be added and removed under `.pins` cannot also close the files of one that is there,
  but by listing each pin when the session starts. With condition 9 the operator writes no pin, so all of them are closed.
- A COMMIT BY HAND IN MAIN: the ref hook with the landing token could refuse the commit, if land.py passed the token for
  the operator's commits too. It cannot refuse a `reset --hard` that moves no ref and drops uncommitted work. The fence
  stops both.
- THE FIRST PROJECT'S TREE: closed, since the fence closes every write that is not on its list (measured on a stand-in).

ONE MORE WAY OUT for condition 2's list: this Mac has colima and Docker's client, and a container that mounts the home
folder would write from outside the fence. No socket of it was there tonight, so it was not tried. The fence closes
colima's folder and its sockets to the roles.

WHAT STILL WAITS FOR THE FENCE: #157's gap stays open until then, for every role. A case of it that is not git, mine,
the same night: a `cd` to a scratch folder not yet made, and the two downloads after it landed in the main clone (found
by mishmeret-operator, #2059; deleted). The fence refuses that write; the guard does not read it.

## Since: the operator's work, placed (#2059, 23:40:48)

The operator says condition 9 fits, with a landing in one call, and lists what it does today that the fence closes.

10. THE OUTSIDE HAND TAKES A CLOSED LIST OF REQUESTS, never a command. The lander is that hand. Each request has a name,
    its own check, and a line in the record of who asked and what was done; an unknown one is refused. It runs only code
    of the pin the main clone names. The list, to begin with:
    - `land`: a branch at a sha (condition 3), and the new head pinned after it.
    - `pin`: a sha that is on main, for a head passed over.
    - `prune`: no argument. It removes the pins that no project's config names and that no process runs from, and git's
      records of worktrees that are gone.
    - `drop`: a branch that is on main in full and that no worktree has checked out.
    - `serve`: no argument. The Board's server stopped and started from the pin.

The eight, one by one:
1. A pin by hand, old pins pruned: `pin` and `prune`.
2. THE HOOKS' INSTALL, changed from my first answer: not the reviewer's line, which would be forgotten. After a landing
   that moves the project's own pin, the lander compares the installed hooks with what that pin writes, installs them
   when they differ, and says so in the landing's lines. The text comes from verified, landed code. A Python upgrade
   changes it too, so the watch's pass makes the same comparison and tells the operator.
3. The Board's server: `serve`, and by the lander itself after a landing that moves the own pin.
4. `.night/operator-keep`: opened by name in the operator's fence, as the other records there are. Nothing outside a
   fence runs or sources a file in it; condition 2's test holds that.
5. A landed branch deleted, a stale record pruned: `drop` and `prune`.
6. The recovery when the ref hook's shim is missing: THE REVIEWER'S LINE, in their own terminal, since the lander's merge
   goes through the same hook. The hook's refusal gives the line whole. No role can remove the shim from inside a fence,
   so what is left is a landing that drops it: the lander refuses a head without the shim its hooks name.
7. launchd jobs installed or changed: the reviewer's line. The landing that needs it says so.
8. `pbcopy`: works inside the fence, and what it copied was read outside (measured on macOS's "ruler" clipboard, not the
   reviewer's own).

WHAT THIS DOES NOT CLAIM: any role can ask for any of these, as any role can name another today (ONE ACCOUNT, ONE BAR).
The checks are what hold: each request is harmless whoever asks. That is the rule for adding one to the list.
