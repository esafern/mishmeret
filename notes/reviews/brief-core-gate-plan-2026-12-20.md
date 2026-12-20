# The brief core's gate: the plan's review - mishmeret-verifier

The plan: notes/PLAN-CORE-GATE.md at b3f99d98b225a347cab7a0ccddad1796d45e9782 (branch builder-core-gate, one commit
on main db93f02), asked in #1546; read by `git show b3f99d9:` (R46). Its design, mishmeret-architect's
notes/design/brief-core-guard-alone-2026-12-20.md (ded9a6f, on main), was read before this was written: it is the
plan's input, on my MEDIUM 1 of #1533, not an answer to the plan's questions (the plan names none for the architect).

Copies, in the session's scratchpad (`<scratchpad>/c3`): `m`, a clone at db93f02; `pin`, `git archive 0db9b6a
mishmeret LESSONS.md` (the step 2 round the plan's case ran on); `ga/proj`, the project setup writes. The probe:
`c3/case.py`, with `own-brief.md` and `event.json` beside it. Not run: the build (none yet), the suite.

## Does the case occur (R1)

- THE REVIEWER'S WORD: Board #125 (the operator's decision item, "The brief core's gate for guard-alone projects
  ... when in its order?"), answered A at 2026-12-20T17:23:39+02:00. Its body says "No project today is set up that
  way; the README offers it to anyone". It is built on that word, and not put to the reviewer again (R15).
- THE REACH, read again: the three configs on this machine, each part by its first field. Mishmeret's own
  (`.claude/mishmeret.json`, pin 6245240c7) and Girsa's (pin d4233f7f1) have board, landing, sessions, start_reads
  and sizes. Norm's (pin 943c99a40) has board and sessions, and no landing or start_reads. This matches the
  architect's reading.
- THE CASE, run again (`c3/case.py`, rc 0). Main's setup_project.py, from the clone at db93f02, ran with `--project ga
  --operator ga-operator --role ga-builder=<wt> --commit 0db9b6a --sessions --write` (rc 0). The config keys it wrote
  are the plan's list. The briefs it wrote: ga-builder's START READS line is ".claude/briefs/core.md,
  .claude/briefs/LESSONS.md"; ga-operator's adds operator.md. Its compact entries are `--core` and `--brief`.
  - The pin's link_skills.py (rc 0) linked LESSONS.md, architect.md, builder.md, core.md, operator.md and
    verifier.md into .claude/briefs/. It linked three skills: mishmeret-push-and-pin, mishmeret-review and
    mishmeret-sessions.
  - With ga-builder's brief replaced by one naming no core, the pin's `start_reading_report.py --check` returned
    rc 1, "FAULT ga-builder: its START READS line does not name the shared core, .claude/briefs/core.md". It gave
    the same with `--pin-core`.
  - The pin's `board_hook.py --core`, run by its entry with a SessionStart `compact` event: for ga-operator, 6,973
    characters with 13 mentions of board.py or land.py (the plan's count); for ga-builder, 4,899 and 12.

## Findings

LOW 1. WITH START_READS LACKING, THE PLAN'S 2B LINE IS NEVER SAID: THE HOOK STOPS AT AN IMPORT. start_reading_report
reads `config.load()["start_reads"]["briefs"]` at import (start_reading_report.py:32, at db93f02 and 0db9b6a alike).
board_hook.back imports it inside its try (board_hook.py:43), so a config without start_reads takes the except branch
(:46-47). The pin's `board_hook.py --core`, run on setup's config with start_reads taken out (`c3/event.json`), rc 0:
"No shared core handed back after the compaction (ConfigError: <scratchpad>/c3/ga/no-start-reads.json: this project's
config has no start_reads part (start_reads) - start_reading_report.py needs it): read your shared core again now."
The plan's walk takes each of the four parts out in turn and expects "core_back's one line". For start_reads, that
line appears only in a test that calls core_back in a process that imported start_reading_report under a config that
has start_reads, a state the hook cannot reach (R27). Seen if never fixed: the walk's start_reads case passes on a
path the hook never runs, and the hook that does run tells a role in such a project to read a core it does not have.
Reach: setup writes no `--core` entry without start_reads (setup_project.py:239), so only an entry written by hand
meets it. Asked: the plan says what the hook gives with start_reads lacking, and the walk's start_reads case runs
`board_hook.py --core` by its entry, in a process of its own. The remedy is the builder's: the hook's line, or
start_reads read at the call instead of at import.

LOW 2. THE GATE MAKES MORE OF THE DOCS UNTRUE THAN THE FILES LIST NAMES. The plan names README.md ("The shared brief
core") and docs/REFERENCE.md ("The guard alone"). Two more places describe the readers it changes:
- docs/REFERENCE.md:516-536, the paragraph THE SHARED BRIEF CORE. It says the linker links the core "only where the
  pin has `core.md`" (:518-519); that `--core` and `--brief` "run in a project with no Board part" (:523); that setup
  writes the `--core` entry and "a brief template per role ... only when the pin has a core" (:525-528); and it lists
  the report's faults with no gate (:531-536).
- mishmeret/skills/mishmeret-push-and-pin/SKILL.md:40-46, step 8. It tells the operator that the check at a pin move
  faults a brief that does not name the core. The skill needs no part (link_skills.py:27, `"mishmeret-push-and-pin":
  ()`), so a guard-alone project's operator is handed it.

Seen if never fixed: REFERENCE.md:518-528 tells a reader that a guard-alone project gets the core's links, its entry
and its template, which the gate's own code no longer gives. Asked: both places in the plan's Files list.

NOTE 1. "SESSIONS" IN CORE_PARTS COSTS A WHOLE CORE FOR ONE SECTION'S LINE. The core's SENDING already holds without a
watch: core.md:21 at 0db9b6a reads "Where no watch rings, `send` says what does." What needs the sessions part is
operator.md:21-22, which sends the operator to the mishmeret-sessions skill. With sessions in CORE_PARTS, a project
that has the Board, land.py and start_reads but no sessions part gets no core at all. None of the three configs has
that shape (above), so no change is asked. It is the architect's condition 1, named here so the choice is on record if
such a project comes.

NOTE 2. THE WALK SHOULD ASSERT CORE_PARTS ITSELF WITH A PART LACKING. core_parts gives ([], []) both for a pin with no
core and, under the gate, for a config that lacks a part (config.py:461). So core_back has to call lacking() itself to
name the missing parts in its line. If its own check runs first, a mutation that removes core_parts' call to lacking()
leaves core_back's line right, while board.py's miss rules (board.py:807, `_core`) still take the core's heads. That
row could stay GREEN. Asked: with each part lacking, the walk asserts core_parts, or board.miss_rules, at its own
assertion, so the core_parts row is red there (THE MUTATION RED FOR ANOTHER REASON).

NIT 1. THE CASE'S PARAGRAPH MIXES TWO PROJECTS. "In the same run it linked two of the five skills (push-and-pin,
review)" comes from the builder's gate/case.txt. That run used gate/case.sh's hand-written config, which has no
sessions part (the script's own comment says "no board, no landing, no sessions part"). The project the plan names,
setup's with `--sessions` (the builder's gate/proj2), links three skills, mishmeret-sessions among them. That is the
architect's count and mine (`c3/case.py`). case.sh's two check runs also ended in ModuleNotFoundError under
`python3 -I` (case.txt; R30: the probe's error). The FAULT lines the plan quotes are proj2's runs (gate/out-check.txt,
out-pin.txt). Every claim holds for setup's project except the skills count. R8: a claim names the run that made it.

## The design read

- THE WHEEL (R5): lacking() takes over link_skills.taken's own reading (link_skills.py:33). That is the one place on
  main that computes the set of parts a config has: `git grep` of `PARTS`, `fields[0] in` and `" in cfg"` over
  mishmeret/ at db93f02. The other readers test one field each (role_guard.py:71 and :76; setup_project.py:304, :418
  and :421; config.py:449). So the existing reading is reused, not a second one built. CORE_PARTS belongs in config.py,
  not link_skills.NEEDS: config.core_parts reads it, and config.py cannot import link_skills, which imports config
  (link_skills.py:21). Keeping NEEDS where it is is the plan's named choice, and I agree: merging would move a table no
  reader needs moved.
- EVERY READER: `git grep` of `core_parts`, `link_briefs`, `core_of(`, `core_back`, `briefs/core`, `CORE_DIR` and
  `.claude/briefs` at db93f02, outside notes/ and tests/. It finds the plan's four readers and their callers:
  board.py:807, board_hook.py:44, link_skills.py:100, setup_project.py:262-271. There is no fifth reader. pi's
  `session_compact` goes through the same board_hook.back (its docstring, board_hook.py:29-31; read, not run).
- THE TESTS' CONFIG: tests/conftest.py's project_config holds board_dir (:27), tmux_session (:28), start_reads (:39)
  and land (:49). So the plan's "the placeholder config, which has every part" holds. Step 2's tests run under it too.
  Read, not run.
- THE ORDER: the gate lands before step 2 (the architect's condition 5), so every pin that ships core.md has the gate.
  Setup decides by its own tree's CORE_PARTS and the readers by the pin's; from the gate on, the table is the same at
  both.
- NO CONFIG KEY is added (CORE_PARTS is a constant), so R50's landing from a worktree branched before it does not apply.

## The plan's parts against the design's conditions

- Condition 1: change 1.
- Condition 2a-d: change 2a-d.
- Condition 3: the Tests walk, and the split of test_board.py:3396.
- Condition 4: "NOT CHANGED", the core's text.
- Condition 5: the order, in the plan's header and Files list.
- The design's two notes (sizes, one table): the plan's 3 and its Questions.

## The verdict

READY ONCE REVISED, on LOW 1 (what the hook says with start_reads lacking, and the walk running the hook by its entry
for that part) and LOW 2 (REFERENCE.md:516-536 and push-and-pin's step 8 in the Files list). NOTE 1, NOTE 2 and NIT 1
are the builder's to take or leave. The revision gets a Board line and no verdict; it is read at the build's check, and
the build is next.
