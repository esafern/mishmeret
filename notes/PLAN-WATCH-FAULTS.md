# Plan: the watch faults, the Board's links, one text and one doorbell (#47, O06, #117, #123, #124-#126)

One round, on the reviewer's word through mishmeret-operator: the watch faults ("5a - next", #105), with #117 (the
history links, Board #35 B), #124 and #125 (the reviewer: "go. and the guard enforces it. mid-turn sendmess only
when the message is marked URGENT:" and "brief tells all roles the rules to follow"), #126, and #123's fault (the
reviewer's "yes", 2026-12-08). Four parts, each with its own tests; a finding on one part holds the others' landing.

## The case

- W, THE WATCH (mishmeret/agents.sh, board.py), three faults on the record, none fixed:
  - W1, O06 (the operator's log): `_new_work` counts an answer to a role's item written after its last start row, and
    never looks at that session's end. An answer that came while the role ran starts it again once after it finishes:
    the operator's sixth session was started 50 s after its fifth ended, for Board #12, answered during the fifth.
  - W2, #47: `git diff | more` stood in a pane; git had exited and the pager ran on. tmux's `pane_current_command`
    named the shell (why - the pipeline's group leader gone - is not measured), `at_shell` passed, and the start line was typed into the
    pager.
  - W3, #47: `start_bounded` writes its ten-minute stamp before the start and never reads the start back; the watch's
    `case` logs 0 and 3 alone. The lost start said nothing and blocked every pass for ten minutes.
- L, THE BOARD'S LINKS (#117; the reviewer's B on Board #35; girsa-ui-steward's #5888 and #5891 answers):
  - L1: `--accent` (#3a6596 light, #86a8d2 dark) colors `.links a` alone. Every other link is the browser's blue,
    1.91:1 on the dark `--bg` #161719; visited #551a8b, 1.63:1. B: `--accent` #0b57d0 light, #6ab0ff dark, for every
    `a`, visited the same, hover an underline and no color change.
  - L2: the history page (`/history/<role>/<session>`) is plain text, so it has no title.
  - L3: each history link opens a new window (`target="_blank"`).
  - L4: every Finished-sessions row with a session shows "whole message"; on Mishmeret's Board 23 of 24 answer 404
    (V93), sessions before #74 and one pi session.
- F, A BOARD WITHOUT THE SESSIONS PART (#123, #126; the citation normalizer, board part alone, no watch):
  - F1: the page loads and `/api/board` fails: board_server.py's `last_prompt` -> role_usage.project_dir():34 ->
    `config.load().get("transcripts")`, which raises "this project's config has no sessions part".
  - F2: `board.py send` to a pi role prints "send nothing more - the watch rings it" (board.py:1425) where no watch
    runs; a role that follows it waits for ever.
  - F3: every board.py command there ends "your corner (never set): '' - set it if it moved".
- M, ONE TEXT AND ONE DOORBELL (#124, #125): every message goes on the Board, and a Claude Code role is also sent
  a SendMessage copy by hand; nothing checks the two match. The watch rings only a message whose sender or
  receiver runs pi (`rings()` passes `pi` to `_new_work`). On Mishmeret's record (its four transcript folders, read
  2026-12-08, one per tool_use id - each call is in its transcript twice, the architect's catch; the first count,
  1,443, was doubled): 706 SendMessage calls - builder 422, verifier 155, operator 108, architect 21; none begins
  "URGENT:". Read again at 23:24 (709, three of this round's own since), case-sensitive (`re.match(r"\s*message
  #\d+", message)`): 119 begin "message #N", 42 "COPY", 548 neither (the architect's and the verifier's 116 at the
  first read; my first 123 was case-insensitive). The verifier's split (V98 LOW 1): 306 went to Girsa's roles by
  exact name and pass item 12; the other 400 are refused - the rule's intended cost. The architect's match against the Board: of 345 since the first Board message, 255 resemble
  no Board message - verdicts, findings, LANDED notes that die with the receiver's session - the rule's main gain.

## The architect's answers (notes/design/watch-faults-2026-12-08.md, main 6117c02; message #129)

- Q1, THE POINTER: `URGENT: message #N`, N on this project's Board, sent by this role to the SendMessage's `to` by
  that role's exact name, not yet done, its own text beginning "URGENT:" (board.messages(), board.unacted()); the
  text after the pointer free. Read `message`, never `content`. A bare notify_when_idle call has no pointer: refused.
  Conditions 1-4.
- Q2, THE SIGNAL: not the launchd file (installed is not ringing: 11 passes of "board.py due failed" with the job
  installed; a night run stops the watch). The rule holds while `<state_dir>/rings.txt` was modified within 180 s (a
  named constant). The watch writes rings.txt only when `board.py rings` succeeds. state_dir read in the main clone.
  The texts follow the same signal. Conditions 5-8.
- Q3, THE PASS: Girsa's watch is on (Board #389 A, started girsa-builder at 22:12:51); its pin has no ring. Pass only
  the exact name of a role of a project in `projects` (config.other_project()); every other address - uds:, a
  session id, bridge:, a prefix, an unknown name - is this project's. A scaffold: written beside it, it comes down
  when each project in `projects` pins this piece. Conditions 9-11.

## What changes

1. W1: `_new_work` counts an answer only after the later of the last start and that session's end row. Messages are
   unchanged: an unacted message stays work. Test: O06's order (start, answer, end, the /clear session's start and
   end left out as empty, none running) starts nothing; an answer after the end still starts it (V98 NOTE 4).
2. W2: term.sh's `term_cmd` reads, for tmux as for WezTerm, the process in the foreground of the pane's tty
   (`#{pane_tty}`, `ps -o stat=,comm= -t`, the `+` row). A pager behind an exited git is that process. Test: a pane
   whose foreground is a pager is not at its shell (a test tmux server, as tests/test_sessions.py's).
3. W3: `start_bounded` reads the start back: within 15 s the pane must leave its shell. If it does not, the stamp is
   removed and it returns 4 ("typed, not started"). The read-back follows start_role's 0 alone: its 1 (an `echo`
   typed, nothing started - still running elsewhere, pi's guard missing) keeps the stamp, so the echo is typed every
   ten minutes, as now. All three callers say each code: the watch (2, 3, 4, other), a role started by name, and
   --next (agents.sh:254), which today says "started again" for any code but 2 and 3 (V98 LOW 2).
4. L1: one rule in the Board page and the mock-ups page: `a, a:visited { color: var(--accent) }`,
   `a:hover { text-decoration: underline }`, `--accent` #0b57d0 / #6ab0ff; `.links a` drops its own color.
5. L2: `/history/...` answers HTML: the text escaped in a `<pre>`, both themes, title "<project> history - <role>,
   session of <YYYY-MM-DD HH:MM>" - the config's `project`, as the Board's own title ("Mishmeret history" here,
   Girsa's name there: V98 NIT 1); the time its first section's header (finish_hook.py:58's form).
6. L3: every history link opens in one named window, `target="<project>-history"`, without rel="noopener" (whether a
   browser reuses a named window under noopener is not measured; dropping it removes the question, and the page is
   the Board's own, same origin). At the build, two history-link clicks
   in the reviewer's browser show one window, its title changed (V98 NOTE 8).
7. L4: `board_view` marks each row whose session has a history section - each role's file read once per view
   through finish_hook.history_file, its session ids from the section headers - and `hist()` shows "whole message"
   for those alone (V98 NOTE 7).
8. F1: `role_usage.project_dir()` returns None when the config has no sessions part (pi_dir() already does,
   role_usage.py:446). Test: `/api/board` on a config with the board part alone answers 200; red without the fix.
9. F2 and M's wording (condition 8): `board.py send` prints, for this project's role, "the watch rings it into
   <role>'s session when idle, or starts it" where the signal (item 12's `ringing()`) holds, else "no watch here: ask
   the reviewer to say \"inbox\" to <role>". To another project's role, the copy line as now, headed "message #N on
   P's Board" (condition 11).
10. F3: a corner never set says "your corner is not set - set it: ...".
11. M, the ring: `rings()` rings every idle running role for its new work - any message, any answer - not only pi's.
   agents.sh writes rings.txt under a temporary name and moves it into place only when `board.py rings` exits 0
   (condition 6).
12. M, the guard: `board.ringing()` - `<state_dir>/rings.txt` modified within RINGING_WITHIN = 180 s, a relative
   state_dir taken from the main clone (start_reading_report.main_clone moved into config.py for both callers, the
   rule written once: V100 NIT A), not the
   session's root, so a session in a worktree reads the file the watch writes (V98 NOTE 7, the architect's condition
   7); False with no sessions part (condition 5). `message_refusal(role, tool_input)` in check(), for a role's
   session while ringing() holds: a SendMessage passes when `to` is the exact name of a role of a project in
   `projects` (the scaffold, its removal written beside it), or when `message` begins `URGENT: message #N` and N
   passes all five checks; else refused, naming the check that failed and teaching the two steps (condition 2). A
   probe settles which input shape the hook receives, and the tests use it. Each of the five checks, the pass and
   the signal shown red with it out, and a pointer to a message already done. It goes in guard-measure's rules.py
   LEFT_OUT (not a Bash rule): outside the lane, on the reviewer's words.
   THE KEEP-ALIVE (V98 MEDIUM 1): the mishmeret-sessions skill's keep-alive is a SendMessage from the operator whose
   first word is KEEPALIVE (role_usage.PING); Girsa's record holds 973 by girsa-operator (the verifier's count).
   Refused, each would be a refusal row and a cache gone cold. It passes: from the config's operator, `message`
   matching role_usage.PING, one line of at most 200 characters - it goes to an idle role (keepalive_due.py names
   it) and cuts into no turn. Moving it to the ring is not taken: the ring types into the pane, a user's turn, where
   the keep-alive's answer is `board.py status --still`. Shown red: another role's KEEPALIVE, a long or many-line one.
   Its refusal says the limit, 200 characters (today's form is 184-193: V100 NOTE B).
13. M, the words (#125, condition 3): the four briefs' SENDING lines (notes/BRIEF-mishmeret-*.md) say: every
   message on the Board, the watch rings it; SendMessage only for an urgent one - `board.py send` with its text
   beginning "URGENT:", then `URGENT: message #N` to the receiver by name, who reads #N on the Board; a pi role has
   no SendMessage, so the ring is its only doorbell; an answer on the Board too. agents.sh's ring comment and
   board.py's usage follow. Girsa's briefs and the scaffold's end: in the landing notice, for girsa-operator.

Each rule is shown red with it taken out (mutations.json). Rule 45: no Bash rule changes; run to show 0 changed.

THE COSTS, named (the architect's): `tmux send-keys` into another role's pane has no guard
rule: a door beside this one, on the record twice (2026-12-02); a piece of its own. And the keep-alive's pass
(V100 NOTE A): it checks the sender, the first word and the size, not the receiver's turn or what the text asks. So
the operator can send any one-line note of up to 200 characters as "KEEPALIVE ..." past the rule, and the receiver's
finish clock counts that turn as no work. `--still` cannot be required: 61 of Girsa's 973 lack it. And a subagent's
SendMessage passes (V103 NOTE 1): its role, "a subagent of type ...", is none of ROLE_NAMES, as for every rule that
reads the role; neither record holds one.

## As built

Items 1-13 as written, with these differences and additions:
- W2 reaches a second reader: `term_list`'s third field, the morning start's at-shell test (agents.sh, "a role whose
  pane is back at its shell"), took tmux's #{pane_current_command} too; it now takes term_cmd's for tmux as for
  WezTerm, and reads only a pane's id and role from tmux (an extra field ignored).
- W3: start_bounded's codes are 0 started, 1 not started (start_role's echo, its stamp kept), 2, 3, and 4 typed and
  the pane still at its shell MM_START_WAIT seconds (15) on, its stamp removed. Each caller says each code.
- L4's reader is `finish_hook.sessions(role)`, beside `section` (one header pattern, HEADER); board_view's `history`
  is {role: [session, ...]}, and the page's `hist()` reads it.
- L3's window is `<project>-history` (the config's project, lowercased, every run of other characters "-").
- The ring for every message removed `pi_roles` and `_new_work`'s `pi` argument: no caller was left.
- F2's text where nothing rings is the copy by hand, "to a role run by pi ... ask the reviewer to say \"inbox\"" -
  both in one line, since send no longer reads who runs pi. An "URGENT:" text where the watch rings prints the
  pointer's SendMessage.
- Item 12's input: `to` and `message` are read, which both shapes on the record carry (the architect's finding), so
  the probe of which shape the hook receives decides nothing here; not run.
- The tests: tests/test_visitor.py (F1, and ringing() with no sessions part); tests/test_term.py (a pane holding a
  pager); tests/conftest.py's `tty_of` and `ps` stub - a stub tmux names a pane's tty for its command, and every
  stub that answered `display-message` with a command name now answers through it. The watch test's new cases: its
  start lost, by name its start lost, its start refused (start_role's 1), its ring step fails.
- Each rule red with it taken out: notes/watch-faults/mutations.json, 37 rows, all RED (mutate.py, 2026-12-09 00:09).
- THE BUILD'S RUN OF RULE 45 (main 84f0ab0's guard against this build's; the extracts of #66's run): Mishmeret
  10,467 commands, Girsa 208,252, each judged as its builder, its operator and `each`: newly refused 0, newly let
  through 0, faults 0 in all six (2026-12-09 00:42). The new rule is a SendMessage's, which no Bash rule reads.
- The README split on main (a511b0f) landed during the build: the words went to docs/REFERENCE.md after the rebase
  (a67fa4f). The two history-link clicks (NOTE 8) not taken: no browser tool in this session; the Playwright test
  holds the color, the one named window and the title.
- Suite after the rebase: 351 passed (2026-12-09 00:40).

## Rounds

- V98 (notes/reviews/watch-faults-2026-12-08.md, main 7c30f47), on 0ba1893: READY ONCE REVISED. Taken: MEDIUM 1
  (the keep-alive passes, item 12), LOW 1 (the case's counts and query), LOW 2 (W3's callers and start_role's 1),
  NOTE 4 (W1's test), NOTE 6 (the two skills in Files), NOTE 7 (L4's reader; ringing() reads the main clone), NOTE 8
  (no noopener; two clicks at the build), NIT 1 (the project's own name in the history title). Already taken at
  0ba1893: LOW 3, NOTES 1-3.
- V100 (the same review, "The revision"), on 8888eb2: READY. NOTE A named as a cost, NOTE B and NIT A taken in item
  12. The build is checked once, at its final commit.
- V103 (the same review, "The build at its final commit", main c1f8c35), on 40ace4f: VERIFIED, LANDED-READY once
  LOW 1-2 are answered. The code round: LOW 1, a pointer addressed "name [ref]" (ListAgents' form when two sessions
  share a name) compared by its name; LOW 2, tests for v1 (ringing() from a worktree) and v5 (a `projects` config
  unread), and v4's strip dropped - the pointer comes first, as taught; NOTE 1 named among THE COSTS; NIT 1,
  section() on HEADER; NIT 2, "1 line". Seven rows added to the mutations (v103-*, the clean l3 and f3 among them),
  all RED. NOTES 2 and 4 go to the operator at the landing.

## Not in this piece

- #107 and the rest of #123: setup_project.py's board part, stand-ins and starter briefs (a new project's roles get
  #125's words there).
- A pi role's at_shell (nothing is typed into pi's pane by the shell path).

## Files

- mishmeret/board.py, mishmeret/agents.sh, mishmeret/term.sh, mishmeret/board_server.py, mishmeret/role_usage.py,
  mishmeret/role_guard.py, mishmeret/config.py and mishmeret/start_reading_report.py (main_clone moved, NIT A)
- mishmeret/finish_hook.py (sessions, HEADER: L4)
- tests/test_board.py, tests/test_sessions.py, tests/test_pi_piece.py, tests/test_guard.py, tests/test_term.py,
  tests/test_visitor.py, tests/conftest.py
- .claude/skills/guard-measure/rules.py (LEFT_OUT; the reviewer's words)
- notes/BRIEF-mishmeret-builder.md, notes/BRIEF-mishmeret-verifier.md, notes/BRIEF-mishmeret-operator.md,
  notes/BRIEF-mishmeret-architect.md
- mishmeret/skills/mishmeret-review/SKILL.md (:11-12, "then the live message"), mishmeret/skills/mishmeret-sessions/
  SKILL.md (:22-24, the keep-alive's pass) - V98 NOTE 6
- notes/watch-faults/mutations.json, notes/PLAN-WATCH-FAULTS.md, notes/LOG.md, notes/STATE-mishmeret-builder.md
- docs/REFERENCE.md (main's a511b0f moved the README's reference there: "Each session's record" and "Messages between
  roles", rewritten to say what runs), README.md (the piece out of In progress) - after the rebase onto main
