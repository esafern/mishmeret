# A project set up by setup_project.py runs agents.sh, and its agent files link the skills (#580, #510)

The reviewer's Board #77 A (2026-12-15 15:13): the Norm fix, with the link step (#510) in the same piece, right after
the wrapper hole's build goes to the verifier. Branch `builder-norm-fix`, from main 2718217.

REVISED on mishmeret-verifier's READY ONCE REVISED (#624; notes/reviews/norm-fix-2026-12-15.md, 690d669): HIGH 1,
agents.sh refuses a config with no sessions part, so the scripts alone left the case open - items 2a and 2b and
their tests; MEDIUM 1, a root script beside a kept old shim ends silently - item 2's condition and a test row; NIT 1,
Norm's b330abc is its pin, a Mishmeret commit, and the base is 2718217.

## The case

- #580 (norm-operator's, relayed by the reviewer, checked by mishmeret-operator on main): a project set up by
  setup_project.py cannot run agents.sh or the watch. mishmeret/project_shim.py, the shim's helper it writes, has
  no `--sh` mode; Mishmeret's own .claude/mishmeret_shim.py has it (main(), line 225), and so does the first
  project's hand-made shim. setup_project.py writes no root agents.sh or agents-morning.sh: it names agents.sh only
  in two comments, on pi_start's line (lines 28, 237). So Norm (pinned at Mishmeret's b330abc) has no agents.sh.
- And (the verifier's HIGH 1): agents-lib.sh:17 runs `config.py --shell` first, which needs the sessions part -
  tmux_session, tmux_conf, transcripts, agent_files, launchd_prefix, state_dir, night, all or none (config.py's
  PARTS) - and with it each role's drawing keys (DRAWN). setup writes a guard-only config; Norm's has none of the
  seven, and `config.py --shell` on it says "this project's config has no sessions part" (rc 1).
- #510 (norm-operator's, through the reviewer, checked by mishmeret-operator): setup_project.py writes each Claude
  Code role's agent file with a start line that lacks the shipped skills' link step. Lines 122-124 write `cd <tree>
  && claude --agent <role> --name <role>`, while the printed start step (lines 232-236) is `cd <tree> && { python3
  .claude/link_skills.py; claude --agent <role> --name <role>; }`. A role started from its agent file's line
  does not relink `.claude/skills/`, so after a pin move its skills point to the old pin. Norm's operator was
  started that way on 2026-12-14; no harm yet.

## The build

1. project_shim.py takes the `--sh` mode: `main(argv)` = `--sh NAME OLD ARGS...`, run by `/bin/bash` from the
   pin's `mishmeret/NAME` with ARGS after the same checks (the pin's tree, this project's config set, MISHMERET_AS),
   and `if __name__ == "__main__": sys.exit(main(sys.argv[1:]))`. It is .claude/mishmeret_shim.py's main() less
   its visitor hint (project_shim.py has no visitor mode). Without `--sh`, its usage and exit 2. A missing pin
   gives its sentence and exit 1, as a command's.
2. setup_project.py writes the root `agents.sh` and `agents-morning.sh`, each `exec python3 "<root>/.claude/
   mishmeret_shim.py" --sh NAME NAME "$@"` with the root found from the script's own folder (as Mishmeret's own
   root scripts), mode 0755. ONLY WHEN THEY CAN RUN: the pin has `mishmeret/<NAME>`, the config the project keeps
   after this run has the sessions part, and the shim it keeps after this run is project_shim.py's (MEDIUM 1: an
   old shim given `--sh` exits 0 and prints nothing). Else each is not written, and the reason is said. A project's
   own file of that name is never replaced: it is KEPT and said.
2a. `--sessions` (new; off by default, the guard alone stays as it is): the written config gains the sessions part
   and each role its drawing keys. The values: tmux_session the project's name; launchd_prefix `com.<project>`,
   never `com.mishmeret` (the same label is the same plist: a project's --install-watch would replace Mishmeret's own
   watch); tmux_conf `~/.tmux-agents.conf`; transcripts `{"claude": "~/.claude/projects"}`, and pi's folder when a
   role is `:pi`; agent_files `.claude/agents/{role}.md` (what setup writes); state_dir `.night`; night the required
   knobs at Mishmeret's own values. Each role: `short` its name past the project's prefix (else its name),
   `colour` from a fixed list in turn, `tmux` true, `corner` false and the page colours "" (no Board part: no
   corner to draw). The config is checked by the pin's config.py before it is written, as now.
