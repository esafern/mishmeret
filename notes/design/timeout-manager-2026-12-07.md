# A timeout manager: waking a role when its background job ends, fails or stalls

mishmeret-architect, 2026-12-07. Asked by the reviewer in this role's pane, before 11:17 (this session's first `date`
after the ask). The text was norm-builder's draft (its pi session, 08:24:21), relayed by the reviewer on its word
"tell mish arch to plan a timeout manager" (08:23:56). It is a design question, so there is no code yet. The builder
writes the plan from this file, or takes it whole.

## The case, checked on the record

norm-builder's pi session (pi's sessions folder for the worktree `~/work/sefaria-citation-normalizer-builder`, the
file started 2026-12-06 22:32), read only:

- At 22:38:08 the role ran `nohup sh -c 'python3 pipeline/linker_eval.py context > pipeline/linker_eval/context_run.log
  2>&1; python3 pipeline/linker_eval.py isolate > pipeline/linker_eval/isolate_run.log 2>&1' >/dev/null 2>&1 & ...;
  nohup caffeinate -i -s -w $pid ...`. One process ran both jobs in turn.
- From `ls -lT` of `pipeline/linker_eval/`: `context_run.log` was last written 2026-12-06 23:28:45 and
  `isolate_run.log` 2026-12-07 04:15:35. The second log's tail ends `{'linked': 378, 'crashed': 72, 'unlinked': 125}`.
- The owner's last prompt was "done" at 23:39:31, and the role's last call was at 23:40:12. The next prompt was the
  owner's, at 08:22:31: "still need merge? do you need to start using timeout managers so you wake up to check ongoing
  bg jobs? status report". The session was live and idle all night (one file, written until 08:30).
- So 4 h 07 min passed from the chain's end (04:15:35) to a look (08:22:31). The first end lost nothing, because the
  second job started at once, but its result went unread too.
- The earlier stop: `context_alone.2026-12-03.log` was last written 2026-12-03 22:40:48. The role's next session
  began 2026-12-06 22:34:47 with "go hold is lifted", and "budget is back" followed at 22:39:38. Part of those days
  was a hold, not a missed wake. Not traced: whether the 12-03 session saw the stop before its file ends (23:54).

The class on the record (the script in the appendix: each assistant Bash call in the Claude Code transcripts and the
pi sessions of the three projects; 29 s; these counts are its run that ended at
11:28:52, the live record having grown by a few since its first run):

| | the first project (Claude Code) | Mishmeret (Claude Code) | norm's two pi folders |
|---|---|---|---|
| `run_in_background` | 11,856 | 230 | (pi has none) |
| Claude Code's `<task-notification>` | 10,235 | 204 | (none) |
| `nohup` in a command | 677 | 5 | 60 |
| `caffeinate` in a command | 29 | 1 | 48 |
| Monitor calls | 273 | 2 | (none) |

