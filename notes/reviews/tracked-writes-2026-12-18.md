# Rule reach 1b, a tracked file changed by the file tools - the plan's review (mishmeret-verifier)

The plan: notes/PLAN-TRACKED-WRITES.md at cab8b578144ef0b53f46b700c95fda3694bfc4b2 on builder-rule-reach-1b (#1436);
the branch head c5de9ce adds the builder's state alone. Read with it, at 325fd6b (the plan's base, main's guard):
role_guard.py's `_tracked` (2031), `inplace_refusal` (2047), `interpreter_texts` (2216), `_py_literal` (2250),
`_py_writes` (2272), `write_targets` (2368) and its four callers, `handover_refusal` (2452), `pin_command_refusal`
(2499), `_glob_names` (2631); the architect's tracked.py (notes/design/scripts-2026-12-16.md:278); guard-measure's
probe.py and extract.py. Every run is on a scratch extract of 325fd6b or reads only (`<scratchpad>/1b/`); the probes
are kept in `.night/verifier-keep/tw/`.

THE ORDER (R3, R59). cab8b57 is already the plan revised on mishmeret-architect's answers A-C (#1435): they reached me
inside the plan's design. The architect's file, notes/design/tracked-writes-2026-12-18.md, was not read until the
findings below were written; "## The architect's answers, read after" folds it in.

## The case (R1)

It occurs. #997 (2026-12-16T16:53:59+02:00, mishmeret-operator to mishmeret-architect) lists among its slips "tracked
files changed by a script, not the Edit tool (the briefs' rewrap, 16:29; restored)". The command, in the operator's
transcript 03c028e9 at 2026-12-16T14:29:48Z (16:29:48 at +02:00): `cd ~/work/mishmeret-operator-cw && python3 -
<<'EOF'`, `for f in [...]: p = f"notes/BRIEF-mishmeret-{f}.md"`, read, rewrapped, `open(p, "w", ...)` written back.
It is (ii)'s row 0 below. Main's guard lets the form through today (step 1's case 20, the glob loop).

Re-run, each by the builder's own command from its transcript (R24):
- Step 1: guard-measure's probe.py on an extract of 325fd6b with the builder's 21 cases: 21 lines, 4 refused (each
  [heredoc-write]), byte-equal (`cmp`) to the builder's probe-1.out.
- Step 2, Mishmeret's record: tracked.py taken from scripts-2026-12-16.md:278-391 (equal by `cmp` to the builder's
  copy), main's guard at 325fd6b, Mishmeret's config, TREES_RE `^<home>/work/mishmeret[^/]*/`. On the builder's
  extract (36,229 commands): "a 98 {builder 89, verifier 3, operator 4, none 2} b 77 {operator 2, builder 41,
  verifier 34}" - the plan's figures. On a fresh extract over the same four folders (149 transcripts, 36,334
  commands): the same 98 and 77.
- (i)'s 98 sorted (isort.py, each path's kind by `git ls-files --eol`, each glob by the guard's `_glob_names`):
  heredoc writes 42, `cp` of text 33, other redirects 18, binaries 5 (docs/board.png 4, mishmeret/favicon.png 1). The
  plan's 41 + 19 counts one Python heredoc whose output goes to roles.out as generated; the same 98. The 19 generated
  writes name 10 paths: held-9-10-15.diff 4; count.out, roles.out, mutations-setup.json, help/, pi-posttool/ and
  time-corners/mutations.json 2 each; mutations-v67.json (a `cp`), watch-ring/mutations.json, mutations.sh 1 each.
- The first project's record: tracked.py with main's guard and the first project's config, on the builder's extract
  (247,948 commands; CPU 96% idle before it, one process, 954 s): "a 5149 ... b 2168", every role's count as the
  plan's, the output line equal to the builder's tracked-g.out. 361 of the 400 kept samples are under design-study/.
  (ii)'s by-role line also holds 8 under "Lesson 35 word-count change audit", a session's label extract.py took for a
  role; the plan's list leaves them out (its seven sum to 2,160).

## The read (my own, before the architect's file)

The direction holds: the harm is real and recent, (i) reuses `write_targets`' CONTENT, the part is off when absent,
and binaries are judged by git's own `--eol`. One finding moves the design of (ii).

