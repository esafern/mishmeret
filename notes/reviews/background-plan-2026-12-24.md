# The plan's review: roles in Claude Code's background sessions (notes/PLAN-BACKGROUND.md)

2696c29f164cf235a6f124eeaaf002bab6d61e01 (builder-background, its first commit, on main 80be529; mishmeret-builder's
#2346, on the reviewer's answer to Board #6, 2026-12-24). It takes the place of PLAN-NO-TMUX.md (no-tmux-2026-12-02.md
here). The plan's review, once. The builder builds meanwhile; the findings go into the build.

Verdict: **READY ONCE REVISED**. Five MEDIUMs, two LOWs, five NOTEs. The design holds: a place for a role, and one home
for each step's forms.

## Does the case occur?

Yes, and the reviewer ordered it. The hung `tmux send-keys` is #251's, 16 h 26 min, read there. The stop of 2026-10-11
17:51 is in role_guard.py's own comment. term_new starts no WezTerm window, and the watch only tells of a role outside
its pane: both read in the scripts at main.

## What was run

Two placeholder sessions of Haiku, user settings alone, no hook of Mishmeret's, nothing typed into either, both stopped
and removed (pin12/visit.py, visit.out):
- The daemon was started from this role's own shell, which holds this role's CLAUDE_CODE_AGENT. A session with `--agent
  vp-role` printed `vp-role`. The plan's sentence "Claude Code sets it" holds.
- A session standing at a permission dialog: the mark is nowhere in what the attach writes, so in_prompt's rule reads
  "?", and nothing would be typed into the dialog.
- The same screen's words are not in the stream as words (MEDIUM 3).
- The daemon is its own process group, its parent 1 (`ps`, the builder's daemon).

## MEDIUM 1 - the scripts speak to the reviewer by typing into the pane; for `bg.<role>` that is the session's prompt

start_role says why it starts nothing with `term_send "$1" "echo '...'"` (agents.sh:135, :164). With `term_send` typing
into a background session, the line at :135, "its last session is still running elsewhere", goes to the very session
that runs, as the reviewer's words. The plan makes it the usual path: a window closed stops no role, so `bash agents.sh`
is run again with the roles running, and its last loop calls start_role for each role not on call. Two sentences are
false there too: "its pane says why" (:331, :394), since no pane holds the words of a `claude --bg` that failed (an
untrusted folder: rc 1 and a sentence, measured 12-02).
If never fixed: each reopening of the window costs every running role a turn on a line that is not the reviewer's, and a
failed start says nothing anywhere.
Asked: a background start's words, and `claude --bg`'s own on a failure, go to next.log and the caller's output, never
through term_send. A test with a `claude` stub: the window opened again over a running role, nothing typed.
The window's pane is tagged for the role as well, so one role has two places. Say which one pane_for_role, term_list's
loop (:455 on) and term_pane_of_pid each give; the plan's item 3 names neither of the last two.

## MEDIUM 2 - a stop cuts a turn that `/clear` waits for

In a pane, a `/clear` typed at a session that has just taken new work stands behind its turn (Claude Code's queue, not
run here). `claude stop` does not wait. The plan's rule, "the session to stop must be the one that said the sentence",
holds for that session too: a ring or a prompt in the pause is the same session, working again. What stands the close
down is board_hook alone, and by the plan it finds its place by the session's `kind`: a `claude agents` read at each
prompt, which can fail (role_sessions.Unreadable). Its fault leaves the file, by its own docstring. Between the last
read of the file and the stop stand a visit of about a second and MM_NIGHT_GAP.
If never fixed: now and then a role is stopped in the middle of the work it was just given.
Asked: (a) board_hook takes away `closing/bg.<role>` by the session id in the file, as it compares today, with no list
read; (b) the stop goes only to a session that role_state calls idle (busy with its turn ended counts as idle there),
read after the prompt is read, with the file read once more just before. The night run's close_in has no close file:
(b) is all it has.

## MEDIUM 3 - what an attach writes is not a screen: its words stand apart

The plan's item 3: "a capture is the visit's screen". The attach places words by column: a role's message came as
`The ESC[7G command ESC[15G printed ESC[23G one`, the dialog's as `Do ESC[5G you ESC[9G want` (spaces added here). The
prompt's own rule still works, since it asks only what follows the mark. But the night run and the morning look for the
closing sentence in a capture (agents-morning.sh:489, :672, READY_LINE): on these bytes it is never found, and a visit
has one screen, not the 200 lines asked.
If never fixed: the night run leaves every finished background role open.
Asked: those two ask said_ready, the transcript's own reader, as a pi role's branch does on the same line (R5). Then a
capture's one use for a background place is the prompt.

## MEDIUM 4 - `--restart` with the window closed restarts nothing

The kill stands inside `if term_has "$SESSION"` (agents.sh:455-457). With no window and the roles running in the
background, `--restart` goes past it, finds each role live and starts none. `bash agents.sh --restart --no-fence` is the
way back when the hand is down.
If never fixed: the reviewer runs the way back and the roles still cannot write.
Asked: the background roles' stop outside that `if`, each waited for until the list no longer has it (the architect's
2.2), before the first start. A test with the window closed.

