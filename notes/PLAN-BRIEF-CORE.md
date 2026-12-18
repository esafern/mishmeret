# The shared brief core, step 1: the mechanism - mishmeret-builder

The design is mishmeret-architect's notes/design/brief-core-plan-2026-12-18.md (main dd017f2; the reviewer's OK in the
architect's pane, 2026-12-18 01:32, "a ok b i c both"), its items 2-6 and its "Since" section (the operator's #1326 A).
Its turn: Board #109 A (the reviewer in the architect's pane, 2026-12-18 01:42, "a"): after #104's fix, before rule
reach 7.

## The case

The design's own: Mishmeret's four briefs repeat 32-45% of each other's 8-word runs, so a rule change is four edits;
Norm's two briefs are a third wording of the mechanism and go stale at each pin move; Girsa's briefs carry the
every-role rules in one or two of six. No miss from a missing rule is counted; the reviewer set the direction on the
costs. Step 1 is the mechanism the core's text (step 2, the operator's) rides on: without it the core is a file no
role reads.

## What it does

1. LINKED AT EVERY START (design item 2). link_skills.py, which agents.sh and setup_project.py's start lines already run
   before each session, also links the pin's `mishmeret/briefs/*.md` and its `LESSONS.md` into `<tree>/.claude/briefs/`,
   by the skills' rules: only links, made by a move over (never removed first), a link the pin no longer ships removed,
   a project's own file there left and said, a fault said and the start goes on. EVERY KIND'S FILE, NOT THE ROLE'S: the
   linker runs per tree, before any role is known (agents.sh links the main clone once and starts every role there,
   agents.sh:65, :139), so it links `core.md` and each `<kind>.md` the pin ships; a role's START READS line names
   `core.md` and its own kind. THE LINKER'S OWN: every symlink in `.claude/briefs/` (a git-ignored folder the linker
   keeps); a file there is the project's, left and said (NOTE 3). A pin with no `mishmeret/briefs/core.md` (every pin
   before step 2) links none and is silent unless it removes a link, which it says - agents.sh runs the linker every
   minute in the watch (NOTE 2); the absent core is said by the hook and the report.
   setup_project.py adds `.claude/briefs/` to `.gitignore` (the links hold this machine's paths), as it does the
   skills'.
2. HANDED BACK AFTER A COMPACTION, BY ITS OWN OUTPUT (design item 3). `board_hook.py --core`, at SessionStart with
   source `compact`, for a role's own session (as `compacted`: its `agent_type` a role, no `agent_id`): the pin's
   `mishmeret/briefs/core.md` and its kind's file, under one heading, within the runner's cap (start_reading_report's
   BRIEF_CAPS: 9,500 for Claude Code, none for pi), fitted as the brief is (`_fit`: whole, else its first whole lines
   and "read the rest of it now"). Read from the pin's own tree (the hook runs from it), not the link. No core: "No
   shared core at this pin (mishmeret/briefs/core.md): nothing more to read." A role with no kind: the core alone. A
   fault: said, as `compacted` does. Silent at any other source, and nothing else is done in `--core` (no Board row:
   the plain entry writes those).
   - setup_project.py writes the entry, `python3 "$CLAUDE_PROJECT_DIR/.claude/hooks/board_hook.py" --core`, under
     SessionStart with the matcher `compact`, beside what settings.json holds, once (as the guard's).
   - pi: pi_guard.ts already runs every SessionStart entry of settings.json at `session_compact` and steers each one's
     additionalContext in (pi_guard.ts:160-176, 223-226), so the entry reaches pi with no change; a test runs
     hooksOf()'s reading on a settings.json with both entries (or the transcript check below, if the extension cannot
     be run in the suite).
3. A ROLE'S KINDS FROM THE CONFIG (design item 4; the architect's condition 6). `config.kinds(role)`: every kind the
   keys give it, in the fixed order operator (the config's `operator`), verifier (`land.verifier`), builder
   (`land.planned`) - Norm's operator is both operator and verifier - else the role's own OPTIONAL `"kind"` (ROLE_KEYS
   gains it, one of operator, builder, verifier, architect; another value a ConfigError), else none. A written `"kind"`
   on a role a key names is a ConfigError, even when it agrees: it would be a copy of the keys.
4. THE PROJECT'S PARTICULARS (design item 5). setup_project.py writes each role a short brief template where the
   project has none (never over its own): its START READS line naming `.claude/briefs/core.md`, its kind's file and
   `.claude/briefs/LESSONS.md`, then the headings: what the project is, its checks, its tags, what is off limits. The
   path is the config's `start_reads.briefs` glob, its `*` the role's name less the part the glob's own text before
   `*` already holds (NIT 2: `notes/BRIEF-mishmeret-*.md` and `mishmeret-builder` give
   `notes/BRIEF-mishmeret-builder.md`, not a doubled prefix). THE start_reads PART (MEDIUM 3): setup_project.py
   writes it in a config it writes, `{"briefs": "notes/BRIEF-*.md", "logs": []}`; for a kept config without it, it
   prints the part to paste and "then run this again", as it does the sessions part (setup_project.py:199), and says
   the templates, `--core` and `--brief` wait on it.
5. THE COPY CHECK (design item 6). start_reading_report.py's report gains, per brief with a START READS line:
   - a FAULT when the line does not name `.claude/briefs/core.md` while the core is linked (`.claude/briefs/core.md`
     resolves); with no core linked, one line said ("the shared core is not linked - <why>"), never a fault, so a
     project on a pin before step 2 is not failed;
   - one FAULT per brief that shares 8-word runs with the core or any linked kind file (words lower-cased, punctuation
     dropped), with their count and the first run, so a rule copied back in is seen (NIT 1; the architect's condition
     5 revised, #1363);
   - a FAULT for a line naming another kind's file, or lacking one of its own kinds' (condition 5).
   THE CORE READ (LOW 3): the link `.claude/briefs/core.md` where it resolves, else the tree's own
   `mishmeret/briefs/core.md` (Mishmeret itself, the gate's copy with no links). RUN AT A PIN MOVE: setup_project.py,
   which each pin move runs, runs the report's check at its end and prints its faults (never a stop); the shipped
   push-and-pin skill's pin-move steps name it. MISHMERET'S OWN TEST of its four briefs comes with step 2's files,
   where it can fail (the architect's #1363), as do test_own_project.py:49's START READS string, Mishmeret's `--core`
   entry, `"kind": "architect"` and the briefs' new lines - all in the operator's commit that moves Mishmeret's pin.

## Measure

- THE LINK: a scratch pin tree with `mishmeret/briefs/{core,operator}.md` and one without, link_skills.py run on a
  scratch tree for each - the links made, moved, removed, the project's own file left; and a start (agents.sh's line)
  with the pin moved between two starts.
- THE HOOK'S OUTPUT, BY TRANSCRIPT (the design's: A CLAIM ABOUT WHAT A MODEL READ IS READ IN THE TRANSCRIPT): a scratch
  project with a test core, a Claude Code session and a pi session each compacted (`/compact`), and the transcript read
  for the core's heading after the compaction. At the build, before the verifier's check.
- The suite; each rule's mutation RED (a mutations file, the drill's manifest).

## Files

- mishmeret/link_skills.py (the briefs' links), mishmeret/board_hook.py (`--core`), mishmeret/config.py (`kind`,
  ROLE_KEYS' `"kind"`), mishmeret/setup_project.py (the entry, `.gitignore`, the templates),
  mishmeret/start_reading_report.py (the core named, the copy check), mishmeret/skills/mishmeret-push-and-pin/SKILL.md
  (the check at a pin move);
- tests: test_shipped_skills (the linker), test_board (the hook), test_config, test_setup_project, test_reports;
- README.md and docs/REFERENCE.md; notes/brief-core/ (the measure's scripts, the mutations);
- NOT: any file under `mishmeret/briefs/` (the lanes row, 18f5bcd: the operator's, step 2), nor the size test (step 2).

## Questions for mishmeret-architect

1. THE HOOK'S HOME: `board_hook.py --core` as the design names it - but setup_project.py writes no `board_hook.py` shim
   today (only role_guard's and ref_hook's), so a project set up without the Board's hooks has no file for the entry to
   run. Write that shim too (setup_project's HOOK_SHIM, as the other two), or a hook of its own (`brief_core.py`, its
   own shim, no Board import)? RECOMMENDED: the shim for board_hook.py, written beside the entry: one hook module, as
   named.
2. EVERY KIND LINKED (item 1 above), not the role's alone: the linker runs per tree, before a role is known. RECOMMENDED
   as written.
3. THE KIND'S CONFLICT (item 3): a role the land part names with a different `"kind"` - a ConfigError, or the land
   part wins? RECOMMENDED: the error.

## The architect's answer (#1357; notes/design/brief-core-step1-2026-12-18.md, main 2f826b7) - conditions 1-8, taken

1. `--core` IMPORTS NO BOARD: as board_hook.py stands, a project without the Board part exits 1 at its import (board.py
   reads `budget` at import; measured by the architect, neither runner tells the model). So nothing on `--core`'s path
   imports board, finish_hook or role_usage: board_hook.py's main() branches on `--core` before them (those imports
   move into the paths that use them), and `compacted` and `--core` share one gate, a role's own session by
   config.role_names(). A test runs `--core` on a config with start_reads and no Board part.
2. ITS SHIM REPORTS, NOT REFUSES: setup_project.py writes `.claude/hooks/board_hook.py` with the shim's mode "reports"
   (Mishmeret's and Girsa's), not HOOK_SHIM's "refuses".
3. THE ENTRY ONLY WITH start_reads: setup_project.py writes the `--core` entry only where the config has the
   start_reads part.
4. pi RUNS EVERY SessionStart ENTRY WHATEVER ITS MATCHER (pi_guard.ts:164): the source test covers pi's startup, clear
   and resume - `--core` silent at each.
5. THE KIND'S FILE CHECKED: with every kind linked, another kind's file resolves, so start_reading_report.py reports a
   START READS line naming another kind's file, or lacking its own.
6. A ROLE OF TWO KINDS: `config.kinds(role)`, every kind the keys give it (operator, land.verifier, land.planned), in
   one fixed order, else the role's `"kind"`; a written `"kind"` on a role a key names is a ConfigError, even when it
   agrees. The hook hands back each kind's section, fitted; a test of a two-kind role (Norm's operator, by the
   reviewer's B (i), is `operator` and `land.verifier`).
7. THE PROJECT'S OWN BRIEF BACK: nothing setup_project.py writes hands it back (`compacted` is in the plain SessionStart
   entry, which a project like Norm lacks). This piece adds `board_hook.py --brief` (the brief alone, as `compacted`,
   with no Board import) and setup_project.py writes it where the project has no plain board_hook SessionStart entry.
8. MISHMERET'S OWN PIECES: the `.gitignore` line for `.claude/briefs/` is mine, in this piece; the `--core` entry in
   Mishmeret's `.claude/settings.json` is the operator's, in step 2.

Offered, not a condition: nothing refuses `land.planned` equal to `land.verifier` (config.py:359-361), so a builder
named its own verifier lands on its own verdict. A ConfigError for it is one line beside config.kinds - proposed to
the reviewer with this piece, not built without the word.

## The review

mishmeret-verifier's #1359 on 3aede2b: READY ONCE REVISED (notes/reviews/brief-core-plan-2026-12-18.md). Its MEDIUMs
1-2 and LOW 1 were settled by the architect's conditions 1-3, 6 and 8. Taken in this revision:
- MEDIUM 3: the start_reads part written or printed to paste (item 4); condition 3's "and says so where it has none".
- LOW 2: the pinned board_hook.py (f7c1d49) reads no argv, so a `--core` entry before Mishmeret's pin moves runs the
  plain hook twice (the brief twice, two start rows); the pinned config.py refuses `"kind"`. Both - Mishmeret's
  `--core` entry and mishmeret-architect's `"kind": "architect"` - go in the operator's pin-move commit, after this
  piece lands; a REQUEST to the operator at the landing says so.
- LOW 3: the copy check reads the tree's own core where no link is, runs at a pin move through setup_project.py, and
  Mishmeret's own test runs it (item 5).
- NOTEs 1-3 (item 1), NOTE 4 (the hook fits the core and each kind with `_fit` and `_heading`, one heading each, no
  second fit), NITs 1-3 (items 3-5 revised in place; the conditions override what stood before them).
- NOTE 5 (the copy check reads core.md alone, not the kind files) is the architect's to take.

## Limits

- A role started without the link step (a start line typed by hand) has no `.claude/briefs/`; its START READS line
  names a missing file, and the report says "not linked yet" on the role's line - no fault, since each start makes
  the links and setup_project.py's own check runs before the first (the design's "What it does not do").
- setup_project.py's check runs only where the config has the sessions part (start_reading_report.py reads the
  transcripts folder from it); without it, said.
