#!/usr/bin/env python3
"""This project's lane check (its config's `land.lane_check`), run by `land.py commit` and `land.py land` from the
repository's top:

    python3 .claude/lane_check.py ROLE [--doc-only] [--because WORDS] [--range A..B] [--plan PLAN]

`--range`, a landing's commits (land.py land: the range, and each commit for its `--because` words), read as the staged
paths are; without it, the staged paths. `--plan`, the builder's code landing: fails when the plan's first `##` section
is not `## The case` (the builder's brief). Each role lands its own work (notes/PLAN-LANE-RANGE.md: until this took
`--range`, no role here could).

Fails (exit 1) on a path outside ROLE's lane in `.claude/lanes.txt` - reported, not failed, under `--because`,
the reviewer's words the commit message then carries; on THE SUITE weakened - an added line of a test file or a pytest
config file that skips a test, narrows what pytest collects or adds a pytest hook or plugin, or of any .py that names
a pytest hook or pytest's private module, or fewer test functions than before - reported, not failed, under words of
its own, `land.py ... --because-tests`, which reach this check in MISHMERET_BECAUSE_TESTS (Board #197 A; unset, as by
an older land.py or by hand, `--because` covers these too); on a path not a `.md` under `--doc-only`; on an added line
of a state file (the config's `sizes.state_files`) that states a pin, a head or a pid as now (size_report.live_values
of the committing tree, which must load: notes/PLAN-LIVE-FACTS.md); and, on every commit, whatever its paths (this
repository is PUBLIC), on an added line holding a personal address, a name or address from the local roster (the display name
joined, or any of its words of three letters or more alone), or this machine's home folder - counted by file, the
text never shown - and on a line of the commit's message so holding one, the file land.py names in
MISHMERET_COMMIT_MESSAGE (notes/PLAN-AUDIT-FIXES.md, item 2; unset, no message is read). The roster is
`.claude/roster.local.json` in the MAIN clone, untracked ({"reviewers": {id: {"display", "email"}}}, a Girsa roster's
shape); without it the names go unchecked and the report says so. An option with no value is refused (exit 2)."""
import fnmatch
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
# THE SUITE (the test methodology audit, 2026-12-13, section 2: the gate reads pytest's exit status alone, so a skip, a
# deselect or a deleted test passes it): an added line that skips a test, narrows what pytest collects or adds a pytest
# hook or plugin, in a test file or a pytest config file, and a net fall in test functions. shortcut: a test body cut
# to `return` or a weakened assert is not seen here - only a mutation or a gate that counts what ran catches it (the
# audit's items 3 and 5, the builder's)
NARROWS = re.compile(r"pytest\.(?:mark\.)?(?:skip|skipif|xfail)\b|\bimportorskip\b|unittest\.(?:skip\w*|expectedFailure)\b"
                     r"|\b__test__\s*=\s*False|\bcollect_ignore\w*|\bpytest_(?:collection_modifyitems|ignore_collect|"
                     r"deselected)\b|\baddopts\b|--deselect\b|\btestpaths\b|\bpython_(?:files|functions|classes)\b"
                     r"|\bnorecursedirs\b|^\+\s*\[(?:pytest|tool[.:]pytest)"
                     # a session ended at 0, SkipTest, a bare mark, a skip imported by name (V152 LOW 1; the run's
                     # exit 0 only: a bare sys.exit( stopped a conftest's stub script, 41857d1)
                     r"|\b(?:os\._exit|sys\.exit)\s*\(\s*(?:0|None|False)?\s*\)|\bSkipTest\b"
                     r"|(?<![\w.])mark\.(?:skip|skipif|xfail)\b"
                     r"|\bfrom\s+pytest\s+import\b.*\b(?:skip|xfail)\b"
                     # ANY HOOK OR PLUGIN, not the three above alone (girsa-verifier, Mishmeret's #455): a conftest's
                     # pyfunc_call hook returning True reports a test asserting False as passed, exit 0
                     r"|\bdef\s+pytest_\w+\s*\(|\bhookimpl\b|\bpytest_plugins\b|\bpytest11\b")
