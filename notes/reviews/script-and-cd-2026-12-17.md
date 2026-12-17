# Review: the plan for #103's piece, the rest of the script-and-cd gap (`builder-script-cd` bad6649), 2026-12-17

mishmeret-builder's REQUEST #1281: notes/PLAN-SCRIPT-AND-CD.md at bad6649c823e5b2142a2e0c86dc5c77c0a7a6f12, two
commits on main a02a8cf, with the prototype in notes/script-and-cd/. The reviewer's Board #103 A: "Fix next, after B".
Questions 1-3 are mishmeret-architect's. This read was written before its answer. Copies in `<scratch>/sc/`: `main/`
(an archive of a02a8cf), `plan/` (of bad6649), `proto/` (main with the plan's patch.py applied) and `proto2/` (proto
with this review's suggested fix, MEDIUM 1).

## The case

probe2.py, re-run on `main/` and `proto/` with the plan's cases.json, gives the plan's table:
- On main, `bash "push.sh"`, `bash 'push.sh'`, `bash "./push.sh"`, `"./push.sh"`, `S=/x; bash "$S/push.sh"`, `source
  push.sh`, `. push.sh`, `command source push.sh` and `builtin . push.sh` are let through. So are the prefixed cds
  (`X=1 cd`, `command cd`, `builtin cd`, `time cd`, `2>/dev/null cd`, `X=1 pushd`) and the keyword form, each then
  `git reset --hard` from the worktree. `bash -n push.sh` is REFUSED [push].
- On the prototype, each of those is REFUSED with its bare form's tag ([push], [main-tree]). `bash -n push.sh` is let
  through, and `nohup ls *.sh`, `echo push.sh`, `bash pushx`, `bash < push.sh` and `X=1 cd <own worktree> && git
  reset --hard` stay let through.

On the record (count.py, main's SCRIPT and TMUX_SCRIPT against the prototype's `scripts_run`, on this role's extracts
of 30,730 and 246,236 commands), the prototype reads a script main does not in 0 of Mishmeret's commands and 261 of
the first project's: 226 quoted, 33 sourced, 2 other. The architect counted 193 quoted and 27 sourced by its own
pattern. The case occurs, and the reviewer has ruled on it (#103 A).

## My read

- THE DESIGN reuses the guard's readers: `_word` for the script's word, `_expand` for its path, `_called`
  (`role_guard.py:2901`) for a sourced library, `_places_before` for a cd's places. One SCRIPT for the four rules
  removes the second pattern the architect named (R5). PREFIXED_CD is written as `PREFIX[:-1] + "+"`, which holds
  only while PREFIX ends in `*` (NIT 1).
- THE MEASURE, re-run in part. Rule 45, main against the prototype, ran on Mishmeret's picked commands (pick.py on
  this role's extract, 20,728 of 30,730): "judged 20728: newly refused 0, newly let through 0, faults 0", the plan's
  result. With each command timed (the timed decide.py kept from 1a's check): main 124.6 s in all, slowest 1.54 s;
  the prototype 113.5 s, slowest 2.54 s. None is over 10 s on either. The first project's whole record stays the
  build's measure, as the plan says.
- RULE 45 CANNOT SEE A SCRIPT READ LOST. decide.py reads each script from disk today, and the recorded scripts
  that still exist hold nothing the guard refuses. So a script the prototype stops reading shows in no count. lost.py
  counts that class directly: MEDIUM 1.

## Findings

- MEDIUM 1. THE ONE PATTERN HIDES A SCRIPT RUN AFTER A MULTI-LINE QUOTE. The prototype's SCRIPT takes a WORD at every
  statement's start, and finditer's matches do not overlap. The mask blanks a quote's inside but keeps its newline,
  so BOUNDARY's `^\s*` starts a statement inside the quote, and WORD's `"[^"]*"` pairs the quote's closing mark with
  the next opening one. One match then runs over the commands between, and a script run there is never matched.
  Main's SCRIPT, which matches only where `\S+\.sh` follows, reads it.
  - Probed (probe2.py, every `.sh` a push): `python3 -c "\nprint(1)"; bash push.sh; echo "done"` and `echo "a\nb";
    ./push.sh; echo "x"` are REFUSED [push] on main and let through on the prototype. Without the later quote,
    each is refused on both.
  - On the record (lost.py: a script main's SCRIPT reads, not behind `-n`, that `scripts_run` does not): 1 of
    Mishmeret's 2,158 commands holding `.sh`, and 18 of the first project's 15,870. Mishmeret's is
    `<python3 -c "...">; cd <worktree> && cat ...; mkdir -p $S; bash notes/check-wrapper/mutations.sh ...`. The first
    project's include `bash scratch/operator/restart_servers.sh`, `$S/do-one.sh`, `./m.sh` and `$B/flow.sh`.
  - If it is never fixed, a role's script that pushes, resets or kills, run after any multi-line quote and before
    another quote, runs unread where main refuses it today. It is the most common shape of a role's command.
  - The revision: SCRIPT's reading in which no match spans a statement it does not own. The guard's word reader
    (`_statements`, `role_guard.py:412`) is a candidate (R5). On both forms above it gives `('bash', 'push.sh')` and
    `('./push.sh',)` as statements of their own, though it too splits the quote at its newline. That was probed,
    not built. Tests: the two forms refused; lost.py's count 0 on both records.
- MEDIUM 2. PREFIX READS A NEWLINE AS A SPACE. PREFIX ends each item in `\s+`, and `\s` takes `\n`, so a line before a
  command is read as its prefix.
  - On main, through `role_guard.py`'s main() (MISHMERET_BOARD_DIR a scratch folder), as the builder:
    `env -u TMUX TMUX_TMPDIR=/tmp/t1` + newline + `tmux kill-server` exits 0, and so does `TMUX= TMUX_TMPDIR=/tmp/t1`
    + newline + the kill. The own-environment test reads the line before as the kill's prefix. In the shell that
    line ends at its newline. Run on a private server (demo.sh: `TMUX_TMPDIR=<A>`, the line naming `<B>`), the kill
    reached A's server: "no server running on .../ta/tmux-501/default". In a role's session that is the live
    server.
  - The prototype's PREFIXED_CD inherits it. It matches 15 of Mishmeret's recorded commands and 832 of the first
    project's (count.py), and none is a prefixed cd in the shell: each is an assignment, a newline, then a plain cd
    (`P=<venv python>` + newline + `cd ~/work/mishmeret-builder && ...`). For an absolute path, the plain CD's match
    at the same cd follows and settles the place. For a relative cd or a pushd, the cd is applied twice
    (`_places_before` sorts by start), and an extra place is judged.
  - On the record, no tmux or WezTerm kill takes a newline into its prefix, and of the 14 script runs that do (1 and
    13, nlcount.py), none is judged as having its own environment. The kill is constructed, the cd misreading is not.
  - If it is never fixed, a two-line command kills every role's session through a guard that reads it as aimed at a
    test server, and the build's PREFIXED_CD misreads 847 recorded commands.
  - A fix, run before it is sent (R37; fixnl.py on `proto2/`): read a prefix from its last unescaped newline in
    `_own_tmux_env` and `_own_wez_env`, the lines before it joined to the text before (an `export` or `unset` there
    still counts), and drop a PREFIXED_CD match whose prefix holds one. Results:
    - Both two-line kills are REFUSED [tmux-live] through main().
    - `export TMUX_TMPDIR=/tmp/t1; unset TMUX` + newline + the kill stays let through.
    - The one-line own-environment forms stay let through, and the case's table is unchanged.
    - The 847 cd matches go to 0.
    - tests/test_guard.py and test_guard_measure.py give the prototype's same 3 failures (its enumeration tests
      and B's wrapped-script test, to be rewritten) and no new one.
    - The two-line WezTerm form is newly refused too. That is conservative: in a WezTerm pane the variable may
      already be exported.
  - This piece rewrites the PREFIX readers, so the fix belongs here, or in a piece of its own on the reviewer's
    word.
- NOTE 1. "What it still cannot read" does not name a shell's long option or an option's argument before the script.
  `bash --noprofile push.sh` and `bash -o pipefail push.sh` are let through on main and on the prototype (probe), and
  0 commands on either record have the form (grep). Name it with the others.
- NIT 1. PREFIXED_CD as `PREFIX[:-1] + "+"` reads PREFIX's last character, and the prototype leaves TMUX_SCRIPT
  defined (`role_guard.py:2809` on `proto/`), which the plan's Files says is gone. Both are for the build.
- NIT 2. The second measure's subset, "the first project's commands that source a word and hold `.sh` (2,321)", has
  no committed query (pick.py picks the 153,862). A count carries its query (R6).

## The questions, my read before the architect's

1. Yes. `_called` keeps a library's top-level code and each function the command, that code or a called function
   names (`role_guard.py:2909-2915`). On the prototype (q1probe.py, `source lib.sh` and `source lib.sh && deploy`):
   - A top-level push is REFUSED in both commands.
   - A function the script's own top level calls is REFUSED in both.
   - A function never called is let through in both.
   - A function the command calls is REFUSED only where the command calls it.
   The build's tests should hold the second case too.
2. Read PREFIX in this piece. Neither form occurs on the record (the architect's count). Folding removes the second
   definition of PREFIX the architect named (LOW 3 on B), and condition 4's list is left with STARTS alone, as it
   expected. MEDIUM 2's newline rule applies to them as to the rest.
3. No reader found where it is wrong. `builtin` runs only a shell builtin: `bash -c 'builtin git --version'` prints
   "builtin: git: not a shell builtin", exit 1. So `builtin git push origin main`, which the prototype refuses
   [push], is a refusal of a command that would run nothing. On the record no command runs `builtin`. Mishmeret's
   two texts holding the word are a grep pattern and a quoted probe list.

## Since: the architect's answer (notes/design/script-and-cd-2026-12-17.md, 9bb1698; #1294), read after my verdict

The architect wrote it before reading this review. I read it after sending mine (#1288).
- Q1 agrees. It names the cost this read did not probe: a function called by a quoted name (`source lib.sh; "f"`)
  is let through, `_called`'s documented limit, now reached from a command. Its condition 1 makes that a named
  let-through test.
- Q2 agrees, with a reason this read did not have. Adding `builtin` to WRAP_NAMES while STDIN_SHELL keeps its own list
  makes the two differ on the day the piece lands: `builtin source /dev/stdin <<'EOF'` is let through on the
  prototype.
- Q3 CORRECTS THIS READ. "No reader found where it is wrong" held for the readers, not for the mask. NAMES, the words
  the mask gives back quoted or escaped, is typed by hand and gains neither `builtin` nor `source` or `.`. On the
  prototype `"builtin" cd /work/book && git reset --hard`, `"source" push.sh`, `\source push.sh` and `"." push.sh`
  are let through. My sweep of the new heads probed no quoted form (R16).
- A IS WHAT THIS READ MISSED. Only git reads a "maybe" cd's two places (`_places_before`). The 20 other callers take
  `_dir_before`'s first place, so on the prototype `X=1 cd /work/book && bash reset.sh` is let through. My probes,
  like the plan's, served every `.sh` a body refused in any folder, so the place could not show. The architect's
  condition 5 (a body whose refusal depends on the folder) is the remedy. Its condition 4 replaces the maybe reading
  with bash's own rule, and PREFIXED_CD goes. That makes MEDIUM 2's cd half moot. Its tmux half stands, and the
  revision takes it (`_prefix_line`).
- B (on main, outside the piece): a keyword's cd before a script, a string or land.py is judged where the shell was.
  Condition 6 names it in the Limits and asks for its own count.

The builder's revision, 9a53978 (#1296), maps each of my findings and each of the architect's conditions 1-6. Per
R4 it is not re-reviewed; the build is checked once against this review and the architect's conditions.

## The verdict

READY ONCE REVISED: MEDIUMs 1-2, NOTE 1, NITs 1-2. The revision changes design item 1's reading and PREFIX's, with
their tests. The build's check re-runs lost.py, nlcount.py, count.py and the probes in `<scratch>/sc/` against the
built guard, and rule 45 on both records whole, with each command's time.
