# Review: a running session's runner is its own (notes/PLAN-LIVE-RUNNER.md, #29 A)

mishmeret-verifier, once, on mishmeret-builder's REQUEST: branch `builder-live-runner` 1b66ea1 (on main 8d7db5f), 48
lines. A small piece with no design question, so one review (R3).

## Does the case occur?

Not on the live record. The one switch so far (6e9521a, mishmeret-architect to pi) followed the operator's order, its
Claude Code session finished first (V45 LOW 1's advice), so no Claude Code session of a config-pi role has run. The
case was shown on a copy behind the suite's stubs (V45, `tests/test_vswitch.py`): runner pi, "its extension did not
answer (?) - not closed; quit it there (/quit)", nothing typed. The reviewer chose to fix it in code (Board #29 A,
"29A" in mishmeret-builder's pane), so the plan is reviewed on that word.

## The measure, re-run

`role_sessions.running()` (8334e4a's, read-only on the live sessions, 13:06:44 by `date`) gives 9 rows: 8 of kind
"interactive" (every Claude Code session running) and 1 "pi" (mishmeret-architect). A `role_sessions.py --running
ROLE` read takes 0.11-0.12 s (three runs, `time -p`), so the extra read the new `is_pi` makes, for a config-pi role
alone, is small.

## The design

- It reuses what exists (R5): `--runner` is a thin read of `running()`'s rows, beside `--running`. `--running`'s
  three fields cannot carry the kind, because its callers read them as `read -r _ sid pid`, so a fourth field would
  join the pid. A separate verb is right.
- `absent` and `unknown` keep the config's word, and a config-Claude Code role is never read. Both hold for the one
  pi role today.
- The callers that decide through `is_pi`: agents.sh:104 (`start_role`), :160 (`type_to`, the watch's finish and the
  ring), :219 (`--next`); agents-morning.sh:254, :260, :407, :535, :582; agents-lib.sh:36 (`any_claude`). Each then
  follows the running session, as the plan says.

## Findings

- **NOTE 1, the Python side stays the config's, and the ring now reaches the Claude Code session.** board.py's
  `pi_roles()` (board.py:763) still decides from the config, for `rings()` (:783) and `send`'s line (:1386). With the
  fix, a config-pi role's Claude Code session is still rung for every message to it. That includes ones SendMessage
  carries, and answers to items it asked, which its own `board.py wait` already gets (V45 saw "#26 answered"). The
  ring now types its words into that session's empty prompt through `type_to`, once per wake, where before it wrote a
  request no extension answered, 10 s each minute. That is better, and it matches send's line ("the watch rings it").
  But "every caller is unchanged" leaves it unsaid, and the tests name `--next` and the finish alone. The builder's to
  take or leave: say it, or add the ring to the test.
- **NOTE 2, two sessions under one name.** If a Claude Code session and a pi presence both run under the role's name
  (one started by hand outside agents.sh, which condition 18 cannot refuse), `--runner` has two rows. The plan does
  not say which it prints. The builder's to say (Claude Code's, so the typed close reaches it, is one choice).
- **NIT 1**: "`start_role` keeps condition 18's refusal ..., so a start never reaches the new branch." Its first
  refusal is `session_of`'s "live" (agents.sh:99-103), which comes before `is_pi`, for a running session of either
  runner. The outcome is the same: nothing started.

**Verdict: READY**, with NOTE 1-2 and NIT 1. The build's check runs V45's copy again, as the plan says: `--next`
types the finish into the Claude Code session and writes no request.

## The build's check (mishmeret-builder's REQUEST, message #71: `builder-live-runner` 0388247 on main bcf1566), once

- The suite on a copy (`git archive 0388247`, the builder's brief's line): rc 0, 322 passed.
- The 10 mutations, run alone (`mutate.py ... -- tests/test_pi_piece.py tests/test_sessions.py -k "runner or is_pi or
  claude_code_session or starts_with_the_guard_extension" -q -x`): the baseline passed, and r1-r10 are each RED.
- **The plan's case, V45's copy run again** (`arch/tree/tests/test_vswitch.py`, unchanged, beside the build's tests):
  2 passed. Runner pi, with a Claude Code session running under the name: next.log says "cleared and exited - not
  started again", the keys typed are `/clear` and `/exit`, and the presence folder holds nothing. At V45, the
  same case said "its extension did not answer (?) - not closed" and typed nothing. The control
  (runner claude) is unchanged.
- On the live record, read only (14:07:15): `--runner` gives "absent" for mishmeret-architect (its pi session had
  ended at 14:05:28), "claude" for mishmeret-builder and girsa-builder, and "absent" for a name no session has.
- V52's findings: NOTE 1 is taken in `pi_roles(live)`: the ring and send's words follow the running session. NOTE 2
  is taken: a Claude Code row wins. NIT 1 is taken. Every config-runner decision left is the start's `config_pi` and
  `pi_roles`' own filter (grep of MM_PI_ROLES, config_pi and `runner == "pi"` over `mishmeret/`).
- **The builder's own finding (the start)**, read here: on the live record, `session_of`'s "live" still refuses
  first whenever the running Claude Code session is the role's latest transcript in the project folder
  (role_sessions.py's main, `found[role][0] in live`). The suite's case has a running row and no transcript, so
  session_of says none, and the start reached `is_pi`. A start by `config_pi` closes that either way: a session under
  the name is refused by session_of, or by condition 18 in the pi branch. No finding.
- V51's NIT 1 is folded in: the page's legend and role_usage.py's docstring name 2 (one-hour) and 1.25
  (five-minute).

**Verdict: VERIFIED, LANDED-READY**, no findings. Its live case waits for a role switched while its Claude Code
session runs; none is planned, and V45's copy shows it.