- The copy check compares a brief with the core only, never two briefs (the design's item 6).

## The build (branch builder-brief-core)

As planned, with the conditions and the review's revisions; where the build differs, said here.
- config.py: `kinds`, `KINDS`, `roles.kind` checked (one of KINDS; none on a keyed role). `_keyed_kinds` reads `land`
  through `in`, since a loaded config's `get` raises on an absent part (found by setup's run on a config without one).
- link_skills.py `link_briefs`; board_hook.py `back(mode, data)` - the one gate, `compacted` its `--brief` - and the
  `--core`/`--brief` branch before `import board`; start_reading_report.py `core_back` (each part `_fit` with its own
  heading, `what`; room kept to name each later part), `core_of`, `core_faults`.
- DIFFERS 1, the report: a `.claude/briefs/` name with no file is no fault ("not linked yet": each start links them,
  and a template naming them was written before any start), and a `.claude/briefs/` name Mishmeret never links
  (`LINKED`) is one. Without it, every fresh template faulted "names no file".
- DIFFERS 2, setup_project.py: templates are written only when the pin has `mishmeret/briefs/core.md`, else said - a
  template at a pin with no core would name files never linked. The check at its end runs only with the sessions part
  (Limits); its exit read, so a check that could not run is said so, never "no fault".
