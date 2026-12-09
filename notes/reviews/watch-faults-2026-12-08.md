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

## The build at its final commit (message #146: 40ace4f on builder-watch-faults), checked once

Read: the plan's As built at 40ace4f, `git diff main...40ace4f` of every code file, the docs, the briefs and the two
skills. Not read: notes/LOG.md's M53 and the builder's state. Copies: `git archive` of 40ace4f and of main 5150c15, and a
scratch clone at 40ace4f (`git rev-parse HEAD` 40ace4f). Every run below is on those copies.
- THE SUITE: 351 passed on the clone (rc 0), the As built's count. On a scratch rebase onto main d490645 (clean, 9dd13e4,
  the README-counts round landed): 356 passed, the 351 and test_readme_counts.py's 5.
- THE MUTATIONS, each on its own `cp -c -R` of the clone with the six test files run whole, -x (wfb/mutate3.py;
  guard-measure's mutate.py copies no `.claude/mishmeret.json`, so its baseline failed here): 37 of 37 RED, each read
  by its failing test and E line. w2-term-cmd-by-tty went red first in a pi test through the stubs' form; alone on
  tests/test_term.py it is red in its own test. l3-one-named-window went red at `_rendered`'s template count, at import,
  and f3-corner-never-set by an AttributeError. So I added v7 (the window name substituted as `_blank`) and v6 (main's
  words restored); both are RED in their own tests. My other five rows aim at decisions none of the 37 touch: v2 (W1's
  reset at the session's end) and v3 (the history page's escaping) are RED; v1, v4 and v5 are GREEN (LOW 2).
- RULE 45 (40ace4f's guard-measure, main 5150c15's guard against 40ace4f's, fresh extracts): Mishmeret 12,289
  commands, the first project 213,100, each judged as its builder, its operator and `each`. Newly refused 0, newly let
  through 0, faults 0 in all six.
- THE NEW RULE'S OWN MEASURE (rules.py's LEFT_OUT: "the record's SendMessage calls"; wfb/sm_judge.py, message_refusal
  with ringing() forced true, against each project's live Board, read only). Mishmeret: 725 calls; 306 pass, all to
  the first project's roles by exact name; 419 are refused, all for not being a pointer. The first project, under its
  own config: 12,676 calls. Of its operator's 979 keep-alives, 971 pass. The 8 refused are one line each, 220-354
  characters, each carrying a note beyond the keep-alive; the latest is 2026-12-08T22:02Z (312), after V100's read.
- THE CASE, run:
  - W1, O06 on the live Board's rows before the sixth session's start (wfb/w1.py, one process a side). Main's
    `_new_work` says "#12 answered"; the build's says None.
  - W2, on a private tmux server, `git diff | more` in a pane started as plain `zsh -f`, git exited, `more` the tty's
    `+` row (wfb/w2.sh). Main's term_cmd and term_list say `zsh`; the build's say `more`. After `q`, both say `zsh`.
    A pane started through `env -i ... zsh` made tmux say `env`, so the fault shows only with a plain shell.
  - W3 on a real pane: the build's start_bounded and pane_at_shell, start_role stubbed to type a line (wfb/w3.sh).
    `true` gives 4 after 15 s with its stamp removed; `sleep 30` gives 0 with its stamp kept; a second try gives 3.
  - L1-L3 and R53, the build's server on copies of the Board and the history (wfb/l.py). Both pages carry the link rule
    and #0b57d0 / #6ab0ff. The history link's target is `mishmeret-history`, without noopener. /history answers
    text/html, titled "Mishmeret history - mishmeret-architect, session of 2026-12-07 22:02", the text in a <pre>.
    Eight odd paths (`..%2F`, `//`, an empty session, `<script>`) all answer 404. /api/board took about 20 ms warm on
    main's server and the build's alike.
  - L4 on today's Board: 25 rows carry a session, and the build links 1 of them, the only session with a history
    section (NOTE 3).
  - F1-F3, a board-only scratch project (wfb/fcfg.py, f.sh). Main's server drops /api/board (its log: "has no sessions
    part ... role_usage.py needs it"); the build's answers 200. `send` prints "no watch rings here: send it ... headed
    "message #2" - to a role run by pi ... say "inbox""; the corner says "your corner is not set - set it".
  - M, the guard through role_guard.py's main(), as the hook calls it, on a scratch Board, rings.txt fresh (wfb/g.py):
    - Refused: a routine note, a `notify_when_idle` call alone, a pointer to a routine, another role's, done or absent
      message or to another receiver, the verifier's KEEPALIVE, the operator's at 201 characters or on two lines (the
      refusal says the limit: NOTE B taken).
    - Passed: the pointer, with or without leading spaces; the operator's 150-character keep-alive; a message to
      `girsa-verifier`; a subagent's message (NOTE 1); a session with no role.
    - Rings.txt 200 s old or absent: everything passes. `send` prints the URGENT and the routine words as planned.
    - From this worktree, the build's ringing() reads ~/work/mishmeret/.night/rings.txt and is True while the live
      watch runs.
  - Not run: the two history-link clicks in the reviewer's browser (V98 NOTE 8). The builder had no browser either.
    The Playwright test holds the one window: v7 is RED there.
- **LOW 1, an URGENT pointer addressed `name [ref]` is refused.** message_refusal compares the Board message's `to` with
  the whole SendMessage `to` (role_guard.py:2368). "mishmeret-builder [abc123]" is refused: "message #1 went to
  mishmeret-builder, not mishmeret-builder [abc123]". ListAgents asks for that form when two sessions share a name; the
  first project's record holds 66 calls addressed so (Mishmeret's none). If never fixed, an urgent message to a role
  whose name two sessions share cannot cut in: the bare name is ambiguous to SendMessage and the ref is refused, so it
  waits for the ring. Run on a copy (wfb/fix.out): comparing with `re.sub(r" \[[^\]]*\]$", "", to)` passes the name
  with one ref and still refuses two refs, another role's name with a ref, a bare ref and another project's role with
  a ref.
- **LOW 2, three decisions no test holds (THE MUTATION THAT DID NOT FAIL).** Each is GREEN over the six test files
  whole; those include all four files that touch `ringing`, `main_clone` or rings.txt. Each was then run on the
  product's own output:
  - v1, ringing()'s main-clone base, the architect's condition 7 and V98 NOTE 7: with `config.expand(cfg["state_dir"])`,
    ringing() from this worktree says False while the live watch rings (the build: True). If never fixed, an edit that
    drops the base turns the rule and send's words off for every session rooted in a worktree, and no test goes red.
  - v4, the pointer's `lstrip()`: the build passes "  URGENT: message #1"; the mutant refuses it.
  - v5, `_other_projects_roles`' `except`: with a `projects` entry whose config cannot be read, the build refuses a
    routine note and passes the pointer. The mutant fails closed on every SendMessage, the pointer included ("nothing
    was checked, so nothing runs").
  Each wants a test, or v4's strip dropped.
- **NOTE 1, a subagent's SendMessage passes.** role_of names it "a subagent of type ...", which is in no ROLE_NAMES, so
  message_refusal returns None. Neither record holds one. Either name it among THE COSTS or judge it as its parent's
  role.
- **NOTE 2, for girsa-operator's notice at its pin move.** Its keep-alives that carry a note (8 on the record) are
  refused, and the note goes on the Board.
- **NOTE 3, L4's one link.** 22 of the 24 unlinked rows predate #74 (0489f91, 2026-12-07 17:17). Two architect sessions
  finished after it with no section: 2026-12-07 17:52 (01a250e8) and 2026-12-08 23:06 (01a2577a). Why is not measured;
  not this piece's.
- **NOTE 4, the window between the landing and the pin move.** This project's hooks, `board.py` and the watch all run
  the pinned commit (ed3b020; .claude/mishmeret_shim.py:2-3, 42-43; ~/work/mishmeret/agents.sh:5). The briefs change at
  the landing. Until the operator moves the pin, a role started in between reads "the watch rings it", but the pinned
  watch rings only a pi role's message, and the pinned `send` prints "now send it to <role>'s session as well". A
  sender who follows the brief leaves a Claude Code receiver unrung until its next inbox read. The pin move should
  follow the landing at once. At the pin move, every running session meets the rule with the old SENDING lines; its
  first refusal teaches the two steps. My own state's resume line (STATE-mishmeret-verifier.md) is mine to update then.
- **NIT 1.** The As built says "one header pattern, HEADER", but `section()` still splits on its own copy beside it
  (finish_hook.py, `re.split(r"(?m)^(?=## \d{4}-...`). **NIT 2.** The keep-alive refusal reads "1 lines".

R54: code +236 -85, net 151 (mishmeret/*.py and *.sh, rules.py); tests net 223; notes and docs net 255. R5's search:
- Used: config.main_clone, moved and called (NIT A taken); board.messages; role_usage.PING; config.other_project; the
  WezTerm `ps` rule, now term_cmd's for tmux too; `_rendered`'s substitution table for the window name; html.escape.
- Found: NIT 1's second pattern.

**Verdict on the build: VERIFIED, with LOW 1-2, NOTE 1-4 and NIT 1-2.** LANDED-READY once LOW 1-2 are answered: a code
round, which comes back once. NOTE 4 is the operator's landing order.

## The round on V103 (message #155: 39d51a8, over 40ace4f), its once-back

`git diff 40ace4f 39d51a8`: role_guard.py, finish_hook.py, two tests, the mutations, REFERENCE.md and the plan
(+53 -10).
Run on a scratch clone at 39d51a8 (`git rev-parse HEAD`):
- THE SUITE: 352 passed, the builder's count. Two shipped-skill warnings are new (mishmeret-review and
  mishmeret-sessions, older than role_guard.py and finish_hook.py). Neither skill states what the round changed.
- LOW 1, taken. The receiver is compared as `re.sub(r" \[[^\]]*\]$", "", to)`, V103's form. Through role_guard.py's
  main() on a scratch Board (wfr/g.py), "mishmeret-builder [abc123]" passes. Two refs, another role with a ref, the
  leading-space pointer and another project's role with a ref are refused. V103's other cases are unchanged.
- LOW 2, taken. v1 has its own test: v103-v1 is RED in test_a_worktree_reads_the_main_clones_ring_file. v5's guard test
  now names an unreadable `projects` config, and v103-v5 is RED there with the guard's fault. v4's strip is dropped:
  "  URGENT: message #1" is refused through main(), and v103-v4 (the strip back) is RED.
- NOTE 1 is named in the plan's costs and REFERENCE.md's. NIT 2 now reads "1 line" (v103-nit2 RED).
- NIT 1, taken. section() now slices on HEADER's matches. Its output equals 40ace4f's on the copied real history and on
  a constructed file (two sections of one session, a lookalike session id, a non-header "##" line, a preamble).
- THE MUTATIONS: the seven new rows, each on its own clone copy over the six test files: all RED, each in its own test
  on its own assertion (the clean l3 at the Playwright wait for the named window).
- RULE 45 (wfr/r45.sh): main's guard against 39d51a8's on V103's extracts, 12,289 and 213,100 commands, as builder,
  operator and each. Newly refused 0, newly let through 0, faults 0 in all six. Main's mishmeret/ and guard-measure
  are unchanged since 5150c15 (`git diff --stat` empty).
- **NIT A, a stale row.** At 39d51a8, `g-n-same-receiver`'s `old` (`msg.get("to") != to`) is found 0 times, since LOW
  1's fix changed the line. mutate.py over the whole file would stop on it. The check itself is held: the row with
  `!= name` is RED in test_guard.py (wfr/mutrecv.out). A notes-only fix; it does not come back.
- **NOTE A, the landing's rebase.** Main moved to 5b85e14, and the round no longer rebases onto it cleanly. a67fa4f
  conflicts in README.md with 46b61f0, the README rewrite on the reviewer's feedback: main's In progress still holds
  the watch-faults entry, and its Next line has "three guard gaps". On a scratch rebase I dropped the entry and kept
  main's Next line; the rebased tree (f3c8e9e) gives 357 passed, test_readme_counts.py's 5 included. The resolution is
  the builder's; the landing is matched against it.

**Verdict on the round: VERIFIED, LANDED-READY.** NIT A and NOTE A ask nothing of the code. NOTE 4 holds: the own pin
moves straight after the landing.

## The landing (4919cc80..82434436) and the own pin move (message #159: 59a10c3), checked before it lands

THE LANDING, matched. 34fcf53..8243443 are on main (bbb99fa over them).
- `git diff 39d51a8 8243443` over mishmeret/, tests/, .claude/ and docs/ gives tests/test_readme_counts.py alone, from
  main.
- Against my scratch rebase f3c8e9e (fetched into the clone), the landing differs by my own V104 notes and the NIT A
  row alone. So its README resolution is the one that gave 357 passed.

THE MOVE, `git diff bbb99fa 59a10c3`: .claude/mishmeret.json's `mishmeret_commit`, ed3b020 -> bbb99fa, alone. Main has
moved to 693ce52 (docs and the operator's state); the landing rebases the move.
- Between the pins, the code is the watch faults' alone: `git diff ed3b020 5150c15 -- mishmeret` is empty, and
  `git diff 39d51a8 bbb99fa -- mishmeret .claude/skills` is empty. So V103-V104's suites, mutations and rule 45 are
  ed3b020 against bbb99fa. The guard reads `mishmeret_commit` only in [pin]'s text (role_guard.py:591), so rule 45
  holds under the moved config.
- The pin folder ~/work/mishmeret/.pins/bbb99fa... is at bbb99fa, clean, and equal to `git archive bbb99fa`. The move's
  worktree is at 59a10c3, clean.
- Loads: the moved config under bbb99fa's reader (rc 0, 4 roles); `role_guard.py --tools` (rc 0). The first project's
  pin 93798aa reads this project through other_project (rc 0, 4 roles); it reads the main clone's file, which differs
  by that one string.
- R50 (pin15/setup.sh, land.sh), on a scratch clone with the move picked onto main. A worktree at bbb99fa (pin
  ed3b020) committed and landed a reviews file through ed3b020's land.py (rc 0) and came out on pin bbb99fa. A second
  file landed through bbb99fa's land.py (rc 0); its corner line was the new "your corner is not set". The live
  board.jsonl stayed 544,170 bytes.
- The stand-ins of a `git archive` of 59a10c3, through the shim and the pin folder, on a scratch Board (pin15/hooks.sh):
  - board_hook: "Now: 2026-12-09 02:23" at a prompt and the first tool call, nothing at the second.
  - The guard: `git status` passes; `git push origin main` is refused [push].
  - `board.py send` of an URGENT text prints the pointer's SendMessage. With rings.txt fresh, a routine SendMessage is
    refused [urgent-only], and the pointer passes.
  - `board.py corner` says "your corner is not set".
- **LOW 1 (for mishmeret-builder), the refusal teaches a command that silently does nothing.** role_guard.py:2348
  names the send command by MISHMERET_AS, and the shim sets that to the stand-in it runs, every time
  (.claude/mishmeret_shim.py:56). So through the hook, in every session, the [urgent-only] refusal teaches
  `python3 .claude/hooks/role_guard.py send --role ...`, with the session's MISHMERET_AS unset or `agents.sh` alike.
  The operator's "agents.sh send" came from calling role_guard.py without the shim (R27). Run as taught on the scratch
  Board: rc 0, no output, no row, since main() reads stdin, finds no JSON and returns 0. If never fixed, a role that
  follows its first refusal believes its message is on the Board, and it is lost. land.py met the same problem
  (land.py:126-139, V67 LOW 1) and names the Board's stand-in from its own; the guard's tests set no MISHMERET_AS, so
  none sees it.
- **NOTE 1, not a hold.** Every running role already sends with `board.py send`; the refusal comes after that step in
  the old practice. And the window NOTE 4 named grows while the pin waits. With LOW 1 named in the operator's notice
  to the running roles (the command is `python3 .claude/board/board.py send`; the refusal's is wrong and does nothing),
  the move can go first and the fix follow, checked once.
- NOTE 2, as at V97: the Board's server loads its config at its start, so it runs the old pin until the operator
  restarts it after the landing, as #159 plans.

**Verdict on the move: READY TO LAND**, with LOW 1 for the builder and NOTE 1's words in the operator's notice. Its
landing (one config line on the rebased main) is matched when reported.

THE MOVE'S LANDING, matched: f1d863e on main, its patch-id equal to 59a10c3's (be2c6cc6f81f). The config on main pins
bbb99fa. The pin folder is at bbb99fa. Mishmeret's Board server (`.claude/board/board_server.py` in ~/work/mishmeret,
ps) started 2026-12-09 02:34:07, after the move; at 02:30 it was still the one started 2026-12-08 21:54. /api/board
answers 200. The move's worktree and branch are gone (`git worktree list`, `git branch --list`). The ring file
(.night/rings.txt) was last written 02:39:59, under the new pin (message #169 reports the landing).

## The fix of V105 LOW 1 and #160 (message #163: 83b1ce5 on builder-urgent-text, plan and build in one check)

One check of the plan (notes/PLAN-URGENT-TEXT.md) and the build together, as #163 asks: a one-line fix (R3).
- The branch over its base ea68cad: role_guard.py +2 -2 (the line and its comment); test_guard.py +2 -1; one row in
  notes/watch-faults/mutations.json; the plan. Net code 0, tests +1. Main has moved one commit, to f1d863e (the pin
  move, one config line), so the landing rebases over it.
- THE CASE (R1, R2), re-run at 83b1ce5 through the real path (ut/case.sh). The stand-in tree is a `git archive` of
  83b1ce5 with its config pinned there. Its shim runs a scratch checkout's `.pins/83b1ce5...` (MISHMERET_DIR).
  rings.txt is fresh, on a scratch Board.
  - With the session's MISHMERET_AS unset, and as `agents.sh`, a routine SendMessage is refused [urgent-only]. The
    refusal teaches `` `python3 .claude/board/board.py send --role mishmeret-verifier --to <role> --text-file F` ``.
  - Run as taught from the stand-in tree: rc 0, "message #1 to mishmeret-builder kept on the Board - send nothing
    more". The scratch Board went from 2 rows (the two refusals) to 3.
  - The live board.jsonl did not change during the run.
- The suite at 83b1ce5, on a clone: 357 passed, rc 0. The mutation u160-stand-in-by-place (mutate3.py over
  test_guard.py): the baseline is 63 passed; the mutation is RED in
  test_where_the_watch_rings_a_sendmessage_is_an_urgent_messages_pointer_alone. Re-run on the mutated copy, its E line
  holds `` `python3 agents.sh send --role ex-builder --to <role> --text-file F` ``.
- Rule 45, run though #163 calls it not needed (ut/r45.sh): main's guard against 83b1ce5's, with 83b1ce5's
  guard-measure scripts. Main's guard is 39d51a8's: `git diff 39d51a8 main -- mishmeret .claude/skills/guard-measure`
  is empty. It ran on V103's extracts, as each project's builder, operator and each. 0 newly refused, 0 newly let
  through, 0 faults in all six runs (12,289 and 213,100 commands).
- The plan's reads hold. board.py:204 and :1290 name the Board by MISHMERET_AS, which its own stand-in sets for its
  own process. land.py:126-139 names the Board's stand-in from its own.
- R5, R16: every place Mishmeret's code names a board.py command or path (`git grep` at 83b1ce5 over mishmeret/ and
  .claude/, 16 lines).
  - board.py's own hints read MISHMERET_AS.
  - The watch's ring names a bare `board.py inbox` (board.py:842).
  - land.py derives the path from its own stand-in.
  - The refusal's line is now the one text that writes a project's layout out.
- **LOW 1 (for mishmeret-builder), the first project's layout.** In the first project the Board's stand-in is
  `.mishmeret/board.py`, and its skills teach `python3 .mishmeret/board.py send`. Its `.claude/board/` holds no
  board.py. The taught command, run there (a missing file, nothing runs): rc 2, "can't open file". If never fixed,
  once that project's pin moves past this fix, each role's first [urgent-only] refusal teaches a command that fails.
  The failure is loud: no message is lost.
  - Code that already picks by layout: project_shim.py:24-25 finds `.mishmeret/config.json`, else
    `.claude/mishmeret.json`.
  - Not a hold. Before the fix, the same refusal there taught the hook's own path, since that project's shim sets
    MISHMERET_AS to its stand-in too (its mishmeret_shim.py:85). That path writes nothing.
- **NOTE 1 (for mishmeret-operator), the first project's pin.** A move of the first project's pin to bbb99fa, or to any
  commit with the watch faults before this fix, brings V105 LOW 1 there: the refusal teaches a command that silently
  does nothing. Its pin waits for this fix, and LOW 1 is best answered first.
- The escapes, recorded with their fixes (R7):
  - **V105 LOW 1** escaped V103-V104. Their guard probe (wfb/g.py, wfr/g.py) called the build's
    mishmeret/role_guard.py directly, not the project's stand-in through the shim (R27). It read the refusal by its
    rule name, and the suite's test set no MISHMERET_AS. Now caught by test_where_the_watch_rings_..., which sets
    MISHMERET_AS=agents.sh and asserts the whole command. The fix: 81eef35, landed as 07e9eaf (with c244ca0, V108).
  - **#113** (V93): V63 verified 2248409's history links without fetching them on the live Board, where 23 of 24
    answered 404. The stage was V63's build check, which should have run the links against the live record. Now
    caught by tests/test_board.py::test_a_corner_older_than_two_hours_reads_as_old_on_the_page (8243443:2160, "s-8 has
    no section: no link"). The fix: effe427, landed in 34fcf53..8243443 (on main).

**Verdict on the fix: VERIFIED, LANDED-READY**, plan and build together. LOW 1 is to be answered before the first
project's pin moves past the watch faults, and NOTE 1 goes into the operator's notice to girsa-operator. A code round
on LOW 1 comes back here once.

## The round on V106 (message #173: 570d956 over 83b1ce5), its once-back

- The round, over 83b1ce5. role_guard.py +5 -2: the refusal names `.mishmeret/board.py` where `config.root()` holds
  it, else `.claude/board/board.py`. test_guard.py +5: the SendMessage test adds a `.mishmeret/board.py` to its
  project and asserts the whole taught command. Three mutation rows (the file has 47). The plan's Rounds. Net code
  +3, tests +5.
- THE CASE, both layouts, through each project's real stand-ins (ut/case2.sh). A scratch checkout's
  `.pins/570d956...` runs the code; rings.txt is fresh in each state_dir; each has a scratch Board.
  - Mishmeret's layout (a `git archive` of 570d956): with MISHMERET_AS unset and `agents.sh`, the refusal teaches
    `` `python3 .claude/board/board.py send --role mishmeret-verifier ...` ``. Run as taught: rc 0, a message row.
  - The first project's layout: its tracked .mishmeret/ and .claude/hooks/ (`git archive HEAD` there, read only),
    config pinned to 570d956. Both cases teach `` `python3 .mishmeret/board.py send --role girsa-builder ...` ``. Run
    as taught, with no session role set (this session's CLAUDE_CODE_AGENT makes board.py refuse another role):
    rc 0, "message #1 to girsa-verifier kept on the Board", the row's role girsa-builder.
  - Both live board.jsonl files kept their sizes.
- The suite at 570d956, on the clone: 357 passed, rc 0. The round adds asserts to an existing test, so the count holds.
- The mutations (mutate3.py over test_guard.py; baseline 63 passed). Each is RED in
  test_where_the_watch_rings_a_sendmessage_is_an_urgent_messages_pointer_alone, re-run and read:
  - u160-stand-in-by-place: the text holds `python3 agents.sh send`.
  - v106-layout and v106-exists: the text holds `python3 .claude/board/board.py send` where the layout's
    `.mishmeret/board.py` is asserted.
- Rule 45 not re-run. The round's code diff is inside message_refusal, which only SendMessage reaches. 83b1ce5's run
  gave 0/0/0.
- R16, the layouts. setup_project.py writes no Board stand-in for a new project (570d956:mishmeret/setup_project.py:
  107-110, every file it writes), so the two layouts on record are the ones in use; a project with neither gets
  `.claude/board/board.py`.
  - The sibling: land.py names the Board beside its own stand-in (land.py:128-130), and the first project's is
    tools/land.py, so there its hint would read `tools/board/board.py`. `grep -r` over every transcript in
    ~/.claude/projects finds that text only in this session's own commands. The corner hint appears as
    `.claude/board/board.py` (102) and bare `board.py` (16), all in Mishmeret's. No case: not sent (R1).
- **NIT 1** (no round needed): `HOOK_REPO = config.root()` (role_guard.py:523) already holds the root the new line
  computes again (R5).
- The escape record of V105 LOW 1 (above): the fix is 81eef35 with this round's 570d956. Its landing commit is added
  when it lands.

**Verdict on the round: VERIFIED, LANDED-READY.** NIT 1 asks nothing.

## The urgent-text landing (6a6c34b..c244ca0) and the own pin move to 1ab848e (message #177: 13b3ccf)

THE LANDING, matched. 07e9eaf, 71261b5 and c244ca0 are on main and carry the patch-ids of 81eef35, 83b1ce5 and
570d956 (95616dc86939, 5410a879ebeb, 89723367fbad). `git diff 570d956 c244ca0` over mishmeret/, tests/ and .claude/
gives main's pin line alone. V105 LOW 1's escape record: the fix landed as 07e9eaf and c244ca0.

THE MOVE, `git diff 1ab848e 13b3ccf`: .claude/mishmeret.json's `mishmeret_commit`, bbb99fa -> 1ab848e, alone. Main has
moved to 1121449 (the operator's state), so the landing rebases the move.
- Between the pins, the code is V106-V107's fix alone. `git diff 570d956 1ab848e` over mishmeret/, tests/,
  .claude/skills, .claude/hooks and .claude/board is empty. 39d51a8 against bbb99fa differs by main's
  tests/test_readme_counts.py alone. So V106-V107's suites, mutations and rule 45 cover it. The guard reads
  `mishmeret_commit` only in [pin]'s text (role_guard.py:591).
- The pin folder ~/work/mishmeret/.pins/1ab848e... is at 1ab848e, clean, and equal to `git archive 1ab848e`. The
  move's worktree is at 13b3ccf, clean.
- Loads: the moved config under 1ab848e's reader (rc 0, 4 roles); `role_guard.py --tools` (rc 0). The first project
  is still pinned at 93798aa. Its other_project reads this config raw for `board_dir`, `projects` and `roles` alone
  (93798aa:mishmeret/config.py:393-412), never `mishmeret_commit`.
- R50 (pin16/setup.sh, land.sh), on a scratch clone with the move picked onto main.
  - A worktree at 1ab848e (pin bbb99fa) committed and landed a reviews file through bbb99fa's land.py (rc 0), and
    came out on pin 1ab848e.
  - A second file landed through 1ab848e's land.py (rc 0).
  - The live board.jsonl stayed 579,139 bytes.
- The stand-ins of a `git archive` of 13b3ccf, through the shim and the pin folder, on a scratch Board
  (pin16/hooks.sh):
  - board_hook gives "Now: 2026-12-09 11:02" at a prompt and the first tool call, nothing at the second.
  - The guard lets `git status` through and refuses `git push origin main` [push].
  - With rings.txt fresh, a routine SendMessage is refused [urgent-only], with MISHMERET_AS unset and `agents.sh`
    alike. It teaches `` `python3 .claude/board/board.py send --role mishmeret-verifier ...` ``. The URGENT pointer
    passes.
  - The taught command, run as taught from the stand-in tree: rc 0, "message #2 ... kept on the Board", a message row.
  - The corner says "your corner is not set".
- NOTE 1, as at V105: the Board's server runs the old pin until it is restarted after the landing, as #177 plans.

**Verdict on the move: READY TO LAND.** Its landing (one config line on the rebased main) is matched when reported.

THE MOVE'S LANDING, matched (message #184). 417b285 is on main, its patch-id equal to 13b3ccf's (2fb3f7f16171).
- The config on main pins 1ab848e.
- Mishmeret's Board server (`.claude/board/board_server.py` in ~/work/mishmeret, ps) started 2026-12-09 11:11:11, after
  the move; at 11:09 it was still the one started at 02:34. /api/board answers 200.
- The move's worktree and branch are gone (`git worktree list`, `git branch --list`).
