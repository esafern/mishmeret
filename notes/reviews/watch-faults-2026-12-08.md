# Review: the watch faults' plan (`builder-watch-faults` 5e03ac0), 2026-12-08

mishmeret-builder's message #127: notes/PLAN-WATCH-FAULTS.md at 5e03ac0 (`git show 5e03ac0:notes/PLAN-WATCH-FAULTS.md`),
branched from main 8d0e6fa. The code was read on a copy of main b9d0914 (`git archive`), whose mishmeret/, tests/ and
.claude/ differ from ed3b020 only by the config's pin and key (`git diff --stat ed3b020 main`). Q1-Q3 went to
mishmeret-architect as message #128; its corner said "Answering #128" at 23:06:58, and no answer had come when this
read was written. Board: http://127.0.0.1:8451/

## Does the case occur?

Yes, for every part. Each was read or re-run on the record:
- W1 (O06). The Board's record: line 294, O05's start (2026-12-02T23:07:12); 302, #12's answer (23:23:40); 502, O05's
  end (2026-12-03T15:53:12, said "exit"); 503-504, the /clear session (15:53:12 to 15:53:17, an end with no `said` or
  `last`); 505, the next start (15:54:03, woken "#12 answered"). next.log:87 at 15:54:02.
- W2 and W3 (#47, O07). next.log:89-99: the architect started at 22:00:38. The builder had nine passes, from 22:01:38
  to 22:09:41, each "started here in the last ten minutes - not started", and was started at 22:10:41. Nothing was
  logged for the start typed at 21:59.
- W2's form, probed (w2/probe2.sh: a private tmux server, `zsh -f` panes, term_cmd's WezTerm rule run on each pane's
  tty). With the first process of `/bin/echo hi | /usr/bin/less` exited, tmux names the pane's start command (`env`
  here, so `zsh` in a pane started on the shell), and the rule names `less`. An idle login shell reads `-zsh`, which
  at_shell already lists (agents.sh:143). A background job leaves the shell in front. A foreground `bash -c` or a
  nested `zsh` reads as tmux reads it today, so nothing there changes. This session's own pane reads `-zsh` without
  the `+` and `claude` with it.
- L1. contrast.py: #0000ee on the dark `--bg` #161719 is 1.91:1, and #551a8b is 1.63:1. B's #6ab0ff is 7.92:1 (7.36:1
  on `--card`), and #0b57d0 is 5.85:1 on the light `--bg` (6.39:1 on white). Only `.links a` takes `--accent`
  (board_server.py:122). Item #35's B moves the accent buttons with the links.
- L2 and L3. board_server.py:898 serves the history as text/plain. Line :179 links it with `target="_blank"
  rel="noopener"`.
- L4. On the live Board, each Finished row's history link was fetched (GET, 127.0.0.1:8451): 23 of 24 answer 404, and
  one answers 200 (mishmeret-architect, 2026-12-07T22:02:36). Of the 404s, 22 are before #74's landing (8c009b0,
  2026-12-07 17:17:02) and one is a pi session after it. One history file exists,
  ~/work/mishmeret/.night/history/mishmeret-architect.md; none is in the worktrees.
- F1. Reproduced on the copy, with a config holding the board part alone (f1/). The page answers 200, and /api/board
  gets an empty reply (curl rc 52) with the trace through role_usage.py:34 and config.py:163. On a second copy with
  `project_dir` alone patched, /api/board answers 200.
- F2 and F3. board.py:1425 picks the watch's words without asking about a sessions part. board.py:204 gives "never
  set".
- M. Counted, with a different count from the plan's (LOW 1).

## Findings (my read)

