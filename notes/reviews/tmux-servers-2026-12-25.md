# A killed role comes back, and a tmux server per project: READY ONCE REVISED

mishmeret-verifier, 2026-12-25. notes/PLAN-TMUX-SERVERS.md on builder-tmux-servers-2 at
c8f39a2e4c0320cba8a1d0fbc78649b9e16f0912 (#2765), in place of the plan of 12-14 (tmux-servers-2026-12-14.md). "My read" was
written before mishmeret-architect's answers were read (#2767); the subject of their commit had been seen, "condition 9
withdrawn, 15-18" in it.

**Verdict: READY ONCE REVISED.** Two MEDIUMs, four LOWs, notes; the architect's 15 to 18 folded in at the end, none refused.

## The case, on my own count (R1)

It occurs. Every end row since 12-08 with last words, no closing sentence and the reason "other": 7 on Mishmeret's Board, 16
on the first project's, where one name had several sessions on 12-14. By role: fifteen came back fresh and two were
resumed; eleven of the fifteen by the watch; the rest as the plan says. Each transcript is there. No end of the reason
"other" holds a closing sentence or is empty, so neither the watch's finish nor the night run leaves a "killed" (its
question 5); `--restart` alone does.

ONE OF THE FIFTEEN HAD GONE ON ELSEWHERE BEFORE IT ENDED (LOW 1). THE RULE KEEPS TWELVE OF THE OTHER FOURTEEN (LOW 2).

WHAT A RESUME COSTS, which the plan had not measured. A start's first turn, to its first end, in thousands of input-token
equivalents (a cache read 0.1, a cache write 1.25 or 2, output 5), by the median:

| | resumed | fresh |
|---|---|---|
| Mishmeret | 253 (2 starts) | 331 (51) |
| the first project | 450 (10) | 669 (120) |

So a resume is not the dearer one. Twelve resumes are few, the first project's 120 are its earliest since 12-08, and each
later request of a resumed session reads the larger context again.

## My read

### MEDIUM 1: the watch puts back what was stopped on purpose, in this plan's own move too

1.4 has the watch lay out a missing session when a role is due. That is right after a kill that nobody chose. Step 2.6
ends the project's session on purpose, then commits the pin and the key, then runs agents.sh. On 12-14 the first project's
watch came in the kill's own second. Here it would lay the session out again on the default server, by the old pin, and
2.3's term_new would then refuse the new one. Condition 9 had kept the watch out of this. The move says it: `bash
agents-morning.sh --remove-watch` before the session ends, `--install-watch` after agents.sh. The same words belong in the
sessions skill, for a reviewer who stops the roles and wants them stopped.

And 1.5's lock is held "from before the session is made": under `--restart` it must be from before the kill, or the watch
comes between the two.

### MEDIUM 2: a killed role does not "go on within a minute, with nobody at the Mac" (question 2's reason)

The watch starts a role that board.due() names, and due() names one for new work alone: "work it was started for and left
is not work again" (_new_work). Two of the fifteen were killed in the middle of a turn, both on 12-24, and neither was
started for that: mishmeret-builder by an answer to an item, eight minutes later; girsa-operator by hand. (Corrected
before it was sent: I had written five, my script taking a compaction after a turn's end for an open turn. The architect's
two are right, read again from each transcript's last records.) A role killed at its work, its message older than its
start, waits for the next message, for hours at night. The first project's demo operator is not on call, so the watch
never starts it. And condition 9's alert has gone out with the condition.

The plan should say which it means: due() names a killed role, once, by 1.1's own rule; or it waits for new work, and
question 2 says so. Either way the alert stays, once for each kill: nobody at the Mac is when it is needed.

### LOW 1: an end with the reason "other" whose conversation had gone on elsewhere

mishmeret-operator, 12-09 11:21:41. Its transcript holds a `continued-in` record of 11:16:20: the conversation had gone on
in another session, five minutes before this one ended, its turn over. That other session's transcript names no role, so
role_sessions.py still calls the first one the role's latest, and the rule would resume the copy left behind. A
transcript with that record is started fresh. One on the record; what ended it is not known.

### LOW 2: a second session's end hides the role's own

`ended(role)` reads the role's last row, whichever of its sessions wrote it. On 12-14 four sessions named girsa-builder and
four named girsa-verifier ended in one second; the last row was a second session's, and role_sessions.py's latest was
another, so by 1.1 both start fresh: two of the plan's own fifteen. The rows have carried the session's address since: the
reader takes the rows of the role's own (`name` absent, or the role). No second session has ended so since then.

### LOW 3: "once in ten minutes" by the clock

A session that its own work kills every eleven minutes is resumed for ever, up to 352,000 tokens a time. By the count
instead: a session with one kill behind its resume is started fresh. No session on the record was killed twice, so nothing
there is lost, and no clock is read.

### LOW 4: the mark of `--restart` for each role, not each that it ends

A role that was killed before `--restart` is not running, so it is not ended and gets no mark; the restart that was to
start everything anew resumes it. The mark is for every role of the project.

### Notes

- NOTE 1: 1.5's lock holds agents.sh's process id, and agents.sh ends in `exec tmux attach-session`, which keeps that id for
  as long as the reviewer is attached, and runs no EXIT trap. It is removed by a line before the attach.
- NOTE 2: the reason that `claude stop` gives is on no Board: no role has run in the background. The REFERENCE tells the
  reviewer to end one so. Measure it at the build; if it is "other", such an end was chosen.
- NOTE 3: its question 4: two calls go past a shell function, no more. term.sh read whole, and `git grep -w tmux` over the
  other scripts finds no call.
- NOTE 4: step 2.4 against the guard on main, 17 forms: the two that name another socket of the live folder pass, by `-L` and
  by `-S`, and so does a session named outright through `-L` or with `$TMUX` cleared. The plan's three lines meet each.
- NOTE 5: the fence closes the live folder whole, so step 2 asks nothing of fence.py.
- Question 1, my read: yes, with LOWs 1 to 3. Question 3: yes, the restart first.

## The architect's answers folded in (#2767; conditions 15 to 18)

Read after the above was written, but for the one correction marked in it. None refused.

- 15, a role killed in a turn is due by itself: MEDIUM 2's first way, and the better one, since a role whose turn had ended
  loses no work by waiting. due() walks the roles on call alone; the plan says that a role not on call waits for a hand.
- 16, at most twice in a day: in place of my LOW 3, which is withdrawn; both are a count. How it is counted is the plan's
  to say: a start row reads "resume" for `--resume` by hand too. The role's own ends killed in the last day, by 1.1's
  reader, need no new mark.
- 17, the reviewer told once each time: MEDIUM 2's alert.
- 18, the way to stop everything written down: MEDIUM 1's second half. By the verbs that are there, `agents-morning.sh
  --remove-watch` and `--install-watch`, not launchctl's lines by hand. MEDIUM 1's first half stays: step 2.6 has to use
  them itself, and 1.5's lock has to come before `--restart`'s kill.
- A fenced role's end row, written through the hand while its session dies: to be seen at the first fenced Claude role's
  trial, on my list for it.

## Not run

The rule itself, which is not built; a resume; a kill of any live session; `claude stop`'s reason (NOTE 2); the move.
