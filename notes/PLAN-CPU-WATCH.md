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
   sample. Its state is `<board_dir>/cpu_watch.json`, under a lock: the mode (on or off), the last reading (time,
   idle) and the count of failed reads in a row.
   - Off to on: this reading and the last both under 15%, the last within 150 s (a sleeping machine's gap pairs
     nothing). On to off: both over 30%, the same way. Anything else: the reading is kept, no notice.
   - A failed read (top's exit not 0, or no idle line) is no reading: it breaks the pair, goes to the job's log, and
     the count rises. At the fifth in a row, one message to the operator role, "the CPU watch cannot read the CPU:
     ...", sent once until a read succeeds.
   - The notice: "LOW RESOURCE MODE ON, from the CPU watch (~/work/CLAUDE.md, "Machine load"): CPU idle X% at T and
     Y% at T2. No new long or heavy job; a job already running may finish; quick jobs go on. Off when idle is over
     30% on two readings a minute apart." with the three busiest processes (`ps -Ao pcpu,comm -r`, the name only);
     OFF the same way. The times are the readings' own.
   - `--status` prints the state and runs nothing; `--dry-run` reads and decides, and prints the notice it would send
     without sending or writing the state.
2. Its sender: `board.notice(text, to)`, no CLI, writes a message from "cpu-watch" with `"notice": true` to each role
   of the config, and for each `Project/role` in the config's `cpu_watch.also`, into that project's Board as
   `_send_out` does (from "Mishmeret/cpu-watch", that project's accept list read the same way). No session can send
   free text under the name: `send` still refuses the role, and the job's only text is its own notice.
3. #132 B: `due()` passes `notices=False` to `_new_work`, which then skips a message with `"notice": true`; `rings()`
   keeps it. A project's watch does this once its pin carries it: until Girsa moves its pin, a notice there starts
   girsa-operator as any message does.
4. The install: `bash agents-morning.sh --install-cpu-watch` and `--remove-cpu-watch`, written like
   `--install-watch` (label `<prefix>.cpu-watch`, every 60 s, its log in the state folder). The install refuses a
   config with no `cpu_watch` key: one machine wants one watch, and only the project whose config names it installs it
   (Mishmeret's: `{"also": ["Girsa/girsa-operator"]}`). `cpu_watch` is optional and outside config.PARTS.

## Not in it

The thresholds (15%, 30%) and a reading a minute stay. Job slots (#123 A) reading the mode is that piece's. No
guard rule: a session running cpu_watch.py by hand reads the same CPU under the same lock and sends only the job's
own notice. The `ps` names go to the local Board only.

## After the landing (not the builder's)

mishmeret-operator installs it (`--install-cpu-watch`), drops the loop from its start, and adds `cpu_watch` to
Mishmeret's config. girsa-operator adds "cpu-watch" to Girsa's `projects.Mishmeret.accept` (a request sent by the
operator). The reviewer changes the line in ~/work/CLAUDE.md (#129 B).

## The tests

`tests/test_cpu_watch.py`, on a placeholder project and a stand-in `top`: on at two readings under 15% and not at
one; off at two over 30% and not at one; a pair beyond 150 s not paired; a failed read breaking the pair, and the
fifth sending one message, once; the notice to every role and to `also`'s role on a second placeholder Board;
`--dry-run` writing nothing. tests/test_board.py: `due` does not start a role for a notice, `rings` rings it.
tests/test_setup_project.py or the shell test of agents-morning.sh: the install refuses with no `cpu_watch` key.
Each rule's mutation in notes/cpu-job/mutations.json, red with it taken out (notes/cpu-watch/ is the operator's
untracked script, retired at the install).

## Files

mishmeret/cpu_watch.py (new), mishmeret/board.py, mishmeret/agents-morning.sh, mishmeret/config.py (the optional
key's check), tests/test_cpu_watch.py (new), tests/test_board.py, docs/REFERENCE.md, README.md,
notes/cpu-job/mutations.json (new), notes/PLAN-CPU-WATCH.md.
