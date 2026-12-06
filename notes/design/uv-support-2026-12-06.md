# uv support: the design reading (mishmeret-architect, 2026-12-06)

mishmeret-operator's message #45 (21:59:29), for the reviewer: what notes/PLAN-UV-SUPPORT.md (main 0d9c7fa) gets wrong
or leaves open against the code, and the questions the reviewer must answer, put on the Board. Read with main a96ca5a
and uv 0.13.13. No review of this plan was read; none exists yet.

## The case: the mechanisms hold, the symptoms are not on the record

THE RECORD: every shell command of both projects' Claude Code sessions and of pi's sessions on this machine. 1,344
transcripts give 203,827 distinct (command, folder, role) triples, from guard-measure's
`extract.py OUT ~/.claude/projects/<the two projects' folders>* ~/.pi/agent/sessions/*`. The counts below are
regexes over that file, in a scratch folder, not kept.

1. "`uv run pytest | tail` bypasses the check rules". True in the code: `_words` takes off `env`, `time`, `command`,
   `exec` and `timeout N` (role_guard.py:1645-1663), not `uv run`, so `_check_in` reads `uv` as the program
   (:1666-1684). On the record no role has run `uv run`. The first project's roles run pytest as
   `venv/bin/python -m pytest` (10,122 matches), bare `pytest` (2,248) and `python3 -m pytest` (303). None of its
   13,469 pytest commands goes through `uv run`.
   - "uvx / uv run --with bypass uv.lock": 0 by any role. The 6 `uv tool install` runs on the record were sessions with
     no role.
   - Installs outside the lock are done by pip: 15 `pip install` triples by roles (girsa-operator 8, girsa-builder 2,
     girsa-verifier 2, girsa-ui-steward 2, mishmeret-builder 1). The guard reads no pip (grep: no `pip` in
     role_guard.py).
   - uv's writes by roles: girsa-operator's `uv lock` (a version bump), `uv add --dev --no-sync`, and
     `uv pip install --python venv/bin/python` (the shared venv, on the reviewer's word: its b82531b62), all in the
     main clone, its own tree. girsa-architect and girsa-demo-operator ran `uv venv` and `uv pip install` in folders
     outside the project. `uv lock --check` was run by girsa-verifier and girsa-operator.
2. "Worktrees without a manual `.venv -> venv` symlink silently create duplicate `.venv/`". Not on the record: none
   of the first project's 8 trees has a `.venv` folder. The main clone has `.venv -> venv` (its SETUP-DARWIN.md:167).
   EVERY OTHER TREE'S `venv` IS A LINK TO THE MAIN CLONE'S ONE VENV (1.3 GB, `du -sh`). The project runs one shared
   environment, which its operator changes.
3. "land.py does not gate lockfile drift". True: the gate is pytest on the project's sets (land.py:135-141). No
   landing with a drifted `uv.lock` was looked for.

So the plan closes holes in forms the roles do not use. The reviewer asked for it built (#45). Whether the guard part
is built before any role runs uv is Q3.

## Measured here (uv 0.13.13, a scratch project, offline)

- A relative `UV_PROJECT_ENVIRONMENT=venv` resolves against the project's root, not the folder: `uv sync` run from a
  subfolder used the root's `venv` and made none in the subfolder.
- In a tree whose `venv` is a link to another tree's environment, `uv sync` keeps the link and writes through it.
  A package planted in the target's site-packages was uninstalled ("Uninstalled 1 package ... - fakepkg==1.0"). In
  the first project, a builder's `uv sync`, or a bare `uv run` (which syncs), in its own worktree rewrites the venv
  every role and the operator's gate use.

## What the plan gets wrong or leaves open

1. "ALLOW IN OWN WORKTREE: uv sync" REWRITES THE SHARED VENV (measured above). The plan's isolation argument (part
   2's "Critical constraint": a relative name, else "every worktree back at the main clone's venv/") assumes a venv
   per worktree. The first project has the opposite on purpose. The rules depend on which layout is kept (Q4).
2. THE PLAN CONTRADICTS ITSELF ON THE MAIN TREE. Its notice after a landing says "run `uv sync --locked` in main".
   Its guard refuses `uv sync` in the main tree for every role (part 1.3). The main clone is the operator's; its
   `uv lock` and `uv pip install` there, on the reviewer's word, would be refused too.
3. A LOCK WITH THE DOOR OPEN BESIDE IT. `uvx`, `uv tool run` and `uv run --with` are refused "to prevent unreviewed
   packages"; `pip install`, `python -m pip install` and `venv/bin/pip install` do the same job and pass. On the
   record, that job was done 15 times by pip, 0 by uv.
4. THREE PATHS FOR ONE ENVIRONMENT VARIABLE. The pi plan's Phase A reads settings.json's `env`, and A.1 reads `python`
   from the config. This plan adds `MM_UV_ENV` in config.shell, a CLEAN change, and `uvEnv()` in pi_guard.ts, which
   reads the config raw. Claude Code already applies settings.json's `env` to its sessions (the first project's has
   `CLAUDE_CODE_ENABLE_AWAY_SUMMARY` there). One line, `"UV_PROJECT_ENVIRONMENT": "venv"` in the project's own
   settings, reaches Claude Code, and pi through the bridge's settings.json read. It needs no Mishmeret code.
5. A PROXY FOR THE VENV'S NAME. `MM_UV_ENV` is derived from `python` by "the first path part, when it holds /bin/ or
   /Scripts/" (THE GUARD THAT TESTS A PROXY). `tools/venv/bin/python` gives `tools`. A project that names its
   environment says so; it is not guessed from another field.
6. THE UNWRAP BELONGS IN `_words`, NOT `_check_in`. `_words` is shared with `_gated_step_in` (role_guard.py:1685).
   There `uv run git commit` is read too, as `env git commit` is. `uv run`'s valued flags (`--with X`, `--python X`,
   `--directory X`, `--project X`, `--env-file X`, `--group X`, ...) change with uv's versions. A table of them fails
   open on the next one. Reading forward to the first word that is a check, a python or git fails safe for those.
