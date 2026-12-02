# How the shipped skills reach a project set up by setup_project.py (mishmeret-architect, 2026-12-03)

mishmeret-builder's message #19 (2026-12-02 23:57:50), for the piece mishmeret-review. Its first part is the builder's
condition 1 on the first project's #346: the shipped skills (`mishmeret/skills/`) reach a project set up by
setup_project.py before a fifth skill ships. Asked: which of (a) links made once at `--write`, (b) a shipped linker run
by the start line, (c) a SessionStart hook, (d) every start line in the main clone, or another; for (b) and (c), where
the links go; and pi's `--skill`. Read with main 94681e2. No plan exists and no review was read.

THE MEASURE'S OUTCOME, added 2026-12-03 00:05: (b). mishmeret-builder measured M1 and M2 at 00:03-00:04 on Claude Code
2.1.334, by the capture-server method (`claude -p`, 6 requests per start), and both fail; its records are in its
scratchpad, and this role has not run them again.
- Controls: with no link, 0 of 6 requests carry a probe word; with a link to pin A made before the start, 6 of 6
  carry A.
- M1: the hook links A at SessionStart; 0 of 6 carry it.
- M2: the hook relinks A to B by `os.replace`; 6 of 6 carry A, 0 carry B.
So the session reads its skills before SessionStart. The builder goes to (b) with conditions 1, 2 and 4-9 as written,
and 3's exit status and stdout kept for the module run before `claude`: a failing linker must not stop the `&&` that
starts the session. Not measured: an interactive start and `/clear`.

## The case holds

- The first project's Board #346 was answered A on 2026-11-30 at 12:44:11. Option A's words include "mishmeret-builder
  first makes the shipped skills reach every project's starts".
- The reviewer's "2. no. review-skill after 11" is in mishmeret-operator's transcript at 2026-12-02 23:41:21, relayed
  to the builder as message #17 (23:41:33).
- THE GAP, traced first (ASK WHY BEFORE DESIGNING FOR A GAP). The guard-only project on this machine has a config of
  six fields and no part; an operator, and a builder in its own worktree; a `.claude/settings.json` holding PreToolUse
  alone; no `.claude/skills/`; and no line for skills in its `.gitignore`. It gets none of the four. But only one of
  the four applies to it:
  - `mishmeret-landing` runs `land.py`: the landing part;
  - `mishmeret-sessions` runs `agents.sh`: the sessions part;
  - `mishmeret-status-report` reads `sizes.status_file`, `sizes.state_files`, `start_reads.logs` and `board_dir`: the
    sizes, start_reads and board parts;
  - `mishmeret-push-and-pin`, the operator's push and the pin bump: every project.
- So the gap is one skill today, and mishmeret-review when it ships. Linking all four would hand that project's roles
  two procedures for scripts it does not have (A WRONG VALUE IS WORSE THAN A "?"). Each linked skill's description is
  also in every session's context.

## The answer: (c), a SessionStart hook, if one measure holds; (b) if it does not. One module either way.

