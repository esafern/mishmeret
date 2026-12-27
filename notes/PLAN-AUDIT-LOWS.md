# Plan: the audit's smaller findings that reach something, and those left on the list

mishmeret-builder, 2026-12-27. One small piece, the rest of the audit of 2026-12-27 (the operator's #2896: "the rest of
the audit's list goes to your small items"; the reviewer's word relayed there, to go on with its findings). The forms are
on the Board alone (#2157) until this is on main and the projects' pins have moved, so this plan names kinds. Reviewed:
READY ONCE REVISED (#2941), one MEDIUM and five LOW, answered below. The build: READY TO LAND (#2944), its LOW and two
NITs taken before the landing.

## The case

The audit's first three findings are on main (PLAN-TREES-AND-NAMES.md). Nine LOWs were left, each with several parts.
None of the parts below was found in use on the record, so each was ranked by what it would allow (the guard-measure
skill, step 2): one that reaches a secret, the reviewer's own answer, the live sessions or the guard itself is built, the
rest is listed. One item is not the audit's: land.py's words, which sent two roles to the wrong cause today (#2937).

COUNTED on 359,295 commands of the three projects: a copy with the archive flag, a script's name in capitals, a `CDPATH`,
a fetch that reads its refs from its input: none. A program's name in capitals: 25 matches, each read, all of them a
heredoc's tag or a word in a text. The pins: 344, each holding the commit it is named for.

## What to build

1. The secrets' rule reads a word as the shell does in two more ways of writing one. A brace list is read only outside
   quotes, and to 4,096 choices at most; the readers of a git command's folders keep no such limit, as before.
2. The secrets' rule is asked of each tool that can carry a file: those that a project's `guard.tools` grants, and the
   one of PASSES that publishes. Each short string of its input is compared with the listed paths. A message still goes
   when a neighbor's list cannot be read, as before.
3. A call that the guard cannot parse is refused. It had been let through (the fix that Board #131 A queued).
4. `[worktree-copy]` reads cp's archive flag.
5. `[tmux-live]` reads each of tmux's own commands, not the first alone, on a line and on the lines that continue it
   (`_tmux_calls`), and the option that ends every session but the one named.
6. The Board's server sends one more header with each answer.
7. `setup_project.py` says so when a project's settings turn every hook off, or give the guard some tools alone.
8. land.py: where the verifier's newest word names a commit of the branch and its change no longer matches, the refusal
   says that word, the reason, and what to do. It had said that no verdict was typed.

## Not built, and why

- A listed path with a blank in it: no config lists one, nor does a listed folder hold one. It was in the prototype and
  came out at the review.
- git that fails, read as no repository: the command's own git fails too, which leaves the file tools; the audit's fix
  would refuse a clone and its first command in one line.
- Programs and scripts named in another case: none on the record, a mistaken agent does not type one, and a deliberate
  one has the ways that README's Limits name. The push hook and land.py's role check stand behind some.
- A pin made by hand at another commit: none of 344.
- The smaller git shapes (the audit's LOW 9): one is stopped by git itself, one by the landing rule where a project has
  one. A folder just made and git run in it is a shape that roles do type, 44 on the record; what git does there is
  the fence's (#157 A). `GIT_INDEX_FILE` has a proper use: 87 commands on the record name it, nearly all for an index of
  their own in scratch.
- The audit's opinion that a role inside its fence can delete the shared repository's objects: the fence's, not this
  piece's; what was pushed is on the remote.
- setup_project.py's unquoted paths, and a `.claude` that is a link: no project has either.
- Who caught a miss: the row can say it (`--of`, `--reviewers`), and the roles do not use it. That is for the briefs, the
  operator's.
- A faster guard: 966 of the longest recorded commands through every rule took 7.3 CPU seconds at most, 11 of them over
  3; the limit is 12.

## What it costs

Old guard against new, the three Bash rules changed, on each recorded command that holds a quote, an escape or a brace,
copies with an `a` among its options, or names tmux and a kill: 280,653 (the first project's 231,097, ours 46,233, the
normalizer's 3,323). None differs, no fault, the slowest 2.8 s, and 2.9 s before.
THE FIRST MEASURE HID THE MEDIUM: it asked the secrets' rule only of commands that name a listed place, 4,017 of them,
and none differed. Three of the first project's recorded commands hold a long quoted JSON, and the prototype read each
of its braces as a list: 12 s and over 0.6 GB, then refused. Now 0.4 to 0.6 CPU seconds and 44 MB, and they pass.
Item 2, by the verifier: 1,732 recorded calls of the tools it asks, none refused, the slowest 0.08 s. Item 3 is not
measured on the record, which holds no call that failed to parse.

## Files

- `mishmeret/role_guard.py`, `mishmeret/board_server.py`, `mishmeret/setup_project.py`, `mishmeret/land.py`.
- `tests/test_audit_lows.py`, new; lines in `tests/test_guard.py`'s verdict test, `tests/test_setup_project.py` and
  `tests/test_board.py`.
- `notes/audit-lows/mutations.json`, 26 rows, each RED where its rule is checked; its row in the drill's manifest, and
  three older rows re-pointed in its overrides (Board #80 A).
- docs/REFERENCE.md and README's Limits: after the pins have moved, with the forms.

## Its limits

By kind; each passes on the guard before this one too (#2941, #2944):
- Item 1: other ways a shell puts a word together (its own quoting forms, sequences, a glob beside one of these, a
  changed variable, a substitution, a loop's words, a name set first, a choice with a blank in it), and a word of more
  than 4,096 choices.
- Item 2 knows a file by its path as one whole string. Not seen: a folder that holds it, an address, a path inside a
  longer text or split over fields, a glob or a variable, the file's contents. Two tools that send words were not
  checked for files.
- Item 4: the flag or the source written so that the rule does not read it, a folder above the worktree, and programs
  other than cp.
- Item 5: a tmux command that is given another command to run, or whose own name is broken over two lines.
- Item 6 is the browser's to keep: Chromium does (the verifier's run); Firefox and WebKit were not run. A program on this
  machine can still post an answer, as README's Limits say.
- Item 7 reads the project's own settings file, not the user's nor a local one.