2b. A KEPT CONFIG WITH NO SESSIONS PART, given `--sessions` (Norm's case): never replaced; setup prints the part and
   the roles' keys it would add, as JSON to paste, from the same function as 2a, and that a role with `tmux: false`
   is not started by agents.sh (Norm's two roles are).
3. #510: each Claude Code role's agent file names the start line the printed step gives, `cd <tree> && {
   python3 .claude/link_skills.py; claude --agent <role> --name <role>; }`, where the pin has the linker; without
   it, the line as now. The linker is decided before the files are made, from the pin the project keeps (its
   config's, else this run's). A pi role's line is unchanged: it passes its skills by path.
4. The docs: docs/REFERENCE.md's "The guard alone" lists the two scripts, and that the agent file's line links the
   skills; the docstring of setup_project.py says the same.

## The tests (tests/test_setup_project.py)

- The written project's agents.sh, run by bash, runs a placeholder tree's `mishmeret/agents.sh` (MISHMERET_TREE)
  with its arguments, the project's `.mishmeret/config.json` as MISHMERET_CONFIG and `agents.sh` as MISHMERET_AS -
  through the written project_shim.py. The same for agents-morning.sh. The written shim without `--sh`: usage, 2.
- THE REAL CONFIG READ: with `--sessions`, the pin's own `config.py --shell` on the written config exits 0 and
  gives MM_SESSION the project's name and MM_LAUNCHD_PREFIX `com.<project>`; without it, the config is guard-only,
  as now, and no root script is written (said).
- The two scripts are written executable; a project's own agents.sh is KEPT; a pin without the script writes none;
  a kept old shim (main's project_shim.py) writes neither, and says why (MEDIUM 1).
- A kept config with no sessions part, given `--sessions`: kept byte for byte, the part printed; pasted into the
  config, `config.py --shell` exits 0.
- Each Claude Code role's agent file holds the printed step's start line, link step included; with a pin that has
  no linker, neither has it; a pi role's file is as now.
- Each new test is shown red with its rule taken out (mutation rows, notes/test-audit/).

## BUILT (READY at e0bf43b, #631; its LOW 1 and LOW 2 folded in)

- project_shim.py: main(), `--sh`, as planned. setup_project.py: `--sessions`, sessions_part() (the tmux session
  and launchd prefix a slug of the project's name - "The Book" gives `the-book`, `com.the-book`; a role's short name
  past `<slug>-`, else its name), root_scripts() (the three conditions, each reason said; the part to paste for a
  kept config; a `tmux: false` role named; LOW 1, the missing Board part said with the watch it stops), the state
  folder's `.gitignore` line (LOW 2), the agent file's start line the printed one, the linker decided first from the
  kept pin. docs/REFERENCE.md's "The guard alone".
- Tests: tests/test_setup_project.py, the new test_sessions_give_the_project_an_agents_sh_it_can_run, and the agent
  line in the first test. 4 passed.
- Mutations: notes/norm-fix/mutations.json, 15 rows, all RED under tests/test_setup_project.py; n15 (the linker from
  this run's commit) was GREEN first and is pinned by the test's kept-older-pin case.
- Checked by hand on a scratch project: `--sessions --write` writes both scripts executable, the real `config.py
  --shell` on its config rc 0 (MM_SESSION=norm, MM_LAUNCHD_PREFIX=com.norm).

## The round (mishmeret-verifier's NOT YET on a0073f8, #639; notes/reviews/norm-fix-2026-12-15.md)

- HIGH 1, the printed step locked the project out: Norm's roles have `colour: ""`; `tmux: true` set as said gave a
  config the pin refuses, every hook failing closed, and the next run still wrote agents.sh. Now: (1) each
  `tmux: false` role's keys are printed - `tmux: true` and a colour (its own, else the list's); (2) root_scripts()
  reads the kept config with refused() and writes neither script on a refusal, saying it; (3) the test runs that
  config (refused, `roles[0].colour must be a colour`, no script) and the printed keys; (4) the operator's steps
  above name the colour and the check outside the guard.
- LOW 1: a project's name giving `com.mishmeret` or no letters at all is refused with `--sessions`, said; test rows.
- Mutations: 18 rows, all RED (n9 re-pointed to the printed keys; n2, n14 moved; n16-n18 new).

## Mended 2026-12-26: a project with no Board part started no role (mishmeret-verifier's MEDIUM, #2782)

THE CASE: a project as this setup leaves it, `bash agents.sh`: "role_sessions.py failed (rc 1) - nothing started", over
"this project's config has no board part". Since e83dca38 (12-24) role_sessions.py imports board.py, for a role's name,
and board.py read the config's `budget` at its import. No live project met it: the three have a Board part.
THE MEND: board.py takes 100 for the percent where the config has sessions and no budget; with no Board nobody is told
of it. With neither part (the guard alone) it stops at its import with its sentence, as before (tests/test_config.py).
THE TEST is the case: the project that the setup wrote, its own agents.sh as a start, a start by name, `--resume` and
`--restart`. The test of this piece stopped at `config.py --shell`, so nothing saw it. Rows n19, n20.
Beside it, a test's own: tests/test_shipped_skills.py sets the report's BRIEFS, which it had read at its import, under
whatever config the first test file to import it had; with tests/test_own_project.py before it, it was red (its LOW).

## Left, said

- A project set up before this keeps its shim, its agent files and any root scripts of its own: setup_project.py
  never replaces a project's file. Its rerun says KEPT for the shim ("it differs from mishmeret/project_shim.py")
  and the agent files. Norm's operator: copies the new project_shim.py over `.claude/mishmeret_shim.py`; pastes the
  sessions part setup prints (`--sessions`) into its config, and each role's keys it prints - `tmux: true` WITH A
  COLOUR (a tmux role with `colour: ""` is a config the pin refuses, and every hook fails closed on it); checks the
  edited config with `config.py --shell` from the reviewer's terminal, outside the guard, before any session runs on
  it; reruns setup with `--sessions --write` for the two scripts; fixes the agent files' start lines by hand (or
  removes them and reruns). The notice to the operator names each step; none is automated.
- The Board part (board_dir, board_port, page_order, budget) is not written: agents.sh does not need it. A project
  that wants the page adds it, and its roles' corners, by hand.
- The watch's install (`agents-morning.sh --install-watch`) is the operator's step, in the mishmeret-sessions
  skill; setup does not print it.
