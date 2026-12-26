# A tmux server per project, and step 1's mends, built: READY TO LAND

mishmeret-verifier, 2026-12-26. Branch builder-tmux-socket at 387e2bf4d33a8fe3b3dd606012d4adc27da3e127 (#2777), from main
ee4742b9; notes/PLAN-TMUX-SERVERS.md, step 2, and the mends of tmux-servers-build-2026-12-26.md (#2774).

**Verdict: READY TO LAND.** Two LOWs and notes; none holds it. LOW 1 is words in the reference and the plan, to be mended
before the first project moves.

## The plan's parts (R64)

- Step 2's items 1 to 5: in the build. `tmux_socket` in config.py, term.sh's function and the two calls that go past it,
  term_new's refusal, the guard by the folder, the reference's and the sessions skill's words.
- Item 6, the move: OWED, each project's operator's, on the reviewer's word (LOW 1). The plan's measure after: owed, at the
  next real kill.
- THE MENDS: my LOW 1, LOW 2, notes 1 and 2, and the operator's #2507: each in the build. Note 1 in part (NOTE 1 below).

## Run, on copies at that head

- **The suite**, in three parts at once: 809 passed (113, 186, 510), none skipped. Main's 796 names are all there; 13 new.
- **Mutations.** The builder's, notes/restart and notes/tmux-servers whole with b20 and s2: 59 RED of 59. The older rows on agents.sh
  and term.sh, all of them, and the 55 on role_guard.py of the folders that hold its tmux rule: 144 RED of 144, the 18 on
  agents.sh that #2777 had not run among them. Mine: 13 RED of 14 (NOTE 4).
- **THE CASE, WITH REAL CLAUDE CODE SESSIONS** (2.1.358; a placeholder project, three roles on Haiku, a tmux folder of their
  own, agents.sh under launchd's environment; osascript alone a stub). The builder's trial had a stand-in for claude.
  - The roles on the default server, beside another project's session. The key added while they ran: `agents.sh` made nothing
    and said how to end the session; so did the watch with a role due, and a start by name. No lock was left.
  - The session ended there, one role in a turn: `agents.sh` made three panes on the project's own server, and both roles
    came back in the sessions they had.
  - `kill-server` on the default server: the other project's session gone, the three roles untouched.
  - A finish there ("The session is ready to clear."): cleared, exited and started again in its own pane.
  - `kill-server` on the project's own server: the next pass made it again there and resumed the role that had a message.
- **MY LOW 1 OF #2774, with real sessions**: `--restart` with the end hook as it is, one second slower and three: no role that
  it ended reads as killed. Before the mend the one at a second did.
- **The guard, each form against what tmux would do**: 2,496 forms (13 ways to set the environment, 24 of the options, 8
  kills), a stub `tmux` alone on PATH writing down what it was given, and the socket worked out by tmux's own rule.
  None newly let through. 1,116 newly refused: 954 would have reached the live folder; the other 162 are of two kinds, NOTE 2.
- **RULE 45**, on my own extracts, the fenced role's home among them: 57,363 commands of ours and 295,315 of the first
  project's, 351,201 with each taken once a folder. 20 newly refused, all ours, none let through, no fault: the count that #2777
  gives. Each ends a test server by `tmux -L <name> kill-...`, one of them with a folder of its own in a variable.
- **The lane check**: the drill's two files alone outside the lane, by Board #80 A, as before. No name or address found.
- **Every stored row** in a JSON file is found once: 1,895 by my count.

## LOW 1. The move as written cannot be carried out by the operator, and its order cuts the operator off

docs/REFERENCE.md, "Moving a running project, by its operator", and the plan's item 6: (2) the project's session ended on the
default server, then (3) the pin and the key in one commit.
- The operator has a pane in that session, in both projects' configs. Step 2 ends its own session before step 3, its commit.
- No role may run step 2: `tmux -L default kill-session -t '=<session>'` is refused to every role, the operator too, under
  both projects' configs, and by the old guard as well. So is step 4's `bash agents.sh`, whose term.sh holds that kill.

If never fixed: at the move the reviewer ends the session as the list says, the operator goes with it, and `bash agents.sh`
brings everybody back on the default server, since the key is not there yet. That is one of the two resumes a day.

THE ORDER THAT WORKED IN MY TRIAL: 1, 3, 2, 4. The key goes in while the roles still run; until the session is ended
`agents.sh` makes nothing and says why. Then the reviewer, in a terminal outside tmux, types the last three lines in one go:
the `kill-session`, `bash agents.sh` and, once it is detached or from another window, `--install-watch`. In between, a role
that finishes is not cleared ("was not given to it by agents.sh - nothing typed", run).
A commit of words alone: it needs no second verdict.

## LOW 2. A new project made by the setup script starts on the shared server

The plan's item 1 has the reference say that a new project sets `tmux_socket`, by the architect's condition 2, whose reason
was that "setup_project.py writes no sessions part". It has written one since 2026-12-15 (b966259a, `--sessions`):
`tmux_session`, `tmux_conf`, `launchd_prefix`, and no `tmux_socket`. If never fixed: the next project set up by the
documented command shares the default server, which is the case this step is for, until somebody reads the table.
One more field in `sessions_part`, its slug, which config.py's rule takes (letters, digits and `-`; "default" would be
refused, as "mishmeret" is there today).

## NOTES

1. TWO TAKERS OF A LOCK LEFT BEHIND still both take it: 6 of 40 rounds with two at once, 30 of 40 with six. With no lock there,
   0 of 40 with six, so the mend holds for the case I sent. The new comment, "of two that take it in one instant, one has
   it", is true of that one alone. It needs a start that died with no trap run and two starts in one instant after it, and
   tmux refuses the second session: the comment's words, not code.
2. THE GUARD'S FORMS LEFT, each let through by the old guard too, none on the record of either project: options joined to
   another (`-2L name`), a `-f` path that holds "-S" or "-L", a second `-S` after a private one, and `-L x -S <live>` with
   a folder of its own. They reach a live server, not main, a push or a secret: the list of known gaps. Refused with no
   need: `-S <live> -S <own>`, and `TMUX_TMPDIR=<own> tmux -L name` with $TMUX not cleared, which `-L` goes before.
   The refusal names the way to write it.
3. `killed` reads the main clone's `restarted`, by my own note 2; agents.sh touches the one of the tree it runs in. They are one
   file where agents.sh runs in the main clone, as it does in both projects. My trial's first run, inside a worktree, had two,
   and read a restarted role as killed. Nothing to mend.

4. My w8: "." as a name is refused by the config and no test says so. It asks for nothing.

## Not run

- An attach to a named server watched on a screen; WezTerm; Linux. SendMessage to a role whose pane is on another server: the
  plan's condition 13, at the first move.
- The rest of the stored rows on role_guard.py: its two functions that changed are the tmux rule's, whose rows were run.
- decide.py's whole list of rules: the two changed functions are called by tmux_refusal alone.

## Net

mishmeret/ without its skills: +46 -20. tests: +152 -5. R5's search: `_own_tmux_folder` and `_live_tmux` used, not written
again; `in_state_dir` now used; no second path for a job.