MEDIUM 1. Design 4's catch-all refuses the scratch writes the plan says pass. With the plan's new reading (an f-string
whose parts are literals or names bound once, `os.path.join` of such), ii.py over today's 77 (ii) commands: 75 still
hold a Python write whose path it cannot read, each run in a tree, so Design 4 refuses each ("judged by the folder the
code runs in: in a guarded tree, refused"). The 75 are the 12 tree rewrites (rows 0-11, below) and 63 scratch writes:
the verifier 34, the builder 28, the operator 1. Those are the same 63 the plan says "must stay let through". The new
reading resolves 2 of the 77 (rows 49, 50), both scratch. It resolves none of the 12 tree rewrites: rows 1-11 name the
file by a name stored 2 to 4 times (`p = "notes/LOG.md"` ... `p = "notes/PLAN-X.md"`), row 0 by an f-string holding a
loop variable. All 12 fall to the catch-all alone. The unread write calls by form: `sys.argv[N]` 37, a name stored
more than once 32, a name bound to a non-literal 13, `+` 8, an f-string with an unread part 5. Every `sys.argv` write's
argument is a `$S`, `$P`, `$R`, `$W`, `$D` or `$SP` path, or a `mkdtemp()` (argv.py). If never fixed: the probe habit
`python3 -c '... open(sys.argv[2], "w")' ... $S/x.json`, run from a tree, is refused at rule 45 or after the landing
(63 on the record, 34 of them this role's), and the roles `cd` into scratch to get past it.
A reading that does what the plan says, measured before it is sent (alt.py, R37):
- every value a name is given, a name stored more than once included (each assignment);
- an f-string's, `+`'s, `%`'s or `os.path.join`'s readable start, its bound names and `$NAME` read as the guard does
  today (`_py_literal`'s bound names, `_expand`);
- a complete path judged as the in-place rule does (a tracked text file in a guarded tree), a readable start by its
  folder, as inplace_refusal's UNREAD branch (2055) does for the shell;
- a path with no readable start at all (`sys.argv[N]`, `os.environ[...]`, a call's result) let through as today: a
  named limit, beside a script file's own writes.
On the 77: 12 refused, exactly rows 0-11 (the rewrap, row 0, by its start `notes/BRIEF-mishmeret-` in the operator's
tree; rows 1-11 by a tracked file each), 65 let through, no scratch write refused. Its limit: `open(sys.argv[1], "w")`
given a tracked file passes (none on the record).

NOTE 1. The (ii) sort: by my read 12 tree rewrites (the builder 11, the operator 1: rows 0-11), not 14 (13 and 1), and
65 scratch writes, not 63. A guess at the two: rows 12 and 24, each `p` stored twice and written back, the
plan's pattern, but each value a scratch path (`.../nc-landed.txt` and `.../bh-check-req.txt`; `$S/proto/mishmeret/
role_guard.py` and `$S/count_b.py`). If never fixed: the tests and rule 45 are read against 14 expected refusals,
two of them writes the rule must let through.

NOTE 2 (the builder's second question: are the generated globs too wide?). No. By the guard's own matcher
(`_glob_names`, 2631), globs.py over main's tracked files: `notes/*/mutations*.json` 48, `notes/*/*.out` 2 (count.out,
roles.out), `notes/*/*.diff` 1 (held-9-10-15.diff), `notes/check-wrapper/mutations.sh` 1, `notes/*/*.patch` none.
No (i) write on the record names a `.patch` either: that glob has no case (R1) - drop it, or name its case. The list
is narrower than the class: notes/check-wrapper/guard-mutations.json and notes/review-skill/mutations.sh are tracked
mutation files it leaves out. By C (by path, from the record) that is the design; a write of either is refused with
the Write tool named. The matcher: the plan names none. R5: `_glob_names`, the sensitive paths' (`*` within one
folder, `**` across); fnmatch's `*` crosses `/`. Today both match the same 52 files. If never fixed: a second matcher
in role_guard.py, and under fnmatch `notes/*/*.out` passes `notes/a/b/c.out`.

NOTE 3. Design 3's unread half is not counted: tracked.py skips every path the guard cannot read whole
(`not rg.UNREAD.search(path)`), and Design 3 judges such a name by its readable start's folder. iu.py over today's
record: 3 more, the builder's `cp` each - a brace list into notes/script-and-cd/ (new files), `$S/build/` with S set
in an earlier command, `$2` inside a heredoc's body. If never fixed: 3 refusals at rule 45 the case did not predict,
and the brace form refused though "a new file is not tracked, so creating one by cp or > passes".

NOTE 4. The reach through `write_targets` (R16, R34). `_py_writes` has one caller, `write_targets` (2428), and it
feeds four rules: inplace_refusal (2050), handover_refusal (2457), pin_command_refusal (2506) and
heredoc_write_refusal (3809, cat and tee only). Handover and pin read an EDITS row as content, and an unread one by
its readable start. New Python rows (a value read, or an unread write judged by its folder) reach [handover] and
[pin] too, under the part; the plan names the in-place rule alone. If never fixed: [handover] and [pin] refusals of
Python writes no test holds, and rule 45 rows under those tags the plan did not predict. Name the reach and test a
Python write into a hand-over folder and into a pin, or keep the new rows to the in-place rule.

NOTE 5. At the build (R50): the config key, so a landing from a worktree branched before it, on a copy; and condition
3's rule 45 on both records, by role, every newly refused command read.

The builder's first question (is (ii) gated on the part the right reading?). Yes, both halves: the new reading and
the rule for an unread path. `_py_writes` runs for every project through `write_targets`, so an ungated reading moves
the first project's in-place, handover and pin rules, and the plan's "0 changed with the part absent" rests on the
gate. MEDIUM 1's reading keeps it.

R5, the helpers searched: `write_targets`' CONTENT (reused by (i)); `_tracked` (changed in place, its one call);
`_py_literal` and its bound names (extended); `_expand` (the `$NAME` reading); inplace_refusal's UNREAD branch (the
readable start's folder); `_glob_names` (not named by the plan: NOTE 2). No second path found besides the matcher.

## The architect's answers, read after

notes/design/tracked-writes-2026-12-18.md (0556b75), with its source, notes/design/rule-reach-2026-12-16.md:139-152.
- A (the projects that list it, as `guard.handover`): agreed; my answer to the first question rests on it.
- B (binary by git's `--eol`, in `_tracked`'s one call): agreed. globs.py reads 2 of main's 461 tracked files as
  `i/-text`, the two the plan's case found.
- C (by path, not by writer; condition 3's list from the 19): agreed. Condition 3 names "the mutation files, the kept
  outputs (`*.out`), the kept diff" and no `.patch`, as NOTE 2 asks.
- (ii): "`_py_literal` reads f-strings and joins of names bound to literals, so the 63 scratch writes resolve to
  scratch and stay let through" (tracked-writes:71-72; rule-reach:143-145, "so a scratch write named from `S`
  resolves to scratch"). That is the prediction MEDIUM 1 measures false: the reading resolves 2 of the 77, and 63
  scratch writes stay unread. The architect says it took the counts as given and did not re-run them; the (ii) mix
  was "not yet separated" in its design (rule-reach:146). So MEDIUM 1's revision is a change to the architect's (ii),
  not only the plan's: the reading of an unread path is the architect's to settle with the builder. Its own words
  for the rule, "as the shell's unreadable names are", fit a readable start judged by its folder (MEDIUM 1's reading).
  They leave open a path with no readable start: the shell judges `"$f"` by the folder it runs in. Two ways that keep
  the 63, each for rule 45 to measure: let it through (measured above, a named limit), or read further, `sys.argv[N]`
  from the command's own words after the code and `os.environ[...]` from its assignments, as `_expand` reads `$NAME`
  (not measured).
- Its remaining risks (a script file's write, text over a tracked binary, the first project's own L58): agreed, each
  a named limit.

## Verdict

READY ONCE REVISED. The case occurs and is counted as the plan says; (i), the part, the binary reading and the
generated list hold. MEDIUM 1 changes (ii)'s rule for a path it cannot read, a change to the architect's (ii) too:
settled between the builder and the architect, then measured by rule 45. NOTE 1-5 at the builder's choice. The
revision is read at the build's check; no verdict follows it.

## Since the verdict

- #1442: the architect's condition 4 (c2895ea) takes MEDIUM 1's reading and its named limit; NOTE 4's rows named
  and tested.
- #1444: its condition 5 (7b9e498) splits what my answer to the builder's first question gated together. The reading
  goes into `_py_writes` ungated (one reader for [in-place], [handover] and [pin] in every project); the part gates
  1b's policy alone (CONTENT of a tracked file, a readable start judged by its folder). In place of "0 changed with
  the part absent", rule 45 on the first project's record lists what the reading newly refuses under those three
  rules, each read; if they are its practice, the gate moves to the reading. The build's check holds condition 5.
