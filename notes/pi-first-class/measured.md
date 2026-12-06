pi 1.8.0, interactive in a private tmux server (-L mmprobe), fake provider; probe.ts beside this file. 2026-12-06 ~23:47.
- presence written at session_start (sid, file, pid = pi's own, comm "pi"); busy at agent_start; idle at agent_settled
  (aborted false, ctx.isIdle() true there); turn_end fires between turns of one run (2 in the tool-call run).
- agent_end's messages carry the last assistant text ("Work done.\nThe session is ready to clear and exit.").
- request seam: a timer (500 ms) started in session_start, holding that ctx: words in the editor ("half typed words")
  held a command request 3 ticks; cleared (C-u), sent next tick. A close while busy (bash sleep 4) seen idle:false 6
  ticks, done 0.5 s after agent_settled.
- sendUserMessage("/finish-and-exit", {expandPromptTemplates:true}) with --prompt-template cmds/finish-and-exit.md:
  the provider got the file's text as the user message.
- sendUserMessage("/new", expand) is NOT pi's /new: it reached the model as text. An extension command
  (mishmeret-new: waitForIdle, newSession()) sent the same way: session_shutdown reason new, session_start reason
  new with a new sid and file; newSession returned {cancelled:false}; the old timer cleared, the request taken once.
- --append-system-prompt SYSPROBE-LINE in the system message before and after the new session (the new session's
  only user message the one sent after it).
- close: ctx.shutdown() -> session_shutdown reason quit, presence removed, pi exit rc 0.
- a request naming an old sid: dropped as stale.
- `--model opus`: footer "(anthropic) claude-opus-5-5 • medium", "$0.000 (sub)" - the Claude subscription (auth.json:
  anthropic, oauth). The agent files: 4 of 4 here `model: opus`.