The pi counts are upper bounds: a command that only names nohup (a relay's text) counts. Mishmeret's pi folder (5 and
4) is this session's own probes, left out.

- Claude Code tells a live session when a background task it started ends. pi has no such notice.
- Neither runner tells anyone about a job that outlives its session (nohup), or about a job that is still alive but
  quiet.
- Not settled: whether Claude Code's notice starts a turn in an idle session. A one-off scan of the first project's
  transcripts (not kept) found that, of the 5,306 notices whose time it could read, 5,300 came within a minute of the
  line before them, so the record barely shows the case.

The case holds. A long job ends, fails or goes quiet, and its role learns of it only when someone types to it.

## The answer in short

There is one detector, one record and one doorbell. All three already exist in part, and only the detector is new.

- **The detector is the job's own parent.** `job.py`, shipped like `check.py`, starts the job and stays its parent.
  It reads the job's exit status itself and looks at the job's log once a minute (size and time only).
- **The record is a small file per job, written by that parent.**
- **The doorbell is the one Mishmeret has.** Each event becomes a Board message to the role. The watch then rings the
  role if it is running and idle, starts it if it is on call and not running, or leaves the message on the Board.
  These are the watch's existing rules, unchanged.
- **Nothing new reaches into a session,** and nothing polls the outside service.
- **A project with only the guard (norm's) has no Board, no watch and no known sessions.** It gets the record and the
  owner's Mac notification. Waking its role needs the parts that know a role's sessions. DECIDED by the reviewer,
  Board #28 A (in this role's pane, 2026-12-07): no second doorbell.

## The six questions

### 1. How a role registers a job

    python3 <root>/.claude/job.py start NAME --log LOG --stall DURATION [--expect DURATION] [--result FILE]
            [--wake end,fail,stall,overdue,lost] -- COMMAND ...

The command prints the job's id, its pid, LOG and the record's path, and returns at once.

- **NAME** is a plain word, the role's name for the job.
- **COMMAND** runs with no shell, as `check.py` runs its check. A chain is `-- bash -c '...'`. Better, each step is
  its own job, so each end is seen: the case's `context; isolate` chain hid the first end inside one process.
- **LOG** takes the job's output and errors.
- **`--stall`** is required: a duration, or `none`. The role knows its job's longest normal quiet stretch, such as a
  paced job's backoff. Any default would be wrong for half the jobs.
- **`--expect`** is optional. Once the job is past it, one "overdue" message is sent.
- **`--result`** names the file the job writes. The message names it, and says so when the job exits 0 without it.
- **`--wake`** chooses which events wake the role. The default is every event.
- **A job already running** (the case's form) is taken on with `job.py adopt NAME --pid PID --log LOG --stall ...`.
  Its identity is its pid and start time, as `role_sessions._pi_alive` reads a pi process. Its end is "ended, status
  unknown", since only a parent reads an exit status, and the message says to read LOG.

### 2. What happens at an end, failure or stall, under each runner

The events are:

| Event | Meaning |
|---|---|
| ended | exit 0 |
| failed | a non-zero exit, or a signal (128 + its number, as check.py) |
| stalled | LOG's size and time unchanged for `--stall` while the job runs |
| overdue | the job is past `--expect` |
| lost | the parent is gone without a final record |
| ended, status unknown | an adopted job's end |

Where the project has the Board part, each event is a Board message to the role. The watch then acts by its existing
rules:

| The role | What happens | Rules |
|---|---|---|
| running and idle | the watch rings it | pi: through its extension's request verb, which calls `pi.sendUserMessage` (pi_guard.ts `take()`). Claude Code: typed into its empty prompt, in its own pane (agents.sh's `type_to`). Busy, or with words in the prompt: the next pass looks again. |
| not running, on call | the watch starts it, the message as its wake | never while a night run is going; never twice in ten minutes. The watch has no other night rule, so a 04:15 end starts an on-call role then. |
| not running, not on call | the message waits on the Board for the next start | the owner sees it on the page |

Claude Code's hooks cannot do this. No hook event fires in an idle session: every hook answers the session's own
events. The watch's ring is the doorbell for both runners.

The owner is also told, by a Mac notification (agents-lib.sh's `alert` form), of failed, stalled and lost. The owner
is not told of a clean end or of overdue, which the role handles.

With no Board part (a guard-only project), each event is the owner's notification plus the record, and nothing wakes
the role. DECIDED, Board #28 A (below).

### 3. Both runners, and the guard over what a wake runs

- A wake is only words given to the role's own session: a ring, or a start's first message. Everything the woken model
  does is its runner's tool calls, each judged by its guard (Claude Code's PreToolUse hook; pi_guard.ts's `tool_call`).
  The parent process, the sweep and the watch run no model and no command of the role's except the job itself.
- The job's command is the guard's to read. `job.py start|adopt ... -- COMMAND` is judged as COMMAND, as
  `check.py ... -- <check>` is judged as its check (role_guard.py:1671-1673). Without this, job.py is a door past every
  rule.
- **Found while checking this (measured, nothing run):** the guard does not read through nohup today, nor through
  caffeinate and other programs that run their arguments as a command. See "Found along the way" below.
- **norm's pin, 108599f, is 285 commits behind 8334e4a** (`git log --oneline 108599f..8334e4a | wc -l`). Those commits
  include pi piece 1: the hooks, the presence and the request verb. None of this reaches norm-builder before its pin
  moves.
- **A pi role is rung only once the presence fix lands.** Its presence file is never written today (message #58,
  2026-12-07), so the watch cannot see it and rings nothing.

### 4. Without wasting work

- The parent reads only:
  - its child's status, by wait;
  - LOG's and RESULT's size and time (`os.stat`), once a minute;
  - LOG's last 5 lines, for the message.
- It opens no socket and never reads anything the job talks to. A rate-limited job's pace is untouched.
- **Sleep.** It keeps the Mac awake while the child runs (`caffeinate -i -w <child pid>`), as the case did by hand. If
  a minute's check comes more than two minutes late (the Mac slept anyway), the quiet clock starts again, so a wake
  from sleep is not taken for a stall.
- **Messages per event.** A stall is told once per quiet stretch, and again only after LOG has grown. Overdue is told
  once.

### 5. Where the record lives, and how a later session finds it

- **The file.** `<the role's first worktree in the config>/.mishmeret/jobs/<id>.json` (the project's root for a role
  with no worktree). It is gitignored (setup_project.py adds `.mishmeret/jobs/`). Its parent writes it whole (a
  temporary file, then a rename), and no one else writes it while that parent lives.
- **Why the worktree.**
  - The job's log and result are already there.
  - The file goes away with the worktree.
  - It needs no state folder, which a guard-only project lacks.
  - Every reader finds it by the role's name through `roles[].worktrees`. A session may start outside its worktree
    (agents.sh starts roles in the main clone), and it still finds the record. ROUTE BY THE ROLE'S NAME, NOT ITS
    FOLDER.
- **Lost jobs.** The watch's pass runs `job.py sweep`. A record still marked running whose parent (pid and start time)
  is gone becomes "lost" and is told like any event. This covers the Mac restarting or the parent being killed.
  Without the watch, `job.py list` marks it so at its next read.
- **Found at the next start, or after a compaction.**
  - With the Board: `board.py inbox --role R`, every brief's start read, ends with a line for each of the role's
    running jobs (name, running since, LOG quiet for N minutes, expected end). Its unread job messages are above them.
    No new step is needed.
  - With only the guard: the brief's start line names `job.py list`.

### 6. Budget

- **Who decides a wake is worth it.**
  - The role, per job (`--wake`).
  - The reviewer, per role, through the config's existing `on_call`: a role not on call is never started by a message,
    and a running one is only rung.
  - The night run's rule stands.
- **What a wake costs.** A ring is one turn of a live session. A start is a cold session that reads its start
  documents again (size_report.py measures each role's).
- **Batching comes from the watch.**
  - One message per event, but at most one ring per running role per pass, and one start per ten minutes. The start
    reads the whole inbox, so several ends in one minute cost one ring or one start.
  - The parent adds no messages of its own: one per stall stretch, one overdue.

## Conditions, for the plan to take whole

1. One detector: `job.py` is the job's parent. It runs COMMAND with no shell, output and errors to LOG, and reads the
   status itself (128 + n for a signal, 127 not found, 126 not started, as check.py). The parent and its child run
   detached, in a new session, so a session's end, a closed pane or a runner's abort does not take them. Measured at
   build, under both runners: a job started this way outlives its session's exit.
2. Local reads only: the child's status, LOG's and RESULT's size and time once a minute, and LOG's last 5 lines for
   the message. No socket.
3. `--stall` is required (a duration or `none`). A stall is told once per quiet stretch and re-armed when LOG grows.
   A minute's check more than two minutes late restarts the quiet clock. Overdue is told once.
4. On macOS, `caffeinate -i -w <child>` runs while the child runs. Elsewhere nothing does, and the README says so (not
   measured on Linux or Windows).
5. `job.py adopt` takes on a running job by its pid and start time. Its end is "ended, status unknown".
6. One record per job, in the role's first worktree under `.mishmeret/jobs/` (gitignored), written whole by its
   parent alone. `job.py list [--role R]` reads it through the config's `roles[].worktrees`.
7. One doorbell: where the config has the Board part, each event is a Board message to the role, sent through
   board.py's own send function (no second writer of the record). Its row is marked `job: NAME`. Its text gives the
   job, the event, the exit status, the times, LOG, RESULT and LOG's last 5 lines. `board.rings()` takes it as a
   message SendMessage cannot carry, so a running Claude Code role is rung for it too. Nothing else types into a
   session.
8. Where there is no Board part, each event is the owner's Mac notification (the text as osascript's arguments, never
   spliced in, as agents-lib.sh:107) plus the record. The role is not woken (Board #28 A): nothing in this piece
   rings or starts a session of a project with no Board part, and no presence or request folder is made for one.
9. Failed, stalled and lost also notify the owner where the Board exists. A clean end and overdue do not.
10. `job.py sweep` runs in the watch's pass and marks a record whose parent is gone "lost", told once. `job.py list`
    does the same where there is no watch.
11. `board.py inbox` ends with a line for each of the role's running jobs. A guard-only brief names `job.py list`.
12. The guard reads `job.py start|adopt ... -- COMMAND` as COMMAND, through the shim and the pin's path alike. A test:
    `job.py start x --stall none -- git push origin main` is refused [push].
13. Tests:
    - a real pi session (tests/pi/'s scripted provider) is rung for a job's end;
    - a stall, using a placeholder job that sleeps;
    - a sleep gap restarts the quiet clock;
    - a killed parent is told as lost;
    - an adopted job's end;
    - two ends in one pass make one ring;
    - a job's message wakes a role that is not running and on call, and only that role.
14. Order: after the presence fix (#58), since a pi role's ring needs its presence; and after the guard reads through
    the prefix programs (below). This piece adds a sanctioned way to start long jobs, and every other way must be the
    guard's to read as well.

## The reviewer's question (Board #28): DECIDED A

The reviewer answered "28 - A" in this role's pane (2026-12-07, before 11:46). The item was withdrawn on the Board
with that answer. norm-builder is woken only once norm's project takes the Board and sessions parts; until then its
jobs reach the owner as Mac notifications.

1. **A project with only the guard: how is its role woken?**
   - **A. Not woken (recommended).** One doorbell, the watch's. A guard-only project gets the owner's notification and
     the record. norm-builder is woken only once its project takes the Board and sessions parts:
     - its config gains them;
     - agents.sh starts its two roles in panes;
     - the watch is installed;
     - the Board gets a port;
     - its pin moves past this piece.
   - **B. A second doorbell for guard-only projects.**
     - The parent rings a live pi session itself, through the extension's request verb. That needs a presence folder
       for a project with no state folder, and a Python copy of agents-lib.sh's `pi_ask`.
     - A Claude Code role waits on `job.py wait` under `run_in_background`, which Claude Code's own notice wakes, if it
       wakes an idle session (not settled, above).
     - Cost: a second path that types into sessions outside the watch's rules (night run, ten minutes, once per wake),
       and a copy of the request writer. Two paths for one job drift apart (DON'T REINVENT THE WHEEL).

   Under A, the case's four hours are saved only once norm's project takes the parts. Under B, they are saved once its
   pin moves past this piece.

## Found along the way: the guard does not read through nohup

Each line below was put to `.claude/hooks/role_guard.py` (the pin 8334e4a) as mishmeret-architect's PreToolUse Bash
input, in its worktree. The guard judged each one, and nothing ran.

- **Refused [push]:**
  - `git push origin main`
  - `nohup sh -c 'git push origin main' &`
  - `env FOO=1 ...`, `time ...`, `nice ...`, `nice -n 10 ...`, `exec ...`, `command ...`, `sudo ...`
- **Passed (rc 0), each written `<prefix> git push origin main`:**
  - `nohup`, `nohup ... &`
  - `caffeinate -i`, `caffeinate -s`, `caffeinate -i -w 123`
  - `timeout 60`, `gtimeout 60`
  - `stdbuf -oL`, `script -q /dev/null`, `flock /tmp/x`, `taskpolicy -b`, `arch -arm64`
  - `setsid`, `ionice -c3`
  - `watch`, `unbuffer`, `chronic`
  - `screen -dm`, `tmux new -d`, `launchctl submit -l x --`

The ref hook does not stop such a push either: a push moves no local branch of main's.

The record uses nohup (677 commands on the first project's) and caffeinate (29). How often such a prefix stood before
git, sed -i or another guarded program is the builder's count, with guard-measure (the record's leading programs,
counted, not a list from memory), and then rule 45's replay. Sent to mishmeret-operator as its own item (message #60);
it does not wait for this plan.

## Who builds it

- mishmeret-builder writes the plan from this file and builds it. Its parts:
  - `job.py` and its shim;
  - the guard's reading of `job.py`;
  - the ring's form for a job's message;
  - the sweep in the watch;
  - the inbox's lines;
  - setup_project.py's gitignore line;
  - the tests.
- mishmeret-verifier checks the plan and the build.
- mishmeret-operator lands it.
- A project gets it at its own pin bump; for norm's, that is norm-operator's.
- Size, by my estimate: medium. A new module of a few hundred lines with its tests, a few lines each in role_guard.py,
  board.py and agents.sh, and the README's section.

## Appendix: the class count's script

Read only. Saved as a file and run with `python3 FILE`, it prints each count per project folder. It is kept here
because a `notes` commit holds documents alone.

```python
import collections
import json
import os

ROOTS = [os.path.expanduser("~/.claude/projects"), os.path.expanduser("~/.pi/agent/sessions")]
KEEP = ("sefer-digitization-pipeline", "mishmeret", "sefaria-citation-normalizer")
HOME = os.path.expanduser("~/work").strip("/").replace("/", "-") + "-"   # a folder name's prefix, the home's path

c = collections.Counter()
for root in ROOTS:
    for d in sorted(os.listdir(root)):
        name = d.lstrip("-")
        if not name.startswith(HOME) or not any(k in name for k in KEEP):
            continue
        proj = ("pi:" if root.endswith("sessions") else "cc:") + name[len(HOME):].strip("-")
        for dp, _, fs in os.walk(os.path.join(root, d)):
            for f in fs:
                if not f.endswith(".jsonl"):
                    continue
                for line in open(os.path.join(dp, f), encoding="utf-8", errors="replace"):
                    if not ("run_in_background" in line or "nohup" in line or '"Monitor"' in line
                            or "task-notification" in line or "caffeinate" in line):
                        continue
                    try:
                        o = json.loads(line)
                    except ValueError:
                        continue
                    m = o.get("message") or {}
                    if not isinstance(m, dict):
                        continue
                    content = m.get("content")
                    if m.get("role") == "user":
                        txt = content if isinstance(content, str) else json.dumps(content)
                        if "<task-notification>" in txt:
                            c[(proj, "task-notification")] += 1
                        continue
                    if m.get("role") != "assistant" or not isinstance(content, list):
                        continue
                    for b in content:
                        if b.get("type") == "tool_use":
                            tool, a = b.get("name"), b.get("input") or {}
                        elif b.get("type") == "toolCall":
                            tool, a = b.get("name"), b.get("arguments") or {}
                        else:
                            continue
                        if tool == "Monitor":
                            c[(proj, "Monitor")] += 1
                        if tool not in ("Bash", "bash"):
                            continue
                        cmd = str(a.get("command", ""))
                        if a.get("run_in_background"):
                            c[(proj, "run_in_background")] += 1
                        if "nohup" in cmd:
                            c[(proj, "nohup")] += 1
                        if "caffeinate" in cmd:
                            c[(proj, "caffeinate")] += 1
for k in sorted(c):
    print(f"{c[k]:7d}  {k[0]}  {k[1]}")
```
