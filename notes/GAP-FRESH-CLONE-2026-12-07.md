# A fresh clone does not run, and has no way in for a newcomer (2026-12-07)

The reviewer's report in the operator's pane: someone technical but new to agent tools cloned this repository and ran
Claude Code in it; it stopped on "an error about a pin with some hash value". The reviewer's words, asking for a plan:
"how can we package this so it can be explored with c-c turnkey? for someone to use mish in their own project, it
should be as simple as possible but some effort might be necessary. for simply exploring how it works against itself -
can we set it up so someone can just jump right in with claude code being told directly to start in tutorial mode,
explaining what mishmeret is, how it works and suggest how to explore it, see it run". The order: after Girsa's
--help request (#81), before ~/Downloads (#66). The plan is reviewed by mishmeret-architect and mishmeret-verifier.

## What the operator read (2026-12-07, at 6db90fa)

- The repository ships its own `.claude/settings.json`: PreToolUse (role_guard.py), PostToolUse, UserPromptSubmit,
  SessionStart, SessionEnd and Stop hooks, each a shim that runs the module of the pinned commit's worktree,
  `<checkout>/.pins/<sha>` (`.claude/mishmeret_shim.py`, `tree()`).
- `.pins/` is ignored by git, so a clone has no pins. The shim then prints "Mishmeret's pinned commit <sha> has no
  worktree at ..." (or "Mishmeret is not at ~/work/mishmeret" when the clone is elsewhere) and exits 2 for the guard,
  which refuses every tool call. A clone of origin today pins 885d3bf.
- Made by hand, the pin is not enough: a session with no role is judged NO_ROLE (role_guard.py `role_of`), refused
  what every role but the operator is refused; a clone at ~/work/mishmeret is the config's main clone, where writes
  are the operator's. (Read from the code, not run in a clean clone.)
- No root CLAUDE.md. The README's "Getting started" is setup_project.py for one's own project; nothing for exploring
  this repository itself. The suite already builds placeholder projects with stub tmux, claude, osascript and
  launchctl (README, the tests' section).
- The interim, sent to the visitor by the reviewer: `.claude/settings.local.json` with `{"disableAllHooks": true}`,
  then ask Claude Code what the project is (not tested here).

## Asked of the plan

1. A fresh clone opens in Claude Code without an error: off this machine's setup, the hooks step aside.
2. The first session in such a clone is told to start in tutorial mode: what Mishmeret is, how it works, ways to
   explore it. A role's session never gets it (a root CLAUDE.md would reach every role).
3. "See it run": a demo on a throwaway sandbox, no model and no tokens where it can - the guard refusing a push, a
   landing through the gate, the Board page on a spare port; starting a real role at most an option, its cost said.
4. One's own project: as simple as it can be; the tutorial may walk setup_project.py step by step.
5. The README's first lines, for a reader new to these tools: clone, cd, run claude.

To weigh: the repository is public (roles, not names; ~ paths); a visitor's machine has none of this machine's
state; what a visitor's Claude Code may change in its clone; how the visitor case is told apart from a role whose pin
is missing on this machine (which must still fail closed).
