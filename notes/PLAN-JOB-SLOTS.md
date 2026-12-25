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
  `cpu-watch`, each text once. After 12-22 the notices are no messages (Board #148 A), and are not counted.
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
   with another HOME would take slots in a folder that no one else counts. `--dir` is for tests alone.
   N is the config's optional `slots`, else `os.cpu_count()` less 6, at least 1 (4 here). `run` says, in words, when a
   project in the config's `projects`, its config read raw as config.other_project reads it, gives another `slots`.
2. Each slot is taken with flock, so any exit frees it. The holder writes its role (config.session_role()), pid,
   command and start into its file. NEW: the command is given the descriptor, so its slot is held while it lives.
   land.py's main lock is unchanged.
3. `slots.py run [--take K] [--wait SECONDS] -- COMMAND`: K slots (1 when absent), all or nothing, so two jobs that each
   hold half never wait on each other; K over N is refused. The command's exit is run's. K is the number of processes
   the command keeps busy at once: a suite in four parts takes 4.
   Its costs, named: a large take can wait behind a stream of small ones; and while the drill holds two of the four, a
   suite in four parts finds no place, and is run in two.
4. No slots within --wait (0 when absent): exit 75 (EX_TEMPFAIL), naming each holder. The caller decides.
5. `slots.py who`: the live holders, a line each (role, pid, command, since), for the operator. NEW: plain characters
   alone, each part cut short, as cpu_watch.busiest() prints a name: what a role writes there, other sessions read.
6. WHO GOES THROUGH IT, by the record (#916 MEDIUM 2):
   - a whole suite outside a landing's gate, `slots.py run --take 1 --wait 600 -- <the suite>`: the shipped review
     skill, for a suite on a copy; the roles' briefs (the operator's lane, asked of it);
   - the mutation drill (step 4 of its skill) and guard-measure's rule 45 (its step 5; the operator's lane).
     NEW: the drill's rows are a run of an hour and a half or more, so it takes 2 of the 4 and not 3, with `--workers
     2`: two are left for the suites. Question 2.
   - ~/work/CLAUDE.md's "Machine load" gains one line, for what no procedure names. The file is the reviewer's: the
     words go to them through the operator. The guard refuses no heavy job outside the slots.
7. The idle check and low resource mode stay beside it.
8. THE GUARD READS ITS `--`. The list is there since the check wrapper's hole: `slots.py` joins role_guard.RUNNERS, and
   a test that is on main already fails until it does. `slots.py run --take 3 -- git push origin main` is refused
   [push], `-- tmux kill-server` [tmux-live].
9. NEW. THE FENCE OPENS THE FOLDER: a fenced role may write in `~/.mishmeret/slots/` and in nothing beside it, or its
   suites would be outside the count. fence.py makes the folder when it makes the role's fence, since a fenced role
   cannot. What this opens: such a role can hold every slot, or write false words of a holder. Neither reaches main, a
   push, a secret or another role's authority; the harm is a job that waits, or a wrong name in `who`. Question 1.

LAND.PY'S GATE STAYS OUT: it holds main, and a wait would lengthen every role's wait for main. The cost: a gate pair PER
PROJECT, each project's main being its own (55 of Mishmeret's 124 holds from 12-01 to 12-16 overlapped one of the first
project's): about four cores at worst. The default leaves them, and two for the sessions and the Board. slots.py and the
REFERENCE say so beside the default.

## Asked of mishmeret-architect

1. The fence's opening (9): the folder alone, made by fence.py. Recommended, for the reach above. The other way is a
   folder under /private/tmp, open already, which any program may clear: a file removed while it is held lets a second
   job take the "same" slot.
2. The drill's take (6): 2 of 4 with 2 workers. The other way is a slot for each of its pytest runs, by its `--hold`:
   fairer, and a slot is then asked for and lost at each of some 1,800 rows. Recommended: 2 of 4, read again after the
   run of 2027-01-15.

## Files

- mishmeret/slots.py (new); mishmeret/config.py, the optional `slots`; mishmeret/role_guard.py, RUNNERS;
  mishmeret/fence.py (9).
- tests/test_slots.py (new); tests/test_guard.py (8); tests/test_fence.py (9).
- notes/job-slots/mutations.json, each rule taken out; .claude/skills/mutation-drill/manifest.json and SKILL.md (Board
  #80 A).
- mishmeret/skills/mishmeret-review/SKILL.md (6); README.md, docs/REFERENCE.md.

## Tests

EVERY TAKE PASSES `--dir` (#916 NOTE 1): without it a test takes the machine's own slots.
- Under contention at most N are held, and a take is all or nothing; K over N is refused.
- `--wait 0` exits 75 and names each holder; the command's exit is passed on.
- A killed holder's slots are free once its command has ended, and not before.
- `who` prints a holder in plain characters, and none that has ended.
- N from the config, and its default; another project's other value is said.
- One test sets HOME elsewhere and reads the default folder as the account's, taking nothing.
- The guard: (8)'s two refusals. The fence: a write in the folder passes and one beside it does not, in a true fence.

## Not in it

- land.py's gate under slots. A slot count measured against the notices: N is read again a week after it lands.
- A project on an older pin takes no slots, and a job's `--take` is believed.
- Windows: no fcntl, not measured.