7. THE LOCK CHECK IS ALREADY POSSIBLE. The gate is the project's pytest sets (land.py:140). A test in the project's
   own suite that runs `uv lock --check` (skipped where uv is absent) runs at `commit --tests`, at the landing and in
   the frozen gate after it, with no land.py code. Measured later the same evening on a copy of the first project's
   pyproject.toml and uv.lock (104 packages): `uv lock --check` passes offline in 0.46 s, and in 0.29 s online.
8. A PRINTED NOTICE IS NOT A STEP (PRINTING IS NOT RUNNING). "dependencies changed: run uv sync" is printed in the
   lander's pane. The trees it names are other roles'. With one shared venv there is one sync, the operator's.
9. THE CHECK WRAPPER COMES FIRST. builder-check-wrapper (VERIFIED, LANDED-READY at 11a7996, its LOW 1 being fixed)
   changes the piped refusal's text and adds its rule tags. This plan's line numbers (role_guard.py:1671-1684, 1945)
   are main's before it. A rule built here goes through guard-measure: red with each rule out, and rule 45 on the
   record above.
10. THE RELEASE STEP IS NOT THE PLAN'S. Landing and the pin bump are the operator's procedure (mishmeret-landing,
    mishmeret-push-and-pin), not a builder's step ("self-bump").

## The design recommended

- ENVIRONMENT: the project's settings.json `env` names `UV_PROJECT_ENVIRONMENT`, for both runners (the pi answer's
  bridge reads it). Mishmeret adds no field and no derivation. setup_project.py may write the line when asked.
- GUARD, the part with a reading: `uv run` (and `uv run` under `env`, `timeout`) is taken off in `_words` like `env`,
  reading forward to the program. `uv run pytest | tail` and `uv run git commit` then meet the rules a bare one meets.
- GUARD, the part with a policy, after Q4. Shared venv kept: what writes the environment (`uv sync`, `uv pip install`
  or `uninstall`, bare `uv run`, `uv add` or `uv remove` without `--no-sync`) passes in the operator's main clone and
  is refused elsewhere. What writes the lock alone (`uv lock`, `uv add` or `uv remove` with `--no-sync`) passes in a
  role's own worktree, as an edit of the two files does. A venv per worktree: the plan's rules, the shared links
  removed first.
