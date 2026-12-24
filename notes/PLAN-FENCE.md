# Plan: the hand, then the fence (Board #154 A, #157 A)

Two pieces, each with its own check and landing. THE HAND: one process outside every session writes the Board's
record and makes a landing's last step. THE FENCE: macOS's sandbox round each role's whole session, writes closed but
for a list. The architect's conditions 1-10 (notes/design/protect-the-thing-2026-12-22.md) and 11-21
(notes/design/board-writer-2026-12-23.md) are taken, all of them, and 22-28 (item 10); what this plan adds to one is
said below. Reviewed at ae61300 (#2184, READY ONCE REVISED); this is the revision, each finding named where it is taken.

WHAT IS OPEN TODAY IS NOT TOLD HERE. It is the Board's #2167 (the architect), #2173 (the verifier's sweep), #2178,
#2184 (M1, M2, the notes) and #2195; this file names them by number until each is closed.

## The case

- The guard went from 894 lines to 4,409 in seven weeks, 58 commits since 2026-12-01, and each piece on a command's
  form found more forms (#2016). A command has no last spelling; git and macOS see one act.
- #157: a `cd` to a folder that is not there takes a git command past the guard, for every role. A download went to the
  main clone that way (#2059).
- 2026-12-23: two holes of one reach in a day, #161 and #163, each a word a role can write that reached a shell outside
  every session. The sweep since lists ten more places to close or to bound (#2173).
- WHAT IT REPLACES: M2-1, M, F, R and the panes half of O; and by Board #168 A (2026-12-23, the architect's list,
  notes/design/fence-queue-2026-12-23.md): M2-4 and M2-5 dropped, M2-6 folded into the hand, M2-7 a line in REFERENCE.
  Planned again after the fence: the secrets piece (#56 A), #100 A and #126 A's second half.

## Piece 1: the hand

mishmeret/hand.py, run by launchd from main's pin, `<launchd_prefix>.hand`. IT CLOSES NOTHING ALONE, and README says so:
until a role's fence is up, that role can still write directly, beside it, by the record's own lock (16). It lands
first for its check's sake, and to carry real traffic before a role depends on it.

1. THE DOORS (12): `<state_dir>/doors/<role>.sock`, one for each role that the config moves over, made by the hand. The
   role is the door's. A path over 104 bytes is refused at the hand's start, with the path: macOS's limit.
2. THE REQUEST: one line of JSON, `{"do": NAME, "with": {...}}`, 1 MB at most; the reply one line. An unknown name or
   field is refused, never dropped (13).
3. THE BOARD'S WRITES (13-16): the functions of board.py that append, each on the list or named with its reason. One
   wrapper round them sends when the session has a door and runs the function when it has none. A READY TO LAND comes
   by the verifier's door alone.
4. LAND (3): `{branch, sha, kind, plan, because}`. The hand holds main's lock and asks, with main's own code and lanes:
   a. the main clone has main checked out; the branch is at the sha; main is its ancestor; no other role holds main;
   b. for code, a plan is named (`named_plan`), and it is read at the sha, `<sha>:<plan>`, never as a file of main's
      tree. .claude/lane_check.py learns to read it so (M4);
   c. THE VERDICT (M3): the last READY TO LAND for the branch, on the Board that main's config names, gives the verified
      head. git remakes the rebase, `git merge-tree --write-tree --merge-base <its base> <main> <verified head>`, and
      the sha's tree must be that tree, or differ from it in documents alone. A conflict there sends it back to the
      verifier. Run by the verifier on 100 landings: 99 pass, 1 is refused rightly; land.py's patch id lost 4;
   d. the lane check passes on main..sha (this is M2-6);
   e. `because` (M4): it must name an answered item, "Board #N X", and the hand reads that answer on the record. The
      commits outside the lane carry the same words (`unworded`). It never stands in the verdict's place.
   Then `git merge --ff-only <sha>` in the main clone with the token, and the pin of the new head. It runs no test and
   no git in a role's worktree. land.py keeps the rest: the stamp, the rebase, the gate, the hold, the gate on main
   after. Its merge asks the hand when there is a door. A refusal or no answer releases the hold; main has not moved.
5. PIN, PRUNE, DROP, SERVE, and the hooks' install after a landing that moves the own pin: as condition 10 has them.
6. A HOOK DOES NOT WAIT FOR A HAND THAT IS GONE (added to 17; LOW 1). A refused connection is known at once: it goes on
   without its row. Connected, it waits 1 second for the reply. THREE ROWS ARE ACTED ON, not only counted, and wait the
   5 seconds that board.py's commands do: a session's start, its end, and the word to the operator that a second
   session of a role began.
7. IT IS KEPT UP (18): KeepAlive. A BAD PIN MUST NOT STOP EVERYTHING (M6): before it ends itself for a new pin, the hand
   runs that pin's `hand.py --check` (the config read, a door of its own opened, one request answered). When it fails
   the old hand stays and tells the operator. THE REVIEWER'S WAY BACK, one line in their own terminal, needs no hand and
   no landing: `bash agents.sh --restart --no-fence`, every role with neither door nor fence, as today.

AS BUILT, where it differs from the lines above, for the check:
- 4b: .claude/lane_check.py is not changed. The hand writes the plan it reads at the sha into a scratch file, and hands
  the lane check that.
- 4e: an answer that a role relayed (`via`) is refused: any door can write one, so it would let a role approve itself.
  Of the Board's answers so far, 132 came by the page and 4 were relayed. So words typed in a role's pane no longer
  carry a landing through the hand: the role asks on the Board. A cost to the reviewer, told to them.
- 5: asked for by `land.py hand pin|prune|drop|serve`. The prune keeps a pin for 14 days, since ps does not show the
  pin of a program started through a shim. The hooks and the Board's server are brought to a new pin when the hand
  starts from it, not by the landing.
- 7: the job is its own, `agents-morning.sh --install-hand`, not `--install-watch`. `--no-fence` leaves a file that
  later starts read, the watch's too, until a `--restart` without it. The start lines that setup_project.py prints give
  no door. The operator is told of a pin that fails; the reviewer, by a notification, of a hand that does not answer.
- 20: `board.py quiet` says that it cannot ask, after three tries.

FROM THE VERIFIER'S CHECK (#2248, NOT YET at dbd31af), each built, each rule with its mutation:
- M1: `serve` stops only a Board that runs in this main clone. M2: a door is used for its own project's record alone,
  so a scratch Board stays one. M3: any change of the config's text makes the hand give way, the named pin's `--check`
  first; and the watch asks only at the doors that were made, so a role just named raises no alarm.
- LOW 1: `--check` loads land.py, ref_hook.py and role_guard.py too. LOW 2: a session and a rule are words. LOW 3: a
  session's row waits 4 seconds for its reply. LOW 4: w2 and w14 have their tests and their selection.
- NOTE 1: the hand makes no landing whose caller has gone. NOTE 4: the landing skill's sentence. NOTE 5: M3 closes it.
- NOT BUILT: NOTE 3, a pin's 14 days counted from the day a config last named it. Nothing records that day; the
  REFERENCE says to ask for the prune a while after a pin moves.

## Piece 2: the fence

8. THE PROFILE is made by mishmeret/fence.py from the config, one function for both runners. agents.sh and pi_start.py
   put `sandbox-exec -f <profile>` before the runner; the profile is written by the watch's side into
   `<state_dir>/fences/`, closed to the roles. A profile that does not load: the role does not start and its pane says
   why.
9. ONE FENCE FOR EVERY ROLE (condition 9). The operator gets a worktree and lands from it. Notes by one call that
   commits and lands. WHAT IS NO DOCUMENT (M7: 44 of its 462 commits since 2026-12-01, the pin's line, the lanes, the
   settings, the shim, a skill) lands as code does, from its worktree, with a verdict each time and no exception (the
   operator, #2187). It commits nothing in the main tree once the hand is on for it, which is with piece 1. Its fence
   differs by git's record of the remote.
10. OPEN BY NAME, never a folder less a list (M1): the role's worktree; scratch; git's objects, its worktree's record
    and its own branches; its own folder of close files, `closing/<role>/`; its own presence file and request, for a pi
    role; the two files and the folder of condition 11; and of the runners' folders only what a session of that role
    must write. The history and next.log are written by the watch from the close file, not by the role (LOW 3).
    A HOME FOR EACH ROLE (M1; the architect's conditions 22-28, notes/design/runner-homes-2026-12-23.md): the runner's
    own folder is the role's, made by the program that writes the profiles; `~/.claude`, `~/.pi`, `~/.cache` and
    `~/Library/Caches` are closed whole, and what the suite needs of the last two is opened by name. The reviewer's
    settings reach it by links whose names are closed (23); one login for the Claude roles, tried with the reviewer
    before anything is built on it (24); one `sessions` folder for the roles (25); our readers take a list of folders
    from one function (26); a home's first questions are answered by hand before the watch may start the role in it
    (27); the runners' updates are the reviewer's (28).
    ADDED TO 22: a new home has an empty memory folder. The role's notes are copied into it once, when it is made, or
    the role loses what the reviewer taught it. Its old transcripts stay where they are, read and not resumed.
    ITS BRANCHES by the first letters of their names (`branches` of the role in the config, its own name when absent):
    "builder-" keeps the names in use, and `builder/...` is not needed.
11. CLOSED, each by the list and held by a test: every file of condition 2, and those of #2173, part A.
12. THE WAYS OUT: the live tmux server, launchd, `open`, Apple events, the page's port, those of #2184's M2 by its own
    lines (run in the trial, 0 bad), and PORT 22 TO EVERY ADDRESS. A profile names no single host but localhost, so it
    is all of them: the operator's push goes by GitHub's port 443 for ssh, a line in the reviewer's steps for the push
    key. What a session needs of the ways closed is opened by name, each with its reason.
    LET THROUGH, with no sandbox, since macOS runs them as root: `ps`, and `top` (LOW 2), which the rule on heavy jobs
    has every role run.
13. THE FINISH (4): finish_hook.py writes the close file and starts nothing; the watch acts on it. It takes the pane
    from tmux's own list and the role from the config and the folder, and from the file its token alone (#2173, 7).
14. `--resume` takes a role's last session from the hand's own start rows, not from the newest file (#2173, 6). The
    three small changes of #2173 are a piece of their own, before this one (Board #167 A).
15. THE START LINE drops the API keys the role does not use (7).
16. ONE KEY switches both, by role: `fence`, `{"hand": [roles], "roles": [roles]}`. Absent, all is as today; so is a
    project that takes a new pin and sets nothing. The architect first in each, then the verifier, the builder, the
    operator (6). A listed role whose start line finds no door is told of (the verifier's NOTE, #2269): with no fence it
    writes by itself, and in one it could not.

AS BUILT, THE FIRST HALF: ROLES RUN BY PI (the architect goes first). The Claude Code roles are a second landing: their
one login is tried with the reviewer before anything is built on it (24), and 25, 14 and the Claude half of 26 and 27 go
with it. Till then such a role in `fence.roles` is not started, and its pane says so. Where it differs from the lines
above:
- 8: agents.sh writes the profile as it starts the role, by `fence.py --start`, whoever runs it: the watch, or the
  reviewer. Never the role, whose fence closes `fences/`.
- 10: the role's sessions, login and pi's own files are open in its home by name, and nothing else there: an extension
  or a prompt left in it would be a word to the next session. pi's program is run from the reviewer's folder, read only.
- 10: main's landing lock (`.git/mishmeret-land.lock`) is open to writing inside it, never to its removal. Found by the
  trial: without it a role in a fence cannot land.
- 13: a close file for each pane, `closing/<role>/<pane>`, so a second session's finish does not close the first. The
  watch keeps what it took in `closing/<role>.taken`, and closes only the session that it finds running itself. Its
  cost: a prompt within the minute before the watch's pass takes the message out of the history.
- 15: variables named *_API_KEY, *_TOKEN or *_SECRET are unset inside. No list of those a role may keep.
- THE TRIAL BEFORE A START (M5) is short: eight files that must be closed, each opened for appending inside, nothing
  written. One that opens, and the role is not started; the last good profile stays in its place. The long trial is
  tests/test_fence.py.
- THE TRIAL ON A WHOLE CLONE, 2026-12-23: a true pi with a scripted model, by fence.py's own words and pi_start.py's own
  line, with the real hand, hooks and guard: it read its inbox, sent a message, set its corner, wrote a note, committed
  it, landed it over a main that had moved, and finished; main's file and the record refused.
- LAUNCHD (#2184's NOTE 3), on a placeholder's job: from inside, its kill, restart, bootout and removal are refused;
  `launchctl` itself is closed for the verbs that launchd lets through, and macOS kills a copy of it. A program that
  speaks to launchd by itself: not tried.
- THE SIGN-IN is made in the role's own pane, inside the fence: pi's login file can hold a command (#2195).
- NOT TRIED: a debugger attached to the hand (developer mode is off on this Mac, and turning it on is the reviewer's); a
  true login in a home; pi's own window in a pane, and its close by the extension there; the watch under
  launchd starting the close; a compaction inside the fence.
- The tests of the fence itself are skipped where the machine is no Mac (Board #174 A), and fail on a Mac where no fence
  can be made.
- 12: `top` is NOT let through, against the line above: it can signal any program (#2313). The CPU's last figures are
  in the watch's cpu_watch.json. The ports are closed at every address; the call that types words into a terminal is
  closed; and so are, in the role's own tree, the files and folders by which git or the guard outside finds its
  settings.
- 37 mutations (notes/fence/), each RED.
- ADDED BEFORE `fence.roles` NAMES ANYONE, the architect's condition 29 (#2409), 2026-12-24. The case: Claude Code's
  daemon and its sessions listen in `/private/tmp/cc-daemon-<uid>` and `cc-socks`, inside the scratch that a fence
  opens; from inside, the architect's trial put the daemon's socket aside and its own in its place, so the watch,
  background.py and the reviewer's `claude attach` would have talked to a program of the role's. Four more
  such names (#2435, the verifier's; #2439, the architect's): `claude-mcp-browser-bridge-<user>`, Claude Code's way to
  the browser; `srt-obs-...`, `claude-host-<uid>` and `ccd-ssh.<uid>`, whose use was not found. All are closed to
  writing as tmux's folder is, by one line, by how the names begin. Open stay
  `claude-<uid>`, scratch, and `claude-<4 hex digits>-cwd`, which Claude Code writes at the end of each shell command
  (#2443: with it closed, 6 commands of 16 ended red). Mutations f23-f26 and f29. A name found
  after this goes to 30, whose pass list ends the search. Its cost: a `claude` run from inside a pi role's fence
  cannot make its own socket there; what it does then is not tried. A Claude role's own folder for them
  (CLAUDE_CODE_TMPDIR) is tried in the second half, with 30.
- SIGNAL 0 IS LET THROUGH, the architect's condition 32 (#2439; the verifier's LOW 1, #2435): Claude Code asks by it
  whether a session lives, and inside a fence `claude agents` said that none did. It sends nothing; every other signal
  to a program outside stays refused. Mutations f27 and f28. When the first role is fenced, `claude agents --json` is
  compared once, inside and outside: no test holds that Claude Code still asks this way.

THE SECOND HALF BEGINS WITH THE TRIAL OF 24. Read and run on Claude Code 2.1.357, 2026-12-24: the variable that names
the folder of the login alone is in this version and the five before it; `claude auth login` signs in with no other
question asked, so a home needs no first start by hand for its login (27 still holds for the rest); `claude auth status`
says signed in or not, by its exit, and two empty homes with one login folder both say not. Next: the reviewer's one
sign-in, in the folders the roles will have (`<state_dir>/homes/<role>`, `<state_dir>/homes/claude-login`), so that it
is not made twice; then the status from two homes, and again once the login has renewed itself.

## The prototypes

- The fence, this plan's: about 50 lines and a trial, on a placeholder project. 24 acts each done with no fence and
  refused inside it; 10 of a role's own kinds of work pass, a new branch and a rebase among them. Run again by the
  verifier, and with its lines of M2 added: 0 bad. Port 22 by three addresses: open with no fence, refused inside.
- The hand, the architect's: 87 lines and a client of 29; its table and its costs are in board-writer-2026-12-23.md.
- The landing by a process outside, the architect's: 31 lines, one landed and two refused; it asked neither the verdict
  nor the lane. Item 4c, the verifier's, on the record's own landings.
NOT RUN YET: a true claude or pi in this profile; Mishmeret's suite in it (the architect's ran in theirs, 465 of 486 at
once and the other 21 mended by the line for `ps`); launchd keeping the hand up; hold and release by a door; a real
session in a home of its own; the shared login; SendMessage between two homes.

## Files

Piece 1: mishmeret/hand.py (new), board.py, land.py, board_hook.py, finish_hook.py, config.py, agents.sh (the watch's
question to the hand, `--no-fence`), agents-morning.sh (`--install-watch`), .claude/lane_check.py (the operator's lane:
the plan at a sha), tests/test_hand.py (new), notes/hand/mutations.json; the mishmeret-landing skill, whose operator's
lines say to commit in the main tree (LOW 5), its wording sent to the operator first. The operator changes its own
brief, in the commit that turns the hand on for it.
Piece 2: mishmeret/fence.py (new), agents.sh, agents-morning.sh, pi_start.py, pi_guard.ts, finish_hook.py, land.py,
config.py, role_usage.py, role_sessions.py and agents-lib.sh (a home for each role), tests/test_fence.py (new),
notes/fence/mutations.json.
Both: the drill's manifest, docs/REFERENCE.md, README's Limits.

## The tests

- THE TRIAL IS THE TEST (5, 21): each act shown done without the fence and refused inside it, for each kind of role, on
  placeholder projects, with an empty environment. The verifier's three notes join it (#2184), and the architect's
  two acts (#2195).
- A session planted in each home is found by every reader (26).
- A FENCE CANNOT BE TRIED INSIDE A FENCE (M5): macOS refuses the second profile. So:
  - the suite holds the profile's text to the config, for each role, which runs anywhere;
  - the trial itself, inside a fence, FAILS with the line to run instead. It is never skipped in silence;
  - on a branch it is run by a role not yet fenced, and once all four are, by the reviewer's one line;
  - after a landing, the program that writes the profiles runs the trial from main's pin before a role starts in a new
    one, and keeps the old profile when it fails, saying so.
- FROM THE CLASS, not a list by hand: every function of board.py that appends (13); every file that launchd's jobs, the
  watch, the page's server, the hand and the panes' shells open, against every role's profile (2).
- The hand: each question of item 4 refused alone; the hand stopped at each step of a landing, main unmoved and the
  hold released; a new pin that does not start; a tool call's time with the hand down.
- The whole gate inside the fence, before the first role moves.
- One mutation for each rule, each RED.

## What it does not stop, for README's Limits

- A push: the key's (option 1). A project with no fence: its roles write where they do today.
- THE GATE AFTER THE LAST REBASE IS THE ROLE'S OWN WORD. The hand runs no test: it would run a branch's code outside
  every fence. The verdict says that the verifier ran the gate on the head it read, and item 4c holds the landing to
  that head.
- #2184's NOTE 1, in README's words when the fence is up.
- Reading, but for a folder the config closes. What a role says of itself by its own door.
- `sandbox-exec` is deprecated in Apple's manual; it works on macOS 27.3. If it goes, the reviewer's line of item 7
  starts the roles without it, and the guard stands as today.
