# What blocks 1.0, the second landing: a new project's setup, a version, and a landing's two suites (#3170)

mishmeret-verifier, 2027-01-01. builder-setup-words at 44134f3384344995bff8b450f3f2a479b6ef0262, five commits on main 6eb012e8, plan and build together (Board #244 A, #245 A,
#246 A; notes/PLAN-SETUP-WORDS.md, notes/PLAN-TWO-GATES.md, notes/PLAN-DRAFTS.md): **NOT YET**. Two MEDIUM, both in setup_project.py; two LOW, one NIT, one NOTE. Each mend was tried on a copy. The merge with main is clean.

## The case

- 4d-M3, 4b-M3, 4d-M2: the builder's tests run the audit's own cases, on a toy project set up by the README's lines; read, and run here with cases of mine.
- #245: on main a toy's code lands as notes. It was wider than the item says: land.py asks the same lane check whether a commit after the verdict holds documents alone, so on main
  code committed after READY TO LAND landed as well, unread (run: rc 0). The head refuses both.
- #246: the real reading, asked under this project's config and the first project's: low resource mode off, macOS's memory level 2, so under pressure. Both find the watch's file.

## Findings

- **MEDIUM 1, setup_project.py, the steps: run twice before the commit, the setup prints no `git add` and no commit, and its steps then make worktrees with no guard, unsaid.** `written` holds
  what this run wrote, and a second run writes nothing. The new warning asks for that second run: a person takes the line out of .gitignore and runs the setup again, to see whether
  it is content. It is, and the steps it then prints, run as printed, give a builder's worktree without the hook. This is 4b-M3 by another way. Main does the same, since 24bee91f
  (2026-11-27), and `test_setup_prints_gits_steps_...` holds it so, on a repository where nothing was committed; the new test of the warning commits by hand at that very place. If never
  fixed: a role works with no guard, and nothing has said so. The mend, run on a copy: the files of `made` that git does not hold yet, or not as they are
  (`git ls-files -m -o --exclude-standard`), join the add. All three ways through then end with the hook in the worktree. Two tests need a line each: the old one a commit before
  its second run, the new one its own commit taken out.
- **MEDIUM 2, setup_project.py, `ignored`: a file that a `!` line lets in is told as ignored.** `git check-ignore -v` prints those too (its manual says so). With `.claude/*` and
  `!.claude/**`, git ignores none of the files, and the setup says NO GUARD IN A ROLE'S WORKTREE, 13 files, and names the `!` line as the one to take out: obeyed, it shuts the guard
  out. The first project's own .gitignore has the shape; on a toy with it the setup says 9 where git ignores 8, and names `!.claude/settings.json` beside the true line. The same
  function decides the bytecode's line: in a project that lists what it lets in, none is written, and `git add -A` takes the bytecode, 4d-M3 again. The mend, run on a copy: a
  pattern that begins with `!` is no answer. Right then on nine shapes of .gitignore and two global files. (`-z` is no way: git takes it with --stdin alone.)
- LOW 1, land.py, `_gate_beside_main`, older than this piece (42021d89, 2026-12-14): side by side, a stop after the branch's suite has ended and before main's has leaves main's running. The
  join in the `finally` is outside the `except` that ends the other suite. Run with a real SIGTERM, on the head and on main: 3 s later land.py and main's suite still ran, and after
  the SIGKILL that follows a stop the suite still ran, with nobody waiting for it. The plan says "a stop kills what runs". If never fixed: a stopped landing can leave a whole suite
  running beside the next heavy run. The mend, run with the same signal: the join inside the `try` too; exit 143 at once, nothing left alive.
- LOW 2, two promises that no test holds. "Where git cannot answer, it fails, so nothing passes": with `check=False` in the starter check all three tests stay green (v1). The bytecode's
  line asked without the user's own ignore file: with the option taken out, green (v2). The code does both today. If never fixed: a later change can lose either unseen. A line for each,
  run on the copy, is red with its break.
- NIT 1, the starter check: one form of the table below passes as a document, under a setting of git's own that few have. The form and its mend, one option, are in the verdict's message; 31 of 31
  with it.
- NOTE 1, the plan's case for #245: code after the verdict, above, belongs in it, since a project that kept the old starter has that gap too.

## The REQUEST's questions

1. The watch's state on the Boards of `projects`: as above. With a PATH that lacks /usr/sbin the level is "not read", said, and the suites run side by side.
2. `except Exception`: nothing is lost. The one SystemExit that land.py raises is its signal handler's, which Python runs in the main thread alone; the thread's own faults are Exceptions.
3. A real SIGTERM, to land.py alone and to its group, during main's suite in the sequence, and during the branch's: exit 143 at once, no suite left alive, main free and unmoved,
   nothing told as main's fault, and the next landing goes through. Side by side: LOW 1.
4. The warning's words are enough for the last screen: it stands right over the steps. What it says is MEDIUM 2.
5. The README's option, its step run: a landing goes through both hooks, a builder's script may not make a `v` tag, the operator's may, and the operator's push goes out.
6. The starter check: the table below.
7. Three real projects, on clones, the setup without --write: no false warning today, since what they hold is tracked.

## The starter lane check, form by form

The source is not the plan: the statuses of `git help diff` (--diff-filter), the settings of `git help config` that change what `git diff` prints, the kinds of file git holds, and land.py's two
ways of asking, staged and a range. 31 forms, each asked both ways: 30 right, 1 let through (NIT 1). Besides them, git failing in two ways: refused. Code in one commit and taken back
in the next, in one range: passes, and brings nothing to main.

## The runs

- The suite, outside a fence, one process under the shared lock: 965 collected, 965 passed, none skipped, 792 s. #3152's eight are gone.
- The builder's rows: 13 of 13, 11 of 11 and 8 of 8 RED, each failure read. Mine: nine, seven RED, v1 and v2 GREEN (LOW 2).
- The page, my probe of the first landing again, in Chromium, Firefox and WebKit: "Keep it" ends the words; the rest as it was.
- The mends together on one copy: tests/test_setup_project.py 14 passed, with the two tests changed and the new lines; four breaks of them RED. Not the whole suite on that copy.

The plans' parts (R64): every file of the two lists is in the diff. None owed but what the findings name. Net code, mishmeret/: 80 lines added, 8 taken out, the skill's words among them.
The helpers searched for (R5): `config.other_project` and `board.CPU_STALE` are used; board.py's `cpu_notice` reads the same file for a session's words, and would mark the session as told, so
it is rightly not used.

## Not run

Linux; a real session on the README; setup --write on a real project's clone; a real landing of the first project's under #246.
