# The shipped skills reach every project's starts, each where its config parts are

The first part of the piece mishmeret-review. The first project's Board #346, answered A on 2026-11-30: "mishmeret-builder
first makes the shipped skills reach every project's starts" (this role's condition 1 there), before a fifth skill
ships; the reviewer's "review-skill after 11" (2026-12-02 23:41, relayed by mishmeret-operator as message #17). The
design is mishmeret-architect's: notes/design/shipped-skills-reach-2026-12-03.md (main 8f5a02c), answering this role's
message #19 - (c), a SessionStart hook, if two measures held, else (b); conditions 1-9.

## The case

`agents.sh`'s `link_skills` (agents.sh:70-93 at main 94681e2) links every skill of the pin into the main clone's
`.claude/skills/` before each start, and every role it starts runs in the main clone. A project set up by
`setup_project.py` has no agents.sh: its printed start lines (`cd <tree> && claude --agent R`, setup_project.py:184-188)
link nothing, and each role starts in its own worktree. So a guard-only project - the citation normalizer on this
machine: a six-field config, no part, no `.claude/skills/`, no skills line in its `.gitignore` - gets none of the four.

Of the four, only `mishmeret-push-and-pin` applies to it (the architect's trace): `mishmeret-landing` runs land.py (the
landing part), `mishmeret-sessions` runs agents.sh (the sessions part), `mishmeret-status-report` reads `sizes`,
`start_reads` and `board_dir`. Linking all four would hand its roles procedures for scripts it does not have.

## The measure that decided (b): a link made in SessionStart does not reach that session

By notes/PLAN-SHIPPED-SKILLS.md's capture-server method (2026-12-03 00:03-00:04, Claude Code 2.1.334; `claude -p` in a
scratch placeholder project, `ANTHROPIC_BASE_URL` at a local server that records each request and answers 400, so no
model ran; a probe skill whose description holds a word, in two folders standing for pins A and B; the hook a script
that links the probe by a temporary link moved over with `os.replace`; 6 requests a start):

| run | before the start | the SessionStart hook | requests carrying A | carrying B |
|---|---|---|---|---|
| R0 control | no link | none | 0 of 6 | 0 |
| R1 control | a link to A | none | 6 of 6 | 0 |
| M1 | no link (and again with an empty `.claude/skills/`) | links A (it ran: source startup, the link made) | 0 of 6 | 0 |
| M2, the bump | a link to A | relinks it to B (it ran; the link reads B after) | 6 of 6 | 0 of 6 |

A session reads its skills before SessionStart runs: M1 and M2 both fail, so the architect's rule gives (b). Not
measured: an interactive start (`-p` alone, as the method's), and `/clear` (no `-p` form) - neither changes the rule's
outcome. Records: the scratchpad's ss/records/.

## The change

- D1. ONE MODULE, `mishmeret/link_skills.py` (condition 1): `link(FOLDER, cfg)` links into `FOLDER/.claude/skills/`
  each skill `cfg` takes; `--pi` prints pi's `--skill` arguments for the same skills. `link_skills`'s rules kept: only
  a link is made, replaced or removed, never a file or folder of the project's own (said); a `mishmeret-*` link to a
  skill the pin does not ship is removed (said).
- D2. A SKILL ONLY WHERE ITS PARTS ARE (condition 2): `NEEDS` maps each shipped skill to the `config.PARTS` its
  procedure runs - landing to landing; sessions to sessions; status-report to board, sizes and start_reads;
  push-and-pin to none. A link to a skill whose part the config lacks is removed, said. A test fails on a folder under
  `mishmeret/skills/` that `NEEDS` lacks, or a part that is not one of `config.PARTS`. mishmeret-review brings its row.
- D3. IT NEVER STOPS A START (condition 3, as (b) has it): any fault is said on stderr and it exits 0; its messages are
  `link_skills`'s, on stdout, in the terminal a start line runs in.
- D4. SAFE BESIDE ITSELF (condition 4): a link already right is not written; one to change is made under a temporary
  name, `.<skill>.<process id>.tmp`, and moved over with `os.replace`, never removed first. The name starts with a dot
  so the removal loop, which takes `mishmeret-*`, never takes another run's mid-move (mishmeret-verifier's NOTE 1: as
  `mishmeret-<skill>.<pid>.tmp` it did, and 25 of 800 runs at once stopped on the move).
- D5. WHERE (condition 5): the folder named, else the one it runs in - each start line `cd`s into the tree first;
  `agents.sh` names `$DIR`, the main clone.
- D6. AGENTS.SH: `link_skills` deleted; `python3 "$HERE/link_skills.py" "$DIR"` in its place. Its pi line takes `--skill`
  per skill from `link_skills.py --pi` (condition 7), not the whole folder.
- D7. SETUP_PROJECT.PY (condition 6, under (b)): writes `.claude/link_skills.py`, a command shim (as `.claude/land.py`
  is); adds `.claude/skills/mishmeret-*` to the project's `.gitignore` when absent, keeping the rest (as settings.json
  gains the hook); each Claude Code start line is `cd <tree> && { python3 .claude/link_skills.py; claude ...; }` - the
  session behind the `cd`, as before (mishmeret-verifier's LOW 1: `cd && link; claude` started claude in the terminal's
  folder when the cd failed), and `;` inside: a linker's fault is said and the session still starts, guarded as before;
  a pi start line names `--skill <the pin>/mishmeret/skills/<name>` for each skill the config takes. The skills and
  the pin are read from the config on disk when the project has one (kept), else from the one it writes.
