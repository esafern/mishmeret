# The roles' window: the project's name in the terminal's title and the tmux window

## The case

The reviewer, in mishmeret-operator's pane (2026-12-17 08:50-08:58; #1201, #1202, #1205): "the window name should say
Mishmeret (tmux). do that in agents.sh"; "the bottom left says mishmeret in bright blue, which is fine. the outer
window still says Claude Code (tmux) in grey. that should change", "same for girsa", "same for norm"; on a screenshot
of the operator's hand fixes, "looks good as per the screenshot". In mishmeret-builder's pane (09:02), on the two
questions #1202 and #1205 left open: "use (tmux) the way Mish has it. yes, create a nickname for projects that are too
long - so use Norm everywhere except the outer top title in grey, which has the full proj. name".

TODAY, read by mishmeret-operator (#1201, #1202): agents.sh makes the roles' tmux session in term.sh's term_new, and
sets neither a title nor a window name. The window takes the running program's name, "claude" (tmux's
automatic-rename): mishmeret:0, girsa:0 and norm:0 each read "claude". tmux sets the outer terminal's title only with
`set-titles on`, which the config's tmux_conf leaves off, so iTerm2 keeps "Claude Code" and shows "Claude Code (tmux)",
"(tmux)" being iTerm2's own job name. The operator's hand fixes (set-titles on, set-titles-string, rename-window) are
lost when a session is made again. The third project's `project` is "sefaria-citation-normalizer", too long for a
window name; the reviewer calls it Norm.

THE PROTOTYPE (a copy of term.sh with item 2's three lines after the respawn; term_new run on a private tmux 3.8
server, TMUX_TMPDIR its own, TMUX unset, killed after; MM_PROJECT "sefaria-citation-#normalizer", MM_NICKNAME "Norm";
then `sleep 3` typed into the pane): `show-options -t ex set-titles` "on", the server's global set-titles still "off";
the session's set-titles-string `"sefaria-citation-##normalizer"`, expanded `#{T:set-titles-string}` to
"sefaria-citation-#normalizer"; the window `#W` "Norm (tmux)", automatic-rename 0, while the pane ran `sleep`. The
config's tmux_conf (~/.tmux-agents.conf) sets neither set-titles nor allow-rename.

## The design

1. A NICKNAME. The config gains an optional `nickname`: the project's short name, shown wherever the project is named
   to a person, but the terminal's title. Absent, the project's name; an empty one refused at load (NIT 2: a window
   " (tmux)"). config.py's FIELDS and OPTIONAL gain it, and its shell lines gain MM_NICKNAME, the nickname or else
   the project.
2. THE SESSION, IN term_new (tmux only). After the session is made, three settings of that session alone (`-t`,
   never `-g`: the three projects share one server and one tmux_conf - LOW 1): `set-option -t SESSION set-titles on`,
   `set-option -t SESSION set-titles-string <the project>` (the full name; tmux reads `#` as a format and `%` as
   strftime's, so each is written doubled, `##` and `%%` - NIT 1), and `rename-window -t <its first pane> "<the
   nickname> (tmux)"`, which also turns automatic-rename off for that window. The status bar's session name
   (tmux_session, the blue "mishmeret" at the bottom left) is unchanged: the reviewer called it fine.
3. EVERYWHERE ELSE THE PROJECT IS SHOWN, THE NICKNAME: the Board page's title (board_server.py, "<nickname> Board"),
   a finished session's history page's title (board_server.py :825, "<nickname> history - <role>"), the calendar's
   name (expiring.py :196, "<nickname>: what expires") - LOW 3 - and the four alerts' titles (agents.sh :150 and
   :322, agents-morning.sh :93 and :241). The project's name stays where it is an identity, which code or another
   project matches: the Board's `projects` keys (config.py :320, :446) and a message's sender (board.py :1092,
   role_guard.py :3518), expiring.py's calendar host (:193, the events' UIDs), the history tab's target
   (board_server.py :599), the ref hook's and the time check's comments.
4. WEZTERM: untouched. Its window is a workspace named by the session; it has no counterpart asked for.
5. DOCS: docs/REFERENCE.md's config table gains `nickname`; the terminal section says what the session sets.

## Files

mishmeret/config.py, mishmeret/term.sh, mishmeret/board_server.py, mishmeret/expiring.py, mishmeret/agents.sh,
mishmeret/agents-morning.sh, docs/REFERENCE.md, tests/test_term.py, tests/test_config.py, tests/test_sessions.py, and
the Board's and the calendar's title tests where they are.

## Tests

- term_new under the tmux stub: the three calls, in order, after the respawn, each `-t <the session>` (LOW 1); a
  project name holding `#` and `%` written `##` and `%%` (NIT 1).
- On the private tmux server (the existing V144 test's form): after term_new the session's set-titles is on, its
  set-titles-string the project, and the window's name "<nickname> (tmux)" - still so after respawn-pane; the
  server's global set-titles still off and its set-titles-string not the project; a second session made by term_new
  with another project keeps its own string and name, and the first keeps its (LOW 1).
- config's shell lines: MM_NICKNAME the nickname, and the project with none; a nickname not text, or empty, refused.
- The Board page's, the history page's and the calendar's titles the nickname, and the project's with none.
- The alerts' titles (LOW 2): the night run's in tests/test_sessions.py's osascript capture; agents.sh's two by the
  same stub where a test reaches them.
- Each shown red with its line taken out.

## Not done, named

- Sessions already running keep their names until made again (the operator's hand fixes hold till then). Each project
  takes it at its next start after its pin moves past the landing; Norm's config gains `"nickname": "Norm"` in the pin
  move's own commit, never before (its operator's): an older pin's config.py refuses the unknown key, and with it
  every tool call (the verifier's NOTE 1; push-and-pin step 3).

## The build

BUILT 3655fa7, as items 1-5. Two places the plan left open: the private-server checks are a helper the V144 test
calls on its own server, under its skip - a new test's own `pytest.skip` was refused by the lane check, which takes
an added skip only on the reviewer's words; and three of the four alerts are held by a source check (every alert
title in agents.sh, agents-morning.sh and agents-lib.sh names $MM_NICKNAME, four of them), since no test reaches
them; the night run's is run (tests/test_sessions.py, its osascript capture: each alert shown titled "Ex: the night
run"). MUTATIONS (notes/window-title/mutations.json, guard-measure's mutate.py on copies; the selection `-k "nickname
or each_terminal_step or first_pane or every_alerts_title or answered_by_a_notice"` over tests/test_config.py,
test_board.py, test_expiring.py, test_term.py, test_sessions.py): the baseline passed, 18 rows, each RED. The `-g`
rows (t2, t3) are RED on the private server's test alone too, and a1 on the night run's alone. The suite at 3655fa7:
"1 failed, 414 passed" - the drill's manifest did not name the new file; 9fbd85c adds its entry (`--because "Board #80
A"`), and the drill run on it alone from a frozen clone of 9fbd85c: "rows 18: RED 18, GREEN 0, apart 0". The suite at
9fbd85c: "415 passed in 331.43s".

## The review

mishmeret-verifier's #1217 on 55a8001: READY ONCE REVISED (notes/reviews/window-title-2026-12-17.md). Its two
questions answered: item 3's split is the right reading; the tests missed LOW 1-2, NIT 1-2. Each taken above: LOW 1
in item 2 and the tests, LOW 2 in the tests, LOW 3 in item 3, NIT 1 in item 2, NIT 2 in item 1, NOTE 1 in Not done.
- Measured on macOS's iTerm2 alone; another terminal may show the title otherwise.
