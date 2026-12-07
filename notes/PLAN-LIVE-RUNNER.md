# Plan: a running session's runner is its own, not the config's (#29 A)

The reviewer's Board #29, A ("Fix it in code"), on mishmeret-verifier's V45 LOW 1 (notes/LOG-mishmeret-verifier.md):
agents-lib.sh's `is_pi` reads the config alone (`MM_PI_ROLES`, agents-lib.sh:34).

## The case

Shown by the verifier on a copy behind the suite's stubs (V45), not yet on the live record: a role whose runner the
config switches to pi while its Claude Code session still runs. The watch's finish, the ring and `--next` then reach
that Claude Code session as pi: a request to an extension that is not there, `--next` says "its extension did not
answer (?) - not closed; quit it there (/quit)" (pi's word) and closes nothing, and the ring writes an unanswered
request for 10 s each minute. The night run's close (agents-morning.sh:254, :260, :407, :535, :582) takes the same
branch. mishmeret-architect's switch (6e9521a, 2026-12-07) avoided it by the operator's order: its Claude Code session
finished first.

Measured (2026-12-07): `role_sessions.running()` gives each row a `kind` - "interactive" for each of the 8 Claude Code
sessions then running, "pi" for a pi presence (role_sessions.py:122).

## What changes

1. `role_sessions.py --runner ROLE` prints the running session's runner: `pi` (its row's kind is "pi"), `claude` (any
   other kind), `absent`; `unknown` with status 1 when the running sessions cannot be read.
2. `is_pi ROLE` (agents-lib.sh): a role the config runs by pi is pi unless a Claude Code session under its name runs
   (`--runner` says `claude`); `absent` and `unknown` keep the config's word. A role the config runs by Claude Code
   stays Claude Code's with no read: is_pi runs in loops (`any_claude` over every role), and `claude agents` is read
   only for a role the config names pi.
3. Every caller is unchanged: agents.sh's `type_to` (the watch's finish and the ring) and `--next`, the night run's
   close and readiness, the morning's `send_land`, `any_claude`. `start_role` refuses first by `session_of`'s "live"
   (its last session still running elsewhere), then by condition 18's (a session under its name running: not
   started), so a start never reaches the new branch.

## Not in this piece

- The other way round - a role switched from pi back to Claude Code while its pi session runs: no case, and covering
  it would read `claude agents` for every role at every is_pi. Said in is_pi's comment.

## Files

- `mishmeret/role_sessions.py` (`--runner`), `mishmeret/agents-lib.sh` (`is_pi`), README.md ("A role run by pi"), this
  plan.
- `tests/test_pi_piece.py`: a config-pi role with a Claude Code session running under its name (a stub `claude
  agents` row of kind "interactive") is reached as Claude Code by `--next` and the watch's finish - typed, no request
  written; with its pi presence running it is reached as pi; absent, the config's word; `--runner`'s four answers.
  Each rule's test red with the rule taken out (`notes/live-runner/mutations.json`).

## Tests and the case

The suite, then each mutation RED. The case, by mishmeret-verifier: V45's copy run again - `--next` types the finish
into the Claude Code session and writes no request.

## As built (mishmeret-verifier's V52: READY with NOTE 1-2, NIT 1)

- NOTE 1, taken: board.py's `pi_roles(live)` is the config's pi roles less one whose running session is Claude
  Code's (`role_sessions.runner_of`, the rule `--runner` prints), so the ring and `send`'s words follow the session
  as is_pi does. `rings()` hands it the rows it already read; `send` reads them, and keeps the config's word when they
  cannot be read. Without it, a config-pi role's Claude Code session was rung for a Claude Code sender's message,
  which `send` had told the sender to deliver by SendMessage as well - the same message twice.
- NOTE 2, taken: two sessions under one name (a pi row and a Claude Code row) read `claude` - the Claude Code session
  is the one a script can always reach, and start_role refuses a third. Tested.
- NIT 1, taken: item 3's wording above.
- ITEM 3 WAS WRONG ABOUT THE START, found by the suite (test_a_role_run_by_pi_starts_with_the_guard_extension_and_no_
  other): condition 18's refusal sits inside start_role's pi branch, so with is_pi following a running Claude Code
  session the start left that branch and typed a second Claude Code session under the name. A start asks the config
  alone (`config_pi`, agents-lib.sh): it starts by the config's runner, and condition 18 refuses it while any session
  under the name runs, as before. Its mutation (r10) is RED by that test.
- The watch's finish and its ring go through agents.sh's `type_to`, whose one branch is is_pi: tested through is_pi
  (each of its answers) and `--next` end to end; the watch's own pass, behind stubs, is not run for this case.
- Pi piece 2's NIT 1 (V51), folded in on its "at the next touch": the page's legend and role_usage.py's docstring
  name the five-minute cache write's 1.25 beside the one-hour's 2.
- `tests/test_pi_piece.py`, 9 new: `runner_of` and `--runner`'s four answers; is_pi in five cases (a Claude Code
  session, both, a pi session, none, unreadable) and no read for a Claude Code role; `--next` types /clear and /exit
  into the Claude Code session, no request written; the ring and `send`'s words. `notes/live-runner/mutations.json`, 10
  rows, each RED.
