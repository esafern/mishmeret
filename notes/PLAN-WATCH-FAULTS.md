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
  1,443, was doubled): 706 SendMessage calls - builder 422, verifier 155, operator 108, architect 21; 123 begin
  "message #N", 42 "COPY", 541 neither (3 of them no text); none "URGENT:". Under the rule every one is refused: the
  rule's intended cost. The architect's match against the Board: of 345 since the first Board message, 255 resemble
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
   unchanged: an unacted message stays work. Test: O06's order (start, answer, end, none running) starts nothing;
   an answer after the end still starts it.
2. W2: term.sh's `term_cmd` reads, for tmux as for WezTerm, the process in the foreground of the pane's tty
   (`#{pane_tty}`, `ps -o stat=,comm= -t`, the `+` row). A pager behind an exited git is that process. Test: a pane
   whose foreground is a pager is not at its shell (a test tmux server, as tests/test_sessions.py's).
3. W3: `start_bounded` reads the start back: within 15 s the pane must leave its shell. If it does not, the stamp is
   removed and it returns 4 ("typed, not started"). The watch logs every return code (2, 3, 4, other), and a role
   started by name says each.
4. L1: one rule in the Board page and the mock-ups page: `a, a:visited { color: var(--accent) }`,
   `a:hover { text-decoration: underline }`, `--accent` #0b57d0 / #6ab0ff; `.links a` drops its own color.
5. L2: `/history/...` answers HTML: the text escaped in a `<pre>`, both themes, title "Mishmeret history - <role>,
   session of <YYYY-MM-DD HH:MM>" (its first section's time; the reviewer's words, in every project).
6. L3: every history link opens in one named window, `target="mishmeret-history"`.
7. L4: `board_view` marks each row whose session has a history section (each history file read once per view), and
   `hist()` shows "whole message" for those alone.
8. F1: `role_usage.project_dir()` and `pi_dir()` return None when the config has no sessions part. Test: `/api/board`
   on a config with the board part alone answers 200; red without the fix.
9. F2 and M's wording (condition 8): `board.py send` prints, for this project's role, "the watch rings it into
   <role>'s session when idle, or starts it" where the signal (item 12's `ringing()`) holds, else "no watch here: ask
   the reviewer to say \"inbox\" to <role>". To another project's role, the copy line as now, headed "message #N on
   P's Board" (condition 11).
10. F3: a corner never set says "your corner is not set - set it: ...".
11. M, the ring: `rings()` rings every idle running role for its new work - any message, any answer - not only pi's.
   agents.sh writes rings.txt under a temporary name and moves it into place only when `board.py rings` exits 0
   (condition 6).
12. M, the guard: `board.ringing()` - the main clone's `<state_dir>/rings.txt` modified within RINGING_WITHIN = 180 s;
   False with no sessions part (conditions 5, 7). `message_refusal(role, tool_input)` in check(), for a role's
   session while ringing() holds: a SendMessage passes when `to` is the exact name of a role of a project in
   `projects` (the scaffold, its removal written beside it), or when `message` begins `URGENT: message #N` and N
   passes all five checks; else refused, naming the check that failed and teaching the two steps (condition 2). A
   probe settles which input shape the hook receives, and the tests use it. Each of the five checks, the pass and
   the signal shown red with it out, and a pointer to a message already done. It goes in guard-measure's rules.py
   LEFT_OUT (not a Bash rule): outside the lane, on the reviewer's words.
13. M, the words (#125, condition 3): the four briefs' SENDING lines (notes/BRIEF-mishmeret-*.md) say: every
   message on the Board, the watch rings it; SendMessage only for an urgent one - `board.py send` with its text
   beginning "URGENT:", then `URGENT: message #N` to the receiver by name, who reads #N on the Board; a pi role has
   no SendMessage, so the ring is its only doorbell; an answer on the Board too. agents.sh's ring comment and
   board.py's usage follow. Girsa's briefs and the scaffold's end: in the landing notice, for girsa-operator.

Each rule is shown red with it taken out (mutations.json). Rule 45: no Bash rule changes; run to show 0 changed.

THE COSTS, named (the architect's): a session started by hand in a worktree reads its own state_dir, which no watch
writes, so the rule is off there - safe, silent (condition 7). `tmux send-keys` into another role's pane has no guard
rule: a door beside this one, on the record twice (2026-12-02); a piece of its own.

## Not in this piece

- #107 and the rest of #123: setup_project.py's board part, stand-ins and starter briefs (a new project's roles get
  #125's words there).
- A pi role's at_shell (nothing is typed into pi's pane by the shell path).

## Files

- mishmeret/board.py, mishmeret/agents.sh, mishmeret/term.sh, mishmeret/board_server.py, mishmeret/role_usage.py,
  mishmeret/role_guard.py
- tests/test_board.py, tests/test_sessions.py, tests/test_pi_piece.py, tests/test_guard.py
- .claude/skills/guard-measure/rules.py (LEFT_OUT; the reviewer's words)
- notes/BRIEF-mishmeret-builder.md, notes/BRIEF-mishmeret-verifier.md, notes/BRIEF-mishmeret-operator.md,
  notes/BRIEF-mishmeret-architect.md
- notes/watch-faults/mutations.json, notes/PLAN-WATCH-FAULTS.md, notes/LOG.md, notes/STATE-mishmeret-builder.md
- README.md (the guard's rules and the Board's doorbell, where they are described)
