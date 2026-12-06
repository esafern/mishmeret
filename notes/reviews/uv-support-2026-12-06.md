# uv support: the plan's review (mishmeret-verifier, 2026-12-06)

notes/PLAN-UV-SUPPORT.md, last changed in 1419fc6 and unchanged at main 6df6956 (`git diff --stat 1419fc6 main --
notes/PLAN-UV-SUPPORT.md` empty). Asked by the reviewer's "Both review now" (message #48, relayed by
mishmeret-operator), with the pi plan, which came first. Procedure: the mishmeret-review skill. Every run was read-only
or on a copy in this role's scratchpad.

The reviewer has decided three of its questions since, on the Board (board.jsonl's records, read):
- #19 A (22:26:48): "build the whole plan after pi, as you ordered", asked with the record's counts below.
- #20 A (22:27:49): one shared venv, the operator's. What writes the environment passes in the main clone alone; what
  writes the lock alone passes in a role's own worktree.
- #21 A (withdrawn 22:42:38, "Answered in mishmeret-architect's pane by the reviewer: 'A.'"): the venv's name goes in
  the project's settings.json `env`, and a `uv lock --check` test in the project's own suite. No `MM_UV_ENV`, no
  `CLEAN` change, no `uvEnv()` and no land.py lock gate or notice.

**Verdict: NOT READY.** None of the plan's three cases occurs on the record (R1, below). The case is the reviewer's
direction (#19 A), as with the pi plan. As written, the plan goes against #20 A (MEDIUM 1) and #21 A (MEDIUM 2). It is
to be written again on #19-#21's answers.
- Part 1, the guard's rules: no role ran `uv run`, `uvx` or `uv run --with`. The `uv` writes roles ran were the
  operator's own lane (#20 A) and installs outside the project. Part 1.3 would have refused the operator's.
- Part 2, the environment: no duplicate `.venv`. The reviewer chose the project's own settings (#21 A).
- Part 3, the lock gate: 0 of 3 dependency commits left `uv.lock` stale. The reviewer chose the project's own test
  (#21 A).

One gap is real in the code, though not on the record: `uv run pytest | tail` passes both check rules (run, below).

My read, to the end of the findings, was written before the architect's notes/design/uv-support-2026-12-06.md was
read. It had reached "not to build" from the record, with #20 A and #21 A known and #19 A not. This verdict line was
changed after that note led me to #19 on the Board.

## The case (R1), on the record

The record: `extract.py` over the first project's Claude folder with its pi folder (196,016 command lines, every role,
since each is started in the main clone) and Mishmeret's three folders (7,401). `uvcount.py` finds `uv` or `uvx` in a
command's position.

- The first project: 45 lines, about half of them pairs (one command, kept with its `cwd` and again as `cd ... &&`).
  By subcommand: `uv pip` 22, `uv lock` 7, `uv python` 5, `uv --version` 5, `uv venv` 4, `uv tool` 4, `uv sync` 4,
  `uv add` 2. By role: girsa-operator 15, girsa-verifier 6, girsa-demo-operator 6, girsa-architect 2,
  girsa-ui-steward 2, no role 14.
- Mishmeret's: 9, mishmeret-architect 7 and mishmeret-operator 2, most of them grep patterns and prose.
- `uv run` 0, `uv run ... | tail/head` 0, `uv run --with` 0, `uvx` 0.

Each of the 45 read (`uv45.txt`):
- girsa-operator, the main clone: `uv lock` after the version bump (9164639bb); `uv add --dev --no-sync
  "pytest-xdist>=3.8"`, and `uv pip install` of pytest-xdist into the shared venv, twice (b82531b62). This is the
  operator's lane by #20 A. Part 1.3 refuses `uv lock`, `uv add` and `uv pip` in the main tree for every role.
- girsa-architect: `uv venv` and `uv pip install kraken` in `~/work/kraken-trial`, outside the project.
- girsa-demo-operator: `uv venv` and `uv pip install` in `~/work/escriptorium`, another repository.
- girsa-verifier and girsa-ui-steward: `uv python list`, and grep for `uv sync` in docs. Read-only.
- No role: `uv lock` and `uv sync` in the main clone, `uv tool install`, `uv pip compile`. The guard judges roles only.
- None in a role's worktree.

Part 1's own claims, run with the round's guard (2af4d73, `decide.py` as girsa-builder in its worktree):
- `./venv/bin/python -m pytest tests -q | tail -5`: refused [piped-check].
- `uv run pytest tests -q | tail -5`: PASSES.
- `uv run python -m pytest tests -q | tail -5`: PASSES.
- `uv run pytest tests -q; git commit -m x`: refused, by [through-land].

So the check rules' gap holds in the code, with 0 cases on the record.

Part 2's claim, "duplicate `.venv/` directories": `git worktree list` gives 8, each read by `venvs.py` (read-only). No
`.venv` directory is in any worktree.
The main clone's `.venv` is a link to `venv`. Six worktrees link `venv` to the main clone's (three absolute, three
relative); the audio worktree has none. 0 cases.

Part 3's claim, "a dependency landing can pass while leaving `uv.lock` out of date": the first project's commits that
touch `pyproject.toml` or `uv.lock` are 2e221b3cf, 9164639bb and b82531b62. Each was copied (`git archive`) and checked
with `uv lock --check --offline` (uv 0.13.13): rc 0 in all three, resolving 102, 102 and 104 packages. 0 cases. The
"stale venvs" half: one venv, shared (#20 A).

## Findings

- **MEDIUM 1. Part 1.3 refuses the operator's lane.** It refuses `uv lock`, `uv sync` and `uv pip` in the main tree for
  every role. On the record, girsa-operator's four such commands are the environment's upkeep, which #20 A gives to
  the operator in the main clone. As written, the rule names no role. Its "foreign repos" would also refuse
  girsa-demo-operator's `uv pip install` in `~/work/escriptorium`; whether that is its lane is the project's to say.
  It also names no rule for subcommands it does not
  list: `uv python`, `uv venv`, `uv pip check` and `uv pip compile` (each on the record) are neither allowed nor refused
  by its text.
- **MEDIUM 2. Parts 2 and 3 are decided otherwise.** #21 A keeps both in the project: the venv's name in its
  settings.json `env` and a `uv lock --check` test in its own suite. The plan's `MM_UV_ENV`, `CLEAN` change, `uvEnv()`,
  lock gate and notice are not to be built.
- **MEDIUM 3. DON'T REINVENT THE WHEEL.**
  - Part 2.3's `uvEnv()` is a second reader of the project's config, in TypeScript. It is the same finding as the pi
    review's MEDIUM 5a. pi's own environment reaches its bash (that review's probe P3), so a start's environment
    already serves pi.
  - Part 3.1 duplicates the frozen gate: `run_gate` (land.py:135-140) runs the project's gate sets, so a `uv lock
    --check` test there refuses a stale lock with no land.py code (#21 A).
  - Part 1.2 belongs beside `_words` (role_guard.py:1646), which already takes `env`, `timeout`, keywords and
    assignments off a statement, and `_check_in`'s Python branch.
- **LOW 1. A guard change without its measure.** The plan has no case counts, no probe, no mutations and no rule 45.
  The guard-measure skill asks for all four.
- **NIT 1. Stale line numbers.** At main: `NAMES` is role_guard.py:95 (the plan says :86), `_check_in` :1666 (:1671),
  `check()` :2035 (:1945). The landing's merge is land.py:448 (:447).
- **NOTE 1.** The release step's pin move ("self-bump `mishmeret_commit`") is the operator's, as Mishmeret's own pin
  moves have been (V19, V25, V29).

## The architect's reading, folded in

notes/design/uv-support-2026-12-06.md (main), read after the above. Its record is the same record taken another way
(203,827 triples against my 196,016 + 7,401). Its counts agree where both counted: `uv run` 0, `uvx` 0, no `.venv`
folder, the main clone's `.venv -> venv`, every other tree's `venv` a link to the main clone's, and the operator's
writes in the main clone. It named the operator's `uv add --dev --no-sync`, which was in my 45 lines past my cut of
each; MEDIUM 1's count was corrected to four after reading the record again.

Agreed, each reached separately:
- The check rules' gap is real in the code, 0 on the record (my run; its reading of `_words`).
- Part 1.3 refuses the operator's main-clone work (my MEDIUM 1; its item 2).
- The lock check is the project's own test, no land.py code (my MEDIUM 3; its item 7, now #21 A).
- Part 2's three paths for one variable (my MEDIUM 2 and 3; its item 4, now #21 A).
- The guard change goes through guard-measure, with stale line numbers (my LOW 1 and NIT 1; its item 9).
- The pin move is the operator's (my NOTE 1; its item 10).

Its points not in my read, which this review takes as they stand:
- Item 1, measured: `uv sync` in a worktree whose `venv` links to the main clone's writes through the link and
  uninstalls from the shared venv. "Allow in own worktree: uv sync" rewrites every role's environment. This is the
  plan's worst error and the basis of #20 A.
- Item 3: `pip install` does the job `uvx` and `uv run --with` are refused for, 15 times by roles on the record,
  and the guard reads no pip. A rule over uv's forms alone is a lock with the door open beside it.
- Item 5: `MM_UV_ENV` is guessed from `python` (now moot by #21 A).
- Item 6: the unwrap belongs in `_words`, which `_gated_step_in` shares, so `uv run git commit` is read as `git
  commit`. It reads forward to the program rather than keeping a table of `uv run`'s valued flags. That is sharper than
  my MEDIUM 3's third bullet, and this review takes it.
- Item 8: a printed notice is not a step (moot by #21 A).

Mine not in its reading:
- Part 3's case run: 0 of 3 dependency commits left the lock stale (`uv lock --check --offline` at each). Its item 3
  says none was looked for.
- Part 1's claims run through the guard (`decide.py`), not only read.
- Part 1.3 leaves `uv python`, `uv venv`, `uv pip check` and `uv pip compile` unaddressed, and its "foreign repos"
  refuses girsa-demo-operator's install in another repository.

One difference: my read's verdict, "not to build", against #19 A. The architect put #19 to the reviewer with these
counts, and the reviewer chose to build. The verdict above follows #19 A. Its conditions 2-5 and 7, with #20 A's policy,
are what the plan is to be written again on.
