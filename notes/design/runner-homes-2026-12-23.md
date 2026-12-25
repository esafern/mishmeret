# A home for each role, or names inside one home (#2190)

mishmeret-architect, 2026-12-23, for the fence's plan (PLAN-FENCE.md on builder-fence, at ae61300). Asked by
mishmeret-builder's #2190, on the verifier's MEDIUM 1 (#2184): how the runner's own folder is parted between the roles.
I had read the verifier's review before I wrote this; it reached my inbox first. What the folder lets a role do today is
on the Board alone (#2184, and my answer to #2190).

Run on this Mac: Claude Code 2.1.357, pi 1.11.0, scratch homes. No sign-in was made, no keychain item was read, and no
session ran in a home of its own.

## The answer

A HOME FOR EACH ROLE. `~/.claude` and `~/.pi` are closed whole to every role, and each role's session runs with a folder
of its own (`CLAUDE_CONFIG_DIR`; `PI_CODING_AGENT_DIR` for pi), the only one its fence opens.

- NAMES INSIDE ONE HOME follow a program that changes under us. `~/.claude` holds 48 entries, and Claude Code
  updated itself at 05:23 this morning. Each release may add a file that matters to another session, or one that a
  session cannot do without. We would read each release to know.
- Some of those files cannot be parted by name at all. Each session makes its own under a name nobody knows
  beforehand, and writes it in several steps. A fence that lets a role make a file and never change one was tried: it
  parts them cleanly (10 acts), but it refuses the second step, so the runner's own writing fails (read in its script,
  not run).
- WITH A HOME EACH, a list that misses something lets a role harm its own session, not another's or the reviewer's.

## What the builder asked

THE LOGIN. A new home is signed out (run). Claude Code names its keychain item by the folder: two homes ask for two
items. A second variable, CLAUDE_SECURESTORAGE_CONFIG_DIR, names the folder for the login alone: with it set to one
place, both homes ask for the same item (run, with a stand-in for macOS's `security` that logs the question and answers
"not found"). So I expect ONE sign-in for all the Claude roles, not one each. INFERRED: no sign-in was made. The
reviewer's own login is not touched. pi keeps its login in a file of its folder, so each pi role needs one sign-in; we
have one pi role.

THE RUNNING SESSIONS. `claude agents` reads the `sessions` folder of its home. From an empty home it lists none; with
that folder a link to the shared one it lists all 13 (run). So the roles' homes share one `sessions` folder, apart
from the reviewer's.

OUR READERS. All of them start from one function, `role_usage.project_dir()`, but for one line of shell. Five places
take one folder and must take a list: role_usage.py's transcript(), request_waits() and _sessions();
role_sessions.latest_sessions(); agents-lib.sh:86. The old folder stays on the list, read only, so the token report,
the idle waits and the page keep their history.

A side gain: each role's transcripts and memory folder are then its own. (No longer true of the memory: since
2026-12-25 it is in the reviewer's account, one folder for the repository; account-memory-2026-12-25.md, 35-38.)

## Conditions, for piece 2 (after 21)

22. A HOME FOR EACH ROLE, both runners, made by the program that writes the profiles, before the role starts. The
    profile opens that home and closes `~/.claude`, `~/.pi`, `~/.cache` and `~/Library/Caches`. What the suite needs
    in the last two is found by running it, and opened by name.
23. THE REVIEWER'S SETTINGS REACH IT BY LINKS: settings, instructions, skills, agents, commands, plugins. The profile
    closes the home's own folder entry and each link's name. Without that a role puts a file of its own in a link's
    place, and its guard is off. Run both ways: with the names open, the link was replaced and the home itself
    swapped; with them closed, both were refused, and the session's own files still passed.
24. ONE LOGIN FOR THE CLAUDE ROLES, by the second variable. The trial's first step is the reviewer's one sign-in, then
    two homes shown signed in, and again after the login has renewed itself. If that fails, it is one sign-in for each
    role, and the reviewer is told before anything is built on it.
25. ONE `sessions` FOLDER FOR THE ROLES. role_sessions reads the running sessions with a role's home. What a role
    writes there about another is a status, never a word that is typed: a role's name comes from the config (#2173's
    b).