# A HOOK BY ITS NAME, OR PYTEST'S INSIDES, IN ANY .py (the verifier's MEDIUM 1 on c3e47a9, #462): defined in a module
# a conftest imports, assigned a lambda, or the private module's test run patched, each forged a pass outside
# NARROWS's reach. pytest's own hook names (pytest 9.2.0's hookspec module, 52; a test compares them with the installed
# pytest's), kept without their prefix so this file does not name them; and the run method's name, which an item's
# patch, public or on request.node, must spell (V on a28ef21, LOW 1: F8, F9). shortcut: Python that replaces a test's
# run, its function or its report without naming a hook, the private module or the run method (a name built at run
# time, `request.node.obj` reassigned - F4, F10) is not read; the verifier's read is behind it. Nor a plugin's own
# new hook names
PYTEST_HOOKS = (
    "addhooks addoption assertion_pass assertrepr_compare cmdline_main cmdline_parse collect_directory collect_file "
    "collection collection_finish collection_modifyitems collectreport collectstart configure deselected enter_pdb "
    "exception_interact fixture_post_finalizer fixture_setup generate_tests ignore_collect internalerror itemcollected "
    "keyboard_interrupt leave_pdb load_initial_conftests make_collect_report make_parametrize_id markeval_namespace "
    "plugin_registered pycollect_makeitem pycollect_makemodule pyfunc_call report_collectionfinish "
    "report_from_serializable report_header report_teststatus report_to_serializable runtest_call runtest_logfinish "
    "runtest_logreport runtest_logstart runtest_makereport runtest_protocol runtest_setup runtest_teardown runtestloop "
    "sessionfinish sessionstart terminal_summary unconfigure warning_recorded").split()
HOOKED = re.compile(r"\bpytest_(?:" + "|".join(PYTEST_HOOKS) + r")\b|\b_pytest\b|\brun" + r"test\b")
COMPILED = (".pyc", ".pyo")     # compiled Python, which a diff shows as binary, with no line to read (F7)
TEST_DEF = re.compile(r"^[+-]\s*(?:async\s+)?def\s+test\w*\s*\(")
PYTEST_CONFIG = {"conftest.py", "pytest.ini", "tox.ini", "setup.cfg", "pyproject.toml"}


def suite_file(path):
    name = os.path.basename(path)
    return name in PYTEST_CONFIG or (name.endswith(".py") and ("/" + path).find("/tests/") >= 0 or
                                     name.startswith("test_") and name.endswith(".py"))


PERSONAL_ADDRESS = re.compile(r"[._%+-]*[A-Za-z0-9][A-Za-z0-9._%+-]*@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}")
NOT_PERSONAL = re.compile(r"(?i)@(?:example\.(?:com|org|net)|[a-z]+\.example)\b|noreply@anthropic\.com"
                          r"|^ID\+login@users\.noreply\.github\.com$")


def git(*args):
    # quotepath: by default git writes a name that is not ASCII in octal escapes, which match no lane (#2960); decode():
    # text=True would end a line at a lone carriage return, which git does not (#3038)
    return subprocess.run(["git", "-c", "core.quotepath=false", *args], capture_output=True, check=True).stdout.decode()


def live_reader():
    """A LIVE VALUE ON AN ADDED STATE LINE (rule reach 2, notes/PLAN-LIVE-FACTS.md): a pin, a head or a pid written into
    a state file goes stale without the file knowing (#980). The one pattern is the committing tree's
    mishmeret/size_report.py (live_values, the config's state files, the advice): (those three, None), or (None, None,
    None, why) - an import or a config that fails fails the check, never passes it."""
    sys.path.insert(0, os.path.join(git("rev-parse", "--show-toplevel").strip(), "mishmeret"))
    try:
        import size_report
        return size_report.live_values, size_report.STATE_GLOB, size_report.LIVE_ADVICE, None
    except Exception as e:      # noqa: BLE001 - whatever stops the read is said, and fails the check
        return None, None, None, f"{type(e).__name__}: {e}"


