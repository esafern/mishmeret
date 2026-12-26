# The builder in the fence, and our own pin 6e180c00 -> 7356f78e (Board #199 A): its check (2026-12-26)

cbee475aab04d667af33a5038925ac99ebb450fa (operator-fence-builder, one commit; mishmeret-operator's #2800): the config's
pin, the builder in `fence.hand` and `fence.roles` with `"branches": ["builder-"]`, `.claude/slots.py`, the builder's
brief, guard-measure's step 5.

Verdict: **READY TO LAND**. One LOW, for the builder's brief, which need not hold the landing; four notes, two NITs.

## The case, run: the landing day, with real Claude Code

A placeholder project outside every folder a fence opens: main at fc9be544 with both pins, a scratch Board, its own hand and
tmux server, Claude Code 2.1.358 with a made-up token, a stand-in for the model's server that can call the Bash tool.
`agents.sh` made each start and each pass of the watch.

THE BUILDER RUNNING WHEN THE MOVE LANDS (the request's second question): it goes on without its door, as #199 says.
- The hand gave way to the new pin 15 s after the move, and the builder's door was there.
- After the move, by the session's own tool calls, `MISHMERET_DOOR` unset: its corner written, a note committed, and landed
  on main.
- The new watch saw it running, rang it once, and started no second one.
- Its finish: the hook, reading the new config, wrote the close file of a fenced role; the watch took it, cleared the session
  and closed it.
- Killed in a turn (its pane), it is started again by the watch, in the fence and afresh: its conversation stays in the
  reviewer's folder, where a fenced start does not look. What it had not committed is in its worktree.

ITS FIRST START IN THE FENCE, by the watch: inside macOS's sandbox, its door and its home given, stopped at the trust
question, "No, exit" first. Answered, it reached its prompt. Then, from inside, by its own tool calls:
- the corner and `done` by the door; the inbox read; no `*_TOKEN` in its shell;
- a branch `builder-in-fence` made, `other-name` refused; a note committed, and landed by the hand;
- main's README and the Board's file closed; `slots.py run` and `who` rc 0.
A ring reached it. Killed in a turn, it was resumed, the same session, from its home, the trust question not asked again (NOTE 4
has another). Its finish was taken, and it was cleared and closed. With `no-fence` there, `agents.sh mishmeret-builder` starts it with neither door nor fence.

The live fence's own text (the new pin, this config, the live paths) round a shell of mine: its worktree, scratch and
`builder-*` refs open; 14 paths closed, among them main's tree, HEAD, config and main's ref, the Board, the other roles'
trees, and the reviewer's settings and instructions.

## The move, for a role that runs now (the first question)

- Rule 45 on our roles' last two days, each command as the role that ran it, the old pin's guard with main's config against
  the new with this one: 6,411 commands, no fault, 14 newly refused, all one form (NOTE 3).
- The rehearsal (pin18.sh): 40 commands for each of six kinds of session, the same answers; two landings from a worktree
  branched before the move, rc 0, no hold left; both pins read our Board alike; the new pin's checks rc 0; launchd's lines
  run the pin that the config names.
- On the live record, read alone: the new pin's `due` and `rings` give nothing, as the old's do; no role reads as killed, so
  no start resumes one.
- `branches` is read by fence.py alone: the guard and the ref hook judge a branch as before.
- The suite at the head: 810 collected, none skipped, the fence's own run outside a fence. 809 passed and one failed in my split
  of the files over three parts; its file whole passes, 15 (NIT 2).
- The lane check PASS; main merges clean.

## Findings

LOW, the builder's brief. `top` does not run inside ("Operation not permitted", rc 126), and the instructions that every
role reads tell it to look at the CPU by `top` before a long job. The builder did in 71 commands on 12-24 and 57 on 12-25. Its
four lines on the fence do not say what to read instead: `~/work/mishmeret-board/cpu_watch.json`, which opens from inside.
Never fixed, each of its checks of the CPU fails, and a heavy job starts unread. The same line can say that
`git worktree add` and `remove` are closed (one and three in five days) and that a clone in scratch works.

NOTE 1. The trust question is silent. While it stood, two passes of the watch, a message waiting, wrote "its pane is not at
its shell - nothing typed" and told nobody. Started by a message with the reviewer away, the builder waits there unseen. So
its first start is best made by name, `bash agents.sh mishmeret-builder`, with the reviewer at the pane.

NOTE 2. The old pin's reader gives the fenced builder as absent, where the new one gives it idle (both run). The Board's
server, up since 12-25, reads by the old one: restarted after the move, as the operator's brief has it, but before that
first start, or the page shows no builder.

NOTE 3. What is newly refused: `tmux -L <name> kill-session` (and kill-server), 14 of the 6,411, all the builder's, as
notes/PLAN-TMUX-SERVERS.md's step 2 means it. A builder that runs at the landing meets it at once, and it builds on tmux now.
The way: `env -u TMUX TMUX_TMPDIR=<its own folder>`, or `-S <its own socket>`.

NOTE 4. A second question may stand at a later start: "Make auto mode your default permission mode?" came in the trial, whose
settings named another default mode. The reviewer's name none, and with none the trial's first start did not ask it.

NIT 1. guard-measure's step 5, `--take <the processes at once>`: the step names eight and more (two projects, two roles, two
sides), and there are 4 slots; `--take 5` is refused, rc 2, with its reason. "4 at most" would do.

NIT 2, the builder's, not of this commit. test_ref_hook.py's
`test_the_way_out_a_refusal_names_works_from_any_pane_or_terminal` passes only after another test of its file: alone it fails
here and on a6a1a187.

## Not run

The reviewer's token, their own hooks and the real model in there; a code landing's gate from inside (the operator's: 644
passed, 99 skipped); `agents.sh --restart --no-fence` whole.

Scripts: `.night/verifier-keep/fb/` (setup.sh, hand.sh, then stage1.sh to stage5.sh, each with its output) and `pin18/`.