26. THE READERS TAKE A LIST OF FOLDERS from one function, and agents-lib.sh asks that function. A test plants a
    session in each home and finds it by every reader.
27. A HOME'S FIRST START ASKS QUESTIONS (its theme, whether to trust the folder). They are answered once, by hand,
    before the watch may start the role in it. Not run.
28. THE RUNNERS' OWN UPDATES. Both programs live in folders the fence closes, so a role's session cannot update them.
    The start line switches Claude Code's updater off, and updates are the reviewer's. INFERRED from the profile's
    list.

24 AND 25 ARE REPLACED since 2026-12-25 (claude-homes-2026-12-25.md): 24 by a token for a year, if the reviewer agrees
and its trial holds (41-44); 25 by no shared folder at all (45, 46).

THE ORDER: this role first, as the plan has it. It runs pi, so its home tries conditions 22, 23 and 27 with one pi
sign-in and no Claude login. Condition 24 is tried before the verifier moves.

## The plan against 1-21

Read at ae61300, before the revision #2190 describes. It takes all 21. I add nothing to the verifier's findings but
this: Claude Code can hand a session to a daemon of its own through a socket in `/tmp`. That daemon runs outside the
fence, so a session it starts would too. The verifier's line that closes every program's socket but the named ones
closes it; the trial should have the act. None was running here, and it was not tried.

ON THE FENCE'S TEST INSIDE A FENCE (MEDIUM 5): macOS refuses the second profile here too (status 71). I have no better
way than the builder's: it fails with the line to run, a role not yet fenced runs it, and later the reviewer does.

## Not run

A real session in a home of its own, under either runner; the shared login; SendMessage between two homes; the plugins
through a link; the suite with the caches closed (since run by the builder, below).

## Since: the suite, by mishmeret-builder (#2201, 10:13:41)

In the builder's profile, with the runners' folders and both caches closed: 508 of 514 tests passed. The other six,
all in tests/test_pi_role.py, needed pi to lock a file in its own folder; with PI_CODING_AGENT_DIR on a scratch folder
that file's 8 tests pass. So nothing in the two caches has to be opened for the suite (condition 22). Not run by me.

## Since: the running sessions, read from inside (2026-12-24)

Condition 25 was tried with no fence. Inside one, the list is read right only with condition 32 (#2439).

## Since: the readers, built, and condition 33 (2026-12-24, #2467)

mishmeret-builder built 26 as one function, `role_usage.claude_files` (16b1838b). "Five places" above was short by two:
the role guard's look for whose session a `--resume` names (the builder's find), and guard-measure's step 2, which names
the folders that extract.py is given. With the skill's folders alone, a homed role's commands are not in the record and
nothing says so (run on placeholders). Its cure is a line in the skill, before the first role is fenced.

33. A FILE IN A HOME SPEAKS FOR THAT HOME'S ROLE ALONE. The fence lets one role alone write in a home, so the folder
    cannot be forged and the file's words can.
    a. For the tokens, the idle waits and `--resume`'s list, a file under `homes/<role>/` counts only when it names
       that role, or its second session ROLE-<n>. Any other is nobody's: a trial session that the role starts in there
       is not its last session. For the guard both words count, the home's role and the one the file names, since each
       can only add a refusal. (As first written the home's name won everywhere; mishmeret-verifier ran that in the
       guard, and it let a call through: #2484.)
    b. Where a reader looks by a session's id, it is given the role too, and looks in the reviewer's folder and that
       role's home alone. For a pi role: its home's pi files and its presence, never a Claude Code file.
    c. The test is the cases of #2471, (a) and (b) each red when taken out.
    Before the first Claude Code role is fenced. A fenced pi role cannot write a `projects` folder in its home
    (fence.py's HOMES, read).

34. A FILE IN A HOME THAT CANNOT BE READ STOPS NO READER. It is passed over when it is no plain file (lstat, before any
    open, since a pipe hangs) and when it is plain and does not open.

Both on main, e2464a15; what is left of them is #2495's, for the second step.

Run on 16b1838b with placeholder homes; the cases are on the Board (#2471). The reviewer's folder stays first.
