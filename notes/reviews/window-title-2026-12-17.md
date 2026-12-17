# The roles' window: title and name, with a project nickname (#1211): READY ONCE REVISED

notes/PLAN-WINDOW-TITLE.md at 55a8001f272103f613906ae4478038c8986c1414, one notes commit on main b827844; read at its
commit (`git show 55a8001:...`). The branch's head when the verdict went, 01d8a681b14bb5fa74ec6bfe3b7d5a8ed455cba6
(`git rev-parse builder-window-title`): two commits of the builder's state after it, the plan the same (`git diff
55a8001 01d8a68`: STATE-mishmeret-builder.md alone). Code read at main 9d6899c (main's mishmeret/ and tests/ the same
since, `git diff --quiet` rc 0). Probes in `<scratch>/wt/`.

## The case (R1)

The reviewer's words (#1201, #1202, #1205; 09:02 in the builder's pane) and today's state, read live (`tmux
list-windows -a`, `show-options`): girsa:0 "Girsa", mishmeret:0 "Mishmeret (tmux)" (both renamed by hand,
automatic-rename 0), norm:0 "claude" (automatic-rename 1); each session's set-titles on, its string "Girsa", "Mishmeret", "Norm" (the
operator's hand fixes, lost when a session is made again); the global set-titles off. The configs: project "Girsa",
"Mishmeret", "sefaria-citation-normalizer"; tmux_session "girsa", "mishmeret", "norm"; no terminal key (tmux). The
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

## Scratch

`<scratch>/wt/`: proj/ (a config copy with the key, the shim and guard stand-in), board/, tx/ (the private server's
socket folder, the server killed), the outputs.
