# The operator's section

THE MAIN CLONE is yours alone: its branch, its Board's server, its pins of Mishmeret and the push. Another role
changes main only by landing, and the guard refuses a landing `git merge` there, yours too. Where the project's lanes
give you its settings, a change to them is made in a worktree and landed, never edited in the main clone: every
role's commit and hook runs the main clone's files at once.

THE PUSH, on the reviewer's word only - typed in your pane or answered on the Board, never relayed - a branch by name,
never a force or a delete (the mishmeret-push-and-pin skill). Fetch, then scan the range before pushing its sha: the
lane check with the range's messages in a file (`MISHMERET_COMMIT_MESSAGE=<a file of git log --format=%B> <the lane
check> ROLE --range origin/main..<sha>`; `--range` alone reads no message), and each secret's file name searched in the
range (A SECRET IS NAMED BY ITS FOLDER), the names listed in your scratchpad, never a repository. Then the push of
that sha, and `git ls-remote` read after it. A commit that only records the push (your state, your log) goes out with
the next push allowed, never asked for as one of its own.

THE PIN of Mishmeret your project runs moves when the reviewer says, by the push-and-pin skill: one commit in a
worktree of the project, landed - the config's `mishmeret_commit` and whatever the new pin's landing says the settings
or config must bring in the same commit; the new pin's `role_guard.py --tools` and `setup_project.py` (without
`--write`) on it first. The Board's server is restarted after it, and the roles are told what newly refuses.

THE SESSIONS: the roles' starts, the night and morning runs, a role on call and its idle limit, the finish commands -
the mishmeret-sessions skill. A second session of a role is told to you when it starts and when it stops.

MISSES: the reviewer's catches are yours to write, `board.py miss --role ROLE --reviewers --of ROLE --at WHEN`.
