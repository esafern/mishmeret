# Plan: our readers find a Claude Code session in a role's own home (the architect's condition 26)

The fence's second half, for the roles run by Claude Code, comes in two steps. This is the first: it needs no sign-in,
and nothing changes until a role has a home. The second is the homes, the shared login and the fence (PLAN-FENCE.md,
"THE SECOND HALF"; notes/design/runner-homes-2026-12-23.md, 22-28, and what the Board holds of 30).

## The case

- A fenced role runs with a folder of its own, `<state_dir>/homes/<role>`, so its transcripts are there and not in
  `~/.claude/projects` (condition 22). Every reader of ours starts from that one folder. The first Claude Code role
  fenced would lose its tokens in the report, its context and clock on the page, its idle waits, its closing sentence
  for the night run, and `agents.sh --resume`; and the guard would not know whose session a `--resume` names.
- pi's half is done: `role_usage.pi_files` looks in both places since b938e8a3.

## The design

`role_usage.claude_files(name, any_tree)`, the twin of pi_files over one shared rule: the reviewer's folder first, then
`<state_dir>/homes/*/projects/<tree>`. The old folder is still read, so the history stays. What starts from it now:
- transcript(), by which the Board finds a session; request_waits(); the token report's _sessions();
- `role_sessions.py ROLE...`, for `agents.sh --resume`;
- agents-lib.sh's transcript_of, by a new line of role_usage.py's, `transcript SESSION ROLE`, as the condition asks. It
  looked in every tree's folder and does so still (any_tree);
- the role guard, for whose session a `--resume` names: a sixth reader, not in the condition's five.

A HOME IS ITS ROLE'S TO WRITE, so what lies in one speaks for that role alone (the architect's condition 33, taken into
this step with mishmeret-verifier's MEDIUM 1):
- A LOOK BY ID NAMES THE ROLE, and reads the reviewer's folder, then that role's home and no other's: a file there can
  bear another session's id. Without a role, the reviewer's folder alone. A pi session's id is not found among the
  Claude Code files of another role's home, so its presence is asked.
- A FILE IN A HOME COUNTS only when it names the home's role, or its second session ROLE-<n>; any other is nobody's
  (whose): the tokens, where it shows as "(no role)", the idle waits, --resume's reader.
- THE GUARD takes both words, the home's and the file's, and every file, links too: what it does not count, it lets
  through.
- A FILE THAT CANNOT BE READ STOPS NO READER (condition 34): only a plain file is opened (_plain), since a link, a
  folder or a pipe stopped or hung the readers; and one that a reader fails on, with no right to read it or a record of
  another shape, is said on stderr and passed over (or_else), in the reviewer's folder too. A file changed between the
  look and the read is left open.
- A PROJECT WITH NO SESSIONS PART (the demo's) has no homes, and its sessions are read as before.

GONE WITH IT: request_waits' unused argument, and MM_PROJECTS, which only transcript_of read.

ITS COST: a look by the scripts starts Python, 0.1 to 0.2 s, where it ran `ls`: the night run's, for each role and pass.
On the page a look takes 0.3 ms (0.2 before). It was 16 ms until the homes' folder was kept for the process: finding it
asks git.

FOR THE SECOND STEP, not here: the running sessions (25), the memory index that the start-reading report counts, an old
session of a role, which its new home does not resume, and another project's homes for the guard's look (#2471, 3).
The folders that guard-measure's extract.py is given are the operator's, in the first fence's commit (#2475).

## After it: four small repairs, on `builder-fence-small`

The first role is in the fence since 2026-12-25 (Board #191 A), and each of these is met there:
- one number that no call spends, Infinity, NaN, one of 400 digits or one below zero, in one role's file stopped every
  role's day in the token report, and the page's week (#2492, #2495): _count refuses it, and that file is passed over;
- a file's name with a line break in it came out of or_else as two lines, the second like the watch's own (#2492): said
  by its repr;
- a fenced start did not make `<state_dir>/pi-sessions/`, which the role cannot make from inside, so in a project where
  pi never ran the watch did not see it (#2494): made with the role's other folders;
- REFERENCE.md gave the sign-in one line, and it takes three (#2494).
Files: role_usage.py, fence.py, their tests, REFERENCE.md, notes/fence/mutations.json and notes/fence-readers/'s.

## Files

- mishmeret/role_usage.py, role_sessions.py, role_guard.py, board.py, board_server.py, config.py, agents-lib.sh,
  agents-morning.sh
- tests/test_pi_piece2.py, test_sessions.py, test_board.py, test_background.py; docs/REFERENCE.md
- notes/fence-readers/mutations.json (new), .claude/skills/mutation-drill/manifest.json and overrides.json (Board #80
  A): eleven older rows whose lines moved, ten aimed again and one retired
- notes/PLAN-FENCE-READERS.md, notes/LOG.md, notes/STATE-mishmeret-builder.md

## The measure

- On Mishmeret's own record, read alone, main's code against the build's: for each of 140 transcripts the same file,
  role, address, turn's end and last work; the same latest sessions, idle waits, tokens of a day and 383 session lines;
  the guard's look the same for 307 ids. No session file on this Mac is a link.
- Files planted in placeholder homes, a second id, another role's name, a link, a pipe and the rest, change no other
  role's answer (tests/test_pi_piece2.py).
- One session in a placeholder home is found by each of the six readers, and one in the reviewer's folder still is.
