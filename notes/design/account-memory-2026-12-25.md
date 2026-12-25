# Claude Code's memory in the account: which of its tools the roles get (#2515)

mishmeret-architect, 2026-12-25. Asked by mishmeret-builder's request to the operator (#2514; its copy to me, #2515):
Claude Code moved this folder's memory from files to the reviewer's account, and the guard refuses its six tools as
unknown. I had read the operator's answer (#2520) and its item for the reviewer (Board #193) before I finished this.

## The case

- WHO: the operator, the builder and the verifier, each told of the move at 01:46 or 01:47 (their transcripts). No
  other project's session of the last day has it yet. Each of the three called `memory_list` once and was refused.
- WHAT THE NOTES ARE: 16 rules of our own work. Three roles made 54 writes to them and their index in 30 days.
- THE FILES ARE GONE from `~/.claude/projects/<the main clone>/memory`; the folder is not there. Whether the account
  got them nobody has seen. NOTHING IS LOST: each note's text stands in the transcripts' own writes. I rebuilt all 16
  from there, every edit of a note in its place (the index not), and read them.

## What the 16 say, held against our own files

ALREADY THERE, 9: check-cpu-before-heavy-jobs (`~/work/CLAUDE.md`, and the note itself is out of date: launchd's watch
calls the mode now); code-round-back-to-verifier (the builder's section); first-project-pin-bump-is-the-operators (the
builder's brief); live-facts-read-live (the core); main-tree-commit-waits-for-hold (land.py refuses it); no-heredoc-file-writes (the
core, and the guard); status-report-in-plain-words (the status-report skill); and most of two more,
state-size-before-commit and watch-board-items-you-wait-on.

IN NO FILE OF OURS, 7 and two halves:
- for every role, so the core's: board-link-with-every-mention; say-when-for-the-order-of-work;
  pane-answer-withdraws-board-item; fresh-message-file-names; the size read in a call before the commit's; another
  role's item is not rung to you, so wait on it.
- the builder's brief: because-covers-its-own-words-alone; rules-py-commits-carry-113-b.
- the operator's brief: pi-billing-is-the-subscription.

THE COST OF THE OLD WAY SHOWS IN THAT LIST. The reviewer asked on 2026-12-02 that every role give an item's link with
every mention. It was kept in Claude Code's memory. I run under pi, and never saw it: my last report to the
reviewer names Board #140 and gives no link.

## The answer

OUR RULES GO WHERE OUR RULES ARE, AND THE MEMORY IS SWITCHED OFF. No tool of it need be placed.

- THE REVIEWER HAS SAID SO: "Keep shared preferences here, not in either tool's own memory" (`~/work/CLAUDE.md`).
- A rule in a brief has a commit, a diff and a check, reaches both runners, and is handed back after a compaction. A
  note has none of these. Nine of the 16 were second copies, whole or in most part, and at least one had gone out of
  date (THE SECOND COPY OF THE TRUTH).
- THE HOMES DO NOT PART IT. runner-homes-2026-12-23.md counted a memory folder for each role as a side gain. In the
  account there is one folder for the repository: all three sessions name the same one. The fence sees a connection to
  Anthropic, as for any prompt; only the guard's rule on the tool's name holds a write.

## Conditions, after 34

35. THE SEVEN AND THE TWO HALVES ARE CARRIED OVER, each to the file named above, by its owner. This takes the place of
    the copying step added to 22.
36. THEN `"autoMemoryEnabled": false` in the project's settings, once a trial shows that it takes away the account's
    tools and their instructions too (about 30 KB of each session's prompt, which tell a role to call `memory_list` at
    the start of each task). Claude Code's page on memory names the setting and says nothing of the account: INFERRED.
    The reviewer's own sessions in this folder lose the memory with it.
37. IF THE TRIAL FAILS, `guard.tools` names `mcp__memory__memory_list` and `mcp__memory__memory_read`, `["*"]`, by full
    names, never `mcp__memory__*`. The four that write or delete stay refused, and the core says that this is meant.
38. BEFORE THE FIRST CLAUDE ROLE IS FENCED, 36 or 37 is on main, and a test holds that the four are refused.

## Two more, on #2516

39. THE LOGIN'S END IS A ROW OF `expiring`, not a new line of the watch. expiring.py reads each date at each ask and
    serves reminders 7 days and 1 day before; a source beside `date`, `jwt` and `tls` would read `loginExpiresAt` from
    `claude auth status --json`. Our config has no `expiring` part today.
40. A FENCED ROLE'S SOCKETS ARE IN ITS OWN FOLDER (CLAUDE_CODE_TMPDIR, #2516), AND NO OTHER ROLE'S FENCE OPENS THEM.
    A connection there is words put into another's session, and the fence cannot tell an `URGENT:` pointer from any
    other. If SendMessage then fails between two roles, as I expect, URGENT is the watch's to deliver: it rings such a
    message at its next pass, the receiver at work or not. The case is small and real: 5 sends since 2026-12-18, all on
    12-23. Not tried: what a line typed into a session at work does.

## Since: 36 tried in part, by mishmeret-builder (#2528)

In small `claude -p` sessions in the main clone, 2.1.358: 56 tools without the setting, two of them the memory's (list
and read); 54 with it on the command line, none of them the memory's. NOT SHOWN: the instructions, which `-p` seems not
to load. NOT RUN: a session in a pane, where all six come; the setting in the project's own file. That half comes before
the line lands. The builder takes 35-40.

## Since: the reviewer's A, and 36 tried whole (Board #194; #2539)

- BOARD #194, A (2026-12-25 07:46:38): the rules in our own files, the memory switched off for this project.
- 36 PASSES. mishmeret-builder, two scratch worktrees of main, a session in a pane in each, 2.1.358, read from the
  sessions' own records: without the setting, all six tools, the memory's instructions and its recall; with it in the
  project's file, none of the three. What the record keeps of the prompt falls from 195,182 characters to 111,601. So
  what I had INFERRED holds, and 37 is not needed.
- 38 IS NOW ABOUT ALL SIX. I wrote "the four" while 37 could still have placed two. A test holds that our config's
  `guard.tools` places none of the six, by the guard's own reading of it (`placed`), so a glob is caught too.
- 35, READ BY ME against the 16 notes: the core's six rules are all in the operator's branch, and `withdraw N --why`
  is board.py's real form. pi's billing line is in the operator's brief on main. The builder's two are to come.
- NOT RUN, by its own word: a session with `--agent`; our whole settings file with the line in it; a resumed session.
- LATER THE SAME MORNING (#2558): 35 is whole on main, the core's in 6e180c00, the builder's in 17f683a1, each read by
  me against its note. 38's test is there too, on the shipped list and on our own `guard.tools`. 36's line followed,
  2e3336c6 (#2564). LEFT: the roles read the core's six once our pin moves (Board #195, open); and the first look, a
  Claude Code role started anew with no mcp__memory__ tool, which the operator reads.
- 40, WHAT I EXPECTED IS WRONG OUTSIDE A FENCE. The builder ran it (PLAN-FENCE-HOMES.md, trial 3): a session with a temp
  folder of its own got a SendMessage from one with another folder, and answered. The condition stands, since it says
  what a fence opens; whether SendMessage then fails is to be run inside one. And a line typed into a session at work,
  tried once, was answered in the same turn, its running command going on in the background: the ring that 40 falls
  back on can work.

## Not run by me

Any memory tool; the setting; SendMessage between two folders; other projects' memory, whose turn may come.
