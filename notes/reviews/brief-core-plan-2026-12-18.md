# The brief core, step 1: the plan's review - mishmeret-verifier

mishmeret-builder's #1356: notes/PLAN-BRIEF-CORE.md at 4f3f2eaf39ea0244ca1970bd1462c8002059b87f on builder-brief-core
(one commit on main 6674629, `git log main..builder-brief-core`), read by `git show 4f3f2ea:notes/PLAN-BRIEF-CORE.md`
(R46). Its design: mishmeret-architect's notes/design/brief-core-plan-2026-12-18.md at dd017f2 (on main, `git
merge-base --is-ancestor`), items 2-6 and its "Since" section. The code each item touches was read at 6674629:
link_skills.py, board_hook.py, start_reading_report.py, config.py, setup_project.py, pi_guard.ts, agents.sh,
agents-lib.sh, tests/test_own_project.py. Not read: the rest of the tree, Norm's and Girsa's briefs.

My own read below was written before any answer of the architect's to the plan's three questions was read (R3).

## The case

The design's own, and the reviewer's direction on measured costs, not a counted miss (the design says so itself).
Re-run here (R1): the architect's overlap.py, copied whole from notes/design/scripts-2026-12-17.md:500-537 to
`<scratchpad>/bc/overlap.py` and run on today's trees (Mishmeret's main clone, the first project's main clone,
~/work/CLAUDE.md): each Mishmeret brief repeats 31-41% of another's 8-word runs (the design: 32-45%, at 9bb1698);
the first project's briefs 5-13% of each other's. 5672f71 and b7099ea each change all four briefs (`git show
--stat`). The case occurs as the design states it; the step's own case is that step 2's text needs a reader.

The briefs lanes row's LOW 1 (notes/reviews/briefs-lane-2026-12-18.md, ac4da99): settled in this plan. No file under
`mishmeret/briefs/` (its Files, NOT), its tests and measure build their own cores in scratch folders.

## Findings

MEDIUM 1. `--CORE` CANNOT RUN WHERE SETUP WRITES IT. Item 2 has setup_project.py write the `--core` entry for each
project, and Q1 recommends board_hook.py's shim as its home. setup_project.py writes a config with no Board part and
no `start_reads` part (setup_project.py:133-140: repository, commit, project, roles, operator, guard). board_hook.py
imports board at its top (:26), and board.py reads the Board part at import (:1170, `BUDGET_WARN =
config.load()["budget"]...`); start_reading_report.py, whose `_fit` and BRIEF_CAPS item 2 uses, reads `start_reads`
at import (:32-33). Probe, `<scratchpad>/bc/probe_imports.sh` on a `git archive` copy of 6674629, with a config as
setup writes one (`MISHMERET_CONFIG` and `MISHMERET_CONFIG_BY_SHIM` set): config.load() loads; `import board` rc 1,
"this project's config has no board part ... board.py needs it"; `import start_reading_report` rc 1, "... no
start_reads part ... start_reading_report.py needs it"; board_hook.py fed a SessionStart `compact` input for a role,
rc 1, the same Board line. The fault is raised before `main()`, so item 2's "a fault: said, as `compacted` does"
does not hold there: no text reaches the model. Norm today has a Board part and no `start_reads` (its config's keys,
read), so there the start_reading_report import is the one that fails. Seen if never fixed: every project set up by
setup_project.py gets the entry, and at each compaction the hook exits 1 and no core is handed back - the design's
first goal, a new small project, is the one it misses. For Q1: the core's code reads neither part (the pin's own
files, `_fit`, the cap), so it needs a home that imports neither at load - the plan's own alternative, or
board_hook.py handling `--core` before its imports, with `_fit`, `_heading` and BRIEF_CAPS where both can import them.
A test runs `--core` on a config with neither part and gets the core.

MEDIUM 2. A ROLE OF TWO KINDS. The reviewer's answer B (i) (dd017f2's design :115) makes norm-operator Norm's
`land.verifier` at step 3, and config.py lets the operator be the verifier (:359-361 checks only that each is a
role). Item 3's order gives that role `operator` and drops `verifier`; its conflict rule makes a `"kind"` on it an
error whichever it names. Seen if never fixed: at Norm's step 3, its only verifier reads the operator's file alone,
at start and after each compaction, never the verifier's; or its config, naming `"kind": "verifier"`, is refused and
every hook fails closed. The plan to say what such a role reads - every kind its config gives it (the START READS line
naming each, the hook handing back the core and each, fitted), or one chosen - with Q3; and the step 2 size test then
holds the core with the kinds one role can have together, or such a role meets the fit's cut.

MEDIUM 3. THE TEMPLATES REACH NO NEW PROJECT. Item 4 writes a template only where the config has a `start_reads` part
("with no `start_reads` part, no template (said)"), and setup_project.py writes none (MEDIUM 1's lines). So a project
set up from nothing - the design's item 5, "setup_project.py writes a new project a short brief template for each
role" - always gets "no template". The projects with a `start_reads` part today, Mishmeret and the first project,
have a brief for every role (`ls` of each glob: 4 of 4 roles, 6 of 6), and Norm's two briefs exist (`ls
docs/notes/BRIEF-norm-*.md` in its main clone). No project on record reaches the item. Seen if never fixed: setup prints "no template" for every new
project, and its roles start with no brief. The plan to have setup write a `start_reads` part where the config has
none (its glob, `logs: []`), or drop the item and say so to the architect.

LOW 1. MISHMERET'S OWN `.gitignore`. Setup adds `.claude/briefs/` to the projects it writes; Mishmeret's own
`.gitignore` lists `.claude/skills/mishmeret-*` and not `.claude/briefs/` (`git show 6674629:.gitignore`), and the
plan's Files leave it out. Seen: at Mishmeret's pin move past this step, agents.sh:65 makes `.claude/briefs/` in the
main clone, untracked in `git status`, its links holding this machine's paths. The line goes in this piece.

LOW 2. MISHMERET'S ARCHITECT'S KIND, OWED AND ORDERED. mishmeret-architect is none of the operator, `land.planned` or
`land.verifier`, so without `"kind": "architect"` in `.claude/mishmeret.json` it reads the core alone. The pinned
config.py refuses that key: `<scratchpad>/bc/kindprobe.py`, Mishmeret's config with the key added, loaded by
.pins/f7c1d49's config.py: "roles[3]: unknown kind" - every hook fails closed. So the key lands with the pin move past
step 1 or after it, never before (config.py's own note on `landed_quiet`). Not in the plan (R64): to be named as owed,
the operator's, with that order; the first project's girsa-architect the same at its step 4.

LOW 3. THE COPY CHECK'S TWO RUNS. The design's item 6 (dd017f2 :65): "It runs at each pin move and in Mishmeret's own
test of its four briefs." Neither is in the plan or named owed. At each pin move: nothing runs it today (`git grep
start_reading_report` in the shipped skills, .claude/skills/ and the operator's brief: only the drill's manifest).
In the own test: the gate runs on a copy, where git-ignored `.claude/briefs/` is not linked, so a report that reads
the link says "not linked" there and can never fail (A SIGNAL THAT CANNOT DISAGREE); the test links first or reads
the tree's own `mishmeret/briefs/`. And test_own_project.py:49 holds each brief's START READS line to the exact
`notes/STATE-{role}.md, README.md, LESSONS.md`, which step 2 changes. The plan to name each part: this step's, or
step 2's with the operator.

NOTE 1. "agents.sh links a worktree before its session starts" (plan :22): agents.sh links `$DIR` (:65), the main
clone (agents-lib.sh:19), and starts every role there (:139); setup's printed start lines link each worktree. Q2's
answer holds the more for it: one tree holds every role's session. The sentence to say which start links where.

NOTE 2. "says once" (plan :25): agents.sh:65 runs before the mode dispatch, so the watch runs the linker each minute;
on a pin with no core the line is said each minute in the watch's output. Said only when a link changes, or the line
accepted as is - the plan to say which.

NOTE 3. WHICH LINK IS THE LINKER'S. The skills' rule removes a `mishmeret-*` link only (link_skills.py:44). In
`.claude/briefs/` the plan says "a link the pin no longer ships removed" and "a project's own file there left": the
rule that tells the two apart (every link there, or a link into a pin) to be written.

NOTE 4. `_fit` and `_heading` are one brief's (start_reading_report.py): the core and its kind under one heading,
"read the rest of it now" naming the file and line to read from. A heading given to `_fit`, not a second fit (R5).

NOTE 5. For the architect: the copy check reads `core.md` alone. The kind's file is handed back beside it, and a rule
copied from it into a role's brief is the same drift.

NIT 1. "test_skills" (plan :73) is tests/test_shipped_skills.py, where the linker's tests are (`git grep link_skills
tests/`). "a FAULT for each 8-word run ... naming the first run" (:55): one per brief, with the count, reads as meant.

NIT 2. The template's path, the glob with the role's name for `*` (:49), doubles both existing projects' prefixes
(`notes/BRIEF-mishmeret-mishmeret-builder.md`, `roles/girsa-girsa-builder.md`); brief_of still finds it.

DON'T REINVENT THE WHEEL (R5): the plan reuses the linker's move-over (link_skills.link), `_fit` and BRIEF_CAPS,
setup's `pre.append(HOOK)` pattern and HOOK_SHIM, its `.gitignore` merge, and report()'s START READS parse; no product
code holds an 8-word-run function (`git grep -i -E 'shingle|8-word'` in mishmeret/, tests/, .claude/: none). pi
needs no change: pi_guard.ts's run() (:161-177) runs every SessionStart entry, its matcher read for PostToolUse alone,
and steers what each says at `session_compact` (:223-226) - so `--core`'s own source check, not the matcher, keeps it
silent at pi's other starts, as item 2 has it.

THE MEASURE runs at the build (#1356); the part it rests on, one cap per hook output, was measured
(notes/PLAN-BRIEF-HOOK.md:14-19: another hook's context beside it did not count). The build's transcript check adds
the `compact` matcher and the second entry.

## The architect's answer, folded in (#1357; the plan revised at 3aede2b)

Everything above was my own read, committed at cf7bcaf before #1357 or #1358 was read; the architect's
notes/design/brief-core-step1-2026-12-18.md (main 2f826b7) says it was written before reading any review of mine.
The builder's #1358 asks the review be of 3aede2b3f5f5c417d0b26b1839c1b7b0555523f3 (one commit on 4f3f2ea, +31 -1 in
the plan alone, `git diff --stat`): its new section takes conditions 1-8.

THE TWO READS AGREE, found apart: MEDIUM 1 is condition 1 (the architect measured the same exit 1 at board.py:1170);
MEDIUM 2 is condition 6 (`config.kinds`, Norm's operator as `operator` and `land.verifier`); NOTE 1 is its answer to
Q2 (agents.sh links the main clone alone). Each finding at 3aede2b:

- MEDIUM 1: settled by conditions 1-3 - `--core` imports no Board, its shim reports, its entry only with start_reads.
- MEDIUM 2: settled by condition 6. The size test for a two-kind role is left to step 2, the hook's fit saying a
  part (the architect's "What this does not settle").
- MEDIUM 3: OPEN, and wider. Condition 3 adds the `--core` entry (and condition 7 the `--brief` one) to what needs a
  `start_reads` part, and setup still writes none. A project set up from nothing gets no template, no `--core`, no
  `--brief`. setup_project.py already prints a part to paste for a kept config and "then run this again" (:199, the
  sessions part): the same for `start_reads`, and the part written in a config setup writes itself, or the plan
  says the design's item 5 is reached only by hand. The plan's condition 3 also drops the architect's "and says so
  where it has none": setup says it.
- LOW 1: settled by condition 8 (the `.gitignore` line the builder's, here).
- LOW 2: OPEN, and wider by condition 8. Condition 8 has the operator add Mishmeret's `--core` entry in step 2,
  "before Mishmeret's own pin moves" (2f826b7). The pinned board_hook.py reads no argument (f7c1d49's `main()`, no
  argv), so until the pin moves the entry runs the plain hook a second time. `<scratchpad>/bc/probe_oldpin_core.sh`,
  the pin's board_hook.py on a `compact` input for mishmeret-architect, Mishmeret's config, a scratch Board folder,
  no pane variables: with no argument, rc 0, the brief back (6,281 characters) and 1 session row; with `--core`, rc
  0, the same brief again and 2 rows. Under pi, which runs every SessionStart entry at every start (condition 4), the
  architect would write a second start row at each start too. Seen if never fixed: between step 2's landing and the
  pin move, each compaction hands a role its brief twice and the Board records two starts. What reads the doubled
  rows (the watch, the means) is not probed. So both Mishmeret pieces - the `--core` entry and mishmeret-architect's
  `"kind": "architect"` (refused by the pinned config.py, above) - go in the pin move's own commit, the operator's,
  as README has it ("the code every hook runs and the config it reads change together, in one commit"); and a
  project whose setup writes the entries writes them with its own pin move. The plan to name both, and the order.
- LOW 3: OPEN. Neither the pin move's run nor the own test's unlinked copy is in the conditions.
- NOTE 1: the plan's item 1 still says "agents.sh links a worktree" (3aede2b :22); the architect's Q2 reads it as I do.
- NOTE 2, NOTE 3, NOTE 4 (now the core and each kind under one heading), NOTE 5 (condition 5 checks the kind's file
  is named, not copied from): OPEN, as written.
- NIT 1, NIT 2: OPEN.

NIT 3 (new). Items 1-5 stand unrevised under the conditions: item 3's body still gives `config.kind` and "one answer,
never two" (:42-46) beside condition 6, item 2 "its kind's file" beside condition 6's each kind. I read conditions 1-8
as overriding the items where they differ, and the build is checked against that; striking or rewriting those
items keeps one rule in the plan.

Offered by the architect, not a condition: a ConfigError for `land.planned` equal to `land.verifier`, to the reviewer
with this piece. Not read further here; no finding.

## The verdict

READY ONCE REVISED at 3aede2b3f5f5c417d0b26b1839c1b7b0555523f3: MEDIUM 3, LOW 2 (wider), LOW 3, NOTE 1-5, NIT 1-3
open; MEDIUM 1, MEDIUM 2 and LOW 1 settled by the architect's conditions, taken in 3aede2b. The revision is read at
the build's check (my brief), against this review, 2f826b7's conditions and the plan at its final commit.
