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
- agents-lib.sh's transcript_of, by a new line of role_usage.py's, `transcript SESSION`, as the condition asks. It
  looked in every tree's folder and does so still (any_tree);
- the role guard, for whose session a `--resume` names: a sixth reader, not in the condition's five.

GONE WITH IT: request_waits' unused argument, and MM_PROJECTS, which only transcript_of read.

ITS COST: a look by the scripts starts Python, 0.1 to 0.2 s, where it ran `ls`: the night run's, for each role and pass.
On the page a look takes 0.6 ms (0.3 before). It was 16 ms until the homes' folder was kept for the process: finding it
asks git.

FOR THE SECOND STEP, not here: the running sessions (25), the memory index that the start-reading report counts, and an
old session of a role, which its new home does not resume.

## Files

- mishmeret/role_usage.py, role_sessions.py, role_guard.py, config.py, agents-lib.sh
- tests/test_pi_piece2.py, test_sessions.py, test_board.py; docs/REFERENCE.md
- notes/fence-readers/mutations.json (new), .claude/skills/mutation-drill/manifest.json and overrides.json (Board #80
  A): six older rows whose lines moved, five aimed again and one retired
- notes/PLAN-FENCE-READERS.md, notes/LOG.md, notes/STATE-mishmeret-builder.md

## The measure

- On Mishmeret's own record, read alone: the same 140 transcripts as before, by claude_files and by the old rule.
- One session in a placeholder home is found by each of the six readers, and one in the reviewer's folder still is.
