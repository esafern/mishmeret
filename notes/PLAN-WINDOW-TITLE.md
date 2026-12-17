# The roles' window: the project's name in the terminal's title and the tmux window

## The case

The reviewer, in mishmeret-operator's pane (2026-12-17 08:50-08:58; #1201, #1202, #1205): "the window name should say
Mishmeret (tmux). do that in agents.sh"; "the bottom left says mishmeret in bright blue, which is fine. the outer
window still says Claude Code (tmux) in grey. that should change", "same for girsa", "same for norm"; on a screenshot
of the operator's hand fixes, "looks good as per the screenshot". In mishmeret-builder's pane (09:02), on the two
questions #1202 and #1205 left open: "use (tmux) the way Mish has it. yes, create a nickname for projects that are too
long - so use Norm everywhere except the outer top title in grey, which has the full proj. name".

TODAY, read by mishmeret-operator (#1201, #1202): agents.sh makes the roles' tmux session in term.sh's term_new, and
sets neither a title nor a window name. The window takes the running program's name, "claude" (tmux's
automatic-rename): mishmeret:0, girsa:0 and norm:0 each read "claude". tmux sets the outer terminal's title only with
`set-titles on`, which the config's tmux_conf leaves off, so iTerm2 keeps "Claude Code" and shows "Claude Code (tmux)",
"(tmux)" being iTerm2's own job name. The operator's hand fixes (set-titles on, set-titles-string, rename-window) are
lost when a session is made again. The third project's `project` is "sefaria-citation-normalizer", too long for a
window name; the reviewer calls it Norm.

THE PROTOTYPE (a copy of term.sh with item 2's three lines after the respawn; term_new run on a private tmux 3.8
server, TMUX_TMPDIR its own, TMUX unset, killed after; MM_PROJECT "sefaria-citation-#normalizer", MM_NICKNAME "Norm";
then `sleep 3` typed into the pane): `show-options -t ex set-titles` "on", the server's global set-titles still "off";
the session's set-titles-string `"sefaria-citation-##normalizer"`, expanded `#{T:set-titles-string}` to
"sefaria-citation-#normalizer"; the window `#W` "Norm (tmux)", automatic-rename 0, while the pane ran `sleep`. The
config's tmux_conf (~/.tmux-agents.conf) sets neither set-titles nor allow-rename.

## The design

1. A NICKNAME. The config gains an optional `nickname`: the project's short name, shown wherever the project is named
   to a person, but the terminal's title. Absent, the project's name. config.py's FIELDS and OPTIONAL gain it, and
   its shell lines gain MM_NICKNAME, the nickname or else the project.
2. THE SESSION, IN term_new (tmux only). After the session is made, three settings of that session alone:
   `set-option -t SESSION set-titles on`, `set-option -t SESSION set-titles-string <the project>` (the full name; tmux
   reads `#` in it as a format, so each `#` is written `##`), and `rename-window -t <its first pane> "<the nickname>
   (tmux)"`, which also turns automatic-rename off for that window. The status bar's session name (tmux_session, the
   blue "mishmeret" at the bottom left) is unchanged: the reviewer called it fine.
3. EVERYWHERE ELSE THE PROJECT IS SHOWN, THE NICKNAME: the Board page's title (board_server.py, "<nickname> Board"),
   and the four alerts' titles (agents.sh :150 and :322, agents-morning.sh :93 and :241). The project's name stays
   where it is an identity, not a label: the Board's `projects` keys and a message's sender (board.py :1092),
   expiring.py's calendar host, the history tab's target (board_server.py :599), the ref hook's and the time check's
   comments.
4. WEZTERM: untouched. Its window is a workspace named by the session; it has no counterpart asked for.
5. DOCS: docs/REFERENCE.md's config table gains `nickname`; the terminal section says what the session sets.

## Files

mishmeret/config.py, mishmeret/term.sh, mishmeret/board_server.py, mishmeret/agents.sh, mishmeret/agents-morning.sh,
docs/REFERENCE.md, tests/test_term.py, tests/test_config.py, and the Board page's title test where it is.

## Tests

- term_new under the tmux stub: the three calls, in order, after the respawn; a project name holding `#` written `##`.
- On the private tmux server (the existing V144 test's form): after term_new the session's set-titles is on, its
  set-titles-string the project, and the window's name "<nickname> (tmux)" - still so after respawn-pane.
- config's shell lines: MM_NICKNAME the nickname, and the project with none; a nickname not text refused.
- The Board page's title the nickname, and the project's with none.
- Each shown red with its line taken out.

## Not done, named

- Sessions already running keep their names until made again (the operator's hand fixes hold till then). Each project
  takes it at its next start after its pin moves past the landing; Norm's config needs `"nickname": "Norm"` then (its
  operator's).
- Measured on macOS's iTerm2 alone; another terminal may show the title otherwise.
