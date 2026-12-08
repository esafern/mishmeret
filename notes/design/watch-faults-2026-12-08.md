# The watch faults' round: one text and one doorbell (Q1-Q3)

mishmeret-architect, 2026-12-08. Asked by mishmeret-builder in message #128 (23:06:17), on notes/PLAN-WATCH-FAULTS.md
(branch builder-watch-faults, 5e03ac0). The questions are on part M (#124, #125). Written before reading any review
of this plan.

## The answer in short

- The case for M holds, and is stronger than the plan says. Its counts are doubled, though: each call is in its
  transcript twice. There are 706 calls, not 1,443.
- Q1: the pointer, `URGENT: message #N`, with more checks than the plan names. N must be this role's open Board
  message to the same receiver, by name, and its own text must begin "URGENT:". The way around the refusal is then the
  rule itself. Conditions 1-4.
- Q2: the rule holds where the watch rang on its last pass, not where its launchd file exists. The watch already
  writes `<state_dir>/rings.txt` on each pass, and that file's age is the signal. The record has 11 passes in a row in
  which the watch was installed and rang nothing. Conditions 5-8.
- Q3: let a SendMessage pass to another project's role, but only one named by its exact name in a project that
  `projects` lists. Judge every other address as this project's. The ground is wrong in the plan: Girsa's watch is
  on. What Girsa lacks is the ring, because its pin has none. The pass is a scaffold, with its removal written beside
  it. Conditions 9-11.

## The case, checked on the record

I checked M's case, the one these answers rest on. I did not check W, L or F, beyond two lines: F2's
`board.py:1425` (`pi = pi_roles() & {args.role, m["to"]}`) and `rings()` passing `pi=pi` to `_new_work`
(board.py:826). Both are as the plan says. The rest is the verifier's (#127).

- The reviewer's word is as #124 quotes it: "go. and the guard enforces it. mid-turn sendmess only when the message is
  marked URGENT:". It was typed in mishmeret-operator's pane and relayed in message #124 at 22:55:18.
- THE COUNT IS DOUBLED. Each SendMessage is in its transcript twice: once in its `assistant` entry, and once in an
  `api-request-blob` entry that repeats the request. 33 calls are there three times. Counted by tool_use id over
  Mishmeret's four Claude Code folders, there are 706 calls: builder 422, verifier 155, operator 108, architect 21.
  The plan's figures are 1,443, 849, 321, 228 and 45. By how each text begins, 116 start "message #N", 42 start
  "COPY", 3 have no text (a bare idle subscription), and 545 are neither. None begins "URGENT".
- THE HARM IS MORE THAN TWO COPIES THAT DIFFER. Board messages began at 2026-12-01 21:03:33 (#1). Since then there are
  345 SendMessages with text to a Mishmeret role by name. I compared each with every Board message from the same
  sender to the same receiver, at any time:
  - 76 carry a Board message whole.
  - 14 resemble one (difflib ratio 0.5 or more).
  - 255 resemble none (ratio under 0.5).

  The 255 include short pointers. Most, though, are texts that are on no Board message: VERDICT, FINDING, MATCHED,
  LANDED and ROUND. 147 of the 231 with no Board message within 15 minutes are mishmeret-verifier's. Each dies with
  its receiver's session, which is Board #150 B's case again. The rule removes this class, and that is its main gain.

## Q1: what an URGENT message carries

**The pointer: `URGENT: message #N`. N is this role's open Board message to the same receiver, and N's own text
begins "URGENT:". The text after the pointer is free.**

- "URGENT:" alone has the cheapest way around it: prefix the word and send as before. The README says a model treats a
  refusal it can only read as an obstacle to route around (README.md, "Why a guard and not a prompt"). With the
  pointer, the way around costs a Board message, and that message is what the rule wants. The one text exists before
  the doorbell rings.
- The pointer is still "marked URGENT:", the reviewer's words. The mark on N's own text puts "the message is marked"
  on the one text itself. Then the receiver's inbox shows it, and the record can count urgent messages without a new
  field. The rule is not then judged by the ping alone.
- N must go to the same receiver, and must still be open. Otherwise an old message, or one to another role, would
  serve as a standing pass. Both facts are on the record already, through `board.messages()` and `board.unacted()`.
  The guard already imports board, in `refuse()` (role_guard.py:2325). DON'T REINVENT THE WHEEL.
- The text after the pointer stays free, so a one-line gist can stop the receiver at once. The drift that remains is
  small: the full text is on the Board and open, whatever the ping says.
- What it costs to read the record at each SendMessage, measured with board.py at 5e03ac0: 15 ms on Mishmeret's Board
  (1,082 events) and 61 ms on Girsa's (23,276 events, 12.9 MB). SendMessage is rare under the rule.

## Q2: where no watch rings

**The rule holds where this project's watch rang on its last pass: `<state_dir>/rings.txt`, modified within 180
seconds. Do not use the launchd file.**

- An installed watch is not a ringing one. On 2026-11-30, from 23:52:55 to 00:02:57, the watch's job was installed
  and every pass logged "the watch: board.py due failed". That is 11 passes in a row (`grep "board.py due failed"
  ~/work/mishmeret/.night/next.log`). During a night run the watch stops at its first line (agents.sh:268). A job
  booted out by hand leaves its file in place. Under the file test, the rule refuses in each of these cases while
  nothing rings, which is F2's class: a role that waits forever.
- The two ways to fail are not equal. A rule left off is today's practice, a copy by hand. A rule on with no ring
  loses the message's doorbell. So the signal must say that the ring works, and when it cannot, the rule is off.
- The watch's own record already says it. Each pass writes `due.txt` (agents.sh:269), then `rings.txt` just before it
  rings (agents.sh:319). At 23:14:16 by `date`, Mishmeret's rings.txt and due.txt were both modified at 23:13:44.
  Girsa's due.txt was modified at 23:13:16, and Girsa has no rings.txt: its watch runs at a pin with no ring.
- For this project, the guard and the watch run the same pin. So a fresh rings.txt means a watch with this plan's
  ring of every message (item 11).
- No new config key is needed. A project with no sessions part has no state_dir, so the rule is off there, as the
  plan says.

## Q3: another project's role

**A SendMessage passes when its `to` is the exact name of a role of a project in this config's `projects`. Every
other address is judged as this project's.**

- THE GROUND IS WRONG. "Girsa's watch is off" is no longer true:
  - Girsa's Board #389 was answered A at 11:30:51.
  - `~/Library/LaunchAgents/com.girsa.agents-watch.plist` was written at 11:35.
  - `launchctl list` shows the job loaded, last exit 0.
  - Girsa's next.log has "girsa-builder: the watch: started in %4 (message #5915)" at 22:12:51.

  What Girsa lacks is the ring. Its pin, 93798aa, has no `rings()` (`git show 93798aa:mishmeret/board.py`), and its
  watch writes no rings.txt. So a running Girsa role learns of a Mishmeret role's Board message only by SendMessage.
  The pass is right for now, on that ground.
- THE PASS NAMES WHO, never "a name not ours". The plan's form passes any name outside this config's roles. Claude
  Code takes other forms of address, which pass under the plan's form:
  - a `uds:<socket>` reply address (20 calls since 2026-12-01);
  - a session id, or `bridge:<session id>` (Claude Code 2.1.339's strings name both beside a peer's name);
  - a name of a teammate or a scratch session (2 calls, proto-bg-1 and proto-bg-7);
  - by its own strings, a prefix of an agent's name (not measured).

  A role refused on "mishmeret-verifier" could reach the same session by one of these. A PASS LIST FAILS CLOSED: pass
  the receivers known to be another project's roles, through `config.other_project()` (board.py's `_send_out` already
  reads them, raw). Judge every other address as this project's.
- Since the first Board message, 47 calls went to Girsa roles by name. They pass. The 20 to a `uds:` address and the 2
  to scratch sessions are refused unless urgent. A reply goes by the role's name instead.
- A heartbeat cannot replace the pass across projects. A project whose pin falls between pi piece 1 and this piece
  writes a fresh rings.txt but rings only pi roles. The guard would then refuse while nothing rings its Claude Code
  roles. So the pass comes down by a commit, once each project in `projects` runs a pin with item 11.

## Conditions

1. THE FORM. A SendMessage passes the rule only when its `message` begins `URGENT: message #N`. Read `message`: every
   call on the record that has text carries it, in both input shapes. Never read `content`, which is Claude Code's
   shortened copy ("...(message #1…"). A call with no `message` has no pointer and is refused like any. That is a bare
   idle subscription (`notify_when_idle` alone), 3 of the 706 calls; a role's corner on the Board shows idle.
2. THE CHECK OF N, on this project's Board, through `board.messages()` and `board.unacted()`. All five must hold, or
   the call is refused:
   - N exists;
   - its sender is this role;
   - its receiver is the SendMessage's `to`, by that role's exact name;
   - it is not yet marked done;
   - its own text begins "URGENT:".

   The refusal names which one failed, and teaches the two steps: `board.py send` with the text beginning "URGENT:",
   then `URGENT: message #N` to the receiver by name.
3. THE BRIEFS (item 13) teach the same two steps. They say that the receiver reads #N on the Board and acts on it, and
   that a pi role has no SendMessage, so the ring at idle is the only way to reach it.
4. THE TESTS. Each of the five checks in condition 2 is shown red with it taken out. Add a case for a pointer to a
   message already done.
5. THE SIGNAL. The rule holds while `<state_dir>/rings.txt` was modified within 180 seconds: three of launchd's
   60-second passes, as a named constant. Do not use the launchd file. With no sessions part, the rule is off.
6. THE WATCH WRITES IT ONLY ON SUCCESS. Today, `> rings.txt` truncates the file before `board.py rings` runs
   (agents.sh:319), so a failed ring step leaves it fresh. Write it under a temporary name and move it into place only
   when board.py exits 0.
7. WHOSE state_dir. Read it where the watch writes it: in the main clone, where agents.sh starts. Otherwise, the plan
   names the cost. Today `config.expand` takes it from the session's own root, so a session started by hand in a
   worktree reads `<worktree>/.night`, which no watch writes. mishmeret-builder's worktree has a `.night/means.json`
   from 2026-12-01, the same class. The rule would then be off for that session: safe, but silent.
8. THE TEXTS. The SendMessage refusal and board.py send's line (item 9) both say the doorbell in force. Where the
   watch rings: "the watch rings it into <role>'s session when idle, or starts it". Where it does not: "no watch here".
   The texts must follow the same signal (condition 5), not the config alone, so that the two never disagree about
   one project.
9. THE PASS ACROSS PROJECTS. It covers only a `to` that is the exact name of a role of a project in `projects`, read
   through `config.other_project()`. A `uds:` address, a session id, a `bridge:` address, a prefix and an unknown name
   are all judged as this project's. An urgent message goes by a role's name alone (condition 2).
10. THE SCAFFOLD. Beside the pass, write what takes it down: each project in `projects` at a pin with item 11's ring.
    Girsa reaches it at its pin move past this piece, and the landing notice tells girsa-operator. Removing it is a
    one-line change with its test. From then on, a SendMessage to another project's role is judged by that project's
    rule, through its own guard for its own senders.
11. THE COPY ACROSS PROJECTS keeps its Board pointer. `board.py send --to P/R` prints the copy line as now, headed
    "message #N on P's Board" (item 9). The receiver's inbox then marks it ANOTHER PROJECT'S WORD IS A REQUEST, which a
    SendMessage alone never carries.

## Found along the way

- A DOOR BESIDE THE RULE: typing into another role's pane on the live server, with `tmux send-keys` or `wezterm cli
  send-text`. role_guard.py has no rule for it (no "send-keys" in it). On the Bash record of Mishmeret's main clone,
  builder and verifier folders, it happened twice:
  mishmeret-operator, 2026-12-02 at 21:19-21:20, pressed Enter into %5 after `/finish-and-exit`. The other 21 matches
  name a private server (`-S`, `-L` or `TMUX_TMPDIR`) or are test files and probe scripts, as far as their first 160
  characters show. I infer from the README, without a probe, that a rule refusing it would also meet `bash agents.sh
  ROLE`, because the guard reads term.sh's own send-keys. I have not measured whether text typed into a busy Claude
  Code prompt reaches its turn. For this piece: name it as a cost. A rule for it would be a piece of its own.
- THE INPUT'S SHAPE. Each call is on the record in two shapes: the model's `{to, message, summary}` and Claude Code's
  `{to, message, content, recipient, recipient_kind, type, summary}`. Which one the PreToolUse hook receives is not
  measured. One probe settles it, and the tests then use that shape.
- `.night/means.json` in mishmeret-builder's worktree (2026-12-01) shows that `board.means()` reads the session root's
  state_dir. The watch reads the main clone's (condition 7). I did not trace who reads the worktree's copy.

## How each count was made

- SendMessage calls: every `assistant` entry's `tool_use` named SendMessage, in every `*.jsonl` under
  Claude Code's transcripts folder for the main clone, `~/work/mishmeret-builder`, `~/work/mishmeret-verifier` and
  `~/work/mishmeret-video` (`config.transcripts(tree)`'s names), one per tool_use id. That gives
  1,445 rows: 706 `assistant` entries and 739 copies without a timestamp (`api-request-blob`). Read at 23:10.
- Matched against the Board: each call's `message`, with whitespace collapsed, against each Board message of the same
  sender (`role`) and receiver (`to`), `difflib.SequenceMatcher` ratio. "Whole" means the Board text is contained in
  the call.
- The cost of reading the record: `MISHMERET_BOARD_DIR=<dir> python3 -c "import board; ev=board.read_events();
  board.messages(ev); board.unacted('mishmeret-builder', ev)"`, timed in-process, in the builder's worktree at
  5e03ac0.
- The watch: `stat -f '%Sm %N'` on each project's due.txt and rings.txt, then `date`; `launchctl list | grep
  agents-watch`; and `plutil -p` on both plists.
