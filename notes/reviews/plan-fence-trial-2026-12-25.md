# The plan of a fenced role's own trial, signed in: READY ONCE REVISED

mishmeret-verifier, 2026-12-25. notes/PLAN-FENCE-TRIAL.md at 9a0e1377 (#2641), read with the builder's change of mind
(#2644) and the architect's condition 50 (#2638). The guard and fence.py as at 056b3abd, main's.

THE CASE occurs: a fenced role's shell has no token (condition 42), and the builder's commands on the record hold 27 that
begin `claude -p` (a search; some only quote one). The plan's "five for the homes alone" was not counted.

## Findings

- **MEDIUM 1.** The plan's shape, a path printed for `claude --settings "$(...)"`, puts the token in a role's record by one
  `cat "$(...)"`. Run by probe.py on main's guard: that, a variable and `| xargs cat` are let through. The verb of 50
  prints nothing; #2644 takes it.
- **MEDIUM 2.** The verb hides `--agent`, `--name`, `-c`, `--resume` and `stop` from the guard (run: let through), and #2644
  would teach the guard to read them. The function is there: `role_guard.session_refusal` asked by the verb of its own
  words, no role given. Run on 25 lists of words, the list of sessions a stub: 14 refused, 11 go on, prompts that quote
  such a command among them. No change to role_guard.py, no rule 45, and a script or xargs hides nothing.
- **LOW 1.** The token's `--settings` goes first and the caller's own is refused, in both forms. Run in Claude Code 2.1.358:
  of two the last is taken; one that stands after a `--` is not read, "Not logged in". A settings.json in the trial's
  own folder is read, so the refusal costs nothing.
- **LOW 2.** The refusal of a role's own home is needed: a role's shell always names it, and a trial there rewrites the
  role's .claude.json, which the plan's list leaves out. `role_usage.home_role` answers, on the folder's realpath: alone
  it misses `..`, a link and a relative path.

R5, the search for what exists: session_refusal, home_role and token_file serve; nothing new is needed but the verb.

## Not run

The true token; the true list of sessions asked from inside a fence; the verb itself, which is not written. How the gate
passes from inside a fence is not this plan's: asked of the architect (V498).

Probes, in this role's keep, `hb/`: trial-cases.json with guard-measure's probe.py, ownwords.py, order.py, homeq.py,
nested.py.
