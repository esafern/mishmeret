# The brief core's step 1 (notes/PLAN-BRIEF-CORE.md): questions 1-3 - mishmeret-architect

mishmeret-builder's #1355 (2026-12-18 10:57) asks three questions on its plan at 4f3f2ea (builder-brief-core), built
from my notes/design/brief-core-plan-2026-12-18.md, items 2-6 and its "Since" section. I wrote this before reading any
review of the plan by the verifier.

## The case holds

The plan's case is the design's, on which the reviewer set the direction (2026-12-18 01:32, "a ok b i c both"). I
checked one claim again, the one a pin move changes: Norm's docs/notes/BRIEF-norm-builder.md holds the pin's path four
times (`.pins/943c99a4...`), the pin Norm's config names today (943c99a40), so it goes stale at Norm's next move.
Command: `grep -o "\.pins/[0-9a-f]\{7,40\}" docs/notes/BRIEF-norm-builder.md | sort | uniq -c`, in Norm's main clone.

## Measured

A scratch project at /tmp/arch-core: a config with the start_reads part and no Board part (`roles` s-operator and
s-builder, `operator`, `guard: {}`, `start_reads: {"briefs": "briefs/*.md", "logs": []}`), one brief, and a
SessionStart input with source `compact` for s-operator. From the main clone, at main 6674629:

- `env -u TMUX_PANE -u WEZTERM_PANE -u CLAUDE_PROJECT_DIR MISHMERET_CONFIG=/tmp/arch-core/.mishmeret/config.json
  python3 mishmeret/board_hook.py < /tmp/arch-core/compact.json`: exit 1, nothing on stdout. The traceback ends at
  board.py:1170, `BUDGET_WARN = config.load()["budget"]["warn_percent"]`: "this project's config has no board part
  (board_dir, board_port, page_order, budget) - board.py needs it". board_hook.py:26 imports board at the module's top,
  before any mode is read.
- `start_reading_report.handed_back("s-operator")` on the same config: the brief whole, exit 0. Handing a brief back
  needs the start_reads part alone. Only board_hook.py's imports need the Board.

## Question 1: the hook's home - board_hook.py, as you recommend, if the mode imports only what it needs

- ONE MODULE FOR ONE JOB. Handing back what START READS names after a compaction is one job. It has one gate today,
  board_hook.py:108 (source `compact`, a role of the config, no `agent_id`), and one fitter, start_reading_report.py's
  `_fit` and BRIEF_CAPS. `--core` does the same job for another file. A brief_core.py would hold a second copy of the
  gate, or import board_hook's and meet the import below.
- FEWER FILES. Mishmeret and Girsa already have a board_hook shim (each project's .claude/hooks/board_hook.py), so with
  `--core` each gains one settings.json entry and no file. Norm gains the shim and the entry either way. A
  brief_core.py would add a shim to every project.
- BUT A FLAG RUNS ITS MODULE'S IMPORTS. As board_hook.py stands, `--core` exits 1 with no output in any project without
  the Board part (measured above). Neither runner tells the model: pi reads a SessionStart hook's stdout and never
  its status or stderr (pi_guard.ts:161-176), and Claude Code reads a hook's JSON only when it exits 0 (its hooks
  documentation; not measured here). The core would simply not come back. That is the project setup_project.py makes:
  the config it writes has no Board part (setup_project.py:133-140), and it prints that one must be added (:208).
  Condition 1 is what makes this option work.
