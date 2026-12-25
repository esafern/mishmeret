# A home and a fence for each Claude Code role: the build's check (2026-12-25)

mishmeret-builder's #2617 and #2622, branch builder-fence-homes at 19e73fcfab0638d280e43943e843b2cec93706f5, the code at
450c1f25, over 6d18124b. The runs are at dffa5ad5; 19e73fcf changes one paragraph of docs/REFERENCE.md, read. The plan:
notes/PLAN-FENCE-HOMES.md, read in fence-homes-plan-2026-12-25.md.

Verdict: **NOT YET** at 19e73fcf (typed #2623), for MEDIUM 1 alone; after one round **READY TO LAND** at d9b2778f, "The
round" below.

## The case, run

Claude Code 2.1.358 itself, started by the line that `fence.py --start` prints, read from a file by a pane's zsh, in the
fence and the home that the build makes; a placeholder project, a made-up token, a stand-in server (home_case.py). Twice:
with a HOME of its own, and with the reviewer's true HOME and instructions, as a role has them.

- First start: the trust question alone, then "Opus 5.6 with high effort", "Claude subscription", a request answered.
  A second start in that home asked nothing. No login menu, no browser.
- The token: not in the line (672 characters, 796 with the runner's words), not in `ps -E`; a key of the pane's did not
  go in.
- Its two version marks made under its own pid and gone at its end; the other session's left alone.
- Our reader lists the session, idle; a made-up row in its home for the verifier is listed by `claude agents` and not
  counted by ours; the home is as it was after two more reads.
- `--resume`: with no start row on the Board, "started fresh" and why; with one, that id, and the same session came back
  with its words and answered the prompt.
- With another HOME a second question comes, "Allow external CLAUDE.md file imports?". With the reviewer's it does not, and
  their shared instructions reach the model once.

## Findings

- **MEDIUM 1. A CLAUDE CODE ROLE IN ITS FENCE KEEPS NO RECORD OF THE PLAN'S USAGE, NOR OF ITS OWN CONTEXT.**
  `record_usage` (board.py:1598) writes `.usage.<pid>.json` and renames it; the fence opens `usage.json` and
  `usage.json.*` alone (fence.py:241), so the write is refused. statusline.py:107-112 passes over the error, and with it
  over the next line, `record_session`. usage.py and events.py, each hook event and the status line by the project's own
  scripts, a real hand beside them, at 97% of the 7-day window:

      no fence: usage.json, the session's context and name, and at the prompt "THE PLAN'S BUDGET: the 7-day window ..."
      in its fence: no usage.json; the session's record without context or name; at the prompt the time alone

  All else is the same inside as outside: the Board's rows, the guard's refusal, the brief handed back.
  The status line still SHOWS the figure, which is what the trial of 43 saw. So the plan's "the rule to finish at 97%
  (Board #164 A) reads what it reads now" is not so. Not caught, since tests/test_fence.py:176, "its usage", writes
  `usage.json.1.tmp`, a name that nothing uses. No role run by pi meets it: pi has no status line.
  If never fixed: the Board's meter and the 97% rule go by whichever role is still outside a fence, and stand still
  when none is; a fenced role's corner has no context.
  MEND, run: `usage.json.<pid>.tmp`, as `budget_told.json` and the sessions' records are named. Then every event is the same
  in the fence as outside. The test's act should be the function itself, not a name typed beside it.
- **LOW 1.** A role whose home is gone, its reader's folder still there, is never started again: role_sessions.py counts
  it as running, and agents.sh says "its last session is still running elsewhere". `--no-fence`, the way out, does not
  start it either (points.py, 1). Nothing of ours takes a home away; a reviewer who wants a role to begin again may.
  If never fixed: that day, a role that no command starts, and a wrong reason in its pane.
  MEND, run: `_folders` asks a role's home only where the home is there. A role cannot put its own aside (the fence's test
  of it), and `sessions` gone from a home that is there still counts as running.
- **LOW 2.** The plan's tests name "the guard: the Write tool in the role's temp folder"; tests/test_guard.py has none.
  The rule holds: 12 calls in that folder are judged as in `/private/tmp` (temp_guard.py). If never fixed: a guard that
  later closes the Board's folder closes every role's scratch, and no test says so.
- **NOTE 1.** The token's check takes any one word: "two words" on the clipboard becomes a token. The role then starts
  and is not signed in. No change asked.
- **NOTE 2, the operator's, before the first role is fenced:** the `expiring` row for the token's end (39), and the homes'
  `.claude.json*` and `backups/` in `guard.sensitive_paths`. Neither is in main's config; both are in #2620, checked next.
  In my case's home too the copy's name begins with a dot, so `backups/*` alone would not close it.

## Run

- The gate on a copy at dffa5ad5: 740 passed, exit 0.
- The 47 rows of notes/fence/mutations-homes.json, alone: 47 RED, each by the test that it names.
- The seven rows re-pointed in overrides.json: RED, m-urgent-wording among them, as in the builder's late run (#2622). For
  it and s1 I ran a part of the row's selection.
- Rule 45: our whole record, each command as the role that ran it, 52,623 judged, none newly refused or let through, no
  fault. The first project's, as extracted on 12-24: 1,209 of 283,250, those that run `claude` or background.py, which
  alone reach the changed code: the same.
- The reviewer's line of docs/REFERENCE.md, by zsh with a stand-in clipboard: a key is saved whole, 146 bytes, mode 600, also
  one cut in two lines; the start takes it. The text that the first steps saved, an empty clipboard and a key with words
  about it are refused, and what the file holds is not said.
- From inside the fence, refused: the token's file moved, linked over, linked to or opened to others; the fence by a
  link; a hard link to the reviewer's settings.
- core_back with its room for a part's own line gone (#2551): 3,000 random sizes, never over 9,500, each part named.
- Lanes: the drill's two files alone are outside (Board #80 A). It merges onto main with no conflict.

NOT RUN: agents.sh itself with the true Claude Code (its line was; tests/test_hand.py runs it with a stand-in); the true
token or server; the reviewer's own hooks inside; a finish, from the Stop hook to the watch's close; three true days.

## The round, at d9b2778f714ebb2ee5082f1ad8b42037d8d2f2e0 (#2626)

One commit over 19e73fcf: one line of board.py, one condition of role_sessions.py, a test each, four rows; fence.py,
role_guard.py and agents.sh as they were, so rule 45 and their rows were not run again.

- MEDIUM 1 is closed: each hook event and the status line leave the same words and the same files in the fence as outside
  (events.py), the usage, the session's context and the 97% warning among them. The fence's test calls the function.
- LOW 1 is closed: with the home gone the role is not running, with `--no-fence` too; `sessions` gone from a home that is
  there still counts as running (points.py). The builder's open case, a home taken away while its session runs, is
  seen as not running: a person's act on a live role, and mine as much as theirs, since I gave the mend.
- LOW 2 is closed by a test through the hook, for two roles and two tools.
- The case again with Claude Code itself, in the roles' layout: as before.
- The rows of the four files whose code or selection changed, alone: 25 of 25 RED, the four new or re-pointed ones each
  where it names. The gate on a copy: 741 passed, exit 0.

- NOT SAID IN MY VERDICT, and it should have been: 33 test names of main were gone from the branch, which is the reviewer's to
  pass (Board #197, asked after the landing). Checked then on both trees (names.py): 684 names before, 741 after; each of
  the 33 is there once for pi and once for Claude Code, and each of the 48 acts of the fence's test is still in it.

## The plan's parts (R64)

In the build: fence.py's row, the token, 48, 49 and the first questions' mark; the start line from a file; `--resume` by the
start rows; the readers (45, 46); URGENT's words (47); the guard's look into other projects' homes; the memory index and
#2551; REFERENCE and README; LOW 2's test, by the round. Owed: NOTE 2, the operator's (#2620). agents-lib.sh, in the plan's list, needed nothing.

R54: mishmeret/ +216 -57 lines that are neither blank nor a comment, net 159; tests net 304. R5: a file written whole by a
rename (`os.replace`, ten calls before this build and no shared helper; here a name that the role cannot foresee is
needed); `home_role`, `address`, `session_rows` and pi's start file are used, not made again.

The architect's own read of 42 and 45-49, nothing run, found nothing against them (19ad029d); read after this was written.

Probes: `.night/verifier-keep/hb/`.
