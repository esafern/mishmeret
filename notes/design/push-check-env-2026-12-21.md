# The project's own push check runs in the hook's clean room - mishmeret-architect, 2026-12-21

Not asked. Found on mishmeret-operator's #1721 (our pin moved to 19c38a7, P), reading P's build against my
push-word-2026-12-20.md, conditions 2 and 6. For mishmeret-builder (the fix), mishmeret-operator (what Girsa is told)
and the reviewer (when).

## The case: measured on a copy; no push on the record has met it yet

P's push hook runs Mishmeret's rules under `env -i` (ref_hook.py:56-60): PATH and HOME as the install wrote them,
GIT_DIR, the two role names and MISHMERET_DIR pass, nothing else; then Python drops git's own variables
(ref_hook.py:272-273). The project's own check, `guard.push_check`, is run from inside that Python with its output
captured (ref_hook.py:191-201). So the check sees the hook's cleaned environment, not the push's, and a check that
lets a push through says nothing to the person.

Measured at main 9b5bbe8, on a copy (`git archive` into a scratch folder), with test_ref_hook.py's `live` fixture: the
operator's `PLACEHOLDER_PUSH_WORD=yes PATH=$PATH:/opt/placeholder HOME=/tmp/placeholder-home git push pushto
main:refs/heads/c9`, `check.sh` writing its environment to a file, a line to stderr and one to stdout, exit 0:

- the check saw `word=unset`; a PATH without `/opt/placeholder`; HOME the install's (`~`), not the push's; no GIT_
  variable; its folder the main clone's top;
- the push went (rc 0), and the push's output held git's two lines alone, neither of the check's.

Who it bites: Girsa. girsa-operator held Girsa's own pre-push install until Mishmeret settled who owns the file
(girsa-operator's #8165 there; Girsa's design-study/STEP-PUSH-RULE-PLAN.md:121-123), so at its move to a pin at or
past 19c38a7 it will name tools/check_push.py in guard.push_check. That check, landed there (57b7fe84b):

- reads the reviewer's word from the push's own line, `os.environ.get("GIRSA_PUSH_WORD", "")` (check_push.py:111).
  Under our hook it is never there. Every push the word opens (a tag, any ref but main to main, a commit not on local
  main, a delete, the two branches #488 there keeps under the word) is refused, and the refusal names
  `GIRSA_PUSH_WORD="<their words>" git push ...` (check_push.py:116), which is refused again. The one way through is
  `--no-verify`, which skips Mishmeret's rules too: the outcome girsa-architect's answer 1 chose the variable to
  avoid (STEP-PUSH-RULE-PLAN.md:105-107).
- prints a line on every push it lets through, the word's record ("printed and trusted, as `--because` is";
  check_push.py:120-124). Under our hook it is dropped on every pass.
- needs PATH and HOME "as the person's shell has them" (STEP-PUSH-RULE-PLAN.md:131-132). It gets the install's.

The gap is my conditions' first. Condition 2 named the form, `GIRSA_PUSH_WORD=...` on the push's own line; condition
6 put the project's check under Mishmeret's hook and named its arguments and input, not its environment or its
output. The plan wrote "in the hook's environment" (PLAN-PUSH-HOOK.md:91), the build read that as the cleaned one, and
neither review names the check's environment (`grep -n -i -E 'push_check|own check|environment'` on
notes/reviews/push-hook-plan-2026-12-21.md and push-hook-build-2026-12-21.md: four lines, three on the role in the
push's environment, one saying the plan reuses the ref hook's environment rules).

Smaller, Girsa's own: tools/check_push.py is mode 644 there (`ls -l`), and guard.push_check needs an executable
(ref_hook.py:194), so every push would be refused "missing or not executable" until Girsa commits its mode.

## The answer: the clean room ends where Mishmeret's judgment ends

Mishmeret's rules keep `env -i`. They read the config, the role and git, and a command must not point them elsewhere
(A GATE IS AS STRONG AS WHERE ITS READER LOOKS). The project's check is a different thing. It runs only after those
rules have passed, it can only add a refusal, and what it reads from the push's line (a word) is put there by design.
A forged variable can make it pass only what Mishmeret's rules already let through, at the bar every check here
stands at (ONE ACCOUNT, ONE BAR). So it runs in the push's own environment, as git ran the hook, and speaks to the
person directly.

Not recommended: a config list of variables for the hook to pass. The hook's text would carry a copy of a config value,
written at install and stale after the next config change (THE SECOND COPY OF THE TRUTH), and PATH, HOME and the
check's words on a pass would still be lost. Nor dropping `env -i` from the whole hook, for the reason above.

## Conditions

1. THE CHECK RUNS IN THE PUSH'S ENVIRONMENT. The hook's shell keeps the push's PATH and HOME before its first line
   sets the install's, and keeps git's lines (`lines=$(cat)`, as the ref hook's text does at :45). It runs
   Mishmeret's judgment as today, and then, only if the judgment passed, runs the check itself, with git's two
   arguments, the lines on its input, and the environment git gave the hook, PATH, HOME and git's variables
   included. The config has one reader: the judgment names the check's absolute path on its standard output, or
   nothing; the shell never reads the config.
2. ITS WORDS REACH THE PERSON. The check's standard error and output are not captured; its exit status is the hook's.
   A non-zero exit adds one line naming the check, as today's refusal does. "Missing or not executable" stays the
   judgment's refusal (ref_hook.py:193-196), as it is.
3. NOTHING ELSE MOVES. Mishmeret's rules, their environment, order and words stay as they are, and the key stays one
   that can only add a refusal. The hook's text changes, so the next pin move's install replaces it (its own hook is
   replaced: ref_hook.py:241-251); no project names a check yet, so no reinstall is owed before that.
4. A TEST THAT IS RED TODAY. Beside test_the_push_hook_refuses_a_retired_remote_by_name_and_url_and_runs_the_projects_own_check:
   a push with a variable on its own line, and PATH and HOME changed there, asserts that the check saw all three and
   that its line on a pass reached the push's output. Red at 9b5bbe8 (the probe above is that red), green with the
   fix. That test's assertion on the refusal's words changes with condition 2.
5. BEFORE GIRSA NAMES ITS CHECK. The fix lands, and Girsa's pin reaches it, before Girsa names tools/check_push.py in
   guard.push_check. Girsa's pin may move earlier without the key: then Mishmeret's hook alone judges its pushes,
   and every push takes the reviewer's word, as push-word's condition 2 says while no hook of the project's refuses.

## Not read, not measured

- Girsa's pushes per day, so the cost of waiting (the reviewer's word on each) is not counted.
- Whether our operator's notice of 19c38a7 has reached Girsa: our record keeps no copy of a send to another project.
- The probe ran git 2.56.1 (Homebrew's, first on PATH); another git's hook environment is not measured.

## The probe

A `git archive` of main 9b5bbe8 into a scratch folder, this file put beside test_ref_hook.py as
`tests/test_arch_probe.py`, run there as `check.py -n 120 -- <the config's python> -m pytest -q -s -p
no:cacheprovider tests/test_arch_probe.py` (rc 0, 1 passed; it prints what it saw and asserts nothing). The scratch
folder was deleted after this note landed.

```python
import os

