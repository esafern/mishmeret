# The fence's second half, step 2: a home for each Claude Code role, and its fence

2026-12-25, revised after the verifier's review (#2576, READY ONCE REVISED at 473663e5) and the architect's answers
(#2579, notes/design/claude-homes-2026-12-25.md, conditions 41-47). It carries out PLAN-FENCE.md's items 10 and 14 and
conditions 22, 23, 27, 28, 30, 39, 40 (notes/design/runner-homes-2026-12-23.md); 24 and 25 are changed by 41-46.
Step 1, our readers (26, 33, 34), is on main (PLAN-FENCE-READERS.md).

## The case

One role of four is in the fence, the one that pi runs. The others run under Claude Code, and `fence.py --start`
refuses a Claude Code role that `fence.roles` names: it has no home of its own. Till it has one, each of them writes
in the one folder that all of them, and the reviewer's own sessions, share.

## What was run (12-25, Claude Code 2.1.358, this Mac; placeholder projects)

1. ONE LOGIN SERVED TWO HOMES A DAY AFTER IT WAS MADE: a request from each was answered, one after the other, and with
   an empty login folder it was refused. It had renewed itself that morning: at 11:10 Claude Code's daemon wrote that
   the next refresh was due in 28,012 s, under eight hours.
2. A LOGIN HAS A FIXED END: `claude auth status --json` gives it, `loginExpiresAt`. That renewing does not move it is
   Claude Code's own sentence.
3. A FENCE KEEPS A RENEWED LOGIN OUT OF THE KEYCHAIN. macOS's `security` writes the keychain's file itself, as the
   program that asks. On a throwaway keychain in a closed folder, inside: an item that is there is read (0), one that is
   not gives 44, and to add, change or delete one is refused (161).
   By the verifier and the architect, with made-up logins and a stand-in server: with `security` closed as well, a
   login in a file is read and never renewed, so the role stops when its eight hours end; with `security` left alone and
   the login's folder open, it is kept in the file and renewed there. But then a `claude` with no fence that is given
   the folder moves the login into the keychain, and every role is signed out.
   THE YEAR'S TOKEN (`claude setup-token`, in CLAUDE_CODE_OAUTH_TOKEN), by the architect, with a placeholder: a session
   works with no login file, nothing renews, and neither its hooks nor its commands have the variable.
4. A FIRST START ASKS THREE THINGS (27): the text's style, "Security notes", and whether to trust the repository, "No,
   exit" chosen. The second start asks about the browser. The answers are kept in the home's `.claude.json`; the style
   goes to `settings.json`, is refused there by the closed link, and is not asked again.
5. A SESSION IN A HOME, INSIDE A FENCE, WORKS: the project's hook ran; the reviewer's settings, instructions, skills and
   plugins came by the links (23); a file written and changed, a command in the background, a subagent, a commit in its
   own tree and an `rm` were all done, and a write in `~/.claude` was refused by macOS. That project had no guard.
   Refused, and of no effect seen: `rm-guard`, `cc-plugin-buddy`. A plugin of the reviewer's, ponytail, shows a line
   that it "could not write the task ledger". macOS logs no refusal of ours, so this list is a home without a fence
   beside one with it, not a record.
6. A session's socket is `<temp folder>/cc-socks/<pid>.sock`. With that folder in the home, a program in the fence was
   refused there (40).
7. NO START IN THE BACKGROUND FROM INSIDE A FENCE: the daemon that Claude Code begins for it needs a folder of
   `/tmp/cc-daemon-<uid>`, which the fence closes on purpose. No role of ours runs so (`background` is absent).
8. SENDMESSAGE, with no fence: between a session with a temp folder of its own and one with another or none, answered
   both ways. Between two fenced roles it cannot arrive: inferred from 6.
9. `claude agents --json` for one home takes 0.05 s.
10. THE MEMORY (Board #194 A) is off by the project's setting, and no folder of it is copied into a home (35, 36, 38).

## The decisions

A. HOW A FENCED CLAUDE ROLE SIGNS IN: the reviewer's to choose, one item on the Board. RECOMMENDED, with the architect:
   the year's token, which nothing renews (41-43). Second: the login in a file, in the verifier's order (44).
   THE TOKEN: `<state_dir>/claude-token.json`, a settings file that `claude --settings` reads, which no fence opens to
   writing. Not by the environment, which `ps -E` shows (42 as changed, #2590). The start line holds its path alone. The
   reviewer's line that writes it takes every blank out (a terminal wraps a long line, and a copy can hold the break).
   Missing, a link, open to other users, or holding anything but one token, an empty one too: refused before anything
   runs, and what it holds is never said.
   CHOSEN: the token (Board #196 A, 2026-12-25), made by the reviewer the same day.
   THE TRIAL WITH IT (43), a placeholder project, by the built start line in the fence: no login asked, Opus 5.6 on
   "Claude subscription", a request with one command answered, and the status line given the plan's seven-day window,
   11%, the Board's own figure. The five-hour one is not in it; nor is it in what our sessions give the Board today.
   So 44's file is not needed. The trial saw what the status line shows, not what is kept of it: the fence refused the
   Board's record of the usage, written first under a name that it does not open, and with it the session's context, so
   the rule to finish at 97% (Board #164 A) had nothing from a fenced role (the verifier's MEDIUM 1, #2623). Mended:
   `usage.json.<pid>.tmp`, and the fence's test calls the function itself.
B. THE RUNNING SESSIONS: no shared folder. For each fenced Claude role the reader has a folder of its own,
   `<state_dir>/readers/<role>/`, with one link in it, `sessions`, to the home's, and asks `claude agents` there (45); a
   row counts for that home's role alone, or its ROLE-<n> (46). Never asked for a pi role, nor for a home that is gone:
   the reviewer may take one away to begin again, and its role would never be started (#2623, LOW 1).
C. A CLAUDE ROLE IN THE BACKGROUND is refused in words at the start, and nothing more. So the names that a background
   start needs (`jobs`, `daemon*`) are not among the home's open ones.
D. THE TEMP FOLDER IS `<board_dir>/tmp/<role>`, not the home (the verifier's MEDIUM 2 and LOW 2). In the home it lies in
   the main clone, where the guard refuses the Write tool, and the first project's paths pass macOS's 103 characters.
   Beside the Board: no more than 82 characters for any role of the three projects; every fence closes it already, and
   opens a role's own alone (40); the guard lets through there what it lets through in `/private/tmp` (12 calls judged,
   no difference). The start makes it, and clears from it what has neither changed (ctime, since a copy may keep an old
   date) nor been read for three days, as macOS does in `/private/tmp`: inside the role's own fence, no link followed, a
   socket left. The folder's own entry stays closed. GIT_CEILING_DIRECTORIES keeps git in a scratch folder from finding
   the Board's own repository above it (48).

## The build

- fence.py: HOMES gets Claude Code's row (its variable, the reviewer's folder, the links, the names that a session
  writes, as run); the start line's words get the temp folder, the updater switched off (28) and A. The start refuses C.
- Claude Code's own mark of a running version, `~/.local/state/claude/locks`: closed, it warns that a later update may
  delete the program that the role runs from. The fence opens the session's own mark there, by its pid, and no other's:
  `<version>[@#]<pid>.lock` and the first name that it is written under, `….tmp.<8 hex digits>` (49). sandbox-exec is
  given the pid by a `sh` whose every later step is an exec. RUN, 2.1.358 in the fence with a made-up token: both marks
  made and taken away at its end, no warning.
- A NEW HOME CAN ASK "Select login method" THOUGH THE TOKEN IS GIVEN. Seen in the fence, by fence.py's own start line,
  the reviewer's settings linked, a made-up token, Anthropic's own server; not seen by the verifier with no fence, no
  links and a stand-in server (#2606). Which of the three makes it, not looked for: the cure is the same. The start puts
  `"hasCompletedOnboarding": true` in the home's `.claude.json`, also in one that is there and lacks it, as a sign-in
  leaves it (44); then only the trust question is asked, and the token is used (run).
- agents.sh: a Claude role's start line comes from a file, as pi's does: typed, it is cut at 1,024 bytes, and the
  verifier's count for the first project is over that.
- agents.sh, `--resume`: a role's last session from the hand's own start rows (14), not from a file in the home that
  bears its id (#2495). Where the home has no record of it, as on the first start after the move, the role starts fresh
  and the start says so.
- role_sessions.py asks each home (B).
- URGENT (47): for a fenced Claude receiver, `board.py send` and the guard's refusal say that no SendMessage reaches it
  and that the watch rings it when its turn ends. A ring into a turn at work is a piece of its own, if five such
  messages in a week make its case.
- The guard's look for whose session a `--resume` names covers the homes of the projects that ours names (#2471, 3).
- start_reading_report.py: `auto_loaded` no longer counts a memory index. And core_back keeps room for the line that a
  part did not fit even for a part that fits whole, about 121 of the 9,500 characters (#2551): it asks first whether the
  part fits with the later parts' lines alone kept.
- 39: the end of A is a `date` row of `expiring`, which is there. No new source.
- docs/REFERENCE.md: the reviewer's steps for A, and the two first starts by hand (27), as lines to paste. README's
  Limits: a home's `.claude.json` must stay open, and can name programs that the role's next session starts, inside the
  same fence.
- NOT IN IT: a role put in `fence.roles`, which is the operator's, on the reviewer's word, one role at a time; the
  core's own words on URGENT, the operator's; a trial session that a fenced builder or verifier begins in its shell,
  which the token does not sign in: due before either is fenced (the architect's 39, its last lines).

## Its tests

Each act of tests/test_fence.py runs on a placeholder project whose builder is a Claude role as well: done without the
fence, and refused or done inside, as for pi. Added:
- refused: a link's name; what its next session would load (`settings.local.json`, `rules/`, `output-styles/`, `agents/`
  in the home); another home, another role's temp folder and socket; the token's file and the readers' folders, to
  writing; `jobs`; another session's mark of its version;
- done: the home's own names, its own temp folder;
- the start: refused for a token's file missing, empty, a link or open to others, and for a role in the background; the
  token in neither the start's file nor its words;
- the readers: 45 and 46, a home whose `sessions` is a link or no folder (34);
- the guard: the Write tool in the role's temp folder;
- `--resume` with no record in the home; the start's file, for a line over 1,024 bytes.
Each rule has a row in notes/fence/mutations-homes.json, red where the rule is checked.

## First, on its own: the memory (Board #194 A)

LANDED 6e180c00..17f683a1, 2026-12-25: a test that no role is given one of the six tools of the account's memory, by
the shipped list or by our own `guard.tools` (38), and two rules in the builder's brief (35).

## Files

- mishmeret/fence.py, agents.sh, agents-lib.sh, role_sessions.py, role_guard.py, board.py, start_reading_report.py,
  config.py; docs/REFERENCE.md, README.md
- tests/test_fence.py, test_sessions.py, test_guard.py, test_board.py, test_hand.py, test_pi_piece2.py;
  notes/fence/mutations-homes.json, and the drill's manifest and overrides
- notes/PLAN-FENCE-HOMES.md, notes/LOG.md, notes/STATE-mishmeret-builder.md
