"""Each rule taken out, one at a time: for every [name, old, new] in MUTATIONS (a JSON list; a fourth element names the
row's own file, else, or with null, FILE), the file (a path inside TREE) with `old` replaced by `new` - exactly once -
on a fresh copy of TREE whole, less .git, .pins/ and .venv/ (never the tree itself; a worktree's .git would share its
index), then pytest run there with PYTEST_ARGS, by the Python that runs this script. A test that needs a git repository
or a clone (the visitor's demo) is left out of the rows' selection: the copy is neither. A link is copied as a link, so
a test that writes through one that leaves TREE writes the original; a row whose own file is behind such a link is
refused.

A fifth element says where the row must go red (Board #176 A): a text, the test's name or words of its failure. The row
is RED only if one test failed, that one alone, and its name (not its file's) or its first `E ` line holds the text;
else it is ELSEWHERE.
With `-x` in PYTEST_ARGS no second failure is seen.

First the same run unmutated, which must pass: a selection that collects nothing, a red suite, or one whose last line
counts no test passed (all of them skipped, or that line kept off by `-qq`) stops it there (girsa-verifier's LOW 2 on
59f84a2: an exit 5 or 2 had read as RED). Then each mutation is RED only on pytest's exit 1
- its tests ran and one failed; any other exit is printed with its code, and a run past LIMIT is TIMEOUT, killed with
what it started. A GREEN, an ELSEWHERE, another exit, a TIMEOUT, or an `old` not found exactly once makes the exit 1.

    python3 -I mutate.py TREE FILE MUTATIONS SCRATCH -- PYTEST_ARGS...

Prints the baseline's result, then RED, GREEN, ELSEWHERE, EXIT <code> or TIMEOUT per mutation, with each test that
failed and the first assertion or error line."""
import json
import os
import re
import shutil
import signal
import subprocess
import sys

DROP_ENV = ("MISHMERET_CONFIG", "MISHMERET_AS", "CLAUDE_PROJECT_DIR")
# THE WHOLE TREE, less these (the architect's mutation-drill condition 2 as settled, 8f334da): four folder lists in a
# row missed the next file a test reads. .git would share a worktree's index; .pins/ and .venv/ are never tracked and
# large, there only when TREE is the main clone itself.
LEFT_OUT = (".git", ".pins", ".venv")
# each pytest run's limit, in seconds: a mutant can make a test wait for ever (#2310; the architect's #665 (b)); the
# whole suite serial takes about 6 minutes
LIMIT = 1200


def run(tree, scratch, pytest_args, rel=None, old=None, new=None):
    """(pytest's exit, its first `E ` line - at exit 0 its counts -, the ids of the tests that failed) on a fresh copy
    of `tree` with `rel`'s `old` replaced by `new`."""
    work = os.path.join(scratch, "mutant")
    shutil.rmtree(work, ignore_errors=True)
    top, keep_out = os.path.abspath(tree), os.path.abspath(scratch)       # a scratch inside the tree is not copied
    # a link stays a link: what is behind one, a credentials file say, is not copied (#2319)
    shutil.copytree(top, work, symlinks=True, ignore=lambda d, names: [
        n for n in names
        if (os.path.abspath(d) == top and n in LEFT_OUT) or os.path.join(os.path.abspath(d), n) == keep_out])
    if rel:
        path = os.path.realpath(os.path.join(work, rel))
        if not path.startswith(os.path.realpath(work) + os.sep):
            raise ValueError(f"{rel} is behind a link that leaves the tree: the row would change the original")
        src = open(path, encoding="utf-8").read()
        open(path, "w", encoding="utf-8").write(src.replace(old, new))
    env = {k: v for k, v in os.environ.items() if k not in DROP_ENV}
    with subprocess.Popen([sys.executable, "-m", "pytest", "-p", "no:cacheprovider", *pytest_args], cwd=work, env=env,
                          stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, stdin=subprocess.DEVNULL,
                          start_new_session=True) as p:
        try:
            out, _ = p.communicate(timeout=LIMIT)
        finally:                    # its group: a child that a test started would outlive pytest
            try:
                os.killpg(p.pid, signal.SIGKILL)
            except (ProcessLookupError, PermissionError):    # gone, or exiting (macOS's EPERM, #687)
                pass
    # after pytest's last summary heading alone: a test's own output may hold such lines
    summary = out.rpartition(" short test summary info ")[2].splitlines()
    failed = [ln.split(" ", 1)[1].split(" - ")[0] for ln in summary if ln.startswith(("FAILED ", "ERROR "))]
    # under -q a set-up that fails is a letter E on the progress line, "E    [100%]": no failure's words
    words = [ln.strip() for ln in out.splitlines() if ln.startswith("E ") and not re.fullmatch(r"E +\[ *\d+%\]", ln)]
    if p.returncode == 0:       # its counts, without colors and time: a test that was skipped tried no rule
        last = re.sub(r"\x1b\[[\d;]*m|=+ ?| in [\d.]+s.*", "", out.rstrip().rpartition("\n")[2])
        return 0 if re.search(r"[1-9]\d* passed", last) else "0 WITH NO TEST PASSED", last.strip(), []
    return p.returncode, words[0] if words else "", failed


def timed(*args):
    """run(), or past LIMIT ("TIMEOUT", its words, no test)."""
    try:
        return run(*args)
    except subprocess.TimeoutExpired:
        return "TIMEOUT", f"past {LIMIT} s", []


def main(tree, rel, mutations, scratch, pytest_args):
    rc, first, _ = timed(tree, scratch, pytest_args)
    if rc != 0:
        print(f"BASELINE EXIT {rc}: the unmutated run must pass before a mutation means anything  {first[:150]}")
        return 1
    print(f"BASELINE passed  {first}")
    bad = 0
    for row in json.load(open(mutations, encoding="utf-8")):
        name, old, new, path, where = (row + [None, None])[:5]
        path = path or rel
        count = open(os.path.join(tree, path), encoding="utf-8").read().count(old)
        if count != 1:
            print(f"NOT FOUND ONCE ({count}): {name}")
            bad = 1
            continue
        rc, first, failed = timed(tree, scratch, pytest_args, path, old, new)
        verdict = "RED  " if rc == 1 else "GREEN" if rc == 0 else rc if rc == "TIMEOUT" else f"EXIT {rc}"
        if rc == 1 and where and not (len(failed) == 1 and (where in failed[0].partition("::")[2] or where in first)):
            verdict = f"ELSEWHERE (not {where!r} alone)"
        print(f"{verdict} {name}  {''.join(f + '  ' for f in failed)}{first[:150]}")
        bad |= not verdict.startswith("RED")
    return bad


if __name__ == "__main__":
    if "--" not in sys.argv or sys.argv.index("--") != 5:
        sys.exit(__doc__)
    sys.exit(main(*sys.argv[1:5], sys.argv[6:]))
