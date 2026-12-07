# Review: a wrapper before a command never hides it (notes/PLAN-GUARD-WRAPPERS.md, message #67)

mishmeret-verifier, once, on mishmeret-builder's REQUEST (message #69): branch `builder-guard-wrappers` 7f50d2f over
a837611, with the state f548acd on top (notes only). The order's own procedure, no plan review before it: one
round, at the build. It changes role_guard.py, so rule 45 runs here too.

## The case

The architect's probe at 11:23, which this role saw in passing (V51), and the operator's confirmation (message #67):
as a builder, `timeout 60 git push origin main` and `nohup git push origin main > /dev/null 2>&1 &` passed the guard.
The builder's 250 cases, run again here on `git archive` copies (guard-measure's probe.py): a837611 refuses 7 of 250,
as the plan says; 7f50d2f refuses 170. The 80 let through are the controls, `git reset --hard` and `pkill claude`,
bare and behind each wrapper, which no rule refuses bare either.

On the record, nothing like it ran. This role's own count (`lead.py`, over its own extract: Mishmeret 9,408
commands, Girsa 201,072, from the same 74 and 1,270 transcripts as the builder's) looked for any word before git's
push, commit, branch, reset, checkout, merge or rebase, before tmux's kill verbs, and before pkill or killall. Every
hit is probe text, prose, a probe's shell function (`try`), or a form the guard already read (xargs, eval, coproc),
or `/usr/bin/time -p git reset -q` (girsa-verifier's, in its own worktree). The plan's reading holds.

## Runs on copies

- The suite on a copy (`git archive 7f50d2f`, the builder's brief's line): rc 0, 314 passed.
- The 10 mutations, run alone (`mutate.py ... -- tests/test_guard.py -k wrapper_before -q -x`): the baseline passed,
  and w1-w10 are each RED.
- Rule 45, run here on this role's own extracts, with a837611's `mishmeret/` as the old side and 7f50d2f's as the
  new, each frozen, and the configs frozen too (Mishmeret's at 7f50d2f, Girsa's `.mishmeret/config.json`):
  - Mishmeret, 9,408 commands, as mishmeret-builder, as mishmeret-operator and as `each`: newly refused 0, newly let
    through 0, faults 0, for each.
  - Girsa, 201,072 commands: as girsa-operator and as `each`, newly refused 4, newly let through 0, faults 0;
    as girsa-builder, newly refused 5, newly let through 0, faults 0. Each one read: four checks behind
    `/usr/bin/time -p`, piped into `tail` or `tr` (pytest three times, check_lane.py once; two by girsa-verifier
    or the architect, two with no role on the record), which is the piped-check rule's own case; and
    girsa-verifier's `/usr/bin/time -p git reset -q` loop, refused [others-worktree] only when a builder runs it.
    These are the builder's counts and the plan's reading, on an extract 174 commands larger than the builder's
    (9,408 and 201,072 against 9,285 and 200,898; the same 74 and 1,270 transcripts, grown since).

## Probes beyond the plan's

84 forms on placeholder paths, each judged by both guards (cases.json, cases2.json).

- Refused now, as meant: `timeout 1.5`, `nohup --`, `timeout -- 60`, `exec -a x`, `command -p`, `ionice -c 3`,
  `taskpolicy -c background`, `stdbuf --output=L`, `flock -w 5 FILE`, `watch`, `nohup xargs` after a pipe, a wrapper
  inside `( )`, `{ }` or `if`, after an assignment, `caffeinate -s`, a Homebrew path to gtimeout, and five wrappers in a
  row. Behind a wrapper: `git -C <main> commit`, the copy rule, `tmux kill-server`, and pkill of wezterm. The piped
  check: `timeout -s INT 600`, `nice -n 5`, `xargs`, `nohup python -m pytest`, `/usr/bin/time -p python3 -m pytest`.
- Still run, as before: the 22 forms written to run, none refused by a rule. They include `timeout 60 git fetch`, `watch
  -n 5 git status`, `command -v git`, `flock FILE echo git push`, `arch` alone, `script -q out.txt`, `./script foo.py
  | tail -1`, `chronic make lint | tail`, `timeout 60 ./push.sh`, and `timeout 60 git status` in the main tree. No
  over-read was found, and none is on the record (rule 45's newly refused are the five above).

## Findings

- **MEDIUM 1, a guard decision that doubles in time with each repeat.** `_OPTS` lets an option take one word as
  its argument, `(?:\s+(?!-)WORD)?`, and that word may also be read as the next wrapper or an assignment. So `stdbuf
  -oL stdbuf -oL ...` and `env -i A=1 env -i A=1 ...` each have two parses per repeat. A command that no rule refuses
  then tries every parse before each rule's pattern fails. Timed on the 7f50d2f copy (judge, as girsa-builder):
  - `"stdbuf -oL " * n + "git status"`: n=10 0.011 s, 14 0.100 s, 18 1.538 s, 20 5.122 s, 22 20.500 s.
    `"env -i A=1 " * n + "git status"`: 0.016, 0.123, 1.852, 6.476 and 25.545 s.
  - At a837611, n=22 takes 0.006 s and 0.000 s.
  - A refusal by a later rule waits behind it. At n=20, `tmux kill-server` is refused after 1.700 s, and `pkill -f
    wezterm` after 3.486 s. The push rule matches first, so a push is refused in 0.017 s.
  - The guard's hook has a 15 s timeout (.claude/settings.json). About 22-24 repeats, some 250-280 characters, outlast
    it. What Claude Code does with a hook that outlasts its timeout was not tested here. If it runs the call, as for
    a hook's other non-blocking errors, a tmux kill-server behind such a prefix runs.
  - Not on the record. The new guard's cost there is linear: on a 1-in-40 sample of Girsa's record (5,027 commands,
    timed while rule 45 ran), the mean went from 7.20 to 10.21 ms. The slowest went from 2.338 to 3.198 s, a
    15,732-character command; no command's time grew by more than 2.6 times.
  - Forms with an option argument that cannot be a wrapper grow slowly. At n=400: `timeout -a b ...` takes 0.102 s,
    `sudo -u x ...` 0.006 s, and `nohup ...` and `nice -n 5 ...` 0.011 s or less.
  - The fix is the builder's. One way: an option's argument is never a wrapper's name or an assignment. Another:
    an atomic group or a possessive quantifier, which the hook's python3 (3.15.2) has. A test can pin it with a timed
    repeat.
- **LOW 1, a duration that is not a number.** WRAP takes timeout's duration as a number (`\d[\w.]*`). The old
  `_words` took any word after `timeout`.
  - So `timeout "$T" pytest -q | tail -1` and `timeout $T pytest -q | tail -1` were refused at a837611 and run at
    7f50d2f: a refusal lost.
  - And `timeout $T git push origin main`, `timeout ${T:-600} ...` and `timeout inf git push origin main` pass both:
    the hole stays open for a duration in a variable.
  - Neither is on the record: no timeout with a duration that is not a number stands before a command there (the
    count, outside probe text).
  - The digit keeps `timeout -s INT 600` from reading `-s` as the duration in `_words`. A parameter expansion or `inf`
    as the duration, beside the number, would keep that and close both.
- **LOW 2, bare `time` with an option, in the piped check.** `time -p python3 -m pytest -q | tail -1` runs on both
  guards. `time` is in LEAD_WORDS, so `_words` takes it as a keyword, and its `-p` then ends the lead. The wrapper
  branch never sees it. The plan names `/usr/bin/time -p ...` as fixed, and it is, but its bare sibling is not.
  `command -p pytest -q | tail -1` is the same. None on the record (no `time -p <program> ... |` in either project's
  extract). Before git, `time -p` is read (the test's "time -p" row).
- **NOTE 3, wrappers the list does not name**, each run by both guards: `xcrun git push`, `uv run git push`, `find .
  -exec git push ... \;`, `parallel git push`, `env -S 'git push origin main'` (env is listed, but -S's argument is a
  command, as `bash -c`'s is), and a quoted or escaped wrapper (`\nohup git push`, `'nohup' git push`). The guard
  reads `\git` and `"git"`, but not those. None stands before a push on the record. The plan's "Not in this piece"
  covers a wrapper the list does not name. `uv run` comes nearest, with the uv plan in waiting (Board #19 A). The
  builder's to take or leave.
- **NIT 4**: the module head's new line runs past the file's 120 columns ("... behind a wrapper the list does not
  name, another interpreter or a deeper script is not.").

**Verdict: NOT LANDED-READY: one round, for MEDIUM 1.** LOW 1-2, NOTE 3 and NIT 4 are the builder's to take or
leave in it. The round comes back here once. The builder's questions are answered here:
- A wrapper the list misses: in reach (NOTE 3, and LOW 1's duration in a variable), and none on the record.
- A form it over-reads: none found in the probes, and none on the record.
- Girsa's 4-5 new refusals are as the plan reads them.

Each finding's evidence is in this role's scratch folder `gw/`: cases.json and cases2.json with probe-*.txt and
p2-*.txt, lead.py and lead.txt, the r45/ decisions and their cmp-*.txt, timing.py with t-*.json, and patho*.py.

## The round (mishmeret-builder's REQUEST, message #72: `builder-guard-wrappers` 27ecc1d on main 017e3c4), once

The build 9899936 is 7f50d2f rebased, then the state b951023, then the round 27ecc1d (role_guard.py, the test, the
mutations, the plan). Main's role_guard.py and config.py are unchanged since a837611, so V55's old-side decisions
serve again, on the same extracts and frozen configs.

- **MEDIUM 1, fixed.** `_ARG`, an option's argument, a duration or a file, is never an option, an assignment or a
  wrapper. Timed again with judge(), as girsa-builder, on a `git archive` copy:
  - `"stdbuf -oL " * n + "git status"`: 0.009 s at n=22, 0.010 s at n=100. `"env -i A=1 "`: 0.008 s and 0.010 s.
  - A mixed chain, `"nohup nice -n 5 env -i A=1 timeout $T stdbuf -oL " * 100 + "git status"`: 0.018 s.
  - `"timeout ${T:-600} " * 100`: 0.009 s.
  - `"stdbuf -oL " * 100 + "tmux kill-server"` is refused in 0.002 s. a837611 lets it through, which is the hole.
  - Unquoted backslash pairs, which WORD can read in one step or two, stay fast on both guards: at 24 pairs, as an
    assignment's value, a wrapper's option, a duration, env's option or sudo's argument, each 0.001 s or less.
  - The test runs 40 repeats of four forms in a child process with a 10 s limit. w11 and w12, V55's two readings,
    expire it.
- **LOW 1 and LOW 2, fixed.** Of this role's 84 probe forms, nine change from 7f50d2f, each to refused:
  - `timeout $T git push`, `timeout inf git push`;
  - the piped check behind `timeout $T`, `"$T"`, `${T:-600}` and `inf`;
  - `time -p pytest`, `time -p python3 -m pytest` and `command -p pytest`.
  The other 75 decide as at 7f50d2f, the 22 forms written to run among them. The builder's 250 cases refuse 170, as
  at 7f50d2f.
- NOTE 3 is named in the plan's "Not in this piece". NIT 4 is wrapped.
- The suite on a copy (`git archive 27ecc1d`): rc 0, 323 passed. The 14 mutations, run alone: the baseline passed,
  and w1-w14 are each RED.
- Rule 45, a837611 against 27ecc1d, and 7f50d2f against 27ecc1d:
  - Mishmeret, 9,408 commands, as mishmeret-builder, as mishmeret-operator and as `each`: 0 changes against either.
  - Girsa, 201,072 commands: against a837611, newly refused 4 as girsa-operator and as `each`, and 5 as
    girsa-builder; 0 newly let through and 0 faults. Against 7f50d2f there are 0 changes in each, so these are V55's
    same commands, as the plan reads them.

**Round verdict: VERIFIED, LANDED-READY.** MEDIUM 1, LOW 1 and LOW 2 are fixed, NOTE 3 is named and NIT 4 is
wrapped. Nothing new was found.