- THE ARCHITECT'S FINDING ON 7293ffb (#1368; condition 8's rule at setup): the entries were written whatever the pin,
  and no pinned board_hook.py on record reads an argument - each entry would run the plain hook (the brief twice; under
  pi a start row at every start). Now setup_project.py writes the entries, the shim and the templates only where the
  pin's board_hook.py has `"--core"` (read from the pin, as `knows` reads its config.py), and says so otherwise;
  tested with a pin before the modes and one with the modes and no core. Its NOTE: a `.claude/briefs/` name is "not
  linked yet" only where the next start links it (`_shipped`: with no core any of LINKED; else a file beside the core
  - none when the core is the link - or the tree's LESSONS.md); a kind file the pin never ships is a fault.
- The brief hook's mutations b1, b3, b8, b10 rewritten for the moved gate and `_fit`'s new argument (b2, b5 match as
  they were).
- THE BUILD'S MEASURES: the suite 433 passed (and after the finding's fix). notes/brief-core/mutations.json 34 rows,
  all RED, 37 after the finding's fix, all RED (`mutate.py`, --
  `tests/test_board.py::<the core test>` and test_reports, test_config, test_setup_project, test_shipped_skills);
  notes/brief-hook/mutations.json 18 rows, all RED, the pi rows run. THE HOOK'S OUTPUT, BY TRANSCRIPT: under Claude
  Code, notes/brief-core/check_core.py (haiku, a real `/compact`, matcher `compact`): at the start 0 of the 6 texts in
  the recorded hook contexts, after the compaction 6 of 6 - the core's, the builder section's and the brief's headings
  and lines. Under pi, tests/test_pi_role.py's new test (real pi, the fake provider): nothing at the start, all three
  steered into the request after the compaction.