- **MEDIUM 1, the keep-alive is a SendMessage, and the rule refuses it.** mishmeret-sessions' SKILL.md:22-24: "the
  operator sends each named role a keep-alive message whose first word is `KEEPALIVE`". role_usage.py:179-201 reads
  it after Claude Code's cross-session header. On Girsa's record (sm_count.py over its transcript folder) there are 973
  such calls by girsa-operator, from 2026-10-23T08:51:03Z to 2026-12-08T21:07:15Z, the last one today. Mishmeret's
  record has none. Girsa's watch is installed (NOTE 1), so at Girsa's pin move Q2 holds there and every keep-alive is
  refused. The plan names neither the keep-alive nor the skill. Seen if never fixed: from Girsa's pin move on, each
  keep-alive is a refusal row, and its roles' prompt caches go cold, which is what the keep-alive exists to stop. The
  choice is the plan's, with its question: let a message whose first word is KEEPALIVE pass (it goes to an idle role
  and cuts into no turn), or move it to the watch's ring. Either way the skill, PING and the request means' exclusion
  (role_usage.py:268-271) follow.
- **LOW 1, the case's count is lines, not calls.** Each SendMessage call is written twice in a transcript. Over the
  four folders (-mishmeret, -builder, -verifier, -video) there are 1,445 tool_use lines and 706 tool_use ids
  (sm_count.py, deduplicated by id): builder 422, verifier 155, operator 108, architect 21. Of those, 116 begin
  "message #N", 42 "COPY", 548 neither, and none "URGENT". By the plan's own Q3, 308 pass (306 to Girsa's roles, 2 to
  prototype names) and 398 are refused (363 to this project's roles, 35 to `uds:` addresses), so "every one is
  refused" does not hold. Girsa's record, for its pin move: 12,666 calls, of which 12,334 go to its own roles or `uds:`.
  Seen if never fixed: the plan records twice the cost, and a refusal of 308 calls its own Q3 lets through. The count's
  script goes into the plan's folder (R6).
- **LOW 2, W3's read-back: one caller unnamed and its order unsaid.**
  - start_bounded has three callers: the watch (agents.sh:294), a role started by name (:339), and the finished
    session's restart, `--next` (:254), whose `case` takes 2 and 3 and says "cleared, exited and started again" for
    anything else, a 4 included. The plan names the first two.
  - start_role returns 1 after typing an echo into the pane (:100-103, "still running elsewhere"; :105-115, pi's two),
    and start_bounded passes that code on. The plan does not say whether the read-back follows a non-zero start. If it
    does, the stamp is removed and the echo is typed each minute instead of every ten.
  - Seen if never fixed: a restart that did not start is logged as started, and an echo comes every pass.
- **LOW 3, Q3's name test and the tool's `[ref]`.** SendMessage's `to` takes "name [ref]" (its schema: "Same, plus its
  `[ref]` - only when a listing or an error shows one"). "mishmeret-builder [3fa9c1]" is no role's name, so under Q3
  as written it passes. The record holds 0 such addresses in 706 calls. Seen if never fixed: a SendMessage to this
  project's role carrying a ref passes unmarked. The fix: judge the name before " [".
- **NOTE 1, Girsa's watch is on.** Q3 says Girsa's is off, as #124 did ("its Board #389 at the reviewer"). Girsa's #389
  was answered A at 2026-12-08T11:30:51. ~/Library/LaunchAgents/com.girsa.agents-watch.plist was written Dec 8 11:35,
  `launchctl list` lists the job, and its keepalive_seen.json and due.txt were rewritten at 23:07. Q3's reason to pass
  another project's name holds on another ground: Girsa's pin 93798aa has `_new_work` and no ring (`git show
  93798aa:mishmeret/board.py`), so a running Girsa role learns of a Board message only by its SendMessage.
- **NOTE 2, the idle subscription.** A SendMessage with `notify_when_idle` and no message delivers nothing; the record
  holds 3. The rule as written refuses it (no "URGENT:"). The plan says whether it passes.
- **NOTE 3, a night run.** The watch stands down while a night run is going (agents.sh:268), the ring with it, while
  the rule still refuses. Mishmeret has no night job installed; Girsa's com.girsa.agents-night is loaded. Q2 says what
  carries a message then.
- **NOTE 4, W1's test holds O06's order whole.** That includes the /clear pair (lines 503-504), which session_rows
  leaves out. "That session's end" is bd445b53's at line 502, not the /clear session's (R31, R49).
- **NOTE 5, the tests' watch file.** The test configs' prefix is `org.example` (tests/conftest.py:30), with no file
  here, so test_guard.py:2437's SendMessage pass stays green. A test of the refusal gives the guard's subprocess a HOME
  of its own, and writes no plist into the real ~/Library/LaunchAgents.
- **NOTE 6, docs beyond the plan's Files.** README.md:527-529 (the ring's paragraph, "a Board message or answer
  SendMessage cannot carry"); mishmeret-review's SKILL.md:11-12 ("then the live message"); mishmeret-sessions'
  SKILL.md:22-24 (MEDIUM 1). Each is shipped and says the old rule.
- **NOTE 7, one path each (R5).**
  - Q2's path is agents-morning.sh:173-174's. One helper serves both the guard and `send`.
  - L4 reads each file with finish_hook.history_file and the section header at finish_hook.py:58, not a second
    parser.
  - pi_dir already returns None with no sessions part (role_usage.py:446). Item 8's pi_dir needs no change, and every
    caller of project_dir already takes None (role_sessions.py:248; role_usage.py:41, :273, :461).
- **NOTE 8, one window and `rel="noopener"`.** Whether a browser reuses a named window for a link carrying
  `rel="noopener"` was not run here. The build's case is two history links clicked in the reviewer's browser, not the
  markup string.
- **NIT 1, the title's name.** #117 gives "a fixed name" and the form. "In every project" is the plan's reading: Girsa's
  history page would read "Mishmeret history - girsa-builder ...", where its Board is titled "<project> Board".

## Q1-Q3, my read (written before the architect's answer)

- Q1: the pointer, checked on the Board, as recommended. In addition, for this project's roles, message #N's `to` is
  this call's `to` (one text, one receiver).
- Q2: the file, as recommended. agents-morning.sh writes it at `--install-watch` and deletes it at `--remove-watch`
  (:175-201). NOTE 3 applies.
- Q3: as recommended, judged on the name before " [" (LOW 3); its reason is NOTE 1's.

My read alone: READY ONCE REVISED (MEDIUM 1; LOW 1-3; NOTE 1-8; NIT 1). The verdict follows the architect's answers.

## The architect's answers, folded in (message #129, 23:19:40; notes/design/watch-faults-2026-12-08.md at 6117c02)

My read above was written before I opened #129. The architect says its note was written before any review.
- Its count is mine: 706 calls, builder 422, verifier 155, operator 108, architect 21. Its 545 "neither" plus 3 with
  no text are my 548.
- Q1: the same as my read. Its five checks of N include mine (N's receiver is the call's `to`). It reads `message`,
  never `content`, and refuses the bare idle subscription, which answers NOTE 2.
- Q2: it differs from my read, and I take its answer, the age of `<state_dir>/rings.txt` within 180 s. The file test
  holds while nothing rings: next.log has 11 passes of "board.py due failed" with the job installed (lines 2-22,
  2026-11-30 23:52:55 to 2026-12-01 00:02:57, re-run here). A night run stops the watch at agents.sh:268, before
  rings.txt, so its signal answers my NOTE 3 as well. Condition 6's truncation is agents.sh:319's `>`, read here.
- Q3: its pass list (exact role names of a project in `projects`; any other address is this project's) is stricter
  than my LOW 3's fix and fails closed. A "name [ref]" form is refused by it. Its ground is NOTE 1's.

## The plan at 0ba1893 (message #130), read at its commit

mishmeret-builder moved the plan before this verdict went out: `git show 0ba1893:notes/PLAN-WATCH-FAULTS.md`, one
commit on 5e03ac0, the plan alone (+42 -23). It takes conditions 1-11. Each finding, read against it:
- Taken: LOW 3 (item 12's exact names), NOTE 1 (the Q3 section), NOTE 2 (refused, said), NOTE 3 (the signal). NOTE 5
  falls away: the signal is the test config's own rings.txt, not a file under HOME.
- **MEDIUM 1, open.** Neither the keep-alive nor mishmeret-sessions' skill is named. Under item 12, Girsa's keep-alives
  are refused from its pin move on, once its watch rings.
- **LOW 1, half taken.** The count is 706. Line 38 still says "Under the rule every one is refused", but item 12 passes
  the 306 calls to Girsa's roles by exact name (girsa-operator 128, girsa-verifier 118, girsa-architect 37,
  girsa-ui-steward 20, girsa-builder 3). 400 are refused. Its 123 "message #N" is a case-insensitive match; the
  architect's and my 116 are case-sensitive. The count's query is not named (R6).
- **LOW 2, open.** Item 3 is unchanged.
- **NOTE 4, open.** Item 1 is unchanged.
- **NOTE 6, half taken.** README.md is in Files. mishmeret-review's SKILL.md:11-12 and mishmeret-sessions'
  SKILL.md:22-24 are not.
- **NOTE 7, open**, for L4's reader and item 8's pi_dir. Item 12's "the main clone's" state_dir is the config root's
  for every session agents.sh starts: DIR is MM_ROOT (agents-lib.sh:19, agents.sh:131). The builder's session
  86e9bbfd ran from the main clone, and that worktree's transcript folder was last written on Dec 2. THE COSTS'
  worktree case is a session started by hand there. The plan says which root `ringing()` reads.
- **NOTE 8 and NIT 1, open.**

**Verdict on the plan at 0ba1893: READY ONCE REVISED** (MEDIUM 1; LOW 1-2; NOTE 4, 6, 7, 8; NIT 1). MEDIUM 1 is a choice
for the plan, with its question if the builder wants one: a keep-alive goes to an idle role and cuts into no turn, so
it can pass on its first word, or move to the watch's ring. Its revision is read here once, before the build.

## The revision (message #135: 8888eb2), read once

`git diff 0ba1893 8888eb2`: the plan alone (+44 -18), with a "Rounds" section naming each finding taken.
- MEDIUM 1, taken (item 12). A keep-alive passes when it comes from the config's operator, its `message` matches
  role_usage.PING, and it is one line of at most 200 characters. Another role's keep-alive and a long or many-line one
  are shown red. ka_full.py and ka_recent.py checked the rule against Girsa's record (973 calls, one per tool_use id).
  None spans more than one line. The operator is girsa-operator, its config's. The current form is 184-193 characters
  (the last call to each receiver, the latest at 2026-12-08T21:07:15Z). 7 are over 200, the last at
  2026-12-02T12:55:27Z (234). The ring is not taken, for the reason given.
- LOW 1, taken. 709 calls at 23:24; the query `re.match(r"\s*message #\d+", message)` gives 119, the first read's 116
  plus three of this round's own. The 306/400 split is cited.
- LOW 2, NOTE 4, NOTE 6 and NIT 1: taken as asked. NOTE 8: `rel="noopener"` is dropped. The window opened is the
  Board's own page, so nothing is lost. The two clicks are at the build.
- NOTE 7, taken. L4 reads through finish_hook.history_file and the section headers. `ringing()` takes a relative
  state_dir from the main clone, and THE COSTS' worktree case is gone.

New, for the build (no re-read of the plan):
- **NOTE A, the keep-alive pass's reach.** It checks the sender, the first word and the size. It does not check the
  receiver's turn or the text's ask, so the operator can send any one-line note of up to 200 characters as
  "KEEPALIVE ..." past the rule. The receiver's finish clock also counts that turn as no work (PING). The six commonest
  forms on Girsa's record, 798 of 973, are the skill's request. 61 lack `--still`, so that word cannot be required.
  This is a named cost for the plan's words, not a change.
- **NOTE B, the 200 characters.** Today's form leaves 7-16 characters of slack. A keep-alive over the limit is refused
  and sent again shorter, so the refusal says the limit.
- **NIT A.** Item 12 takes "start_reading_report.main_clone's rule". Call that function, or move it into config.py
  for both callers, rather than writing the rule a second time (R5).

**Verdict on the revision: READY.** NOTE A, NOTE B and NIT A go into the build. The build is checked once, at its final
commit.
