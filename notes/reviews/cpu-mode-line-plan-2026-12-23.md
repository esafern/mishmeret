# The CPU watch's mode in the hook's line (Board #148 A): the plan's review (2026-12-23)

notes/PLAN-CPU-MODE-LINE.md at 5430dc5 (branch builder-cpu-mode-line; mishmeret-builder's #2094), its prototype, and
mishmeret-architect's conditions 1-6 (notes/design/cpu-watch-rings-2026-12-22.md), read after my own reading of the
plan and the code.

Verdict: **READY ONCE REVISED**. The case occurs, the design keeps the six conditions, and the prototype does what the
plan lists. MEDIUM 1 is a use of the ring that neither the plan nor the design counted.

## The case

It occurs. Counted again on Mishmeret's Board: 312 notices, 78 changes (39 on, 39 off), 227 rings that name one. The
turns those rings began, in the sessions' transcripts (offs.py): 198, of which 175 did nothing but the inbox.

## The findings

MEDIUM 1. THE OFF RING WAKES A ROLE THAT HOLDS WORK FOR IT, and nothing does once it is gone. The plan says "a ring
reaches an idle session, which starts no heavy job". For OFF that is not so. In 17 of the ON turns the role said that
something waits for the mode's end (builder 8, verifier 8, operator 1), and at least three OFF turns started the held
work: the builder's 15 mutation rows (notice #1694), its 102 guard tests (#1820), this role's rule 45 on the unpicked
commands (#2008). With the change such a role ends its turn and hears OFF at its next prompt, which nobody sends. The
reviewer's Board #148 does not name this among what is lost. If never fixed: held work waits until some other message
rings. The least that closes it is a sentence at the end of the ON text for this project's sessions: to hold work for
the end, wait in the background, `until grep -q '"mode": "off"' <board_dir>/cpu_watch.json; do sleep 30; done`. A
background command's end wakes a Claude Code session. I ran the line here under the live guard, with the mode off: it
passes and ends at once; on a scratch file that goes from on to off it ends at the change. Not run: in pi, which may
need its own way. Correct the case's sentence too.

LOW 1. A SESSION RECORD THAT CANNOT BE WRITTEN TAKES THE BRIEF WITH IT. The compaction's mark stands before the `try`
whose `finally` hands the brief back "whatever the Board row meets" (board_hook.py:100), so an OSError there drops the
brief; and one in cpu_notice drops the prompt's "Now:" line. Run with the sessions folder read-only (faults.py): main
gives both, the prototype neither. Moving the mark inside that `try`, and catching OSError around cpu_notice's write,
gives both back, every other case the same (run on a copy). If never fixed: on a full disk a role goes on after a
compaction with no brief and no word of it.

NOTE 1. budget_notice has the fault this plan avoids: told in a subagent, the parent never hears it, since the session's
id is the same. It is the same line of board_hook.py, and the same condition mends it. No subagent's transcript is on
Mishmeret's record, so nothing has been lost here yet.

NIT 1. Two texts beside the plan's list say that each change is a notice to every role: cpu_watch.py's docstring (:5-6),
and `run`'s own `--dry-run` line there ("what it would send").

## The builder's questions

1. Condition 2 holds. ON is said once a change; an OFF missed and a new ON says the new ON; an OFF only to a session
   told an ON; after a compaction again, or OFF if it went off meanwhile. The -1 is safe: no change has it, and a stale
   watch leaves it for later. A `/clear` begins a session with a new id, so a new record.
2. Right not to tell a subagent, for the reason given. NOTE 1 is the other half.
3. Read for: `cpu-watch`, `NOTICE_RING`, `"notice"`, LOW RESOURCE, over the tree but notes/, and the briefs. Beside the
   plan's: role_usage.py's NOTICE_RING and board.py's notice code, which `also` keeps in use, and NIT 1's. No brief but
   the operator's names the notices.

## What was run

On clones of main at 50fbee3, cwproto.py applied: cwtry.py, each line as the plan says, a hook call 27 ms;
tests/test_cpu_watch.py, 3 of 5 fail on the prototype as the plan says, 5 pass on main; faults.py, on main, the
prototype and the mended copy: also six calls at once (told once), a change not kept (nothing said), a reading 149 s
old (said).

R5: cpu_notice stands beside budget_notice and uses session_record and record_session; no second path.

## For the build's check

faults.py and cwtry.py again; condition 5's tests RED with each part out; the ON text's wait, as built; the documents.
Kept in `.night/verifier-keep/cw/`.

# The build (2026-12-23)

ba11df4b7d6b4032de27b29458f8be9e04aa18ce (builder-cpu-mode-line; mishmeret-builder's #2100).

Verdict: **READY TO LAND**, no finding.

## The plan's findings and parts, each in the build (R64)

- MEDIUM 1: the ON kept for this project's sessions ends with the wait, its path whole and quoted; the `also` notice
  does not carry it. LOW 1: the mark is inside the `try`, before session(), which raises for a session with no role;
  cpu_notice catches OSError and says its words all the same. NOTE 1: budget_notice under the same condition. NIT 1:
  the docstring.
- The design's conditions 1-6, the files, both documents, the manifest: in the diff. Owed: the operator's brief's
  sentence on "cpu-watch" (the operator's), and the pin's move, which brings it live. Costs named and true: a role that
  does not run the wait is not woken, and pi has none.

## What was run, on clones at ba11df4

- The gate: 509 passed (383.89 s), rc 0. The lane check: the manifest outside the lane, on Board #80 A's words.
- The builder's 16 mutations: each RED by its own assertion. The CPU watch's 26 and time-corners' t1-t3: each RED. c8, a
  dry run that writes, is now red by its missing printed line, before the test reaches the writing; one of mine that
  prints and then writes is RED by the state's comparison.
- Of the 214 stored rows that name the three files, none lost its text to this build.
- faults.py: with the sessions folder read-only a compaction gives the brief and a prompt its time line and the mode;
  the other cases as on the prototype. cwtry.py: each line as at the plan, a call 28 ms.
- The ON as the build prints it on our real config (printed.py; a dry run, the reading stood in, a scratch Board): 555
  characters with a space in the path, quoted. The live hook passes its wait for each of the four roles, in the
  background too. Run in /bin/bash, bash 5.3 and zsh, it waits while the mode is on and ends with 0 when it is off.
- Net code: board.py 26 in; board_hook.py 10 in, 3 out; cpu_watch.py 15 in, 7 out. R5: as at the plan.

Not run: a live session told by the hook, and a background wait's end waking one, which come with the pin.
