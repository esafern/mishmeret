# The roles' window: title and name, with a project nickname (#1211): READY ONCE REVISED

notes/PLAN-WINDOW-TITLE.md at 55a8001f272103f613906ae4478038c8986c1414, one notes commit on main b827844; read at its
commit (`git show 55a8001:...`). The branch's head when the verdict went, 01d8a681b14bb5fa74ec6bfe3b7d5a8ed455cba6
(`git rev-parse builder-window-title`): two commits of the builder's state after it, the plan the same (`git diff
55a8001 01d8a68`: STATE-mishmeret-builder.md alone). Code read at main 9d6899c (main's mishmeret/ and tests/ the same
since, `git diff --quiet` rc 0). Probes in `<scratch>/wt/`.

## The case (R1)

The reviewer's words (#1201, #1202, #1205; 09:02 in the builder's pane) and today's state, read live (`tmux
list-windows -a`, `show-options`): girsa:0 "Girsa", mishmeret:0 "Mishmeret (tmux)" (both renamed by hand,
automatic-rename 0), norm:0 "claude" (automatic-rename 1); each session's set-titles on, its string "Girsa",
"Mishmeret", "Norm" (the operator's hand fixes, lost when a session is made again); the global set-titles off. The
configs: project "Girsa", "Mishmeret", "sefaria-citation-normalizer"; tmux_session "girsa", "mishmeret", "norm"; no
terminal key (tmux). The
case occurs.

THE MEASURE AS RUN (R6): the plan's prototype used `sleep` in the pane; the live hand fixes are item 2's own settings
with Claude Code running, and hold (mishmeret:0 above), as the reviewer saw ("looks good as per the screenshot"). Its
expansion re-run on a private tmux 3.8 server (`-S` a socket of its own, `-f /dev/null`, killed by that socket): the
string `a%Yb##c` shows as "a2026b#c" (NIT 1); the global allow-rename off.

## The design read

- Item 2 per session is right: the three configs share one tmux_conf (~/.tmux-agents.conf) and one tmux server (all
  three sessions at /private/tmp/tmux-501/default), so a global setting would give every project one title. term_new
  is the one place a session is made (no new-window in mishmeret/). The guard's tmux rule reads only kill verbs
  (role_guard.py:2764), so agents.sh's new lines pass it.
- Item 1: #1202 put "the project as it is, or a new optional key" to the reviewer, who chose the key. tmux_session is
  short too but an identity, in lower case ("norm"); not a second copy (R5).
- THE QUESTION, item 3's split: yes, the right reading. "Everywhere" is what a person reads; the identities are keys
  that code or another project matches - config.py:320 and :446 match `projects` keys against `project`, a message's
  sender `<project>/<role>` is how a reply is addressed. LOW 3 lists what item 3 leaves out.

## Findings

