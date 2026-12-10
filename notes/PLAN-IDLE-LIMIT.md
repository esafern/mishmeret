# Girsa's idle-exit rule: the limit on the waits, keep-alives removed, the `with` start once (#199)

## The case

Girsa/girsa-operator's #196, through mishmeret-operator's #199 on the reviewer's Board #36 A ("36A", 2026-12-09
11:48): Girsa's idle-exit rule, M1-M5 (its design-study/IDLE-ROLES-NO-KEEPALIVE-PLAN-OPERATOR.md, 74f9da36f, "Who
changes what"). The reviewer's words behind it, in Girsa's pane: "change the rules say strongly no keep-alives to
idle role. all roles exit on 2 hours or mean, whichever comes first. make clear rule for what mean means. put in a
det guard to perform and enforce rule." Its form is mishmeret-architect's answer, notes/design/idle-limit-2026-12-09.md
(8a8e74f, conditions 1-12; message #207), with the reviewer's two answers:

- Board #37 A, "The idle waits, at 95": the limit is the smaller of the role's cap and the 95th percentile of its
  WAITS - from the end of its last working turn to the next request - not of the gaps between requests. A gap holds
  the work too: on the gaps Girsa's builder stays up through 96 of 100 waits, its architect 87 (the design's table).
- Board #38 A, "Remove them": keep-alives go from Mishmeret whole, not behind a switch. Girsa sent all 1,036 on
  record and has retired them (#392 A); no Mishmeret or normalizer prompt has ever been one (the design, "Measured").

What the code does today, read: role_limit (board.py:742) gives `idle`, or for `"mean"` 1.5 times the kept mean gap
(role_usage.request_means, :268); due() starts a `with` role whenever its partner is live (:874) and _held keeps any
session up while its partner lives (:853-854); a start row with no `limit` is never finished (:884, :902);
keepalive_due.py names roles to ping; the [urgent-only] rule passes the operator's one-line KEEPALIVE
(role_guard.py:2354-2359); `board.py send` takes a KEEPALIVE text like any other.

## What changes

1. THE FORM (conditions 1-2; config.py). `on_call` is `{"idle": SECONDS, "percentile": P, "morning": ..., "with":
   ...}`. `idle` is the cap, an int over 0. `percentile` is OPTIONAL, an int from 50 to 99, never a bool. `"mean"`
   and MEAN_FACTOR are retired: a config naming `"mean"` is refused at load, and the refusal names the new form.
   ON_CALL gains `"percentile": (int,)`; the ON_CALL comment says the form.
2. THE WAITS (conditions 3-5; role_usage.py). request_means becomes `request_waits(folder=None)`, the one reader:
   {role: [wait seconds, ...]}. A wait runs from the end of the role's last turn that was not a KEEPALIVE's answer
   (a `turn_duration` record after a turn whose request was not a ping) to the next request (a prompt reaching the
   role after its turn ended, neither a KEEPALIVE nor a background task's notice), pooled across all of the role's
   session files: for each request after the first, the latest working turn's end before it and after the request
   before it - the design's appendix, as measured. A FINISH COMMAND IS NO WORK (V115 MEDIUM 1; its forms by V116): a
   prompt that is the config's `night.finish_command` or `night.finish_exit_command` AS RECORDED - Claude Code's
   `<command-name>/x</command-name>` (all 77 on the record), pi's the command file's expanded body, known by its
   first line (.claude/commands/x.md, its front matter left out) - is neither a request nor a working turn, as a
   KEEPALIVE is not - so a wait the limit cut short is read whole, from the last working turn's
   end to the next real request, in the next session. ONE POOL OF TURN ENDS FOR BOTH RUNNERS: `_pi_requests` also
   gives each pi turn's end (the assistant message that ended it, not under a finish command), and those join the
   role's turn ends with Claude Code's, so a pi session's first request is read against the last working turn of the
   session before it (pi_start.py starts a new file each time). Waits of 12 hours or more are left out (MEAN_DAY,
   renamed WAIT_DAY). `percentile_wait(waits, p)`: nearest rank, in integers: w at rank -(-p x n // 100), no
   interpolation (condition 4; V115 NIT 4: the float form picks another rank at some (p, n)). MIN_WAITS = 10: under
   ten waits, no percentile.
   The kept file becomes `<state_dir>/waits.json`, {"date", "waits": {role: sorted whole seconds}}, read again once
   a day after 06:00 as `due` does now (board.py:1386); the percentile is taken at each read, so a changed P is read
   the same day (condition 5). means.json is no longer read or written.
3. THE LIMIT (board.py). role_limit(role): None when not on call; else `idle`, or with `percentile` the smaller of
   `idle` and percentile_wait(the role's kept waits, P) when it has MIN_WAITS or more. No case returns None for an
   on-call role.
4. EVERY STARTED SESSION HAS A LIMIT (condition 10): one helper, `session_limit(role, start)`: its start row's
   `limit`, else role_limit(role) while the role is on call. due() and finishes_at() both use it. This closes the
   12-08 case (girsa-architect's session started before its on_call, never finished), so Girsa's step "finish each
   running role once" is not needed.
5. THE `with` START (condition 9). due() starts a `with` role that is not running only when its partner's running
   session's first start row is newer than the role's own last start row - from the Board's session rows, no new
   state. Its edges (V115 NOTE 2): a role with no start row of its own is started; a partner whose running session
   has no start row starts nothing. A `with`-woken session is finished when its partner is not running, or by its
   own limit. _held's partner-live exemption goes for every session; finishes_at follows, since it calls _held.
6. KEEP-ALIVES REMOVED (condition 6). Goes: mishmeret/keepalive_due.py and its tests (test_sessions.py's keep-alive
   check test, and keepalive_due's part of the one-reader test); the guard's KEEPALIVE pass and KEEPALIVE_MAX; the
   sessions skill's keep-alive paragraph; README.md:160's bullet; docs/REFERENCE.md's keep-alive sentences (:324-325,
   :358, :364, :480); the operator's brief's keep-alive line (:42). WIRED TO NOTHING, so also goes: `board.py status
   --still` and `still()` - its one caller was the keep-alive's answer (git grep: board.py's own and the skill). Stays:
   PING, is_ping, last_work_end's skip and the waits' skip of a keep-alive's turn (the record keeps its 1,036); the
   night run's marks (agents-morning.sh reads kept and landed-kept itself, :366, :379 - only its comment naming
   keepalive_due.py changes).
7. THE GUARD (condition 7; guard-measure). In message_refusal, a SendMessage whose text matches role_usage.PING is
   refused for every role session, as `[keepalive]`, before the Board and ringing checks and before the
   other-project pass: "keep-alives are retired - an idle role is finished at its limit and started again by its
   work". AT THE BUILD: no Board item named - a standing test holds that no refusal cites one project's Board items
   (V115 NIT 2 answered that way); board.send()'s error, no refusal of the guard's, says "Mishmeret's Board #38". A
   session with no role is unchanged (the rule reads roles, as the rest of message_refusal).
8. THE BOARD (condition 8). board.send() refuses a text matching PING beside its empty-text refusal - it is
   _send_out's one caller (board.py:944), so the one check covers every path, `--text-file` included, which the
   guard cannot read (V115 NIT 1).
9. THE WORDS (condition 12): docs/REFERENCE.md's "A role on call" (`"mean"`, the keep-alive clause, and :326's "While
   its `with` role runs, its own limit does not finish it") and its config row (:74); config.py's ON_CALL comment;
   README.md's keep-alive bullet; the sessions skill, its description (SKILL.md:3) too (V115 NIT 3); the operator's
   brief; the verifier's brief (notes/BRIEF-mishmeret-verifier.md:18, "finished with it once you are idle": started
   once per builder session, finished by its own limit too; V115 LOW 2).

## Mishmeret's own config: the one step outside the code

.claude/mishmeret.json names `{"idle": "mean"}` for mishmeret-architect, and tests/test_own_project.py loads it with
the branch's reader, which refuses `"mean"`. The architect's #210 asks for `{"idle": 7200, "percentile": 95}` in the
commit that retires `"mean"`. That key cannot land before the pin moves: the live hooks read this config through the
pinned config.py (5586679), whose ON_CALL is idle, morning and with alone (config.py:127, :328), so it would refuse
the config in every hook until the move (#66's lesson). So this piece changes the architect's on_call to `{"idle":
7200}`, which both readers take, and the pin-move commit (the operator's) adds `"percentile": 95` - the reviewer's
#37 A, as the architect names it. Until then the live architect is finished at 2 hours idle, not at 1.5 times its
mean. .claude/mishmeret.json and .claude/agents/mishmeret-architect.md are outside the builder's lane: the
reviewer's words are asked at the commit.

The words that say "150% of the mean" for this role change in the same commit (#210, condition 12; #26 A): the
architect's agent file (.claude/agents/mishmeret-architect.md:3) and brief (notes/BRIEF-mishmeret-architect.md:18).
They say both, the interval named (V115 NOTE 1): 2 hours idle until the pin move adds the percentile, then the
smaller of 2 hours and the 95th percentile of its waits.

## For the pin notice (V115 LOW 1)

The first project's pin move past this piece needs, in the same commit: girsa-ui-steward's and girsa-architect's
`{"idle": "mean"}` moved to the new form (the new reader refuses `"mean"` at load); its stand-in for keepalive_due.py
and that stand-in's test row removed (the module is gone, so its test fails at the pin bump's gate); and no caller of
`status --still` left (none live there today). The notice to mishmeret-operator names the three.

## Guard-measure (the procedure; condition 7)

- The case on the record: the SendMessage KEEPALIVEs, counted once per tool_use id over both projects' extracts
  (V103 counted the first project's operator's: 971 of 979 passed the [urgent-only] rule, 8 refused for a note).
- The hole first, on main's guard: a role's "KEEPALIVE ..." SendMessage where nothing rings passes today; the
  operator's passes where the watch rings.
- Each rule red with it taken out (notes/idle-limit/mutations.json), and rule 45 on the whole record. No Bash rule
  changes, so rule 45 is expected to show 0 changed; it is run, as the condition asks.

THE BUILD'S CASE: SendMessage tool_uses whose message begins KEEPALIVE, once per tool_use id, by the sending
session's role - the first project's folder 998 of 12,740 SendMessages, all its operator's (989 one line of at most
200 characters, the pass main's guard gave where the watch rang; 9 longer); Mishmeret's four folders 0 of 747; the
citation normalizer's folder no SendMessage. The new rule refuses all 998; main's let all 998 pass where nothing
rang. THE HOLE ON MAIN'S GUARD: mutation g1 (the rule out) is main's behavior - the test's keep-alives from the
operator and the builder pass with no rings.txt.
EACH RULE RED: 25 of 25 rows (config 3, role_usage 9, board 10, guard 3).
THE BUILD'S RUN OF RULE 45: fresh extracts - the first project 212,807 commands, Mishmeret's 13,838 (its four
folders and pi's) - judged by main (34f0605's mishmeret/) and the build, as a builder, as the operator and `each`:
newly refused 0, newly let through 0, faults 0 in all six. Its config copies had `"mean"` set to 7200, which the
new reader requires and no Bash rule reads.

## Tests (condition 11, and Girsa's plan's M5)

- Nearest rank: 20 waits of 1 to 20 minutes give 18 minutes at P90 and 19 at P95.
- A wait measured across a keep-alive's turn, and across the end of a session (pooled); pi's wait from its ending
  assistant message.
- A finish typed at the limit, then a request in a new session: one wait, from the last working turn's end - for
  Claude Code and for pi, and across the two runners.
- The `with` start's edges: no start row of its own, started; a partner session with no start row, nothing.
- CONDITION 13 (mishmeret-architect's #230, notes/design/idle-limit-m4-2026-12-10.md, on the first project's #226):
  a `with` role finished after its start for the partner's session is started again by a message to it and by an
  answer to its item, the partner live or not - due()'s fallthrough to _new_work after _with_due (row b10).
- Nine waits give the cap, ten the percentile; with `percentile`, the smaller of the two; without it, `idle`.
- `"mean"` refused at load, naming the new form; `percentile` 49, 100 and true refused.
- The kept file reads a changed P the same day.
- A start row with no limit is finished at the role's limit, and due() and finishes_at() agree.
- A `with` role past its limit while its partner lives: finished, and not started again until the partner's next
  session starts; a work-woken session finished by its limit while the partner lives.
- A KEEPALIVE refused: by SendMessage for every role (ringing or not, to another project's role too), and through
  `board.py send --text` and `--text-file`.
- Each shown red with its fix taken out.

## Costs, named (the design's)

- Mishmeret's own verifier, today never finished while the builder runs, is finished at its limit and started again
  by its next message.
- The limit follows the whole record, not the current work; which window predicts better was not measured.
- request_waits reads the main clone's session folder alone (project_dir): a role's sessions in its worktree's
  folder are not read - as before this piece.
- Each request after the cache's hour and before the limit finds the cache cold.
- `board.py status --still` goes: a call to it after the pin move fails loudly (argparse); Girsa's procedures retired
  the keep-alive first.
- Typing "KEEPALIVE ..." into another role's pane (`tmux send-keys`) is not covered, as before.

## Not in this piece

- Each role's `percentile` in each project's config: the pin-move commits (Mishmeret's operator, Girsa's operator).
- Retiring the `with` start (the design offers it to the reviewer, not as a condition).
- Reading the worktrees' session folders (a cost above).

## Files

- mishmeret/config.py, mishmeret/role_usage.py, mishmeret/board.py, mishmeret/role_guard.py, mishmeret/board_hook.py
  (its role_limit call, if its signature moves), mishmeret/keepalive_due.py (removed), mishmeret/agents-morning.sh and
  mishmeret/agents-lib.sh (comments naming keepalive_due.py)
- tests/test_config.py, tests/test_board.py, tests/test_sessions.py, tests/test_guard.py, tests/test_pi_piece2.py
- .claude/mishmeret.json (the architect's `"mean"` to `{"idle": 7200}`) and .claude/agents/mishmeret-architect.md
  (its limit's words): the reviewer's words
- mishmeret/skills/mishmeret-sessions/SKILL.md, docs/REFERENCE.md, README.md, notes/BRIEF-mishmeret-operator.md,
  notes/BRIEF-mishmeret-architect.md, notes/BRIEF-mishmeret-verifier.md
- notes/idle-limit/mutations.json, notes/PLAN-IDLE-LIMIT.md, notes/LOG.md, notes/STATE-mishmeret-builder.md
