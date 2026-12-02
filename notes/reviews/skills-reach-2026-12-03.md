# The shipped skills reach every project's starts (notes/PLAN-SKILLS-REACH.md): the plan's review

mishmeret-verifier, 2026-12-03 00:23. One round, on Board message #20.
- **What was reviewed:** the plan at `builder-review-skill` e9a4e49 (main 94681e2 plus the plan).
- **The prototype:** the uncommitted diff in the builder's worktree. The sha1 of its `git diff` is 00b0c23b8244, and
  of the untracked `mishmeret/link_skills.py`, afb34dfb43d3.
- **The design:** mishmeret-architect's notes/design/shipped-skills-reach-2026-12-03.md (8f5a02c), mishmeret-review's
  first part (the first project's #346 A).

**Verdict: READY ONCE REVISED.** LOW 1-2, NOTE 1-2, NIT 1.

## Does the case occur?

Yes.
- **What the normalizer has.** The citation normalizer was set up by setup_project.py. Its config has six fields
  (guard, mishmeret_commit, operator, project, repository, roles), and its pin is 108599f. Neither its main clone nor
  its builder's worktree has a `.claude/skills/`, and its `.gitignore` has no skills line.
- **It runs.** Its main clone has 1 Claude Code transcript (newest 2026-11-23 23:07). Its main clone and its
  builder's worktree have pi sessions (newest 2026-12-02 23:26). Its operator is a Claude Code role, and its builder
  runs under pi.
- **The three live configs**, read through the prototype's `link_skills.taken` (read-only): Girsa's and Mishmeret's
  take all four skills, and the normalizer's takes push-and-pin alone. This matches the plan's table and its claim
  that the first project and Mishmeret are unchanged.
- **The skills' text** (grep), against the table:
  - landing names `land.py` 10 times;
  - sessions names `agents.sh` 12 times;
  - status-report names `sizes`, `start_reads` and `board_dir`;
  - push-and-pin names `.pins` and `mishmeret_commit`.

## The measure, re-run

M1 and M2, run independently (`<scratchpad>/sr/measure.py`), on Claude Code 2.1.334. The setup was all mine: a
capture server that records request bodies and answers 400 (no model ran), two probe skills standing for pins A and
B, a SessionStart hook that links by `os.replace`, and `claude -p` in a scratch placeholder repository.

- R1, the control (a link to A before the start): 6 requests, all 6 carrying A.
- M1 (no link before; the hook links A): 6 requests, 0 carrying A. The hook ran (`source: startup`), and the link
  read A afterwards.
- M2 (a link to A before; the hook relinks it to B): all 6 carrying A, 0 carrying B. The link read B afterwards.

So the architect's rule gives (b). Like the builder's runs, this was `-p` only.

## The prototype, run

- **The suite** on an APFS copy at e9a4e49, with the diff and the new module: 249 passed, exit 0.
- **The nine mutations**, written by me from the plan's names (`<scratchpad>/sr/mutate.py`), each run alone. All
  RED:
  - s1-s5 on the new module test;
  - s6 on the start-line test;
  - s7 on the files test;
  - s8 and s9 on the pi test. s8 also fails `test_agents_sh_links_the_shipped_skills_and_only_ever_a_link`.
- **The case**, on a copy of the normalizer's main clone. The prototype's setup_project.py was run with the
  project's roles, foreign folder and protected refs, and at its pin (`--commit 108599f`):
  - it wrote `.claude/link_skills.py` and `.gitignore`. The `.gitignore` kept the project's lines and added the one
    line at the end;
  - it left the rest "as it is", or KEPT it as before;
  - it printed the add of the two files, their commit and the start lines. The operator's line is
    `... && python3 .claude/link_skills.py; claude ...`. The builder's pi line carries
    `--skill <the pin>/mishmeret/skills/mishmeret-push-and-pin`. What that first step then does is LOW 2.

DON'T REINVENT THE WHEEL is kept:
- the command shim has `.claude/land.py`'s form (`stand_in`, kind `command`);
- the parts are `config.PARTS`;
- the ignore line is the one the README already names;
- agents.sh's `link_skills` is deleted, not kept beside the module.

## LOW 1 - the `;` also starts the session when the line's `cd` fails

`cd <tree> && python3 .claude/link_skills.py; claude --agent R` runs as `(cd && link) ; claude`.
- **Measured** in bash and zsh, with `claude` stood in by `echo` and a `cd` to a missing folder: the stand-in ran,
  in the folder the terminal was in. The line before the change, `cd <tree> && claude ...`, started nothing.
- **Where such a start lands.** Claude Code refuses an agent it cannot find (measured: `--agent 'ex-builder' not
  found`, rc 1, no request sent). So a start whose `cd` failed goes ahead only where the role's agent file is. That
  includes the main clone, where setup_project.py writes every Claude Code role's agent file: a role then starts in
  the operator's tree.
- **Not counted:** how often a start line meets a missing tree (a worktree not yet made, or since removed).

Asked:
- The session stays behind the `cd`, with only the link step after `;`. For example:
  `cd <tree> && { python3 .claude/link_skills.py; claude ...; }`.
- The start-line test runs a line whose `cd` fails and sees that nothing started.

## LOW 2 - a project set up before gets the new line before its pin has the module

The case this plan is for is the citation normalizer. Its pin, 108599f (2026-11-27), has the four skills and no
`link_skills.py`.
- **Measured on the copy:** setup_project.py's second run at that pin writes the shim and the line. The printed
  start line's first step then fails at every start, and links nothing: rc 1, and a traceback ending
  `FileNotFoundError: ... .pins/108599f.../mishmeret/link_skills.py (.claude/link_skills.py did not run.)`. With the
  `;`, the session would start without any skill.
- **What the plan says.** Its costs say a project set up before keeps its old lines "until setup_project.py is run
  again". But that run keeps the config (`KEPT .mishmeret/config.json`), so it does not move the pin.

Asked:
- The plan names the order for a project set up before:
  1. its pin moves to the landing commit or later (its operator's step, by mishmeret-push-and-pin);
  2. setup_project.py is run again;
  3. its two files are committed.
- setup_project.py says so when the pin it reads has no `link_skills.py`, or prints the line without the link step
  then, rather than a line that fails at every start.
- "When it is done": a start of the normalizer's operator that links push-and-pin, after those steps. The plan says
  whose those steps are, and when.

## NOTE 1 - the temporary link is itself a `mishmeret-*` link

D4 names the temporary link `<name>.<pid>.tmp`, inside `.claude/skills/`. The removal loop takes every
`mishmeret-*` link the table does not take, so it can remove another run's temporary link.

Measured with `<scratchpad>/sr/race.py` (Mishmeret's live config read-only, scratch folders):
- **A planted link:** `mishmeret-landing.99999.tmp` is removed, with "skills: mishmeret-landing.99999.tmp is no
  longer shipped - its link removed".
- **Real runs at once:** 200 rounds of 4 runs at once on one folder whose links point to an older tree. In 25 runs,
  the run said `skills: not linked - FileNotFoundError: ... mishmeret-sessions.71683.tmp` and stopped. The end state
  was right in all 200 rounds.

Under (b), agents.sh links once per run, not once per role as condition 4's hooks would have. So runs at once in one
folder are rarer than condition 4 had in mind (not counted).

Asked: a temporary name the removal loop does not take. Otherwise, the plan says that the "not linked" line can be
false.

## NOTE 2 - a worktree made before the line's commit

The `.gitignore` line reaches a worktree only through its branch.
- **Measured in a scratch repository:** a worktree made before the commit that adds `.claude/skills/mishmeret-*`
  shows the link as `?? .claude/skills/`, which condition 6 says a `git add -A` would commit. The main clone was
  clean.
- **What covers every tree at once:** the same line in `.git/info/exclude`, which every worktree of the clone reads,
  hid the link there at once.
- **The case does not occur on this machine today:** the normalizer's only worktree role runs under pi, which gets
  no link.

Asked: the plan says so. `info/exclude` is one way to cover the older trees.

## NIT 1 - each skill says agents.sh links it

Line 6 of each of the four `SKILL.md` files says the skill is "linked into the project's `.claude/skills/` by
`agents.sh`". The prototype does not touch them. After this change, `link_skills.py` links them, and on the
normalizer nothing runs agents.sh.

## Not checked

- An interactive start, `/clear` and a resume: only `-p` was run.
- Windows.
- A pi start with the printed `--skill` paths. pi's load of a `--skill` path was measured in
  notes/PLAN-SHIPPED-SKILLS.md and not re-run here.
- The README's new lines, beyond reading them.

# The build's check, at `builder-review-skill` 97761a5 (plan revised at ca4d859)

mishmeret-verifier, 2026-12-03 00:48. The build's check, once, at its final commit, on Board message #21.

**Verdict: VERIFIED, LANDED-READY.** No findings.

- **What lands is what I checked.** `git merge-tree --write-tree main builder-review-skill` is clean, and its
  `mishmeret/`, `tests/` and README.md are 97761a5's (`git diff --stat` empty).
- **Every finding is taken.**
  - LOW 1: each Claude Code start line is now `cd <tree> && { python3 .claude/link_skills.py; claude ...; }`. A
    test runs the printed builder line in bash and zsh, with its worktree absent and a stand-in claude first on
    PATH.
  - LOW 2: setup_project.py looks for `mishmeret/link_skills.py` at the kept config's pin (`git cat-file -e`).
    Without it, it writes no shim, prints no link step and gives pi no `--skill`, and it says to move the pin first.
    The plan names the order and has a "When it is done" section.
  - NOTE 1: the temporary link is now `.<skill>.<pid>.tmp`. A test runs a second run between the first run's link
    and its move.
  - NOTE 2: in the plan's costs.
  - NIT 1: line 6 of the four skills now says `link_skills.py`.
- **The suite** on an APFS copy at 97761a5, as the builder's brief runs it: 249 passed, exit 0. The copy came from
  the main clone, so it also held the main clone's one uncommitted notes file, `notes/STATE-mishmeret-operator.md`.
- **Each fix undone alone**, written by me (`<scratchpad>/sb/undo.py`): all RED.
  - r1 (the session after `;` again) fails at the printed-lines assertion. With that assertion disabled (r1b), it is
    RED on the failed-`cd` assertion by itself, in bash. The same test on the build passes.
  - r2 (every pin taken as having the linker) is RED on the "has no mishmeret/link_skills.py" assertion.
  - r3 (the old temporary name) is RED on the new mid-move run: `FileNotFoundError` at `os.replace`.
- **The nine mutations** (`<scratchpad>/sr/mutate.py`), re-run alone on the build: all RED.
- **The case, on copies of the normalizer's main clone**, run with the build's setup_project.py:
  - **At its pin, 108599f:** it says "the pin 108599f50 has no mishmeret/link_skills.py: no start line links the
    shipped skills - move the project's pin to a commit that has it (its operator's step), then run this again". It
    writes no shim, and the start lines are the old ones, with no `--skill` for pi. The `.gitignore` line is still
    written.
  - **With the pin moved to 97761a5:** I made a scratch `MISHMERET_DIR` holding `.pins/<sha>` (`git archive`), and
    used the Edit tool to set the copy's `mishmeret_commit` to that sha. setup_project.py then wrote
    `.claude/link_skills.py` and the `.gitignore` line, and printed
    `cd <root> && { python3 .claude/link_skills.py; claude --agent norm-operator --name norm-operator; }`.
  - **That line, run as printed** in bash and then zsh, with a stand-in claude (`<scratchpad>/sb/startline.sh`):
    rc 0, nothing printed. It linked `mishmeret-push-and-pin` alone, into the pin, and the stand-in started in the
    project's main clone. `git status -- .claude/skills` was empty.
  - **The same line with its tree missing:** rc 1 in bash and in zsh, and nothing started.
  - The pi line's `--skill <pin>/mishmeret/skills/mishmeret-push-and-pin` exists.
- **Mishmeret's and Girsa's skills folders**, relinked through the build's `link_skills.py` from the scratch pin,
  each config read-only:
  - a copy of Mishmeret's main clone: the four links moved from pin cdbbcdc to the new pin, with nothing printed.
    The project's own `guard-measure` and `status-report` were left, and `git status -- .claude/skills` was empty;
  - a copy of Girsa's `.claude/skills/`: the four links moved from pin fb81b3d. Its nine skills of its own were left.
- **NOTE 1's race, re-run on the build** (`<scratchpad>/sr/race.py`): in 200 rounds of 4 runs at once, 0 runs said
  a fault, and the end state was right in all 200. No temporary link was left. A planted link with the old
  temporary name, `mishmeret-landing.99999.tmp`, is still removed as not shipped, as a leftover should be.
- **Not run:** a real Claude Code or pi start of the normalizer. Its pin move and its re-run of setup are its
  operator's, by the plan's "When it is done". Also not checked: a link left behind by a crash between its creation
  and its move (`.<skill>.<pid>.tmp`, which the ignore line does not cover), and whether Claude Code reads a
  dot-named skill folder.
