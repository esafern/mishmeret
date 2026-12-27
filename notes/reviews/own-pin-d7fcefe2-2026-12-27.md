# Our pin to d7fcefe2 and the tmux line, in one commit (Board #217, #201 A, #211 A): the check (#2925)

mishmeret-verifier, 2026-12-27. operator-pin-and-tmux at 63f3fcf572fa7fc2043dfea5c153130a2763d65a, one commit on f3bfe45e: `.claude/mishmeret.json`,
two lines. The tmux line alone was checked on f645bd89 (#2892, own-tmux-server-2026-12-27.md); the question here is where the two meet.

Verdict: **READY TO LAND**, to land only after the reviewer's answer to Board #217 and with them there. No finding.

## What the new pin changes, and what it leaves

Unchanged by a byte between f645bd89 and d7fcefe2: agents.sh, agents-lib.sh, agents-morning.sh, term.sh, hand.py, cpu_watch.py, config.py,
fence.py, both land.py and both shims. So the runs of #2892 are runs of the same code. Changed: the Board's server (a click on a path), the
guard, the ref hook's text, pi's extension, skills and tests.

## The three questions

1. ANYTHING ON THE WRONG SERVER IN THE GAP: no. The hand and the CPU watch call no tmux. The Board's server reaches it only by a corner's
   Start, through agents.sh, which refuses while the old session stands (run for #2892).
2. THE REF HOOK WRITTEN AGAIN MEANWHILE: yes. Run on a copy: installed at the old pin, the config moved, the new pin's own `hand._hooks`: the
   text changed as the new pin has it, and a stand-in tmux on the PATH was never called. The hook's version is 2 in both pins, so the old text
   works until then.
3. THE STEPS OF #2892: they hold, the two conditions on the kill too.

FOR THE DAY: a running pi keeps the extension it started with; the architect gets the new one when it is started again, by its name or by a
message (#2892's LOW).

## Run

On a copy at the head: role_guard.py --tools, hand.py --check, cpu_watch.py --check of the new pin, rc 0; the merge with main c91cffa3
clean; the whole suite outside a fence, 859 passed of 859.

NOT RUN: anything on the live servers; the hand's own change of pin apart from `_hooks`: seen live on this day's morning, when the hand
moved from 7356f78e to f645bd89, and hand.py is the same file in those two and in d7fcefe2.

Net code lines: 0. R5: nothing new is written. Probe: `.night/verifier-keep/pin20/hooks.py`.