def lane(role, path, rows):
    return (any(r == role and k == "may" and fnmatch.fnmatch(path, p) for r, k, p in rows)
            and not any(r == role and k == "not" and fnmatch.fnmatch(path, p) for r, k, p in rows))


def forbidden():
    """(pattern, why names are unchecked or None): the roster's names and addresses, the home folder, and the login
    name alone - a path folded into one word (`-Users-<login>-work-...`, Claude Code's own folder names) carries it
    without the home folder's slashes (girsa-verifier's LOW 1 on 37f9e61)."""
    main = os.path.dirname(git("rev-parse", "--path-format=absolute", "--git-common-dir").strip())
    home = os.path.expanduser("~")
    pats, why = [re.escape(home), r"\b" + re.escape(os.path.basename(home)) + r"\b"], None
    try:
        with open(os.path.join(main, ".claude", "roster.local.json"), encoding="utf-8") as fh:
            people = json.load(fh)["reviewers"].values()
    except (OSError, ValueError, KeyError, AttributeError):
        people, why = (), "no readable .claude/roster.local.json in the main clone: no name was checked"
    for p in people:
        pats += [r"[ ._]?".join(map(re.escape, (p.get("display") or "").split()))] if p.get("display") else []
        # each name alone, a whole word: a surname alone passed at a builder's commit (V134, Board #291); 0 hits as a
        # whole word in this repository's history when added. shortcut: a part of 1-2 letters is not matched alone (an
        # initial would hit every line); if a roster name is that short, list its other forms in the roster
        pats += [r"\b" + re.escape(w) + r"\b" for w in (p.get("display") or "").split() if len(w) > 2]
        pats += [re.escape(p["email"])] if p.get("email") else []
    return re.compile("(?i)" + "|".join(pats)), why


