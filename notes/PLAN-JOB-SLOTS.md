# Slots for heavy jobs (#520, Board #68 A, its turn #123 A)

mishmeret-builder, 2026-12-25. The design is mishmeret-architect's, notes/design/job-slots-2026-12-14.md, conditions
1-7 as amended (#905, #913, #918, #919). This plan replaces the one of 2026-12-16 (734ac707 on `builder-job-slots`,
READY ONCE REVISED #916, its findings taken in below). What is new since is marked NEW.

## The case

The reviewer's words (12-14, 21:34): an idle check looks only at the moment a job starts, so two jobs can both see an
idle machine and start together, or a job can spike after it starts; a small lock with a fixed number of slots closes
that gap beside the rule (~/work/CLAUDE.md, "Machine load"). Then (21:40): "# of slots is config setting - depends on #
cores avail".

THE RECORD:
- To 12-16: low resource mode 6 times on the first project's Board and 3 on Mishmeret's, then three more here. One was
  the case's own form: three suites of the first project started at once, each having seen an idle machine.
- NEW. The CPU watch, from its start on 12-21 01:27 to 12-22 23:36, sent "LOW RESOURCE MODE ON" 39 times: 5 on the
  first day, 34 on the second. In 23 of the 39 all three of the busiest programs were jobs (Python, a test's browser),
  in 11 two were, in 4 one, in 1 none; in 12 the very busiest was macOS's own. Counted over the Board's messages from
  `cpu-watch`, each text once. After 12-22 the notices are no messages here (Board #148 A): the verifier counted them on
  the first project's Board and in the sessions' transcripts, 20, 21 and 34 on 12-23 to 12-25: 114 in five days. The
  first project's jobs are among the three busiest in 68 of them.
- The one of 12-25 20:06 was the verifier's own: a gate on a copy, and beside it six workers of a build's mutation rows.
- So the rule and the watch, both in force on those days, did not keep the jobs apart.

THE PROTOTYPE, measured on this Mac:
- 2026-12-16, 6 slot files, each taken with `fcntl.flock(LOCK_EX | LOCK_NB)`: 8 jobs at once, each `run --take 3 --wait
  30` of a 0.6 s sleep: all exit 0, at most 6 slots held at once (sampled each 20 ms), 3.4 s against a bound of 2.4. A
  take of 1 with `--wait 0` while 6 are held exits 75 and names the holders; the holder killed, 0 are held.
- NEW (.night/builder-keep/slots_child.py): `run` killed outright while its command goes on. THE SLOT WAS FREE AT ONCE,
  the job still running. With the lock's descriptor given to the command the slot stays held until the command ends.
  A shell passes the descriptor on to what it starts, and Python does not: a server that a shell command leaves behind
  holds the slot, one that pytest leaves does not. It happened the same day: a trial of the drill stopped the shell
  round it, and the drill ran on.

## The design

1. mishmeret/slots.py: N slot files in one folder for the user on this machine, outside every repository:
   `~/.mishmeret/slots/`, the `~` the account's home by `pwd.getpwuid(os.getuid())`, never `$HOME` or `$TMPDIR`: a job
   with another HOME would take slots in a folder that no one else counts.
   N is the config's optional `slots`, else `os.cpu_count()` less 6, at least 1 (4 here). `run` says, in words, when a
   project in the config's `projects`, its config read raw as config.other_project reads it, gives another `slots`.
2. Each slot is taken with flock. The holder writes its role (config.session_role()), its pid and the command's, the
   start and the program's name into its file; not the command, whose words may hold a secret, since every project's
   sessions read the file (the architect's 11). `ps -p` has the rest. land.py's main lock is unchanged.
   NEW: the command is given the descriptor, so that a slot stands for the work and not for the wrapper: `run` killed
   outright, it is held until the command ends. When the command has ended `run` says LOCK_UN, which is for every copy
   of the descriptor, so a server left behind keeps nothing (10).
   A slot file is opened with O_NOFOLLOW. One that is missing and may not be made is gone without, and that is said (9).
3. `slots.py run [--take K] [--wait SECONDS] -- COMMAND`: K slots (1 when absent), all or nothing, so two jobs that each
   hold half never wait on each other; K over N is refused. The command's exit is run's. K is the number of processes
   the command keeps busy at once: a suite in four parts takes 4.
   Its costs, named: a large take can wait behind a stream of small ones; and while the drill holds two of the four, a
   suite in four parts finds no place, and is run in two.
4. No slots within --wait (0 when absent): exit 75 (EX_TEMPFAIL), naming each holder. The caller decides.
5. `slots.py who`: the live holders, a line each (role, both pids, program, since), for the operator; it says when run's
   own pid is gone and the command goes on. A holder is live by its lock, never by its pid (#2749 LOW 1). NEW:
   plain characters alone, each part cut short, as cpu_watch.busiest() prints a name: what a role writes there,
   other sessions read.
6. WHO GOES THROUGH IT, by the record (#916 MEDIUM 2):
   - a whole suite outside a landing's gate, `slots.py run --take 1 --wait 600 -- <the suite>`: the shipped review
     skill, for a suite on a copy; the roles' briefs (the operator's lane, asked of it). The line says that it runs in
     the background: a wait and a suite outlast a tool call's 10 minutes (#2749 LOW 2);
   - NEW: a build's mutation rows run K at once, under `run --take K`: step 2 of the shipped mishmeret-mutations skill.
     Its reader runs them at every piece, and so does the verifier (#2749 MEDIUM 2);
   - NEW: the first project's whole suites, asked of its operator with the pin's move, since its files are its own;
   - the mutation drill (step 4 of its skill) and guard-measure's rule 45 (its step 5; the operator's lane).
     NEW: the drill's rows are a run of an hour and a half or more, so it takes 2 of the 4 and not 3, with `--workers
     2`: two are left for the suites. Read again after the run of 2027-01-15. A drill held for hours by its `--hold`
     keeps both all that time, so the skill says to stop it then: it goes on from where it was.
   - ~/work/CLAUDE.md's "Machine load" gains one line, for what no procedure names. The file is the reviewer's: the
     words go to them through the operator. The guard refuses no heavy job outside the slots.
7. The idle check and low resource mode stay beside it.
8. THE GUARD READS ITS `--`. The list is there since the check wrapper's hole: `slots.py` joins role_guard.RUNNERS, and
   a test that is on main already fails until it does. `slots.py run --take 3 -- git push origin main` is refused
   [push], `-- tmux kill-server` [tmux-live].
9. NEW. THE FENCE OPENS THE SLOT FILES, NOT THEIR FOLDER (the architect's 8), or a fenced role's suites would be outside
   the count. fence.py makes the folder and the N files, and opens the data of each by its name, `(allow
   file-write-data (literal ...))`, as it does for land.py's lock. In an open folder a role could put a link in a
   file's place, through which a job outside writes, or take away a file that is held. What is opened is a holder's
   words: false ones reach no main, push, secret or authority. To hold a slot a role needs no right to write.

LAND.PY'S GATE STAYS OUT: it holds main, and a wait would lengthen every role's wait for main. The cost: a gate pair PER
PROJECT, each project's main being its own (55 of Mishmeret's 124 holds from 12-01 to 12-16 overlapped one of the first
project's): about four cores at worst. The default leaves them, and two for the sessions and the Board. slots.py and the
REFERENCE say so beside the default.

## Asked of mishmeret-architect, and answered (#2747)

1. The fence: my way, the folder opened, was wrong; the files alone (9 above). The verifier ran it from inside a true
   fence: through a link in a file's place, the next `run` outside emptied a file of the role's choosing.
   A folder under /private/tmp, open already, may be cleared by any program: a file removed while it is held lets a
   second job take the "same" slot.
2. The drill's take: 2 of 4 with 2 workers, yes. A slot for each of its pytest runs, by its `--hold`, is not possible:
   that command is asked and ends, and its slot is free again before the pytest begins.
3. The descriptor given to the command: yes, with the LOCK_UN (2 above), which the architect ran with a
   child left behind.

## The build, where it differs

- ONE LOOK AT A TIME. Two jobs that each took half of what they asked would both be told that there is no place. So a
  look at the slots, `who`'s too, is made under a lock on the folder itself: no file more, and none opened to a fence,
  since a lock needs no right to write. A look that lasts 5 seconds is an error, in words.
- NO `--dir`. The tests start true programs that start others (agents.sh, fence.py), and an option forgotten once would
  make or take the machine's own slots. conftest.py names the suite's folder in MISHMERET_TEST_SLOTS, which nothing else
  sets, and the two tests that build an environment of their own name theirs. It was needed: one of the hand's tests had
  made the machine's folder, with no option to forget.
- THE SHIM: roles run `.claude/slots.py`, as they run `.claude/check.py`. setup_project.py writes it where the pin has
  slots.py. A project set up before adds it with its pin's move, Mishmeret's own too (its operator's).
- K over the count is refused by the count of the slots that can be opened, so one rule and not two.
- A drill under `slots.py run` is stopped by its own pid, which `who` names: to stop `run` leaves the drill running.
- THE BUILD'S RUN OF RULE 45, the whole record, by the role that ran each command (mishmeret-verifier's, #2754): 51,994
  of this project's commands and 295,203 of the first project's; none newly refused, none newly let through, no fault.
  Mine, main b15ed6df against 043cd937, was on a part: each command holding the word "slots" (130 and 65), and every
  40th of the rest. That was too little: the guard reads the scripts that a command names, so one without the word can
  change too. The record has no true use of `slots.py run` yet: what the guard reads behind it is shown by the tests.
- The suite: 777 passed, none skipped; 19 tests new, none of main's gone; no folder of the machine's own made by it. The
  32 rows of notes/job-slots/mutations.json RED.

## Files

- mishmeret/slots.py (new); mishmeret/config.py, the optional `slots`; mishmeret/role_guard.py, RUNNERS;
  mishmeret/fence.py (9); mishmeret/setup_project.py, the shim.
- tests/test_slots.py (new); tests/test_guard.py (8); tests/test_fence.py (9); tests/test_config.py,
  tests/test_setup_project.py; tests/conftest.py and tests/test_hand.py, the tests' own folder.
- notes/job-slots/mutations.json, each rule taken out; .claude/skills/mutation-drill/manifest.json and SKILL.md (Board
  #80 A).
- mishmeret/skills/mishmeret-mutations/SKILL.md (6); README.md, docs/REFERENCE.md. The review skill
  is not this lane's (it checks the builder's work): its line is asked of mishmeret-operator, with the briefs' lines.

## Tests

NO TEST TAKES THE MACHINE'S OWN SLOTS (#916 NOTE 1; the build, above).
- Under contention at most N are held, and a take is all or nothing; K over N is refused.
- `--wait 0` exits 75 and names each holder; the command's exit is passed on.
- `run` killed outright: its slots are free once its command has ended, and not before. A command that ends and leaves
  a child behind: free at once.
- `who` prints a holder in plain characters, its program and no more of the command, and none that has ended; it says
  when run's pid is gone.
- A link in a slot file's place is not followed; a missing file that may not be made is gone without, and said.
- N from the config, and its default; another project's other value is said.
- One test sets HOME elsewhere and reads the default folder as the account's, taking nothing.
- The guard: (8)'s two refusals. In a true fence: a slot is taken and its words written; a slot file renamed,
  removed or replaced by a link, and a new file made beside it, are each refused.

## Not in it

- land.py's gate under slots. A slot count measured against the notices: N is read again a week after it lands,
  counted as in The case.
- A project on an older pin takes no slots, and a job's `--take` is believed.
- Windows: no fcntl, not measured.
