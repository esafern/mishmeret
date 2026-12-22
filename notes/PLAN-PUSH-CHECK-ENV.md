# Plan: the project's own push check runs in the push's own environment (the reviewer's Board #145 A)

mishmeret-architect's #1722 and its note, notes/design/push-check-env-2026-12-21.md (conditions 1-5), on P
(notes/PLAN-PUSH-HOOK.md, landed ..19c38a7). The reviewer's answer: A, next, before M2-1.

## The case

P's push hook runs Mishmeret's rules under `env -i`, Python drops git's variables, and push_refusal() then ran
`guard.push_check` from inside that room with its output captured (ref_hook.py at 28e0c39, :54-61, :191-201). So the
check never saw a variable set on the push's own line, nor the push's PATH and HOME, and its words on a pass never
reached the person. The architect measured it on a copy at 9b5bbe8 (the note's probe): the operator's
`PLACEHOLDER_PUSH_WORD=yes PATH=$PATH:/opt/placeholder HOME=/tmp/placeholder-home git push ...` - the check saw
`word=unset`, the install's PATH and HOME; the push went, and neither of the check's lines reached its output.

Measured again here, as this piece's red test on main 28e0c39 (scratch sc/pce-red.txt):
test_the_push_hook_runs_the_projects_check_in_the_pushs_own_environment_its_words_to_the_person, its push with the
word `yes` refused by the check ("placeholder: no word, refused"): the word never reached it.

Who it bites: Girsa, whose tools/check_push.py reads GIRSA_PUSH_WORD from the push's line and prints its record on a
pass. No push on the record has met it: no project names a check yet. Reach: under the hook every word-gated Girsa
push is refused, the named way out refused again, leaving `--no-verify`, which skips Mishmeret's rules too.

## The design (the note's conditions)

1. The hook's shell keeps the push's PATH and HOME (`p=$PATH h=$HOME`) before setting the install's, and git's lines
   (`lines=$(cat)`, as the ref hook's text). Mishmeret's judgment runs under `env -i` as before, its refusal printed
   on stderr and the hook's exit 1. On a pass it prints the check's absolute path on stdout, or nothing - the shell
   never reads the config. The shell then runs the check with git's two arguments, the lines on its input, and the
   environment git gave the hook, PATH and HOME restored.
2. The check's stderr and stdout are not captured; its exit is the hook's; a non-zero exit adds one line naming it
   ("refused by the push hook: the project's own push check, <path> (guard.push_check), refused the push (its words
   above)"). Missing or not executable stays the judgment's refusal (push_check(), where).
3. Nothing else moves: push_refusal()'s rules, their environment, order and words. The check moves from
   push_refusal() to push_check(where), (why, path), called by main() after push_refusal() passes. The next pin
   move's install replaces the hook's text; no project names a check yet, so no reinstall is owed before that.
4. The red test above, green with the fix; the retired-remote test's assertion on the refusal's words changes with 2.
5. It lands, and Girsa's pin reaches it, before Girsa names its check: the operator tells Girsa.

## Files

- mishmeret/ref_hook.py: PUSH_HOOK's text; push_refusal() ends at its own rules; push_check(); main() prints the
  check's path on a pass.
- tests/test_ref_hook.py: the new test; the retired-remote test's refusal words.
- notes/push-hook/mutations.json: h9 and h10 re-pointed (their lines moved), h17-h21 the round's.
- docs/REFERENCE.md (the push hook's check item, the `push_check` row), README.md (Limits: a forged word).

## The build

- test_ref_hook.py: 14 passed (scratch sc/pce-green.txt).
- EACH CHANGE RED WITH IT TAKEN OUT (guard-measure's mutate.py, -- tests/test_ref_hook.py -q -x -k 'push_hook or
  way_out'; scratch sc/mut-pce.txt): 20 RED, each at its own case - h17 the check under `env -i` (the word refused
  at the pass), h18 its words to /dev/null (the refusal's line missing), h19 the judgment's refusal not stopping (a
  builder's push let through), h20 the path never printed (the check never run), h21 the refusal's line naming no
  check. h12 (the shim missing) is red now as Python's failure to open it, at its own case: the judgment's exit
  stops the hook.
- Not measured: git's own variables reaching the check (the shell keeps the hook's environment; no test reads one),
  another git or OS.

## Not in this piece

- Girsa's tools/check_push.py's mode (644 there; guard.push_check needs an executable): Girsa's.