LOW 1 (the tests: the session's scope). "Three settings of that session alone" is the property that matters, the three
projects sharing one server; the test list asserts the session's own values only. If never asserted, a `-g` slip
passes and every project's window shows the last-started project's title. Asked: the private-server test also asserts
the global set-titles still off and set-titles-string unset, and a second session made by term_new keeping its own
string and name; the stub test asserts `-t <session>` in each call.

LOW 2 (the tests: the four alerts). Item 3 changes the titles at agents.sh:150 and :322, agents-morning.sh:93 and
:241; no test reads an alert's title (git grep of tests/ for each title: none). The night run's test already captures
osascript's arguments (tests/test_sessions.py:158) and asserts the text alone (:186). If never added, "each shown red
with its line taken out" cannot hold for these four: each line's mutation stays GREEN. Asked: a title assertion per
alert, the night run's in that test.

LOW 3 (item 3's list). Two labels a person reads are in neither list: board_server.py:825, the history page's title
"<project> history - <role>" (the reviewer's browser tab), and expiring.py:196, the calendar's name "X-WR-CALNAME:
<project>: what expires" (the calendar app). By "everywhere", both the nickname, with their tests; or each kept with
its reason. In the identity list beside board.py:1092: role_guard.py:3518 (the sender to another project). land.py:670
(the frozen copy's temp-folder prefix) is neither. If never fixed: the reviewer still reads
"sefaria-citation-normalizer history - ..." and "sefaria-citation-normalizer: what expires".

NIT 1. tmux runs the title string through strftime as well as formats: `%` is written `%%` beside `#` as `##` (above;
`a%%Yb` shows "a%Yb"). No project's name has one (0 of 3); a test row with `%` beside the `#` one.

NIT 2. "A nickname not text refused": an empty one passes config.py's `_typed` (:206-214, the type alone) and gives a
window " (tmux)" and a page " Board". Refused, or the project's name.

NOTE 1 (the pin move). Under a pin before the landing, a config with `nickname` refuses every tool call: f7c1d49's
config.py on a scratch copy of our config with the key, "unknown nickname" (rc 1); the guard through the shim, rc 2. The
push-and-pin skill's step 3 holds it ("lands with this bump, never before"); the plan's "Norm's config needs ... then"
could say "in the pin move's own commit", and the pin notice to Norm's operator says so.

THE VERDICT: READY ONCE REVISED - LOW 1-3 in the plan's tests and item 3; NIT 1-2 at the build; NOTE 1 at the plan's
next touch. No design question went to mishmeret-architect, so no answer to fold in.

R5 searched: tmux_conf (shared, so per session is right), tmux_session (an identity), term.sh for any other window or
title setting (none), config.py's FIELDS for a short display name (none).

## The revision at b741938 and the build at 25e2e90a6dd5 (#1219): READY TO LAND

The branch: 3655fa7 (the code, 13 files), 9fbd85c (the drill's manifest), 25e2e90 (the plan's build section) on
b827844; `git merge-tree --write-tree main 25e2e90` rc 0 (main f8bd316). Every run in `<scratch>/wb/`, on `git clone
-s` copies checked out at 25e2e90.

- THE REVISION, read once: LOW 1 in item 2 and the tests, LOW 2 in the tests, LOW 3 in item 3 (:825, :196, and
  role_guard.py:3518 in the identity list), NIT 1 in item 2, NIT 2 in item 1, NOTE 1 in "Not done". Each taken.
- R64, the plan's parts, each in the diff: item 1 config.py (FIELDS, OPTIONAL, the empty refusal, nickname(),
  MM_NICKNAME); item 2 term.sh's three lines after the respawn, `-t` each, `#` and `%` doubled; item 3 board_server.py
  (:598 page and mock-ups, :825), expiring.py :196, the four alerts, the identities unchanged (:599, :193, board.py,
  role_guard.py untouched); item 4 WezTerm's branch untouched; item 5 REFERENCE.md (the field, the project's row, the
  terminal section). Files and tests as listed; the alerts held as the build section says (below). Nothing owed.
- THE GATE: `land.py gate --tree <copy>` from this worktree (f7c1d49's land.py): exit 0, "415 passed, 3 warnings".
- THE MUTATIONS, re-run: the drill on a frozen clone of 25e2e90, `--only notes/window-title/mutations.json`, 2
  workers: baselines "selections 8 ... red 0"; "rows 18: RED 18, GREEN 0, apart 0, EXIT 0, faults 0, timeouts 0".
  Each RED on its own test (the run's json): n1-n3 the nickname config test, n4-n6 the Board and history titles' test,
  n7 the calendar's, t1-t7 the stub test (test_each_terminal_step_makes_its_terminals_own_call), a1-a4 the source
  check (test_every_alerts_title_names_the_projects_nickname). LOW 1's real-server half: t3 (the title string `-g`)
  alone on `tests/test_term.py -k first_pane`, on its own copy: RED, "assert 'project-b' == 'project-a #1 at 100%'" -
  the second project's title on the first's session, the case LOW 1 named; the same unmutated, 1 passed.
- THE CASE, RUN as agents.sh runs it (case.sh): 25e2e90's term_new under /bin/bash 3.2 (agents.sh's shebang; the tests
  run the PATH's bash 5.3), then the roles' tmux_conf sourced (agents.sh:201-202's load_tmux_conf), on a private server
  (TMUX unset, TMUX_TMPDIR its own, killed by its socket); two sessions; in the first pane a program that sets its pane
  title and asks a rename (`\ek...\e\\`): norm - set-titles on, title "sefaria-citation-normalizer #1 at 100%" whole,
  window "Norm (tmux)", automatic-rename 0, the pane's title the program's; mishmeret with MM_NICKNAME empty - window
  "Mishmeret (tmux)"; the global set-titles off, its string tmux's own, allow-rename off. Both bashes double alike
  (`An #1 project at 100% & co` to "An ##1 project at 100%% & co", 3.2.57 and 5.3.20).
- THE GUARD READS THE NEW LINES: role_guard.mask over term.sh at main and at 25e2e90 (f7c1d49's guard), the command
  words after term_new kept: 21 of 22 at main, 25 of 26 at the build (the 4 new lines read); the one masked, the same
  `for` inside term_capture's quoted Python, in both.
- LOW 2's three alerts held by a source check, not run (no test reaches a finished session's alert, the watch's, or
  the 06:00 reminder): the build section says so. Their mutations a2-a4 RED on it. A fifth alert with $MM_PROJECT
  fails it (len 4). Accepted: the night run's is run, the others are one variable each.

THE VERDICT: READY TO LAND at 25e2e90a6dd59dc123c9cf0e5edb14c3c64b4ec4 (the branch then c474483, the builder's state
after it alone). No finding.

R54: mishmeret/ +20 (30 added, 10 removed); tests +104 (111 added, 7 removed). R5: config.nickname() is the one
reader the three Python places share; the shell's MM_NICKNAME from it.

## Scratch

`<scratch>/wt/` (the plan's probes: proj/, board/, tx/) and `<scratch>/wb/` (f/ the frozen clone, g/ the gate's, mu/
t3's, runs/, drill/, case.sh, tt/ its server's folder - the server killed).