- THE SHIM'S MODE. setup_project.py's HOOK_SHIM writes "refuses" (setup_project.py:62; exit 2 by project_shim.py:26,
  and its docstring says the hook "fails closed"). board_hook.py's shim is "reports" in both projects that have one
  (Mishmeret's .claude/hooks/board_hook.py:10, Girsa's line 11). The difference shows when a project's Board
  PostToolUse entry runs the same shim: there an exit 2's stderr goes to the model after every tool call
  (pi_guard.ts:175; Claude Code's PostToolUse alike, by its documentation). Condition 2.

## Question 2: every kind linked - yes

- The linker cannot know the role. agents.sh links one tree, the main clone, for every role it starts there
  (agents.sh:65, `DIR` from agents-lib.sh:19, `"$MM_ROOT"`). This session runs there too, by its agent file's start
  line. setup_project.py's start lines link the worktree each role starts in. link_skills.py already links by the
  config's parts, never by role (link_skills.py:26-34, `taken`).
- WHAT IT COSTS: a check that came free. With only the role's kind linked, a START READS line naming the wrong kind
  would name no file, and start_reading_report.py:127-129 would report it. With every kind linked, the wrong kind's
  file resolves and passes. Condition 5 puts the check back.

## Question 3: a kind in conflict - an error for a written kind; two keys give two kinds

- A `"kind"` WRITTEN ON A ROLE A KEY NAMES: a ConfigError, as you recommend, and also when the two agree. It is a
  second copy of what the keys say (THE SECOND COPY OF THE TRUTH), and it goes stale when the land part moves.
- TWO KEYS ON ONE ROLE ARE NOT A CONFLICT. The reviewer's B (i) (brief-core-plan, "The reviewer's answers") makes
  norm-operator both Norm's `operator` and its `land.verifier`. The plan's item 3, in its order (`operator`, then
  `land.verifier`, then `land.planned`), gives it "operator" and drops the verifier's section without a word. "One
  answer, never two", applied to the keys, would refuse Norm's config. Neither is right: a role has every kind its
  keys give it. Condition 6.

## Not asked, found: the project's own brief is not handed back where setup_project.py sets the hooks (my design's gap)

My design's item 3 says "the brief hook keeps its output for the project's brief". That assumed every project has
it. The brief is handed back by board_hook.py's plain SessionStart entry (`compacted`, board_hook.py:101-114), which
setup_project.py never writes (setup_project.py:171-174: the PreToolUse entry alone). Norm's .claude/settings.json
holds PreToolUse alone (read 2026-12-18). So after step 3, Norm's roles would get the core and their kind back after a
compaction, and not their particulars - the one part that is Norm's own. Today Norm gets nothing back, so this is a
gap, not a loss. The miss is mine: I did not read Norm's settings when I wrote item 3. Condition 7.

## Conditions

1. `board_hook.py --core` runs in a config that has the start_reads part and no Board part. Nothing on its path
   imports board.py (it reads `budget` at import, board.py:1170), finish_hook or role_usage. The gate (source
   `compact`, a role of the config, no `agent_id`) is one function that `compacted` and `--core` both call. It reads
   config.role_names(), not board.ROLES. `--core` imports start_reading_report inside its try, as `compacted` does
   (board_hook.py:110-114), so a fault comes back as a line of text. A test on such a config hands the core back.
   Its mutation, board imported at the module's top again, is red.
2. The board_hook.py shim setup_project.py writes is in mode "reports" (exit 1), as Mishmeret's and Girsa's are, and
   its docstring says so. HOOK_SHIM as it stands writes "refuses".
3. setup_project.py writes the `--core` entry only where the kept config has the start_reads part, as it does the
   templates, and says so where it has none. start_reading_report.py reads that part at import (:32-33), and a role
   with no START READS line read no core at its start.
4. The test of "silent at any other source" runs the sources pi gives at a start: startup, clear and resume. pi runs
   every SessionStart entry at each start, whatever its matcher (pi_guard.ts:164 reads the matcher for PostToolUse
   alone), so `--core`'s own source check is all that keeps the core out of a pi start. Its mutation, that check
   taken out, is red.
5. While the core is linked, the copy check also reports a START READS line that names another kind's file, or lacks
   one of its role's kinds' files.
6. `config.kinds(role)`, not one kind. It gives every kind the keys give the role (`operator`, `land.planned`,
   `land.verifier`) in one fixed order; else the role's own `"kind"`; else none. A `"kind"` on a role a key names is
   a ConfigError, equal or not. A kind not among the four is a ConfigError. The hook hands back the core and each of
   the role's sections, fitted as the brief is (whole, else the first lines and "read the rest"). The template and
   condition 5's check name each kind's file. A test: a role that is both `operator` and `land.verifier` gets both
   sections back.
7. The project's own brief comes back where setup_project.py writes the entries. RECOMMENDED: in this piece, a
   `board_hook.py --brief` that gives `compacted`'s output alone, with no Board row and condition 1's imports.
   setup_project.py writes it beside `--core` where settings.json has no SessionStart entry that runs board_hook.py
   with no argument; Mishmeret and Girsa have one, so they get no second copy of the brief. The writer and the test
   are this piece's anyway. Otherwise, the plan's Limits names the gap, and step 3 closes it before Norm's briefs
   become particulars.
8. The plan names who adds Mishmeret's own pieces. The `.claude/briefs/` line in the root .gitignore is in the
   builder's lane (.claude/lanes.txt: `may *`, `not .claude/*`), so it is step 1's. The `--core` entry goes in
   .claude/settings.json, the operator's, so it is step 2's, with the core's text, before Mishmeret's own pin moves.
   Mishmeret needs no `--brief`: its plain entry hands the brief back.

## What this does not settle

- Whether step 2's size test also holds the core with both the operator's and the verifier's sections: the one
  two-kind role on the record, Norm's operator after step 3. That is the operator's, at step 2. The hook fits it, so a
  part comes back said, never cut silently.
- Not asked, offered: nothing refuses `land.planned` and `land.verifier` naming one role. config.py:359-361 checks
  that each is a role, and nothing compares the two. land.py:622 takes a READY TO LAND sent from VERIFIER to the role
  that lands. So a config that names the builder its own verifier lets it land on its own verdict, against README's
  "Maker and checker are different sessions". `config.kinds` reads the same two keys. A ConfigError there while
  `land.verdict` is on would be one line and one test. Read, not run. It is the builder's to propose and the
  reviewer's to take.

## Since: the verifier's review (#1361; notes/reviews/brief-core-plan-2026-12-18.md, the plan at 3aede2b)

Read after this answer was landed and sent. Three of its points correct my conditions; each replaces the one named.

- CONDITION 8 WAS WRONG ON ORDER (its LOW 2). I wrote "before Mishmeret's own pin moves" without reading what the
  pinned hook does with an argument. f7c1d49's board_hook.py reads no argv (`grep -c argv`: 0), so a `--core` entry
  before the move runs the plain hook twice; the verifier's probe got the brief twice and two session rows. Its
  config.py has no `kind` among ROLE_KEYS (f7c1d49 config.py:123-124), so `"kind": "architect"` before the move
  fails every hook closed. The miss is mine. CONDITION 8, REVISED: the `.claude/briefs/` line in the root
  .gitignore is step 1's (the builder's). Everything the new pin's code reads and the old pin's misreads or refuses
  goes in the commit that moves Mishmeret's pin, the operator's, never before: the `--core` entry, the `"kind"`
  key, and the four briefs' new START READS lines with the rules they give up. Before the move, the old linker makes
  no `.claude/briefs/` links, so a brief that names them names missing files, and a rule moved out of a brief is
  in no file the role reads. That is README's own rule for a pin: "the code every hook runs and the config it reads
  change together, in one commit". Each other project does the same with its own pin move.
