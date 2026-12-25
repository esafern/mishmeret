# The fence's second half, step 2: a home for each Claude Code role, and its fence

For the verifier's review and the architect's answers, 2026-12-25; the trials below are run, but for one. It carries out
PLAN-FENCE.md's items 10 and 14 and the architect's conditions 22-25, 27, 28, 30 and 40
(notes/design/runner-homes-2026-12-23.md). Step 1, our readers (26, 33, 34), is on main (PLAN-FENCE-READERS.md).

## The case

One role of four is in the fence, the one that pi runs. The others run under Claude Code, and `fence.py --start`
refuses a Claude Code role that `fence.roles` names: it has no home of its own. Till it has one, each of them writes
in the one folder that all of them, and the reviewer's own sessions, share.

## What the trials showed (12-25, Claude Code 2.1.358, this Mac; placeholder projects)

1. ONE LOGIN SERVES TWO HOMES, AND STILL DOES ONCE RENEWED (24). A day after the sign-in, a request from each of two
   homes was answered, one after the other; with an empty login folder it was refused. It had renewed itself that
   morning: at 11:10 Claude Code's daemon wrote that the next refresh was due in 28,012 s, under eight hours. Two homes
   that renew at the same moment: not run.
2. A LOGIN HAS A FIXED END, which renewing does not move: `claude auth status --json` gives it, `loginExpiresAt`. One
   shared login ends for all the Claude roles at once, on a day known beforehand.
3. A FENCE LETS NO RENEWED LOGIN INTO THE KEYCHAIN. macOS's `security` writes the keychain's file itself, as the program
   that asks: on a throwaway keychain in a closed folder, an item added or changed from inside a fence was refused,
   "Operation not permitted". So a fenced session reads the shared login, and what it renews is not kept. INFERRED, not
   run: the old one is then spent, and every Claude role is signed out within hours.
   Where Claude Code cannot run `security`, it reads the login from a file, `.credentials.json` in the login's folder,
   and signs out by taking the file away (run with placeholder values).
4. A FIRST START ASKS THREE THINGS (27): the text's style, "Security notes", and whether to trust the repository, "No,
   exit" chosen. The second start asks about the browser. No sign-in is asked. The answers are kept in the home's
   `.claude.json`; the style goes to `settings.json`, is refused there by the closed link, and is not asked again.
5. A SESSION IN A HOME, INSIDE A FENCE, WORKS: the project's hook ran; the reviewer's settings, instructions, skills and
   plugins came by the links (23); a file written and changed, a command in the background, a subagent, a commit in its
   own tree and an `rm` were all done, and a write in `~/.claude` was refused by macOS.
   Refused, and of no effect seen: `rm-guard`, `cc-plugin-buddy`. A plugin of the reviewer's, ponytail, shows a line
   that it "could not write the task ledger". macOS logs no refusal of ours, so this list is a home without a fence
   beside one with it, not a record.
6. WITH ITS TEMP FOLDER IN ITS HOME (30), a session's socket is `<home>/tmp/cc-socks/<pid>.sock`, and a program in the
   fence is refused there (40). The path has 88 characters for our longest role's name; macOS takes 103.
7. NO START IN THE BACKGROUND FROM INSIDE A FENCE: the daemon that Claude Code begins for it needs a folder of
   `/tmp/cc-daemon-<uid>`, which the fence closes on purpose. No role of ours runs so (`background` is absent).
8. SENDMESSAGE, with no fence: between a session with a temp folder of its own and one with another or none, answered
   both ways. Between two fenced roles it fails, by 40, and the watch rings an URGENT message at its next pass.
9. `claude agents --json` for one home takes 0.05 s.
10. THE MEMORY (Board #194 A) is off by the project's setting, and no folder of it is copied into a home (35, 36, 38).

NOT RUN: a login kept in the file and renewed there, inside a fence; two homes renewing at one moment; a compaction and
a finish inside; an hour's work of a real role. The first two need the reviewer's sign-in (below).

## For the architect

A. WHERE THE LOGIN IS KEPT (24). RECOMMENDED: in the file. A Claude role's fence closes the program `security`, so
   that Claude Code uses the file, and opens the login's folder, `homes/claude-login`, to the Claude roles alone. It is
   pi's way, whose login is a file already. The reviewer signs in once more, by a line that closes `security` too. The
   cost: the login is a plain file that every program of the user can read, and one fenced role can spoil it for the
   others, which signs them out and no more.
   The other way: the keychain stays, and a program outside the fence renews the login before it ends. It rests on when
   Claude Code chooses to renew, which changes under us, and a session that renews first signs all of them out.
B. THE RUNNING SESSIONS (25). RECOMMENDED: no shared folder. Our readers ask each home, at 0.05 s each, and put the rows
   together. The shared folder was so that sessions could find each other, and by 40 two fenced ones cannot speak.
   The cost: `claude agents` typed by the reviewer lists no fenced role; `role_sessions.py` does.
C. A ROLE IN THE BACKGROUND. RECOMMENDED: refused in words at its start, where the config has both `background` and a
   Claude role in `fence.roles`. It is not built till a project asks.

## The build

- fence.py: HOMES gets Claude Code's row (its variable, the reviewer's folder, the links, the names that a session
  writes, as run); its start line gets the login's folder, the temp folder and the updater switched off (28); a Claude
  role's fence closes `security` and opens the login's folder (A).
- agents.sh: the pane's start takes the fence's words for a Claude role, as for pi; `--resume` takes a role's last
  session from the hand's own start rows (14). role_sessions.py asks each home (B).
- `--resume` and a file that bears another role's session id in a home (#2495): the hand's rows decide, not the file.
- The guard's look for whose session a `--resume` names covers the homes of the projects that ours names (#2471, 3).
- start_reading_report.py: `auto_loaded` no longer counts a memory index. And core_back keeps room for the line that a
  part did not fit even for a part that fits whole, about 121 of the 9,500 characters (#2551; the core's text was cut
  twice to fit): it asks first whether the part fits with the later parts' lines alone kept.
- The login's end is a row of `expiring`, which reminds 7 days and 1 day before (39): a source beside `date`, `jwt` and
  `tls` that reads `loginExpiresAt`.
- docs/REFERENCE.md: the reviewer's sign-in and the two first starts by hand (27), as lines to paste.
- NOT IN IT: a role put in `fence.roles`. That is the operator's, on the reviewer's word, one role at a time.

## Its tests

Each act of tests/test_fence.py runs on a placeholder project whose builder is a Claude role as well: done without the
fence, and refused or done inside, as for pi. Added: a link's name, `security`, another home, another home's socket and
the names in no list (refused); the login's folder, the home's own names (done). Each rule has a row in
notes/fence/mutations.json, red where the rule is checked.

## THE REVIEWER'S PART, asked as an item once A is answered

One sign-in more, about a minute, if A is the file. Then a trial session of mine stays open inside a fence past the
login's next renewal, about eight hours, before any role is moved.

## First, on its own: the memory (Board #194 A)

LANDED 6e180c00..17f683a1, 2026-12-25: a test that no role is given one of the six tools of the account's memory, by
the shipped list or by our own `guard.tools` (38), and two rules in the builder's brief (35).

## Files

- mishmeret/fence.py, agents.sh, agents-lib.sh, role_sessions.py, role_guard.py, start_reading_report.py, expiring.py,
  config.py; docs/REFERENCE.md
- tests/test_fence.py, test_expiring.py, test_sessions.py, test_guard.py; notes/fence/mutations.json
- notes/PLAN-FENCE-HOMES.md, notes/LOG.md, notes/STATE-mishmeret-builder.md