## MEDIUM 5 - the path that the case is for is under NOT MEASURED

Every start, ring and finish with no terminal is the watch's, launchd's job. The plan's measures ran from a shell.
What launchd changes: PATH, no TERM (my visit set one for the attach; the plan does not say it does), and launchd ends
what is left of a job's process group when the job ends, some seconds after the start. The daemon has a group of its
own, so it most likely lives (inferred, not run).
If never fixed: the first project to turn the key on finds out.
Asked, before the build's check: a start, a ring and a finish by `agents.sh --watch` under `env -i` with the plist's
PATH (R26). Before any project turns the key on: the same from a placeholder job of launchd's own, and a look a minute
later.

## LOWs

- LOW 1. WORDS TYPED AT A VIEW THAT WAITS. While `view ROLE` waits for the next session, what the reviewer types stays
  in the pane's input, and the next attach reads it: a "yes" meant for the session that ended answers the one that
  begins. Not run. Drop the input before each attach (termios.tcflush), and let ^C end the view.
- LOW 2. THE VIEW'S POLL. One `claude agents --json` cost 0.17 s of CPU here (0.09 user, 0.07 system). Five views that
  ask each second hold most of a core on a machine in low resource mode today. Ask every ten seconds or more.

## NOTEs

- NOTE 1. The guard. The plan names `claude stop`, `rm` and `attach` for the reviewer's question; background.py's own
  `stop`, `type` and `start` belong in it, since a rule on `claude` alone does not see a Python script. Typing into
  another role's pane by `tmux send-keys` is not refused today either; its kill is.
- NOTE 2. The budget meter and a corner's context are written by the status line, when it is drawn. Whether it is
  drawn with nobody attached is not measured; the stop at 97% (#164 A) rests on it.
- NOTE 3. `claude update` in the night run: a daemon that lives on keeps its version and its spare processes, so the
  next start may not be on the new one. Not measured.
- NOTE 4. A row just begun has no pid and no status (seen: `state` "working", `pid` null). role_info gives "- <id> -":
  not absent, so nothing is started twice; the watch then says "its session could not be read".
- NOTE 5. The shipped skill mishmeret-sessions says how roles start, in panes; it is not in the plan's Files.

## The first review's findings (no-tmux-2026-12-02.md)

MEDIUM 1, the copy: closed by the design; its rule stays at a start and at `--resume` (items 4, 7). LOW 1, the
keep-alive: gone from the code, read. NOTE 1, the pid and not the state: the one reader asks without `--all`. NOTE 2,
the daemon's whole environment: the plan's last list says it of the overrides, and Q&A #10 of PATH.
