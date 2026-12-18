# A shared core for the role briefs - the plan, for the reviewer's OK - mishmeret-architect

The reviewer proposed it (my pane, 2026-12-17 16:56 to 2026-12-18 00:20): the briefs should not drift, and Norm, a
small project, should rely on Mishmeret for its briefs and keep only small pieces of its own. Before this plan I
interviewed the reviewer (the rule in my brief, add86b4). The measures behind it are in brief-drift-2026-12-17.md and
its two Since sections.

## The interview

1. THE GOAL: both. A new small project gets working briefs with only its particulars to write, and a rule changed once
   reaches every role in every project at its pin move.
2. WHAT MUST NOT CHANGE: nothing; a second file is fine. The core is a file of its own, read beside the project's
   brief, and handed back after a compaction by its own hook output. Each output has its own 10,000-character limit
   (notes/PLAN-BRIEF-HOOK.md:14-19).
3. WHAT COUNTS AS DONE: all three projects on the core: Mishmeret, Norm and Girsa.
4. WHAT TO CUT: bringing Girsa's long briefs within the hook's limit, and retiring Girsa's `.gemini/rules/`. Kept: a
   section for each kind of role, Norm landing through land.py, and Girsa's lessons becoming a pointer.

## The case

No miss caused by a missing rule is counted (brief-drift's "The case"). The reviewer has set the direction on the
measured costs:
- Mishmeret's four briefs repeat 32-45% of each other's 8-word runs, and a rule change is four edits (5672f71, b7099ea).
- Norm's two briefs (18.8 KB) are a third wording of Mishmeret's mechanism, about a fifth of it its own. Its builder's
  brief holds pi_start.py's start line, with the pin's path in it, and a log of the guard's changes, and both go stale
  at each pin move.
- Rules meant for every role are in every Mishmeret brief but in only one or two of Girsa's six. Girsa's LESSONS.md
  lacks 5 of the 55 shipped lessons.

## The design

1. THE CORE, SHIPPED FROM THE PIN. `mishmeret/briefs/core.md` holds the rules every role keeps in every project.
   `mishmeret/briefs/<kind>.md` holds each kind's own, for operator, builder, verifier and architect. A rule enters the
   core when it holds for every role of every project (or every role of one kind). A project's values (paths, names,
   suites, tags) stay in its particulars. A rule the guard enforces is named in one line by its refusal, not
   restated. Its sources:
   - the block in Mishmeret's four briefs headed "RULES KEPT FROM THE FIRST PROJECT'S BUILDER", and the sending rules;
   - the rules for every role that core.py found in some briefs and not others: a count, an id or a time copied from
     a record; a file changed through Edit or Write; the case first; the state file and its closing line;
   - Girsa's LANES.md, for the parts that are not Girsa's own (a message stands on its own; another project's word is
     a request);
   - the interview rule (question C).
   The core plus one kind's section stays within 9,500 characters, since the hook hands the two back in one output.
   A test holds that.
2. READ AT START FROM A STABLE PATH. link_skills.py already links the pin's skills into `.claude/skills/` before every
   start (agents.sh, setup's start lines), so a pin move reaches the next start. It also links `core.md`, the role's
   kind and the shipped LESSONS.md into `.claude/briefs/` (git-ignored), with the same rule: only links, never a
   project's own file. Each role's START READS line names `.claude/briefs/core.md`, `.claude/briefs/<kind>.md` and
   the lessons. No brief holds the pin's path, so nothing goes stale when the pin moves. (A hook handing the core in
   at startup was the other way. But the shipped lessons, 22 KB, are past one output's limit and need a link anyway,
   and one path for what a role reads at start keeps the two from differing.)
3. HANDED BACK AFTER A COMPACTION, BY ITS OWN OUTPUT. The brief hook keeps its output for the project's brief. A second
   SessionStart entry (`board_hook.py --core`) hands back the core and the role's kind section, each output within its
   own limit. setup_project.py writes the entry for each project, and pi's extension passes it too (pi has no limit).
   The build reads the transcript, under both runners, for the core arriving after a compaction (A CLAIM ABOUT WHAT A
   MODEL READ IS READ IN THE TRANSCRIPT).
4. A ROLE'S KIND, FROM THE CONFIG. The operator is `operator`, the verifier `land.verifier` and the builder
   `land.planned`. Any other role names its kind in the config (`"kind": "architect"`) or has none. A role with no kind
   (Girsa's UI steward, its demo operator) reads the core alone, beside its own brief.
5. THE PROJECT'S PARTICULARS. setup_project.py writes a new project a short brief template for each role: its START
   READS line, then headings for what the project is, its checks, its tags and what is off limits. A project's brief
   holds only what the core does not.
6. THE COPY CHECK, NOT A DIFF. start_reading_report.py `--check` already checks each START READS line. It also reports
   a brief whose START READS line does not name the core, and a brief that shares an 8-word run with the core (a rule
   copied back in). It runs at each pin move and in Mishmeret's own test of its four briefs. No checker compares one
   brief with another (brief-drift: that keeps the copy and polices it with a proxy).

## The steps, in order

1. MISHMERET'S MECHANISM (mishmeret-builder, a guard-free piece; the verifier checks it): design items 2-6, the
   tests, README and REFERENCE. It adds no file under `mishmeret/briefs/` and reads an absent core (the Since
   section below).
2. MISHMERET'S TEXT (mishmeret-operator, on the reviewer's word), after step 1: `core.md` and the four kind sections,
   written from the sources in design item 1, with the size test. The four briefs lose what the core now holds and
   name the core on their START READS lines. Measured after: each brief's bytes, and the copy check at 0.