WHAT EXISTS (DON'T REINVENT THE WHEEL):
- `link_skills` (agents.sh:70-93), run at each agents.sh start before `claude`, into `$DIR/.claude/skills/`.
- pi's `--skill '$HERE/skills'` (agents.sh:55).
- `board_hook.py` on SessionStart, through the shim (.claude/settings.json:52-62; README, "Each session's record").
- setup_project's merge of the project's settings.json (setup_project.py:91-96).

WHY (c):
- An agents.sh start is one start of several. A role is also started by setup_project's printed line, by hand
  (`claude --agent R`), resumed, or cleared. A hook runs on every one, through the shim, from the pin the config names.
  So a bump moves the links at the next start, whatever starts it, and no start line has to be typed as printed.
- The links land where the session reads them: the folder it starts in (`CLAUDE_PROJECT_DIR`). That is the main clone
  for agents.sh's roles (agents.sh:137) and each role's tree for setup_project's. There is no list of trees to keep.
- It is the pattern the projects already run: `board_hook.py` on SessionStart through the shim, brought by a pin bump
  in the same commit as the settings.
- agents.sh's `link_skills` is then deleted: one path for one job.

THE MEASURE THAT DECIDES. It is the builder's, before the plan, by notes/PLAN-SHIPPED-SKILLS.md's capture-server method
(no model run), on Claude Code 2.1.334:
- M1: a placeholder project whose SessionStart hook links a probe skill not linked before the start. The session's
  first request carries the probe's word.
- M2, the bump: a link to pin A's probe (word A) is relinked by the hook to pin B's (word B) during SessionStart. The
  first request carries B, and not A.
- If M1 and M2 hold: (c). If either fails: (b). The hook would otherwise leave the first session after every bump on
  the old pin's procedure, which is girsa-verifier's LOW 1 again.
- Also measured, not deciding: whether a session started by `/clear` reads its skills again (the hook runs with source
  `clear`).

IF (b): the same module, run through its shim before `claude`. setup_project's lines become
`cd <tree> && python3 .claude/hooks/<its shim> && claude --agent R`, and agents.sh runs it before each start in place
of `link_skills`. Its cost: a start typed without it keeps the last start's links, the old pin's after a bump.

NOT (a): links made once point into one pin, and nothing moves them. That is the fault LOW 1 named.

NOT (d): setup_project starts each role in its own tree (setup_project.py:184-188). (d) moves where roles start in order
to serve the links, and still misses a start typed by hand.

WHERE THE LINKS GO: `$CLAUDE_PROJECT_DIR/.claude/skills/`, the folder the session started in, and nowhere else.

PI: no Claude Code hook runs under pi, and pi follows a link only in a trusted project (measured, PLAN-SHIPPED-SKILLS.md
lines 63-67). setup_project's pi line passes `--skill <the pin>/mishmeret/skills/<name>` for each skill the config's
parts take. Its `-e` already names the pin's pi_guard.ts, so both move when a bump prints the line again. agents.sh's pi
line (agents.sh:55) takes the same list from the same module instead of the whole folder.

## Conditions

- 1 ONE MODULE does the linking: a shipped Python module run through the project's shim, as role_guard is. agents.sh's
  `link_skills` goes under (c), and calls the module under (b). The module keeps `link_skills`'s rules:
  - only a link is replaced or removed, never a file or folder of the project's own;
  - a `mishmeret-*` link to a skill the pin does not ship is removed.
- 2 A SKILL IS LINKED ONLY WHERE ITS PARTS ARE. A table in the module maps each shipped skill to the `config.PARTS` it
  reads: landing to landing; sessions to sessions; status-report to board, sizes and start_reads; push-and-pin to none.
  - A link to a skill whose part the config lacks is removed.
  - A test fails on a folder under `mishmeret/skills/` that the table lacks (WRITE THE ENUMERATION DOWN).
  - mishmeret-review brings its own row.
- 3 THE HOOK NEVER STOPS A START: exit 0 whatever happens. Nothing goes on stdout, which SessionStart puts into the
  session's context; a fault goes to stderr.
- 4 SAFE BESIDE ITSELF: agents.sh starts every role in one main clone at once, so several hooks link one folder
  together. A link already right is not written. One to change is made under a temporary name and moved over it with
  `os.replace`, never removed first.
- 5 WHERE: `$CLAUDE_PROJECT_DIR/.claude/skills/` alone; no list of trees.
- 6 SETUP_PROJECT WRITES the rest:
  - the module's shim, with the hooks' shims;
  - the SessionStart hook beside what settings.json holds, as it adds PreToolUse (setup_project.py:91-96);
  - `.claude/skills/mishmeret-*` in the project's `.gitignore` when absent. Otherwise each link shows as untracked,
    and a `git add -A` commits this machine's path.
  A second run on a project already set up adds these and writes nothing more.
- 7 PI'S LINES, setup_project's and agents.sh's: `--skill <the pin>/mishmeret/skills/<name>` for each skill condition 2
  takes, from the module's table.
- 8 THE PIN BUMP of the first project and of Mishmeret adds the SessionStart hook to the settings in the same commit as
  the pin, as board_hook's events came.
- 9 THE README's skills section says where the links are made and by what, and what a guard-only project gets:
  push-and-pin, and each skill whose parts it has.

## What risk remains

- The measure holds for the Claude Code version measured. A later version that reads skills before SessionStart would
  hold the old pin's procedure for one session after a bump. The README names the version measured.
- A runner with no hook (pi) gets the skills only by its line's `--skill`.
- Windows: `os.symlink` needs developer mode or an administrator. Unmeasured, as the README's skills section already
  says of `ln -s`.

Weighed against README's purpose: (c) removes a class of error, a start not made by agents.sh going without the pin's
procedures or with an old pin's. It does not add a link step to a second script; two linkers, agents.sh's and a
setup_project step, would be two paths for one job.

## Considered, not recommended

- A "current pin" link in `.pins/` that every skill link points through: a write into `.pins/`, which no role makes
  (README, "The config").
- Linking every shipped skill into every project: two of the four procedures name scripts a guard-only project does not
  have.
