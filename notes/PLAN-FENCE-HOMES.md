# The fence's second half, step 2: a home for each Claude Code role, and its fence

DRAFT, 2026-12-25, not yet reviewed: the trials below come first, and the build rests on them. It carries out
PLAN-FENCE.md's items 10 and 14 and the architect's conditions 22-25, 27, 28 and 30
(notes/design/runner-homes-2026-12-23.md). Step 1, our readers (26, 33, 34), is on main (PLAN-FENCE-READERS.md).

## The case

One role of four is in the fence, the one that pi runs. The others run under Claude Code, and `fence.py --start`
refuses a Claude Code role that `fence.roles` names: it has no home of its own. Till it has one, each of them writes
in the one folder that all of them, and the reviewer's own sessions, share.

## What is known, each run on this Mac

- One variable names the folder of the login alone, so two homes can ask for one login (PLAN-FENCE.md, "The second
  half"). Whether it holds once the login has renewed itself is asked after 11:00 on 12-25 (#177).
- A LOGIN HAS A FIXED END, and renewing does not move it: `claude auth status --json` gives it, `loginExpiresAt`
  (2.1.358). One shared login ends for all the Claude roles at once, on a day known beforehand.
- CLAUDE_CODE_TMPDIR moves the file that ends each shell command, `claude-<4 hex digits>-cwd` (30), so a role's fence
  need not open that name in `/private/tmp`. It moves scratch and `cc-socks/`, where sessions listen, as well. A
  session's own record names its socket's path (13 of 13).
- The running sessions are listed through a `sessions` folder that the homes share (25).

## The trials, before the build

1. The shared login asked again from two homes (24). If one fails, the reviewer is told before anything is built.
2. A home made by hand, on a placeholder project: what a first start asks (27), and what a session writes there, by
   name, which is the list that the fence opens. Seen already in the reviewer's own home: a folder new to Claude Code
   asks whether to trust it, with "No, exit" chosen.
3. Two sessions with a temp folder each: SendMessage both ways, `claude agents`, `claude attach`, a role in the
   background; then the same inside a fence.
   A fenced role's sockets are in its own folder, and no other role's fence opens them (the architect's condition 40):
   a connection there is words put into its session. If SendMessage then fails between two roles, the watch rings an
   URGENT message at its next pass, the receiver at work or not. First: what a line typed into a session at work does.
   RUN 12-25, 2.1.358, no fence: a session with its own temp folder got a SendMessage from one with another folder and
   from one with none, and answered both; `claude agents` listed it. A line typed into it at work, once, was answered in
   the same turn; the shell command then running went on in the background and ended well. NOT RUN: a session with no
   folder of its own as the receiver, `claude attach`, a role in the background, all of it inside a fence.
4. Claude Code's memory, which moved from files to the reviewer's account on 12-25. No folder is copied into a home
   (35, in place of PLAN-FENCE.md's "ADDED TO 22"). If the reviewer chooses our own files, the memory is switched off
   (36): `"autoMemoryEnabled": false` took its tools from a `claude -p` session (2.1.358); a session in a pane, and its
   instructions, are not tried. One of 36 and 37 is on main before the first Claude Code role is fenced (38).

## The build, as far as it is known

- fence.py: HOMES gets Claude Code's row (its variable, the reviewer's folder, the links closed by name, what a
  session writes), and the start line its variables: the login's folder, the temp folder, the updater off (28).
- agents.sh: the pane's start and the one in the background take the fence's words; `--resume` takes a role's last
  session from the hand's own start rows (14). background.py and role_sessions.py read the running sessions with a
  role's home (25).
- The guard's look for whose session a `--resume` names covers the homes of the projects that ours names (#2471, 3).
- start_reading_report.py: `auto_loaded` no longer counts a memory index, if the memory is switched off.
- The login's end is a row of `expiring`, which reminds 7 days and 1 day before (39): a source beside `date`, `jwt` and
  `tls` that reads `loginExpiresAt`.
- NOT IN IT: a role put in `fence.roles`. That is the operator's, on the reviewer's word, one role at a time.

## Files

- mishmeret/fence.py, agents.sh, agents-lib.sh, background.py, role_sessions.py, role_guard.py,
  start_reading_report.py, expiring.py, config.py; docs/REFERENCE.md
- tests/test_fence.py, test_expiring.py, test_background.py, test_sessions.py, test_guard.py; notes/fence/mutations.json
- notes/PLAN-FENCE-HOMES.md, notes/LOG.md, notes/STATE-mishmeret-builder.md
