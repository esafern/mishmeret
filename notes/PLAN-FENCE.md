# Plan: the hand, then the fence (Board #154 A, #157 A)

Two pieces, each with its own check and landing. THE HAND: one process outside every session writes the Board's
record and makes a landing's last step. THE FENCE: macOS's sandbox round each role's whole session, writes closed but
for a list. The architect's conditions 1-10 (notes/design/protect-the-thing-2026-12-22.md) and 11-21
(notes/design/board-writer-2026-12-23.md) are taken, all of them; what this plan adds to one is said below.

WHAT IS OPEN ON MAIN TODAY IS NOT TOLD HERE. It is the Board's #2167 (the architect), #2173 (the verifier's sweep) and
#2178; this file names them by number until each is closed.

## The case

- The guard went from 894 lines to 4,256 in seven weeks, 57 commits since 2026-12-01, and each piece on a command's
  form found more forms (#2016). A command has no last spelling; git and macOS see one act.
- #157: a `cd` to a folder that is not there takes a git command past the guard, for every role. A download went to the
  main clone that way (#2059).
- 2026-12-23: two holes of one reach in a day, #161 and #163, each a word a role can write that reached a shell outside
  every session. The sweep since lists ten more places to close or to bound (#2173).
- WHAT IT REPLACES: M2-1, M, F, R and the panes half of O; and, on the architect's list, for the reviewer: M2-4 and
  M2-5 dropped, M2-6 folded into the hand, M2-7 a line in REFERENCE (notes/design/fence-queue-2026-12-23.md).

## Piece 1: the hand

mishmeret/hand.py, run by launchd from main's pin, `<launchd_prefix>.hand`. No role can do what it does by itself once
piece 2 is on; until then it works beside direct writes, by the record's own lock (condition 16; run by the
architect).

1. THE DOORS (12): `<state_dir>/doors/<role>.sock`, one for each role of the config, made by the hand. The role is the
   door's. A path over 104 bytes is refused at the hand's start, with the path: macOS's limit for a socket.
2. THE REQUEST: one line of JSON, `{"do": NAME, "with": {...}}`, 1 MB at most; the reply one line. An unknown name or
   field is refused, never dropped (13).
3. THE BOARD'S WRITES (13-16): the functions of board.py that append, each on the list or named with its reason. One
   wrapper round them sends when the session has a door and runs the function when it has none. A READY TO LAND comes
   by the verifier's door alone.
4. LAND (3): `{branch, sha, kind, plan, because}`. The hand holds main's lock and asks, with main's own code and
   lanes: the branch is at the sha; main is its ancestor; the verdict is on the Board that main's config names; the
   lane check passes on main..sha (this is M2-6); no other role holds main. Then `git merge --ff-only <sha>` in the
   main clone with the token, and the pin of the new head. It runs no test and no git in a role's worktree.
   land.py keeps the rest: the stamp, the rebase, the gate, the hold, the gate on main after. Its step at line 748 asks
   the hand when there is a door. A refusal or no answer releases the hold; main has not moved.
5. PIN, PRUNE, DROP, SERVE, and the hooks' install after a landing that moves the own pin: as condition 10 has them.
6. A HOOK NEVER WAITS (added to 17; #2170, agreed in #2178). board.py's commands try for 5 seconds. A hook tries once,
   0.2 seconds, and goes on without its row. The one exception is a session's start row, once a session: the watch reads
   it to know what is new work.
7. IT IS KEPT UP (18): KeepAlive; it ends itself between requests when main's config names another pin. The watch tells
   the operator and the reviewer when it does not answer.

## Piece 2: the fence

8. THE PROFILE is made by mishmeret/fence.py from the config, one function for both runners. agents.sh and pi_start.py
   put `sandbox-exec -f <profile>` before the runner; the profile is written by the watch's side into
   `<state_dir>/fences/`, closed to the roles. A profile that does not load: the role does not start and its pane says
   why.
9. ONE FENCE FOR EVERY ROLE (condition 9). The operator gets a worktree and lands its notes, by one call that commits
   and lands. Its fence differs by git's record of the remote.
10. OPEN: the role's worktree; scratch; git's objects, its worktree's record and its own branches; its close file; its
    presence file, for a pi role; the two files and the folder of condition 11; the runners' records and caches.
    ITS BRANCHES by the first letters of their names (`branches` of the role in the config, its own name when absent):
    "builder-" keeps the names in use, and `builder/...` is not needed.
11. CLOSED, each by the list and held by a test: every file of condition 2, and those of #2173, part A.
12. THE WAYS OUT: the live tmux server, launchd, `open`, Apple events, the page's port, and PORT 22 TO EVERY ADDRESS:
    a login by ssh to the machine itself would start outside every fence (#2178). A profile names no single host but
    localhost, so it is all of them. The operator's push then goes by GitHub's port 443 for ssh: a line in the
    reviewer's steps for the push key.
13. THE FINISH (4): finish_hook.py writes the close file and starts nothing; the watch acts on it. It takes the pane
    from tmux's own list and the role from the config, and from the file its token alone (#2173, 7).
14. WHAT A FENCE CANNOT CLOSE (#2173, parts B and C): its changes a, b and c are built here, and `--resume` takes a
    role's last session from the hand's own start rows, not from the newest file.
15. THE START LINE drops the API keys the role does not use (7).
16. ONE KEY switches it: `fence`, `{"hand": true, "roles": [...]}`. Absent, all is as today; so is a project that takes
    a new pin and sets nothing. Roles move over one at a time, the architect first (6).

## The prototypes

- The fence, this plan's: about 50 lines and a trial, on a placeholder project. 24 acts each done with no fence and
  refused inside it; 10 of a role's own kinds of work pass, a new branch and a rebase among them. Port 22 by localhost,
  127.0.0.1 and this Mac's own address: open with no fence, refused inside; port 443 outside passes.
- The hand, the architect's: 87 lines and a client of 29; its table and its costs are in board-writer-2026-12-23.md.
- The landing by a process outside, the architect's: 31 lines, one landed and two refused; it asked neither the verdict
  nor the lane.
NOT RUN YET: a true claude or pi in this profile; Mishmeret's suite in it (the architect's ran in theirs, 465 of 486 at
once and the other 21 mended by the line for `ps`); launchd keeping the hand up; hold and release by a door.

## Files

Piece 1: mishmeret/hand.py (new), board.py, land.py, board_hook.py, finish_hook.py, config.py, agents.sh (the watch's
question to the hand), agents-morning.sh (`--install-watch`), tests/test_hand.py (new), notes/hand/mutations.json.
Piece 2: mishmeret/fence.py (new), agents.sh, agents-morning.sh, pi_start.py, finish_hook.py, cpu_watch.py, land.py,
config.py, tests/test_fence.py (new), notes/fence/mutations.json.
Both: the drill's manifest, docs/REFERENCE.md, README's Limits.

## The tests

- THE TRIAL IS THE TEST (5, 21): each act shown done without the fence and refused inside it, for each kind of role, on
  placeholder projects, with an empty environment. Skipped, and said so, where there is no sandbox-exec.
- FROM THE CLASS, not a list by hand: every function of board.py that appends (13); every file that launchd's jobs, the
  watch, the page's server, the hand and the panes' shells open, against every role's profile (2).
- The hand: each refusal of item 4 alone; the hand stopped at each step of a landing, main unmoved and the hold
  released; a tool call's time with the hand down.
- The whole gate inside the fence, before the first role moves.
- One mutation for each rule, each RED.

## What it does not stop, for README's Limits

- A push: the key's (option 1). A project with no fence: its roles write where they do today.
- THE GATE IS THE ROLE'S OWN WORD. The hand runs no test, so a `land` request made by hand could name a gate that never
  ran. The verdict and the lane check still hold, and the verifier runs the gate itself before its verdict.
- Reading, but for a folder the config closes. What a role says of itself by its own door.
- `sandbox-exec` is deprecated in Apple's manual; it works on macOS 27.3. If it goes, `fence` is taken out of the config
  and the guard stands as today.

## Questions for the verifier

1. The gate as the role's word: is a line in Limits enough, or must the hand ask for the verifier's own gate row?
2. Item 6's 0.2 seconds: what row, besides a session's start, does something act on?
3. Is piece 1 worth landing alone? It closes nothing by itself: a direct write still works until piece 2.