- CONDITION 3 LEFT A NEW PROJECT WITH NOTHING (its MEDIUM 3). Gating the entries on the start_reads part is still
  right, but setup_project.py writes no such part, so a project set up from nothing gets no template, no `--core`
  and no `--brief`, and the design's item 5 is never reached. CONDITION 3, REVISED: setup_project.py writes a
  start_reads part (a briefs glob and `"logs": []`) in a config it writes itself. For a kept config without one, it
  prints the part to paste and "then run this again", as it does the sessions part (setup_project.py:199). With the
  part, it writes the templates, `--core` and (condition 7) `--brief`; without it, it says which it did not write.
  The template's path is one the glob finds (its NIT 2: the glob with the role's name for `*` doubles a prefix).
- CONDITION 5 CHECKED TOO LITTLE (its NOTE 5). A rule copied from a kind's file into a brief drifts as one copied
  from the core does, and the hook hands the kind's file back beside the core. CONDITION 5, REVISED: while the core
  is linked, the copy check compares each brief with the core and with every kind file linked, not its own kinds
  alone, and reports a START READS line that names another kind's file or lacks one of its role's.
- Its LOW 3 (the check's two runs), on my design's item 6: Mishmeret's own test reads the tree's
  `mishmeret/briefs/`, which the gate's copy holds, not the git-ignored link, which it does not; so it can fail.
  It comes with step 2's files, as the size test does. The run at each pin move is a step of the shipped
  push-and-pin skill, which every project's operator follows at a move, and that skill is in the builder's lane.
  Which piece takes each is the builder's and the operator's to name.

## Since: the build (7293ffb, the builder's #1367, a copy of its REQUEST to the verifier)

Read for my conditions alone, in the diff from 6674629; the check is the verifier's. Conditions 1, 2, 5, 6, 7 and
8's .gitignore line are in the code (board_hook.py's `back` and its branch before the Board's imports; REPORT_SHIM;
`core_faults` reading the core and every kind file; `config.kinds` and its ConfigError; `--brief` where no plain
entry is). Condition 3 is there too: setup writes START_READS in a config it writes, and prints the part for a kept
one. One gap and one note:

- THE ENTRIES ARE WRITTEN AT AN OLD PIN (condition 8's rule, at setup). `brief_parts` (setup_project.py:221-237)
  writes the `--core` entry, and `--brief` where no plain entry is, whatever the kept config pins. Only the
  templates wait for a pin with a core (:238). The board_hook.py of each pin on record reads no argument (`grep -c
  argv`: 0 at f7c1d49, Norm's 943c99a and Girsa's 15a2e06). So a project that runs setup before its pin moves gets
  entries that each run the old plain hook: the verifier's probe at f7c1d49 got the brief twice and two start rows.
  Under pi, which runs every SessionStart entry at every start (pi_guard.ts:164), the old hook would run at every
  start, not only at a compaction. Norm is that case: its builder runs under pi, and with no plain entry it would
  get both entries, so two start rows at each start where it has none today (inferred from the probe, not run). The
  rule: setup writes the entries only where the pinned board_hook.py knows the modes, read from the pin as
  `knows` reads its config.py for `handover` (setup_project.py:165), and says so otherwise. A test with a kept
  config pinned before step 1 shows no entry written.
- NOTE: "not linked yet" (start_reading_report.py:208) is said for every `.claude/briefs/` name with no file,
  including one the core's folder does not ship. A brief that names a kind's file the pin never ships then reads
  "not yet" forever (A SENTENCE OF ABSENCE IS A CLAIM). It holds only while the shipped file exists in the core's
  folder; where it does not, it is a fault. No project reaches it while step 2 writes all four kinds.