def main(argv):
    value = lambda flag: argv[argv.index(flag) + 1] if flag in argv and argv.index(flag) + 1 < len(argv) else None
    if not argv or argv[0].startswith("-") or any(f in argv and not value(f) for f in ("--range", "--plan", "--because")):
        print(__doc__.strip(), file=sys.stderr)
        return 2
    role, doc_only, because, rng, plan = argv[0], "--doc-only" in argv, value("--because"), value("--range"), value("--plan")
    diff = ["diff", rng] if rng else ["diff", "--cached"]     # a landing's commits, or a commit's staged paths
    with open(os.path.join(HERE, "lanes.txt"), encoding="utf-8") as fh:
        rows = [tuple(line.split()) for line in fh if line.strip() and not line.startswith("#")]
    names = sorted(set(git(*diff, "--name-only", "--no-renames").split("\n")) - {""})
    out, failed = [f"lane check, {role}: {len(names)} path{'s' * (len(names) != 1)} {f'in {rng}' if rng else 'staged'}"], False
    if plan:     # the builder's brief: a piece's plan opens with `## The case`
        try:
            with open(plan, encoding="utf-8") as fh:
                first = next((line.strip() for line in fh if line.startswith("## ")), None)
            why = None if first == "## The case" else f"its first section is {first or 'none'}, not `## The case`"
        except OSError as e:     # a run by hand (land.py names a plan it found): the check's own line, no traceback
            why = f"cannot be read ({e.strerror})"
        if why:
            out.append(f"  THE PLAN {plan}: {why}")
            failed = True
    for p in names:
        if not lane(role, p, rows):
            said = f", ON THE REVIEWER'S WORD ({because})" if because else ""
            out.append(f"  OUTSIDE THE LANE{said}: {p}")
            failed |= not because
        if doc_only and not p.endswith(".md"):
            out.append(f"  NOT A DOCUMENT (--doc-only): {p}")
            failed = True
    pattern, why = forbidden()
    carries = lambda line: [a for a in PERSONAL_ADDRESS.findall(line) if not NOT_PERSONAL.search(a)] or pattern.search(line)
    added, path, hunk, narrowed, tests = {}, None, False, {}, {"+": 0, "-": 0}
    live, state_glob, advice, live_why = live_reader()
    lived, at = [], 0       # (path, its line, the values) on an added state line; `at` the new side's line number
    # not splitlines(), which ends a line at characters that git does not, U+2028 among them (#3038)
    for line in git(*diff, "-U0", "--no-color", "--no-renames").rstrip("\n").split("\n"):
        # a "+++ " line is a header only before the file's first @@: an added line "++ x" reads "+++ x" too, and was
        # left unscanned, the file's next lines filed under it (notes/PLAN-KNOWN-GAPS.md, item 9)
        if line.startswith("diff --git "):
            hunk, path = False, None
        elif line.startswith("@@"):
            hunk = True
            at = int(re.match(r"@@ -\S+ \+(\d+)", line).group(1))
        elif not hunk and line[:4] in ("--- ", "+++ ") and line[4:] != "/dev/null":
            path = line[6:]     # "+++ " after "--- ": a deleted file is named by its "--- " (its tests are counted)
        elif hunk and line[:1] in "+-" and path:
            if line[0] == "+":
                if live and fnmatch.fnmatch(path, state_glob) and live(line[1:]):
                    lived.append((path, at, live(line[1:])))
                at += 1
            if line[0] == "+" and carries(line):
                added[path] = added.get(path, 0) + 1
            suite = suite_file(path)
            if line[0] == "+" and (suite and NARROWS.search(line) or (suite or path.endswith(".py"))
                                   and HOOKED.search(line)):
                narrowed[path] = narrowed.get(path, 0) + 1
            if suite and TEST_DEF.match(line):
                tests[line[0]] += 1
    # land.py always sets it, empty with no word given; one pinned before that sets none, and has --because alone (#2698)
    tested = os.environ.get("MISHMERET_BECAUSE_TESTS", because)
    said = f", ON THE REVIEWER'S WORD ({tested})" if tested else ""
    for p, n in sorted(narrowed.items()):
        out.append(f"  THE SUITE{said}: {p}: {n} added line{'s' * (n != 1)} skip{'s' * (n == 1)} a test, narrow"
                   f"{'s' * (n == 1)} what pytest collects or add{'s' * (n == 1)} a pytest hook or plugin")
    for p in (p for p in names if p.endswith(COMPILED)):
        out.append(f"  THE SUITE{said}: {p}: compiled Python, which a hook or patch can hide in with no line shown")
    if tests["-"] > tests["+"]:
        out.append(f"  THE SUITE{said}: {tests['-'] - tests['+']} test function{'s' * (tests['-'] - tests['+'] != 1)} "
                   f"fewer ({tests['-']} removed, {tests['+']} added)")
    if any(line.startswith("  THE SUITE:") for line in out):       # --because, a word for a path, is none for this
        out.append("  a weakened suite takes the reviewer's words for it: land.py's --because-tests")
        failed = True
    for p, n, values in lived:      # refused (Board #114 A; under B, reported and not failed)
        out.append(f"  LIVE VALUE in {p}, line {n}: {', '.join(values)} - {advice}")
        failed = True
    if live_why:
        out.append(f"  THE LIVE-VALUE CHECK did not load mishmeret/size_report.py: {live_why}")
        failed = True
    for p, n in sorted(added.items()):
        out.append(f"  {p}: {n} added line{' carries' if n == 1 else 's carry'} a personal address, a roster name or "
                   "this machine's home folder (the text is not shown here)")
        failed = True
    if os.environ.get("MISHMERET_COMMIT_MESSAGE"):
        with open(os.environ["MISHMERET_COMMIT_MESSAGE"], encoding="utf-8") as fh:
            n = sum(1 for line in fh if carries(line))
        if n:
            out.append(f"  the commit message: {n} line{' carries' if n == 1 else 's carry'} a personal address, a roster "
                       "name or this machine's home folder (the text is not shown here)")
            failed = True
    out += [f"  {why}"] if why else []
    print("\n".join(out + ["FAIL" if failed else "PASS"]))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
