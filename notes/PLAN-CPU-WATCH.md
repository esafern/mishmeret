## The case

The CPU watch (~/work/CLAUDE.md, "Machine load"; #431) is a loop in mishmeret-operator's own session
(notes/cpu-watch/cpu_watch.sh, untracked in the main clone): it dies at each of that session's finishes. The Board
holds 50 notices, each a message headed "LOW RESOURCE MODE", 49 from mishmeret-operator and 1 from girsa-operator: 18
on 2026-12-14, 12 on 12-15, 8 on 12-16, none on 12-17 to 12-19, and 12 on 12-20. The operator's #1538: nothing
watched from 12-16 until 12-20 17:17, when it started the loop again. Today the mode flapped: on (#1559), off
(#1562), on (#1565), off (#1568) in eight minutes, each notice ringing every idle role.

The reviewer asked for the watch to run outside any session, by launchd, with its notices on the Board as now
(#1538). The interview (Board #127, #129, #132):
- #127 A: the job sends the notices itself, under a sender name no role has, "cpu-watch".
- #129 B: off needs two readings over 30% a minute apart, as on needs two under 15%. The line in ~/work/CLAUDE.md
  is the reviewer's to change; the new line, for them: "Off when idle is back over 30% on two readings a minute
  apart."
- #132 B: a notice rings a running role but never starts a finished one; a finished role finds it in its inbox at
  its next start.

THE PROTOTYPE'S MEASURE (the scratchpad's cpuw/, main 5255993):
- One reading, `top -l 2 -n 0 -s 2`, its second sample: 2.75 s real (`/usr/bin/time -p`).
- wake.py, on placeholder events against main's board.py: a message to mishmeret-builder from "cpu-watch", a sender
  that is no role, after its session ended - `_new_work` gives "message #9001" (the watch starts the role); a running
  idle session - `rings` rings it. #132 B changes the first and keeps the second.
- `board.py send --role cpu-watch` is refused today (`_check_role`: unknown role), and `send --to Girsa/...` takes a
  sender only from Girsa's `projects.Mishmeret.accept`, which lists the four roles.

## The design

1. `mishmeret/cpu_watch.py`, one run a reading; launchd runs it every 60 s. It reads idle from `top`'s second
   sample. Its state is `<board_dir>/cpu_watch.json`, read, changed and written under its `.lock`, as
   `budget_notice` and `record_session` do (the verifier's NIT 1): the mode (on or off), the last reading (time,
   idle) and the count of failed reads in a row.
   - A PAIR is this reading and the last kept one, at least 45 s and at most 150 s apart (the verifier's LOW 2: no
     least gap paired a hand run with the job's, as #1562's 18:29:55 and 18:30:00 were; a sleeping machine's gap
     pairs nothing). A reading under 45 s after the last kept one is not kept: the state is left as it was, and the
     run says so. Off to on: a pair both under 15%. On to off: a pair both over 30%. Anything else: the reading is
     kept, no notice.
   - A failed read (top's exit not 0, or no idle line) is no reading: it breaks the pair, goes to the job's log, and
     the count rises. At the fifth in a row, one message to the operator role, "the CPU watch cannot read the CPU:
     ...", sent once until a read succeeds. It is not a notice (the verifier's NOTE 5): it starts a finished
     operator, since only a session can mend the job.
   - The notice: "LOW RESOURCE MODE ON, from the CPU watch (~/work/CLAUDE.md, "Machine load"): CPU idle X% at T and
     Y% at T2. No new long or heavy job; a job already running may finish; quick jobs go on. Off when idle is over
     30% on two readings a minute apart." OFF the same way. The times are the readings' own. With it, the three
     busiest processes (`ps -Ao pid,pcpu,comm -r`, the command's last part), each with its working folder (`lsof
     -a -d cwd -p PID -Fn`, 0.00-0.02 s each, measured), the home folder written `~`: a worktree's name tells whose
     job it is, as the operator's notices said it (the verifier's NOTE 3). A process whose folder cannot be read (a
     system one's: mds_stores, WindowServer here) is named alone.
   - `--status` prints the state and runs nothing; `--dry-run` reads and decides, and prints the notice it would send
     without sending or writing the state.
2. Its sender: `board.notice(text, to)`, no CLI, writes a message from "cpu-watch" with `"notice": true` to each role
   of the config, and for each `Project/role` in the config's `cpu_watch.also`, into that project's Board through
   `_send_out`, which gains the extra field (the verifier's NOTE 1: from "Mishmeret/cpu-watch", `"notice": true`,
   that project's accept list read as now). `send` still refuses the name; `notice()` takes any text, so a session's
   own Python could call it - no guard rule, by its reach: a false notice reaches no main, push, other role's
   authority, reviewer's file or secret, and every message is kept with its sender (the verifier's NOTE 4).
3. #132 B: `due()` passes `notices=False` to `_new_work`, which then skips a message with `"notice": true`; `rings()`
   keeps it, in its own words, "the watch (not the reviewer): notice #N for you - board.py inbox --role ROLE". A
   project's watch does this once its pin carries it: until Girsa moves its pin, a notice there starts
   girsa-operator as any message does.
   - THE RING'S TURN IS NOT WORK (the verifier's NOTE 2): `role_usage.last_work_end` skips a turn whose prompt is a
     notice's ring, as it skips a keep-alive's, so a notice does not keep an idle Claude Code role up its limit again.
     A pi role's limit runs from its presence turning idle (pi_guard.ts), which the ring's turn moves: its cost, said
     in REFERENCE.
4. THE COMMAND AND THE PIN (the verifier's LOW 1): the plist runs `/bin/bash <the project>/agents.sh --cpu-watch`,
   the project's shim, as the watch's runs `agents.sh --watch` - so each run takes the current pin; the pinned
   `agents.sh` runs that pin's `cpu_watch.py` under the project's config. The install: `bash agents-morning.sh
   --install-cpu-watch` and `--remove-cpu-watch`, written like `--install-watch` (label `<prefix>.cpu-watch`, every
   60 s, its log in the state folder). The install refuses a config with no `cpu_watch` key: one machine wants one
   watch, and only the project whose config names it installs it (Mishmeret's: `{"also": ["Girsa/girsa-operator"]}`).
   `cpu_watch` is optional and outside config.PARTS; a pin without it refuses the key ("unknown cpu_watch"), so the
   key goes in with the own pin move to a commit carrying it, in one commit (as 1b's key did, V350).
   - A BUG ON THE WAY: `agents-morning.sh` takes an unknown flag as the morning run (the verifier read
     `--install-cpu-watch` at dbb4eb9 falling through to step 1). It now refuses any first argument starting `--`
     that it does not know, before the morning run.

## Not in it

The thresholds (15%, 30%) and a reading a minute stay. Job slots (#123 A) reading the mode is that piece's. No
guard rule (item 2). The processes' names and folders go to the local Boards only.

## After the landing (not the builder's), in this order

1. mishmeret-operator moves Mishmeret's own pin to a commit carrying this, adding `cpu_watch` to Mishmeret's config
   in the same commit, R50 run there.
2. Then it installs the job (`bash agents-morning.sh --install-cpu-watch`), sees one run's notice or state in
   `--status`, and drops the loop from its start.
3. girsa-operator adds "cpu-watch" to Girsa's `projects.Mishmeret.accept` (a request sent by the operator); until
   then the Girsa copy is refused and said in the job's log.
4. The reviewer changes the line in ~/work/CLAUDE.md (#129 B).

## The tests

`tests/test_cpu_watch.py`, on a placeholder project and a stand-in `top`, `ps` and `lsof`: on at two readings under
15% and not at one; off at two over 30% and not at one; a pair beyond 150 s not paired; a reading 5 s after the last
not kept, the state unchanged (LOW 2); a failed read breaking the pair, and the fifth sending one message, once, not
a notice; the notice to every role, and to `also`'s role on a second placeholder Board with `"notice": true` (NOTE
1); the processes with their folders, `~` for home; `--dry-run` writing nothing. tests/test_board.py: `due` does not
start a role for a notice, `rings` rings it in its own words. tests/test_role_usage.py (or where last_work_end's
keep-alive test is): a notice ring's turn is not work. The shell tests of agents-morning.sh: the install refuses
with no `cpu_watch` key; the plist's command is the project's `agents.sh --cpu-watch`; an unknown flag is refused,
and no morning run starts. THE CASE UNDER THE PLIST'S ENVIRONMENT (LOW 1): one run of `agents.sh --cpu-watch` from a
scratch project under `env -i` with the plist's PATH, through its shim to its pin, its state written.
Each rule's mutation in notes/cpu-job/mutations.json, red with it taken out (notes/cpu-watch/ is the operator's
untracked script, retired at the install).

## Files

mishmeret/cpu_watch.py (new), mishmeret/board.py, mishmeret/role_usage.py, mishmeret/agents.sh (`--cpu-watch`),
mishmeret/agents-morning.sh, mishmeret/config.py (the optional key's check), tests/test_cpu_watch.py (new),
tests/test_board.py, the role_usage and agents-morning.sh tests' files, docs/REFERENCE.md, README.md,
notes/cpu-job/mutations.json (new), notes/PLAN-CPU-WATCH.md.

## The build (0e0076f)

- Where the plan's tests went: role_usage's (a notice's ring no work, no request) in tests/test_board.py's new test,
  beside `due`'s; agents-morning.sh's and agents.sh's in tests/test_cpu_watch.py. tests/test_config.py's sample config
  gains `cpu_watch`, since its optional-fields test drops every OPTIONAL key from it.
- FOUND IN THE BUILD, beyond NOTE 2: `due()` never finished an idle role holding any unacted message
  (board.py's finish check), so an unread notice would have held a role up for good, not two hours. A notice there
  is now passed over (row b3).
- The mutations, notes/cpu-job/mutations.json through guard-measure's mutate.py, the selection tests/test_cpu_watch.py
  and the new test in tests/test_board.py: 23 rows, 23 RED, after two GREEN on the first run (c1, on at one reading;
  c5, a failed read keeping the pair) were answered by a case each in the tests.
- THE CASE UNDER THE PLIST'S ENVIRONMENT (LOW 1): a scratch project pinning 0e0076f (its `.pins/<sha>` from `git
  archive`, Mishmeret's own shim and agents.sh copied, the tests' placeholder config with `cpu_watch`), run as
  `env -i HOME=... PATH=<the plist's> /bin/bash <proj>/agents.sh --cpu-watch`: rc 0, one reading kept (59.84%),
  `--status` printing it. The script: the scratchpad's cpuw/case-plist.sh, its output case-plist.txt.
- LANDED ed2564f5..8f6dedf2 (READY TO LAND #1605). ITS ROUND (the verifier's NOTE 1, NITs 1-3): another project's
  refusal tested, a project listed before one that accepts, and its row c12; the install test's "no morning run"
  reads the run's own "Step 1"; `tilde` taken from setup_project, not a fourth copy (c9 re-pointed with it). NIT 2,
  kept as built: the notice names the rule's thresholds, not "~/work/CLAUDE.md" - one machine's file, and this code
  ships to every project that pins it.
- THE DOCS ROUND (the reviewer's Board #136 A; mishmeret-operator's #1613 LOW and #1641, the architect's #1617): the
  documented `agents.sh --cpu-watch --status` is refused in a session, as every `agents.sh` form is ([wezterm-live]).
  The install's closing line now prints the pin's own command, `MISHMERET_CONFIG=<config> <python>
  <pin>/mishmeret/cpu_watch.py --status`, and the install test runs that line (rc 0, the state) - row s4, RED with
  the old words; REFERENCE names that form for `--status` and `--dry-run` (both run from a session, rc 0, on the own
  pin 8f6dedf); the sessions skill says `bash agents.sh`, `bash agents.sh ROLE` and `--resume` are the reviewer's
  terminal's, never typed in a session. The sweep (`git grep agents.sh`): every other mention is a script's own
  output in the reviewer's terminal, a comment, or what a script does; the skill's test-server line (`env -u TMUX
  TMUX_TMPDIR=<folder> WEZTERM_UNIX_SOCKET=<socket> bash agents.sh`) kept - the verifier measured it let through.
  LANDED c4ed708b..d844d35c (#1649). Its round (LOW 1, NIT 1): the test runs the printed line with MISHMERET_CONFIG
  and CLAUDE_PROJECT_DIR taken out of its environment, from a folder in no git tree - row s5, the line without its
  config, RED (a ConfigError); NIT 1's space.