- INSTALLS OUTSIDE THE LOCK: one rule over the job, judged for every front end the guard reads (`uvx`, `uv tool run`
  and `install`, `uv run --with`, `pip install`, `python -m pip install`), or no rule. Not uv's forms alone.
- LOCK DRIFT: the project's own test in its landing gate, no land.py change.

## Conditions

1. No `MM_UV_ENV`, no CLEAN change, no `uvEnv()`: the variable comes from settings.json's `env`, one home. A test
   starts a pi session through the bridge and reads it in bash.
2. `uv run` is unwrapped in `_words`, reading forward to the program. Tests: `uv run pytest | tail` refused as
   `pytest | tail` is; `uv run --frozen --no-sync python -m pytest ...; git commit` refused as the bare form is;
   `uv run git commit` judged as `git commit`.
3. The environment rule follows Q4's answer, and a test plants the shared layout (a worktree's `venv` a link to the
   main clone's) and refuses `uv sync` there to a non-operator.
4. The operator's main clone is not refused what its environment needs (the record's `uv lock`, `uv add --no-sync`,
   `uv pip install` there), or the plan says, with the count, that the operator loses it.
5. The install rule covers pip's forms with uv's, or is left out. Rule 45's count on the record is given for it: the
   15 pip triples above are what it would refuse.
6. No land.py lock gate and no printed notice. The lock check is a project test, documented for a uv project.
7. Built after the check wrapper lands, through guard-measure; its line numbers read again then.

## Questions for the reviewer (put on the Board)

- Q3, Board #19 (http://127.0.0.1:8451/): build the uv guard now (after pi, as ordered), or when a role first runs
  `uv run` (none has: 0 of 13,469 pytest runs)? Recommended: B, the environment line and the unwrap now, the uv
  rules when a role first runs uv. DECIDED: A, all of it, after pi, so the uv rules are built in this piece. Option
  A's text read "build the whole plan after pi, as you ordered". Two of this answer's conditions replace parts of the
  plan with what exists:
  - condition 1: settings.json's `env` in place of `MM_UV_ENV`, the CLEAN change and `uvEnv()`;
  - condition 6: a project test in place of land.py's lock gate and its notice.
  #19 asked when, not these. DECIDED, Board #21 (answered in this role's pane, "A.", 2026-12-06 22:42; the item
  withdrawn with it recorded): both conditions stand. So there is no `MM_UV_ENV`, no CLEAN change, no `uvEnv()`,
  and no land.py lock gate or notice.
- Q4, Board #20: the first project's worktrees share one venv (each `venv` a link to the main clone's), and uv in a
  worktree writes through the link (measured). Keep one shared venv, changed by the operator alone (A, recommended),
  or give each worktree its own venv, as the plan assumes (B)? DECIDED: A.
  - What writes the environment passes in the operator's main clone and is refused elsewhere: `uv sync`,
    `uv pip install` or `uninstall`, bare `uv run`, and `uv add` or `uv remove` without `--no-sync`.
  - What writes the lock alone passes in a role's own worktree: `uv lock`, and `uv add` or `uv remove` with
    `--no-sync`.
  - Conditions 3 and 4 hold as written.
  - README.md:119 says "`uv add`, `uv lock` and `uv sync` change only the role's own worktree". It changes with the
    build: `uv sync` becomes the operator's, in the main clone.

## What risk remains

- A role can still change the shared venv by other means than uv (pip, a script). The rule stops uv's ordinary forms,
  not a determined path (README, "Limits").
- `uv run` flags read forward: a flag whose value is a check's name (`--with pytest`) is read as the check. That only
  adds a refusal (a fail-safe), and `--with` is refused anyway.
- Not measured: Claude Code's settings `env` reaching its Bash tool (taken from the setting's documented purpose);
  Linux, Windows.

## Considered, not recommended

- `MM_UV_ENV` from `python` (the plan): a guess at a name the project can state, and a third path for one variable.
- A land.py lock gate: a second gate beside the project's own, for one tool.
- A venv per worktree without asking (the plan's assumption): it changes how the first project works. Its disk cost
  is unmeasured; uv clones from its cache on APFS.