- D7a. A PIN WITH NO LINKER (LOW 2): when the pin that config names has no `mishmeret/link_skills.py` (`git cat-file -e`
  in this checkout), setup_project.py writes no shim, prints the start lines without the link step and the pi lines
  without `--skill`, and says: "the pin X has no mishmeret/link_skills.py: no start line links the shipped skills -
  move the project's pin to a commit that has it (its operator's step), then run this again". Never a line that fails
  at every start. The `.gitignore` line is written either way.
- D9. THE FOUR SKILLS' LINE 6 (NIT 1): "linked ... by `link_skills.py`", not "by `agents.sh`".
- D8. THE README (condition 9): the skills section - where the links are made and by what, the table, what a guard-only
  project gets, the cost, the measure; setup_project's paragraph names the shim and the line.
- Condition 8 (the SessionStart hook in each pin bump) falls away with (c): no settings change; the first project and
  Mishmeret run the module from their pin's agents.sh at their next bump.

## The measure on the prototype (the brief's Python)

1. Tests, new and changed:
   - `test_every_shipped_skill_names_the_config_parts_it_needs_and_is_linked_only_where_they_are` (new): the table
     against the folders and `config.PARTS`; a guard-only config takes push-and-pin alone; a link whose part is absent
     removed and one not shipped removed, each said; the project's own folder and a non-`mishmeret-*` link left; a link
     already right not written again (its inode kept); a missing one made; a config fault said, exit 0.
   - `test_the_written_project_is_guarded_as_claude_code_runs_its_hook`: each start line's first step run as printed in
     the main clone and the worktree, through the written shim and a pin - push-and-pin linked alone, from the pin, and
     `git status -- .claude/skills` empty.
   - `test_setup_writes_...`, `test_setup_prints_...`: the shim and the `.gitignore` line written (a project's own
     `.gitignore` kept, its unended last line ended, the line added), a second run 9 "as it is"; the start lines.
   - `test_a_role_run_by_pi_...`: agents.sh's pi line names the four skills one by one.
   - `test_agents_sh_links_the_shipped_skills_and_only_ever_a_link`: unchanged, green - agents.sh through the module.
2. Nine mutations, each alone in a copy of the tree, each RED: s1 a row of `NEEDS` missing; s2 the parts not read;
   s3 a link whose part is absent kept; s4 a right link written again; s5 a fault raised (exit 1); s6 the start line
   without the link step; s7 no `.gitignore` line; s8 agents.sh linking nothing; s9 pi given the whole folder. (s5's
   first form left a broken line and was red for that; redone, red on the module test.)
3. The suite: 249 collected, 249 passed (248 and the new test).

4. After mishmeret-verifier's review (2026-12-03): the start-line test runs the builder's printed line in bash and zsh
   with its worktree not yet made and a stand-in `claude` on PATH - it exits non-zero and starts nothing; the `--commit
   HEAD~1` run (a pin with no link_skills.py) says so, and prints no link step and a bare start line; the module test
   runs a second run between this run's temporary link and its move (by wrapping `os.symlink`, another process id) and
   the move lands. Each fix undone alone in a copy, RED: r1 the braces dropped (red on the line's form, and, that
   assert bypassed, on the failed cd starting the stand-in in bash); r2 the shim written at an old pin; r3 the link
   step printed at an old pin; r4 the `mishmeret-*.tmp` name (FileNotFoundError on the move). The nine above, re-run on
   the revised tree: all RED. The suite: 249 passed.

## When it is done

A start of the citation normalizer's operator, after the steps in the costs below, links `mishmeret-push-and-pin` alone
into its main clone. Whose and when: this piece lands (mishmeret-builder); mishmeret-operator moves Mishmeret's own pin
at the push (no change to what Mishmeret's roles get); mishmeret-builder sends the normalizer's operator the order -
pin, setup_project.py again, the commit - as a request on its reviewer's word, through this Board's reviewer; its
operator does those steps and starts with the printed line. Girsa's pin bump (girsa-operator's) brings the module
through agents.sh, nothing else to do.

## Files

- `mishmeret/link_skills.py` (new); `mishmeret/agents.sh`; `mishmeret/setup_project.py`; `README.md`; the four
  `mishmeret/skills/*/SKILL.md` (line 6).
- `tests/test_shipped_skills.py`, `tests/test_setup_project.py`, `tests/test_sessions.py`.

## Its costs and what it does not cover

- A Claude Code session started without the link step - a bare `claude --agent R` typed by hand, a resume outside
  agents.sh - keeps the last start's links: after a bump, the old pin's procedure until the next linked start (the
  architect's (b) cost). The README says so.
- A project set up before this keeps its old start lines until, in this order: (1) its pin moves to this piece's landing
  commit or later - its operator's step, by mishmeret-push-and-pin, on its reviewer's word; (2) setup_project.py is run
  again (it keeps the config, so it does not move the pin itself; at an older pin it says so, D7a); (3) its two new
  files, `.claude/link_skills.py` and `.gitignore`, are committed.
- A worktree made before the `.gitignore` line's commit shows `?? .claude/skills/` until it merges that commit
  (mishmeret-verifier's NOTE 2, measured in a scratch repository); the same line in the clone's `.git/info/exclude`,
  which every worktree reads, hides it at once. It does not occur here today: the normalizer's worktree role runs pi,
  which gets no link.
- The first project and Mishmeret link from their pin's agents.sh: what they get is unchanged (each has every part);
  they move at their pin bumps, no settings change.
- Claude Code reading skills before SessionStart is measured on 2.1.334 with `-p` alone.
- Windows: `os.symlink` may need developer mode; unmeasured, as before.