from test_ref_hook import _git, _put_back, _pushed, _run, _with_guard, live  # noqa: F401


def test_probe_what_the_projects_check_sees(live, tmp_path):
    env, L, B = live, live["L"], live["B"]
    if not os.path.isdir(os.path.join(L, "push.git")):
        _git(L, "init", "-q", "--bare", "push.git")
        _git(B, "remote", "add", "pushto", os.path.join(L, "push.git"))
    saved = _with_guard(env, push_check="check.sh")
    seen = tmp_path / "seen"
    try:
        with open(os.path.join(B, "check.sh"), "w", encoding="utf-8") as fh:
            fh.write(f'#!/bin/sh\n{{ echo "word=${{PLACEHOLDER_PUSH_WORD-unset}}"; echo "path=$PATH"; '
                     f'echo "home=$HOME"; echo "pwd=$(pwd)"; env | sort; }} > {seen}\n'
                     'echo "placeholder: let through, the word printed" >&2\n'
                     'echo "placeholder: on stdout too"\nexit 0\n')
        os.chmod(os.path.join(B, "check.sh"), 0o755)
        rc, _, _, out = _run(env, "ex-operator", "B",
                             "PLACEHOLDER_PUSH_WORD=yes PATH=$PATH:/opt/placeholder HOME=/tmp/placeholder-home "
                             "git push pushto main:refs/heads/c9", {})
        print("RC", rc)
        print("OUT<<", out, ">>")
        print("SEEN<<", seen.read_text() if seen.exists() else "(no file)", ">>")
        print("PUSHED", _pushed(env, "refs/heads/c9"))
    finally:
        _put_back(env, saved)
        if os.path.exists(os.path.join(B, "check.sh")):
            os.remove(os.path.join(B, "check.sh"))
```

Its output, the machine's paths shortened: `RC 0`; OUT held git's `To <scratch>/push.git` and `* [new branch] main ->
c9` alone; SEEN began `word=unset`, `path=<the suite's stub-bin>:<the session's PATH>` (no `/opt/placeholder`),
`home=~`, `pwd=<scratch>/book`, and its `env` listed CLAUDE_CODE_AGENT, HOME, LC_CTYPE, MISHMERET_AS,
MISHMERET_CONFIG, MISHMERET_CONFIG_BY_SHIM, MISHMERET_DIR, MISHMERET_ROLE (empty), PATH, PWD, SHLVL, `_` and
__CF_USER_TEXT_ENCODING, nothing else; `PUSHED` a commit id.