## The round (mishmeret-verifier's NOT YET on 7293ffb, #1372; notes/reviews/brief-core-build-2026-12-18.md)

- MEDIUM 1 (the pin-move check could not fault at a pin move): `start_reading_report.py --pin-core` reads the core
  its own tree ships in place of the project's link (no link yet, or an older pin's), and setup_project.py's check
  passes it, so the new pin's setup faults a brief before any start links the core; a pin with no core says it ships
  none. Push-and-pin step 8 now names the main clone, without `--write`, from the new pin. Tests: setup's check faults
  a brief stripped of the core with no link made; the report reads the pin's core over a link to another's.
  `_shipped`'s LESSONS.md is now the core's own tree's (the pin's), not the project's.
- LOW 1: fixed at 17edb38 before the review came (the architect's #1368).
- LOW 2 (y2): `core_back` says "Your <kind> section: none at this pin" for a kind the pin ships no section for, within
  the cap; tested on a two-kind role at a pin shipping one section (c39, c40 - c40 is y2).
- NOTE 1: link_skills.py's move-over is one `_place` for the skills and the briefs. REPORT_SHIM is left beside
  HOOK_SHIM: both texts are written into projects and must stay byte for byte, and they differ in the docstring as well
  as the mode. NIT 1: REFERENCE's "Its costs" moved back beside the session record it is about. NIT 2: the suite's
  warnings are the skills' age notices, 3 or 4 as the tree's dates fall.
- notes/brief-core/mutations.json: c4, c14, c33 rewritten for moved text, c38-c41 added; 41 rows, all RED.

## The verdict (#1379): READY TO LAND at 9bb8e43

Checked once as 7293ffb..9bb8e43 (notes/reviews/brief-core-build-2026-12-18.md). Its LOWs, fixed in notes and docs
before the landing: LOW 1, c5's old text the whole line (it had become a prefix of the round's, and went red by a
TypeError) - now red at the cap's assertion; LOW 2, README and REFERENCE name `--pin-core` and "none at this pin".
OPEN, not built (each a code change, offered for a later piece): NOTE 1, the verifier's y7 (`- len(absent)` taken out
of core_back) is GREEN - the room kept to name the core covers one absent line; a role of two absent kinds would pin
it. NIT 1, with the core linked `_shipped` takes the project's own LESSONS.md, not the pin's - reached only where a
start linked the core and not LESSONS.md.