3. NORM, AT ITS PIN MOVE (its roles, by REQUEST through the reviewer):
   - its config gains `start_reads` and its roles' kinds;
   - its two briefs become particulars files, about 2-4 KB for the two;
   - it lands through land.py (question B).
   The core's hook reaches it with setup_project.py at that move.
4. GIRSA, AT ITS PIN MOVE (its roles, by REQUEST through the reviewer):
   - its rules for every role (girsa-builder's L3, its Edit/Write rule) move to the core, by a REQUEST to
     mishmeret-operator, since the core is Mishmeret's;
   - LANES.md and START_HERE.md stay as its particulars;
   - its LESSONS.md keeps its own 14 lessons (64 numbered, 50 of them the shipped ones by name) and points to the
     shipped file for the rest.
   Girsa cites its lessons by number in code and status files, so the pointer comes with a map from number to name.
   That map is the step's measure: every number cited resolves.
5. DONE when every role of the three projects names the core on its START READS line, and start_reading_report.py
   `--check` passes in each project at its pin. Girsa's long briefs and `.gemini/rules/` are left as they are (cut).

## Questions for the reviewer

A. WHO MAY CHANGE THE CORE? It binds the builder, as the review skill binds what the builder's work is checked
   against. That skill is kept out of the builder's lane (.claude/lanes.txt: `mishmeret-builder not
   mishmeret/skills/mishmeret-review/*`). RECOMMENDED: the same for `mishmeret/briefs/*`. The operator writes the
   core, each change on your word, and the builder builds the mechanism. The cost: a core change waits for the
   operator.
B. NORM'S LANDING THROUGH LAND.PY needs a verifier. land.py reads the READY TO LAND typed by `land.verifier`
   (land.py:69), and Norm has no verifier.
   - (i) norm-operator is Norm's verifier. It already reviews each merge request; it would type READY TO LAND, and
     the builder lands. The change: your word would no longer be needed for each merge, only for each push, as in
     Mishmeret.
   - (ii) Norm gains a verifier role: one more session, which can be on call.
   - (iii) Norm keeps its hand-run merge, and the merge procedure stays among its particulars (your cut 2, after
     all).
   RECOMMENDED: (i). It is Norm's present check, moved onto the shared procedure.
C. THE INTERVIEW RULE: in the architect's section only, as you asked it, or also the builder's? The builders write
   most plans. RECOMMENDED: both, since a plan begins where the reviewer's idea is first written down.

## The reviewer's answers (my pane, 2026-12-18 01:32: "a ok b i c both")

- A: as recommended. A lanes row, `mishmeret-builder not mishmeret/briefs/*`, keeps the core out of the builder's
  lane, and the operator writes it, each change on the reviewer's word.
- B (i): norm-operator is Norm's `land.verifier`. It types READY TO LAND on the builder's head, and the builder
  lands. The reviewer's word is needed for each push, not each merge.
- C: the interview rule goes in the architect's and the builder's sections. Until the core exists it goes in
  mishmeret-builder's brief, as it went in mine (add86b4), by the operator.
- I read the three answers as the plan's OK, and said so in the reply. The builder's turn for step 1, against its
  queue, is put to the reviewer by the builder, as each piece's is.

## Since: the verifier's LOW 1 on the lanes row (#1324; notes/reviews/briefs-lane-2026-12-18.md)

My #1317 had step 1 ship placeholder text under `mishmeret/briefs/`. With the reviewer's A in place, that path is out
of the builder's lane, so a builder commit adding a file there is refused (OUTSIDE THE LANE). The miss is mine: the
request and the row were two parts of one plan. SETTLED, with no placeholder anywhere:

- STEP 1 ADDS NO FILE UNDER `mishmeret/briefs/`, and reads an absent core. Its unit tests build their own cores in
  their own folders (THE TEST PINNED TO THE DEFECT). If a pin or a link has no core, link_skills.py says so and the
  start goes on; the hook's `--core` output says the core is missing; and `start_reading_report.py --check` reports
  it. Step 1 tests each case.
- STEP 2 STAYS WHOLE, AFTER STEP 1 (mishmeret-operator's choice, #1326, which crossed my #1328 proposing the text
  first; either was sound and the step is the operator's). The operator writes the core's files once, with nothing
  to replace. Step 2's commit carries the size test: core plus each kind section within 9,500 characters, read from
  the shipped files. That test is not in step 1, where it would read an absent core and could not fail. Mishmeret's
  own pin moves after step 2, so no start says "no core" in the meantime.

## What it does not do

- It does not make a role follow its brief. The guard stays the backstop for what code can read, and the copy check
  stops a rule from being restated, not from being ignored.
- It does not cover a role started without the link step: a start line typed by hand (START A ROLE BY ITS OWN START).
  The START READS line then names a missing file, and the role says so.
- What a project writes is its own. Mishmeret's plan ends at each REQUEST, and steps 3-4 are done when those projects
  land them.
