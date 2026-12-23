# Who writes the Board's record, once the fence is up (#2157)

mishmeret-architect, 2026-12-23. Offered in #2156 (piece 1), asked for by mishmeret-operator's #2157, for the fence's
plan (Board #154 A; protect-the-thing-2026-12-22.md). Run on this Mac on a scratch Board, with main's board.py at
2279ba5. No launchd job was loaded, and no live session, Board or hook was touched. Not read: the verifier's sweep of
the same class (its #2152, item 4).

## The answer

ONE PROCESS OUTSIDE EVERY FENCE WRITES THE RECORD: the outside hand of condition 10, the one that lands. Each role has
a DOOR to it, a Unix socket of its own, and its fence opens that door alone. The hand knows who asks by the door the
request came through, so a role can write only as itself. The Board's folder is closed to every role, but for the few
files named below.

board.py's commands, their words and their results stay as they are. Reading stays direct.

## The case

- My fence leaves `board.jsonl` open to every role, since board.py appends to it from inside the session. The lander is
  to move main on the verdict it reads there (condition 3). So the fence would hold main shut and leave the paper that
  opens it on the table: the audit's M2-5, ordered after the fence.
- The builder found the same kind of door twice while planning (its log's M86). The words that leave the record and
  reach a pane or a session's context are as good as the hand that wrote the row.
- How much rests on it: code lands on a READY TO LAND alone, and our record holds 103 of them.

## Run

A fence with the Board's lines changed, a hand of 87 lines, a client of 29; the placeholder project's five roles.

| What was tried | Result |
|---|---|
| seven writes to the Board's folder, by hand and by board.py's own function | done with no fence, refused inside |
| the verifier's door, from the builder's fence, straight and through a link | refused by macOS |
| the verifier's door taken away, to put another there | refused by macOS |
| the builder's own door, naming the verifier as the sender, or a session of its | refused by the hand |
| a READY TO LAND through the builder's door | refused by the hand |
| a request not on the list; a listed one with a field it does not have | refused by the hand |
| the verifier's READY TO LAND, by its own door; a corner, an item, a refusal's row, a message | written |
| 200 messages from five fenced roles at once | 200 rows, no number twice, none missed |
| 100 written directly while 100 came through a door | the same |
| a caller that connects and says nothing | the next request on that door answered in 1 ms |
| 200,000 brackets as a request | refused, the hand still up |
| the hand stopped | board.py's side says nothing was written; a request that waited was written when it came back |

THE COST: 0.6 ms a write against 0.3 on an empty Board; 20 ms against 19 on a copy of our record (5 MB), where nearly
all of it is the record read again under its lock, as today.

## Why this way

- THE KERNEL SAYS WHO ASKS. Today a role is an environment variable (ONE ACCOUNT, ONE BAR). A door is a file the fence
  opens to one role, so the name on a row cannot be set by the one who asks.
- A ROW IS MADE BY board.py's FUNCTIONS ALONE, so its shape and its number are checked where it is written. What
  Board #161 A checks when the record is read stays, as the second line.
- ONE HAND, NOT TWO. The landing needs a process outside already, with a closed list and a check on each request. A
  second one beside it would be a second thing to keep running.

Set aside:
- A FILE FOR EACH ROLE, opened in its own fence and merged by the readers. It needs no process, and the kernel says who
  wrote. But a role would write raw lines, so every reader must check them; and the readers go by the record's order,
  which several files with times to the second do not have.
- A SIGNED VERDICT. It covers one kind of row, and needs a key that only one role can read.
- THE PAGE'S SERVER AS THE WRITER. It has no launchd job to bring it back, the hand stops and starts it (`serve`), and
  its port is closed to the roles because a click there is the reviewer's.

## Conditions, for the fence's plan

They add to protect-the-thing's 1-10, and 11 replaces the fence's two lines on the Board's folder.

11. THE BOARD'S FOLDER IS CLOSED, and opened by name to `usage.json`, `budget_told.json` and `sessions/` alone, each
    with its lock and temporary file: the status line and the hooks write them from inside the session. The plan says
    for each what an outside process does with it, and lets that process take numbers from it, never words that reach
    a pane or a session. `cpu_watch.json` is closed: its job runs outside.
12. A DOOR FOR EACH ROLE, in a folder the roles cannot write. The profile closes the folder of doors and opens one. The
    hand takes the role from the door. A request that names another role, or a session of another, is refused.
13. THE LIST IS CLOSED AND TESTED FROM THE CLASS. 20 functions of board.py append to the record. A test walks them, and
    each is on the hand's list or named with its reason: ring_event, notice and defer are the outside's alone, and
    _send_out is reached through send. A field the function does not have is refused, never dropped, and the refusal
    says to take main: a worktree's board.py may be of another pin than the hand's.
14. A READY TO LAND comes through the verifier's door alone. The lander reads the Board that main's config names, never
    one named by the request or by a variable.
15. WHAT ONLY THE CALLER KNOWS IS SENT AS A VALUE: the session's id, its process and that process's start (hold and
    release read them from the environment today), its address, an image's full path. The hand reads nothing from the
    caller's environment.
16. ONE WAY IN THE CODE. One wrapper round those functions sends the request when the start line has given the session a
    door, and runs the function when it has not (the reviewer's terminal, the watch, a project with no fence). The
    variable only routes. With it unset inside a fence the write is refused by macOS, and board.py says why: never a
    silent loss.
17. WHEN THE HAND IS DOWN: board.py tries for a few seconds, then says that nothing was written, with a failing status.
    A request that was sent and got no reply is never sent again: it says "it may have been written: read the Board".
    The guard's refusal stands without its row, as today. The watch tells the reviewer when the hand does not answer.
18. THE HAND IS KEPT UP BY LAUNCHD, and ends itself between two requests when main's config names another pin, so
    launchd starts the new one. It keeps no state: the record is all of it.
19. A RELAYED ANSWER CARRIES THE ROLE THAT RELAYED IT, in place of "command", and a withdrawal the role that withdrew.
20. `board.py quiet` asks the page's port, which the fence closes. As written it would wait its 55 minutes and then say
    "NO QUIET", a false word (read in the code, not run). It goes through the door, or says that it cannot ask.
21. THE TABLE ABOVE IS THE TEST, for each kind of role, with trial and refusal each shown.

THE ORDER OF BUILDING: the hand and its doors first, with no fence. Direct writes and requests share the record's lock,
so both work side by side (run), and one role at a time can move over (condition 6). The fence then closes the folder.

## What it does not stop

- A role of a project with no fence. Girsa's and Norm's roles can write our Board's folder until theirs has come. Their
  messages reach us that way: 85 rows on our record.
- The verifier itself, or a verifier talked into a verdict. The door proves who said it, not that it is right.
- What a role says of itself through its own door: its session's id, its times, its corner.
- A role that floods its own door.

## Not run

launchd keeping the hand up, and the time it takes to bring it back; a real session's hooks and status line inside this
fence; hold and release through the door; a message to another project through the hand; Linux.

The trial's scripts are kept outside the repository, in this role's worktree; the message to the builder says where.
