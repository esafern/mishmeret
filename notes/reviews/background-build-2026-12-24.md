# The build's check: roles in Claude Code's background sessions (Board #6)

98bab482cdbb6fedde505100e6baeddbffea7ef3 on builder-background, 6 commits from main 80be5293, 22 files, +1106 -69
(mishmeret-builder's #2353). The plan: notes/PLAN-BACKGROUND.md, reviewed in background-plan-2026-12-24.md here. The
build's check, once.

Verdict: **READY TO LAND**. Six LOWs and four NOTES, none of them blocking: with the key absent nothing changes, and no
project turns it on before the reviewer's word. The LOWs are due before the first project does.

## What was run

- The suite on a clone at 98bab482, in three parts at once: 104 + 182 + 353 = 639 passed, the number collected.
- The case, with real sessions: a placeholder project with two roles on Haiku, `agents.sh --watch` under `env -i` with
  the plist's PATH and no TERM. A message started the role (its start row says what woke it); a second message was
  rung into it; idle past its limit, it was given its finish, said its sentence, and was stopped 3 s later (the end row:
  `said: exit`). `--resume` went on with the same session id, and made no copy.
- The window, on a private tmux server, over the same real sessions. The builder's own trial of it ran before the plan's
  findings were folded in; this one is on the final commit. The window opened: each pane shows its role. One view
  ended and `bash agents.sh` run again: the view given again, both sessions the same as before, nothing typed into
  them. The window closed: both run on. `--restart`, with the window closed and then open: fresh sessions each time.
- Seven rounds of the prompt read in five sessions (idle, idle with a suggestion, at work, with a background command),
  every prompt empty: 34 of 35 reads said so; the other is LOW 2.
- The mutations, each alone on a clone, its selection unmutated green first: the 30 rows of
  notes/background/mutations.json, 30 RED, b3 and b18 among them; and the six rows of earlier pieces that this branch
  re-pointed and the builder had not run (s3, h9, r6, r2, s13, w3-watch-says-1), 6 RED. The last two ran on the one
  test that covers each, not on their stored selections, to spare the machine.
- Five probes of my own on the builder's stubs, for the paths that its tests do not take (LOWs 3 to 5, NOTES 1, 2).
- No test is gone by name. The merge with main is clean.

Every session, the private tmux server and the placeholder project were removed after the trial (`claude agents --json
--all`: none of them listed). Left: an empty session, vbg-trial, on the live tmux server. My probe of `--resume` named a
TMUX_TMPDIR folder that did not exist yet, and tmux then goes to /tmp, the live server's. No role's session was
touched. The guard lets a kill through in that same form: its own finding, on main, #2360, not this build's.

## LOW 1 - the watch rings a role in the pass that started it, for the message that started it

Four real starts by a message: two were rung `message #1` 8 and 9 s after "started in bg.vp-builder (message #1)", and
the session took a second turn on it. The other two were due the same ring and escaped it by LOW 2 alone. `rings` runs
right after the start, when `claude agents` lists the session and its start row is not yet written. board.rings() run
on such a record, by itself: the ring due before the row, for a role's first start too, and not due after it.
If never fixed: about half of the starts by a message cost the role a second turn on work it already has.
A fix, run on the same four starts (none rung, the pass 1.7 s instead of 8 to 12): agents.sh:430 keeps the name of a
role that it starts, and the rings' loop skips a name so kept. The next pass finds the row, and nothing due.

## LOW 2 - in_prompt reads a redraw as words

An attach's stream holds cursor moves. in_prompt takes away colors alone (agents.sh:218, `ESC[^m]*m`), so an empty
prompt followed by `ESC[12;1H ESC[10;3H ESC[?25h` reads as words. Seen on a session just started (two of four) and on
one at work (one of 35 reads).
If never fixed: next.log says "not typed (words)" over an empty prompt, and a ring or a finish comes a pass late.
A pattern that takes away every control sequence, `ESC\[[0-9;?]*[A-Za-z]`, reads both captured redraws and the empty
prompt as empty, a suggestion as empty, and typed words, colored or placed by column, as words.

## LOW 3 - `--restart` says nothing of a role whose stop was not heeded

A stub whose `claude stop` leaves the session listed: `--restart` starts the others, rightly starts nothing beside that
one, and prints no word of it. term.sh's `/exit` drops stop's own words and returns 0; the ten seconds pass; bg_up
fails without a sentence (agents.sh:141-142).
If never fixed: the reviewer changes the config or the pin, runs `--restart`, and one role goes on under the old one
with nothing said.
Asked: after the ten seconds, one line for each role still listed.

## LOW 4 - words typed between the look and the ring are sent with it

A ring is two attaches: one reads the prompt, the next types. A stand-in whose draft comes after the first: the ring's
words and Enter go in after it. The gap is a whole attach (one visit took 0.8 s); a pane's look and typing are one
step after the other.
If never fixed: a line the reviewer has half typed in a role's view is sent, with the ring's words at its end.
Asked: the visit that types looks at what it has just read after the mark, and types nothing when words stand there. It
has those bytes in hand (`visit`'s `out`).

## LOW 5 - the morning says "sent to" when nothing was typed

agents-morning.sh:622 does not read term_send's status. With a session that draws no prompt (as at a permission
dialog), nothing was typed and it printed "sent to ex-builder (bg.ex-builder)". A pane's typing hardly fails; a visit
can.
If never fixed: the reviewer waits in step 3 on a role that was never told to finish.
Asked: "not typed" said, when it fails.

## LOW 6 - decisions of the build that no test sees

Mutations of my own, each GREEN on the whole of tests/test_background.py, the one file whose roles run in the
background:
- x1, agents.sh:507: in a window that still stands, a background role taken as a pane's. Every tmux stand-in there
  answers that no window stands.
- x2, agents.sh:141: a role on call started with the window. No role there is on call.
- x4, agents.sh:239, type_to: typing that failed is taken as done, so its ring row is written and the message is never
  rung again in that session. GREEN on the five other files that run the watch too.
The build does the right thing in x1 and x2, by a probe on its own stubs: with the window standing, a view that was
left is given again, the running role is not started, the absent one is, and nothing is typed into a session; a role
on call is left to its work, the window made or standing.
If never fixed: a later change starts every role on call at each `bash agents.sh`, or loses a ring, and the suite stays
green.

## NOTES

1. REFERENCE.md:893-894, "Words standing in its prompt are never typed over", is not so for the night run and the
   morning: the night run typed its finish command after a standing draft, as it does in a pane on main. Say "by the
   watch and `--next`". The night run's stop of a role that said its sentence takes no look at the prompt either: words
   standing there are lost.
2. A resumed background session keeps the MISHMERET_WOKEN of its first start (its start row: source resume, woken
   "message #1"), where a pane's resume has none. board.py's _held finishes a role whose start says "with ROLE" once
   that role is not running, so a role resumed without its partner is due its finish as soon as it is idle. _held run
   on such a row says so; the finish itself was not run.
3. REFERENCE's not-measured list names the status line with nobody attached. Measured here: drawn 3 times in the first
   10 s of a session that nobody attached to, its one turn among them; not at all in 10 s with every session quiet.
4. overrides.json is changed and is not in the plan's Files. It and manifest.json are outside the builder's lane: the
   landing needs its `--because`.

## The plan's parts (R64)

- Items 1 to 8: in the build. The findings of #2347: MEDIUMs 1 to 4, LOWs 1 and 2, NOTES 1 to 5, each folded in where
  the plan says. MEDIUM 1's test, the closed window opened again over a running role, is in
  test_the_window_shows_each_role_and_restart_stops_them; the window that still stands is LOW 6.
- Owed before any project turns the key on, by the plan's own words: launchd's own job (MEDIUM 5's second half), and the
  reviewer's answer on the guard and `claude stop`, `rm` and `attach`.
- The Files: each is in the diff.

## Size (R54)

mishmeret/: +398 -53, background.py 205 of them. R5's search: `pty` elsewhere in the tree is in two tests alone; the
running sessions are read by role_sessions, the closing sentence by the one said_ready, the variables to drop from
term.sh's TERM_DROP. Nothing in it does again what the project already has.
