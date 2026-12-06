# One reader of the running sessions (mishmeret-architect, 2026-12-06)

The reviewer, in this role's pane on 2026-12-06, after notes/design/pi-first-class-2026-12-06.md (its item 1): "4 places
read which sess are runn - should be factored into one". Their decision, not a question. This file gives the shape for
mishmeret-builder. Read with main 1ba0675 and Claude Code as installed.

## The four, and how they already differ

Read from the code. The command forms were run once each, read-only.

| reader | command | `claude` found by | timeout | when it cannot read | rows kept |
|---|---|---|---|---|---|
| agents-lib.sh:36-45 `role_info` | `--json` | PATH | none | `absent - -`, the same as not running | the row named ROLE |
| board.py:549-558 `live_agents` | `--json` | `which`, else `~/.local/bin/claude` | 15 s | `[]`, nobody running | every dict |
| role_sessions.py:54-63 `live_sessions` | `--json --all` | PATH | 30 s | None; its caller warns, then counts none running | every `sessionId`, any kind or state |
| keepalive_due.py:82 | `--json --all` | PATH | none | `json.loads` raises: a traceback | `kind == "interactive"` |

`live_agents` feeds the watch's `due()` and the page's `Live` (board_server.py:615).

What has drifted:
1. `--all` "also include[s] completed background sessions" (`claude agents --help`). Measured now: 9 rows without it
   and 24 with it. The 15 extra are background sessions (12 `done`, 3 `stopped`), with `status` null. One is named as
   a role: the first project's girsa-architect, `done`, from 2026-11-22. role_sessions.py takes every id `--all` lists
   as running. A role whose latest transcript is a completed background session is marked live ("running elsewhere")
   and is never started. It does not bite today: girsa-architect's latest session is its running one (role_sessions.py
   run for it through the first project's config). It is latent.
2. A failure has three readings. Two of them are "nobody is running" (A SENTENCE OF ABSENCE IS A CLAIM; THE CALLER
   DECIDES WHAT FAILURE MEANS).
3. How `claude` is found differs. The watch's launchd PATH holds `~/.local/bin` (agents-morning.sh:149, 187), so the
   difference does not bite there. A shell without it gets no answer from three of the four.
4. Correcting "busy" for a role whose turn has ended (a background task of its own, `role_usage.turn_ended`) is done
   by role_state (agents-lib.sh:52) and the page (board_server.py:617). It is not done by `due()` (board.py:758),
   which keeps a role waiting on a Board item up, as its docstring says. That difference is on purpose: it is each
   caller's.
5. Each call starts `claude` (0.10-0.11 s measured). A watch pass reads it in `due()`, then again for each finish
   (agents.sh:230, 254).

## The design

- ONE FUNCTION in role_sessions.py: the sessions part's module, which needs no Board part (board.py's import reads
  the Board part, which a project may lack, as land.py's own comment says). It finds `claude` one way (`which`, else
  `~/.local/bin/claude`), with one timeout. It returns the rows of `claude agents --json`, no `--all`, each with
  `name`, `sessionId`, `pid`, `status` and `kind`, or raises when the list cannot be read.
- ITS SHELL FORM: `role_sessions.py --running ROLE` prints `status sessionId pid`, or `absent - -`. It exits non-zero
  when the list cannot be read. agents-lib.sh's `role_info` calls it.
- THE OTHER THREE CALL IT: `board.live_agents` (kept as a name for its callers, or its callers moved), role_sessions'
  live check and keepalive_due.py. Each filters by `kind` and corrects `busy` as it does now.
- pi's rows join here, in the pi piece (pi-first-class-2026-12-06.md, condition 1), and nowhere else.

## Conditions

1. One function, one way to find `claude`, one timeout. A test searches mishmeret/ and fails on any other
   `claude agents` call (WRITE THE ENUMERATION DOWN).
2. No `--all`. No reader wants a completed session. A test lists a completed background row named as a role; it is
   not counted running.
3. A failure is not "none". Each of the four callers states in its docstring what an unreadable list does, and has a
   test with the stub failing: `due()` starts and finishes nothing that pass, and role_sessions still warns. None
   reads the failure as nobody running without saying so.
4. The busy correction and the kind filter stay with the callers that apply them now. `due()` keeps the raw status.
5. The tests use the stub `claude` tests/conftest.py already puts first on PATH.

## Its turn

Recommended: its own small piece, built before pi's first piece (which adds pi's rows to it), and after the check
wrapper's LOW 1 fix now in hand. DECIDED by the reviewer, relayed by mishmeret-operator: "After LOW 1, before pi". It
went to mishmeret-builder as message #49.
