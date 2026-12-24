# The architect in the fence, its first role, and our own pin's move to 3b3092b7 (Board #191 A): its check (2026-12-25)

a86f472de954249dff56c0e46aa1cfe43b29ae03 (operator-fence-architect, one commit on 0281dace; mishmeret-operator's
#2489). Three files: the config (the pin, `fence.roles`), guard-measure's step 2, the operator's brief.

Verdict: **READY TO LAND**. Two LOW, neither holds it.

## The operator's four questions

a. The start. In a trial project (this head, a scratch home, Board and tmux server, a real hand of the new pin): by name
   and by the watch the architect starts inside the sandbox, with its door, its home and links, the watch's reason, and
   no token of the shell. Not started, the reason in its pane and pi not run: no door made; the first project's config
   unreadable; a file where a link must be; a Board in a folder that the fence leaves open.
b. The landing while it runs with no fence, the real pi: the session goes on as it was and is rung as before; its finish
   is taken by the watch. After "ready to clear" it starts again inside the fence; after "and exit" nothing starts. It
   need not be finished first; what to time is the sign-in.
c. The other three start lines have no door and no fence; agents.sh is the same file in both pins.
d. With no login the pane shows pi's "No API key found for amazon-bedrock" and the watch takes the role for an idle one:
   a new message is rung once and refused, its inbox keeps it; after two hours idle the finish is typed once, refused.

## Findings

**LOW 1. `/login` alone is not enough.** With no login pi takes `--model opus` for amazon-bedrock's, and the running
session keeps that model after the login. If never fixed: the reviewer signs in, and the next prompt fails as before.
Run (a made-up key, saved by the same screen): `/model anthropic/claude-opus-5-6` mends the session; a new start takes
that model by itself. The start's opening words are to be typed again. The three lines are with the operator, whose
brief says `/login` alone, as docs/REFERENCE.md does.

**LOW 2, the builder's.** `fence.py --start` does not make `<state_dir>/pi-sessions/`, and the fence lets pi write its
presence there but not make the folder. If never fixed: in a project where pi never ran, the first fenced role is never
seen by the watch, which says each minute that it is due a start. Run. Ours has the folder.

## What was run

- The suite on a clone: 673 passed, 0 failed, 28 files of 28.
- The way back: the trial's tmux session killed as `--restart` kills it, the fenced pi ended at once.
- A request to localhost, as the browser's answer comes, reaches a program inside the fence.
- The pin's move: mishmeret/ differs between the pins by the mutate skill and its line in link_skills.py, so what
  own-pin-6df3db92-2026-12-24.md ran of the guard, land.py and the hand stands. Its rehearsal, run again on this commit:
  two commits and two landings from a worktree branched before the move, rc 0; the old pin reads the moved config; the
  new pin's four checks rc 0; launchd's line runs the pin that the config names; the hooks' answers the same.
- The lane check passes; main merges clean.

NOT RUN: a true sign-in, and whether pi can open the page from inside the fence; a model's work there with a true login;
a compaction; the night run; the ten minutes in which agents.sh refuses a second start (read).

Scripts: `.night/verifier-keep/fa/`; setup.sh makes the trial project, hand.sh its hand.
