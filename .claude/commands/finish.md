Finish this session ("land" is a change reaching main, "finish" is ending a session - the first project's Board #183
A, 2026-11-10; notes/PLAN-OWN-FINISH.md). The transcript is about to be cleared and no later session will read it, so
anything that lives only in this conversation is lost unless it is written down now. Work through the whole session,
not just the last task, and do every step below before saying it is finished. What is your role's own - your state
file's size, what your log holds, what you land - is your brief's, `notes/BRIEF-<your role>.md`; each step follows it.

1. **Inventory the session.** List every request the reviewer made, in order, and for each say: done and verified /
   done but not verified (say what was not checked) / partly done (say what is missing) / not done (say why). Include
   corrections the reviewer gave mid-way and whether each was adopted everywhere it applies, not only at the place it
   was raised.

2. **Find the loose ends.** Everything flagged "later", "not done", "the reviewer's call", "unverified", every
   measurement quoted from memory rather than a file, every file changed on disk that no commit holds, every process
   started (servers, background runs), every temporary file in the scratchpad that holds something not saved elsewhere.
   The scratchpad and `/tmp` are lost with the session: move what matters to its home, and name the rest as
   disposable. Every message the Board holds for you: `python3 .claude/board/board.py inbox --role <your role>` - mark
   each one you have acted on done (`board.py done N --role <your role>`), and put each one still open in your state
   file's Next, with its number and sender.
   **Delete the unneeded files from the day before** (the reviewer, 2026-11-19, the first project's finish): every
   copy, unpacked package, log folder and scratch file a session of your role made on an earlier day and named
   disposable (your state file's list) - looked at first, each delete a command of its own with its path written
   whole; what a later step still reads stays, said why. Your state file then lists what was deleted and what is kept.

3. **Check the record.** Each item from 1 and 2 must be in your log (`notes/LOG.md` for the builder,
   `notes/LOG-<your role>.md` for the others) or in the file that owns it (README.md for what Mishmeret does, LESSONS.md
   for a lesson, a tool's docstring for its behaviour, your brief for a rule of your role). Write what is missing.
   Rewrite your state file, `notes/STATE-<your role>.md`, in place, as your brief says: what is open, waiting and next
   now - the next session reads it, not your log. A decision that is the reviewer's to make is listed as such, with
   what it blocks. Nothing goes in the record from memory that a file or a command can confirm - confirm it. This
   repository is public: roles, never people's names; paths with `~`.

4. **Check the work.** In your worktree: `git status --short` clean, or every remaining file accounted for. Your notes
   committed (`python3 .claude/land.py commit <your role> notes -F MSG FILES...`; the gate runs the config's
   `python`) and landed from your worktree (`land.py land <your role> notes`): a landing is its own role's
   (BRIEF-mishmeret-operator.md). A notes landing refused while another role holds main is run again after the
   release, before the session ends - never left for the next session. A builder's
   piece in flight stays on its branch until it is VERIFIED, the notes committed on that branch with it (landing them
   would land the piece), named in its state. Every server you started was restarted
   after the last change to it or anything it imports, or stopped. Re-run, do not recall.

5. **Rules and memory.** A correction the reviewer gave that should outlive this session goes into its ONE home in a
   tracked file - your brief, README.md or LESSONS.md - a few lines. Memory holds only what the repository cannot: the
   reviewer's own facts and places.

6. **Report.** One message: what was done this session, what is verified and what is not, the loose ends and where
   each is now recorded, the decisions waiting on the reviewer, and the first thing the next session should do.
   Pushing is mishmeret-operator's, on the reviewer's word.
   **Then put the finish on the Board**: bullet points, one per thing this session accomplished, each with its commit,
   Board item or file; then the bullets of what is left open and the first thing the next session does - written to a
   file and posted with `python3 .claude/board/board.py finished --role <your role> --summary-file <the file>`. The
   corner says Finished with it until the role's next session starts.
   **And tell each session that waits for yours** - one you promised a next piece, your paired verifier or builder -
   with `board.py send`: that you have finished, and what it no longer waits for. The Board tells it nothing (the
   first project's case of 12-16: a verifier waited three hours for a plan from a session that had finished). A
   second session (ROLE-N): its `board.py finished` tells each corner whose wait names it (`--waiting-for
   ROLE-N`); a session that waits on it any other way is still told by hand.

7. **Stop your background waits.** Stop every background task of your own that only waits - a `board.py wait`, a
   Monitor - with TaskStop. A running background task makes `claude agents` show the session busy, so nothing finds it
   idle. The question stays on the Board; the next session waits on it again. A background run that does real work is
   finished or stopped and named in step 2, never left running.

8. **The closing sentence.** Once every step above is done, end the report with this sentence on its own line, word
   for word: "The session is ready to clear." The project's Stop hook (`finish_hook.py`) reads it, then the session is
   cleared, exited and started again in its pane. If a step is not done, say what is left instead, and do not write the
   sentence.
