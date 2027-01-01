#!/usr/bin/env python3
"""
mishmeret/land.py - a project runs it through its own shim, `.claude/land.py` (the config's roles and paths, never
another project's names)

Every commit and every landing, one procedure (Board #85 A, step 2; design-study/STEP-LANDING-SCRIPT-PLAN.md, its
section 10 the review's list; girsa-architect's answers in STEP-LANDING-SCRIPT-ARCHITECT.md). The rules it follows were
written in five places and done by hand, or by three scripts each with its own file list (DON'T REINVENT THE WHEEL);
here they are steps, each a git or tool call whose return code is read, and the Board's hold released on every
exit - a stop's SIGTERM, or SIGHUP, included (M07 item 6; notes/PLAN-LAND-SIGNAL.md).

  PYTHON .claude/land.py commit ROLE notes|code -F MESSAGE NAME... [--tests "PYTEST ARGS"...|none] [--because "WORDS"]
                                                                   [--because-tests "WORDS"]
  PYTHON .claude/land.py land ROLE notes|code [--plan PLAN] [--accept FILE::NAME...] [--because WORDS]
                                              [--because-tests WORDS]
  PYTHON .claude/land.py check-conflict FILE... [--accept NAME...]
  PYTHON .claude/land.py gate [--set landing|rebuild|after-apply] [--tree DIR]
  PYTHON .claude/land.py hand pin SHA | prune | drop BRANCH | serve

`commit`: the index empty first; the NAMEs staged and compared; the lane check (`--doc-only` for notes), the message
handed to it; on a branch, a code commit's tests, `--tests` (required: `none` runs none and the message says so; any
other must pass a test, read from the record of what ran, pytest_record/; given more than once, every one is run, all
in one pytest run - so `none`, or an option, beside a second is refused); in the main tree (the config's operator
alone) a code commit takes the reviewer's words (`land.verdict`) and runs the landing gate under the Board's hold,
`--tests` not read; the message's times checked by the role guard's own function; HEAD
unmoved; `git commit -F`.
`land` (in a worktree): a code landing of the role the config's `land.planned` names gives its plan (`--plan`,
committed); a code landing, the verifier's READY TO LAND typed on the Board for its head (`land.verdict`); the names
before the hold (code: a test the branch removed, by a collection, refused before main is held); the hold
(code); the rebase as its own step - stopped, the rule printed; every commit the rebase replayed
checked against the three versions git merged it from, however the rebase was continued; the base on main's tip; the
range's lane check, with the plan (its `## The case`); the landing gate on a copy of the worktree, main's beside it
and compared test by test (code); `git merge --ff-only` in the main
clone; then the gate again on a frozen copy of the main clone taken whole, the config's live rulings file with it
(code); the hold released.
`check-conflict`: at a stopped rebase, each resolved file compared statement by statement with the three versions git
is merging, before it is continued. `gate`: the one home of the gate's file lists.
`hand`, for a session with a door (notes/PLAN-FENCE.md): the hand asked to pin a commit of main, to remove the old pins
that nothing names, to delete a branch that main holds in full, or to start the Board's server again. With a door,
`land` asks the hand for its merge too.

Standard library only, git and the repository's tools by subprocess, nothing from pipeline/ imported: a landing tool
must not depend on the code it lands. Exit 0 done, 1 a red gate, 2 refused.
"""
import argparse
import ast
import collections
import contextlib
import fcntl
import io
import json
import os
import pwd
import re
import shlex
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
import urllib.parse

import check
import config
import fence

HERE = os.path.dirname(os.path.abspath(__file__))
# THE PROJECT'S OWN (its .mishmeret/config.json, `land`): the operator, the role whose code landing names its plan, the
# verifier a code round goes back to, the lane check run at each commit and landing (the project's path to it), the
# live rulings file the frozen gate's copy is checked for, and what a running review server loads (`server_loads`: its entry,
# the folders whose modules it may import - the first first - and the page's folder)
_CFG = config.load()
_LAND = _CFG["land"]
OPERATOR = _CFG["operator"]
BUILDER = _LAND["planned"]
VERIFIER = _LAND["verifier"]
LANE_CHECK = _LAND["lane_check"]
LEDGER = _LAND.get("ledger")        # absent (config.OPTIONAL): the frozen copy's check reads the changed files alone
SERVER = _LAND.get("server")        # absent: a repository with no review server - nothing it loads, nothing to restart
SERVER_CODE_FOLDERS = tuple(SERVER["folders"]) if SERVER else ()

# THE GATE'S LISTS, their one home (in Girsa: START_HERE, LANES.md, two scripts and a test header each wrote the five
# out; no test pinned them) - the project's `land.gate_sets`, each set's environment (`gate_env`), and the test files no
# gate runs, each with why (`hand_run`; a new test file is in a set or there, or the project's test fails)
GATE_SETS = _LAND["gate_sets"]
GATE_ENV = _LAND["gate_env"]
HAND_RUN = _LAND["hand_run"]
# a pytest run's time limit, the gate's and `--tests`' (notes/PLAN-TEST-AUDIT-CODE.md item 4; config.OPTIONAL), and
# the plugin that records what ran, in a folder of its own so nothing else of this package is put on the path (item 1)
GATE_TIMEOUT = _LAND.get("gate_timeout", 1800)
# a code landing needs the verifier's typed READY TO LAND (item 6; config.OPTIONAL, on when absent: the operator times
# the pin move that brings it, once the verifier sends verdicts typed)
LAND_VERDICT = _LAND.get("verdict", True)
HAND_REPLY = 300        # seconds: the hand runs the lane check at each commit of a landing before it moves main
RECORD_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pytest_record")


class Refused(Exception):
    """A step that must not go on: its sentence, exit 2."""


class Red(Exception):
    """A gate that failed: exit 1."""


def git(cwd, *args, env=None):
    """git's run in `cwd`, a name that is not ASCII given as it is: by default git writes it in octal escapes, which
    match no name (#924)."""
    return subprocess.run(["git", "-c", "core.quotepath=false", "-C", cwd, *args], capture_output=True, text=True,
                          env=env)


def said(cwd, *args):
    """git's answer, stripped; refused where git fails."""
    run = git(cwd, *args)
    if run.returncode != 0:
        raise Refused(f"git {' '.join(args)}: {(run.stderr or run.stdout).strip()}")
    return run.stdout.strip()


# THE TOOLS IT CALLS, one function each - the tests replace these, so what the script does with their answers is what
# they test
def lane_check(repo, role, doc_only=False, rng=None, because=None, plan=None, message=None, because_tests=None):
    cmd = [sys.executable, os.path.join(repo, LANE_CHECK), role]
    cmd += ["--doc-only"] * doc_only + (["--range", rng] if rng else []) + (["--because", because] if because else [])
    cmd += ["--plan", plan] if plan else []
    # THE COMMIT'S MESSAGE, to the lane check's run alone (notes/PLAN-AUDIT-FIXES.md, item 2: a PUBLIC repository's scan
    # for personal details never read it): a variable, not an argument - a project's check that does not read it, or
    # parses its arguments strictly (the first project's), is unchanged. The words for the tests the same way (Board
    # #197 A), emptied where none are given: a variable of the caller's shell is nobody's word
    env = dict(os.environ, MISHMERET_BECAUSE_TESTS=because_tests or "")
    if message:
        env["MISHMERET_COMMIT_MESSAGE"] = message
    run = subprocess.run(cmd, cwd=repo, capture_output=True, text=True, env=env)
    return run.returncode, (run.stdout + run.stderr).strip()


# the lines by which a commit carries the reviewer's words: for a path outside the lane, and for a weakened suite
WORDS, TEST_WORDS = "The reviewer's words: %s", "The reviewer's words on the tests: %s"


def unworded(top, role, rng, because, because_tests=None):
    """THE REVIEWER'S WORDS AT A LANDING COVER ONLY THE COMMITS MADE UNDER THEM (the Mishmeret move's step 2, Board #114
    A: `commit --because` passed, and `land` had no way to say the same of the range): the commits of `rng` that fail
    their own lane check, each judged with those of the words that it carries (WORDS, TEST_WORDS, which `commit`
    writes) - so the words at the landing never reach a commit that was not made under them, nor a question that they
    were not given for (Board #197 A). The line is compared whole (girsa-verifier's LOW 2 on 0e730ccf: as a substring,
    words that began another commit's covered it)."""
    bare = []
    for c in said(top, "rev-list", "--reverse", rng).split():
        lines = said(top, "log", "-1", "--format=%B", c).splitlines()
        carried = lambda line, words: words if words and line % words in lines else None
        if lane_check(top, role, rng=f"{c}^..{c}", because=carried(WORDS, because),
                      because_tests=carried(TEST_WORDS, because_tests))[0]:
            bare.append(c[:8])
    return bare


def board(repo, *args):
    """This package's board.py ARGS, run in this process: (exit status, what it said). IN THIS PROCESS, ON THE CONFIG
    READ AT THE START (notes/PLAN-LAND-RELEASE.md; Board #7): a landing's rebase can bring main's newer config into the
    worktree, which an older pin's reader refuses - its release run as a new process failed, and main stayed held.
    `repo` is the callers' and unused: the config is the one this process read.
    ITS HINTS NAME THE BOARD'S STAND-IN (V67 LOW 1): board.py names itself by MISHMERET_AS, which the shim set to this
    land.py's; for the call it is the Board's own, `.claude/board/board.py` beside it (mishmeret_shim.py's layout)."""
    out, was = io.StringIO(), os.environ.get("MISHMERET_AS")
    if was:
        os.environ["MISHMERET_AS"] = os.path.join(os.path.dirname(was), "board", "board.py")
    try:
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            import board as board_py    # inside: its import reads the config's Board part, which a project may lack
            rc = board_py.main(list(args))
    except Exception as e:          # a fault is a status, as a process's was: the caller says it
        return 1, f"{out.getvalue()}{type(e).__name__}: {e}".strip()
    finally:
        if was:
            os.environ["MISHMERET_AS"] = was
    return rc, out.getvalue().strip()


def own_hold(role):
    """True when ROLE holds main by this session's own hand (or by a hold with no session): land.py keeps it (#102). A
    hold whose session is another's - its process gone, so `hold` takes it over - is not kept, as before (V109 NOTE 1).
    A Board that cannot be read: False, so `hold` runs and says why."""
    try:
        import board as board_py
        now = board_py.held()
        return bool(now and now["role"] == role and now.get("session") in (None, board_py._session()[0]))
    except Exception:
        return False


def _hold_refusal(role):
    """Why ROLE's notes move of main waits for a hold - board.py's one rule (notes/PLAN-HOLD-WAIT.md; Board #66 A: a
    notes move inside another's landing threw its gate away, 28 times in 123 holds) - or None. Refused, never waited
    for (the architect's #875). A Board that cannot be read lets the move go, said (its condition 2)."""
    try:
        import board as board_py
        refusal = board_py.hold_refusal(board_py.held(), role, board_py._session()[0])
    except Exception as e:
        print(f"  the Board's hold could not be read ({type(e).__name__}: {e}) - main moved without it")
        return None
    return refusal and f"{refusal} - run this again after its release, before your session ends"


def project_python():
    """The gate's Python (#102, the reviewer: "how can we prevent it from using sys python to start with?"): the config's
    `python`, from the main clone - a worktree may lack the venv, and the frozen gate runs in a copy - else this
    process's own. One named but missing is refused: never a silent fall-back to whichever Python started land.py."""
    cfg = config.load()
    if "python" not in cfg:
        return sys.executable
    path = config.expand(cfg["python"], config.main_clone(config.root()))
    if not os.access(path, os.X_OK):
        raise Refused(f"the config's python is {cfg['python']!r}, and {path} is not there to run: make it (the "
                      f"project's environment), or correct the config")
    return path


def _record_folder():
    """Where the record of what ran is made: the state folder, which no fence opens (notes/PLAN-FENCE-AUDIT.md, 2). In
    scratch (None) for a gate that runs in a fence itself, and for a project with no state folder."""
    cfg = config.load()
    if "state_dir" not in cfg or fence.inside():
        return None
    folder = config.expand(cfg["state_dir"], config.main_clone(config.root()))
    os.makedirs(folder, exist_ok=True)
    return folder


def _copies_place():
    """Where a landing's copies are made (notes/PLAN-GATE-PLACE.md): on a Mac a folder of their own among the account's
    caches, by the account's home and never $HOME. In scratch (None) for a landing that runs in a fence itself, and on
    another system. The tests (tests/conftest.py) and the demo, which writes in its own folder, alone name another."""
    if sys.platform != "darwin" or fence.inside():
        return None
    return os.environ.get("MISHMERET_TEST_COPIES") or os.path.join(
        pwd.getpwuid(os.getuid()).pw_dir, "Library", "Caches", "mishmeret-land")


def _copies_folder():
    """A new folder for one landing's copies. What lies in the place already is named and left: a landing stopped in its
    gate has no time to remove a big clone's copy."""
    place = _copies_place()
    if place:
        try:
            fence.made(place, mode=0o700)
        except (ValueError, OSError) as e:
            raise Refused(f"no place for the landing's copies: {e}")
        for left in sorted(os.scandir(place), key=lambda entry: entry.name):
            with contextlib.suppress(FileNotFoundError):        # another landing's, which ended meanwhile
                if left.is_dir(follow_symlinks=False):
                    day = time.strftime("%Y-%m-%d", time.localtime(left.stat(follow_symlinks=False).st_mtime))
                    print(f"  also in {place}: {left.name}, of {day}: a landing that was stopped, unless one is "
                          "running")
    return tempfile.mkdtemp(prefix=f"{_CFG['project'].lower()}-land-", dir=place)


def run_pytest(label, tree, args, env=None, record=None):
    """pytest with `args` in the folder `tree`, its output to a log (check.run_to_log, the one function that runs a
    command to a log; mishmeret-architect's condition 2, notes/design/check-wrapper-2026-12-03.md): its exit status, its
    last line printed under `label`, and on a failure its FAILED lines and the log's path (the log removed on a pass).
    Run by the project's Python (project_python), the one place that picks it (PLAN-UV-SUPPORT.md item 3 meets it).
    ONE RECORD OF WHAT RAN (notes/PLAN-TEST-AUDIT-CODE.md items 1 and 4): the plugin pytest_record/ writes {test id:
    outcome}, read into `record` where a dict is given; exit 0 with no record is refused - nothing ran (`--version`,
    `--help`). The run is killed after the config's `land.gate_timeout` seconds (exit 124)."""
    fd, path = tempfile.mkstemp(prefix="pytest-record-", suffix=".json", dir=_record_folder())
    os.close(fd)
    os.unlink(path)                             # absent until the plugin writes it at the session's end
    base = os.environ if env is None else env
    env = dict(base, MISHMERET_PYTEST_RECORD=path,
               PYTHONPATH=os.pathsep.join(filter(None, (RECORD_DIR, base.get("PYTHONPATH")))))
    try:
        rc, log = check.run_to_log([project_python(), "-m", "pytest", *args, "-q", "-p", "no:cacheprovider", "-p",
                                    "pytest_record"], cwd=tree, env=env, timeout=GATE_TIMEOUT)
        wrote = os.path.exists(path)
        if wrote and record is not None:
            with open(path, encoding="utf-8") as fh:
                record.update(json.load(fh))
    finally:
        if os.path.exists(path):
            os.unlink(path)
    with open(log, encoding="utf-8", errors="replace") as fh:
        lines = fh.read().strip().splitlines()
    print(f"  {label} in {tree}: exit {rc}: {lines[-1] if lines else 'no output'}")
    if rc == 0 and not wrote:
        os.unlink(log)
        raise Refused(f"{label}: pytest exited 0 and wrote no record of what ran (pytest_record): it passed no test - "
                      f"`--version` or `--help` runs none")
    if rc:
        print("".join(f"    {line}\n" for line in lines if line.startswith("FAILED"))[:4000], end="")
        print(f"  the whole log: {log}")
    else:
        os.unlink(log)
    return rc


def run_gate(tree, name, record=None, label=None):
    """The gate set `name` in the folder `tree`: pytest's exit status, its last line printed."""
    return run_pytest(label or f"gate ({name})", tree, GATE_SETS[name], dict(os.environ, **GATE_ENV.get(name, {})),
                      record)


def compared(main, branch):
    """THE GATE COMPARED WITH MAIN, by test id (notes/PLAN-TEST-AUDIT-CODE.md item 3; mishmeret-architect's condition
    9): (the branch's passed count, main's, the ids that passed on main and are skipped, xfailed, deselected or not
    collected at all on the branch). Counts alone pass a swap - one test skipped, a trivial one added; or a test file
    renamed out of pytest's pattern, trivial ones added (V167 MEDIUM 2: the lane check's diff counts that even)."""
    on_main = [i for i, outcome in main.items() if outcome == "passed"]
    lost = sorted(i for i in on_main if branch.get(i, "absent") in ("skipped", "xfailed", "deselected", "absent"))
    return sum(outcome == "passed" for outcome in branch.values()), len(on_main), lost


def _memory_level():
    """macOS's own memory pressure level: 1 normal, 2 a warning, 4 critical. None where it cannot be read (Linux)."""
    try:
        return int(subprocess.run(["sysctl", "-n", "kern.memorystatus_vm_pressure_level"], capture_output=True, text=True,
                                  timeout=10).stdout)
    except (OSError, ValueError, subprocess.SubprocessError):
        return None


def pressure():
    """(whether this machine is under pressure, why) - Board #246 A, notes/PLAN-TWO-GATES.md: low resource mode is on, or
    macOS warns of its memory. One project's config runs the machine's CPU watch, so its state is looked for on this
    project's Board and on those of `projects`. A reading that is not there, or is old, is no pressure, and is said."""
    import board as board_py
    folders = [board_py.board_dir()]
    for name in _CFG.get("projects", {}):
        with contextlib.suppress(config.ConfigError):
            folders.append(config.other_project(name)["board_dir"])
    mode = "not read"
    for folder in folders:
        try:
            with open(os.path.join(folder, "cpu_watch.json"), encoding="utf-8") as fh:
                state = json.load(fh)
            if time.time() - state["last"]["at"] <= board_py.CPU_STALE:
                mode = "on" if "on" in (mode, state.get("mode")) else "off"
        except (OSError, ValueError, KeyError, TypeError, AttributeError):
            continue
    level = _memory_level()
    return mode == "on" or (level or 0) > 1, (f"low resource mode {mode}, macOS's memory level "
                                              f"{'not read' if level is None else f'{level} (1 is normal)'}")


def _gate_beside_main(where, tip, because_tests, copy):
    """The branch's landing gate, and main's own at `tip` beside it, in parallel, on a clone in `copy` - after it where
    the machine is under pressure (`pressure()`, read once, here), and then not at all if the branch's is red. Run at every
    code landing, no record of main kept (V162 MEDIUM 1: one keyed by main's tree would have hit at 0 of the last 7
    landings; measured, the pair took no longer than one). Red: the branch's gate failed. Refused, unless
    `because_tests` carries the reviewer's words: the branch passes fewer tests than main, or one that passed on main is
    skipped, xfailed, deselected or not collected on it - narrowing in any form, an ini's `-k`, a conftest's skip, a file
    renamed out of pytest's pattern alike. A stop in this gate kills main's too (check.stop_all). Same machine, both
    runs: no tolerance (condition 11)."""
    base, own = _clone_at(where, os.path.join(copy, "tip"), tip), _branch_copy(where, os.path.join(copy, "branch"))
    on_main, on_branch, main_side = {}, {}, {}
    pressed, why = pressure()
    print(f"  the branch's gate and {where.main_branch}'s run {'one after the other' if pressed else 'side by side'}: {why}",
          flush=True)

    def run_main():
        try:
            main_side["rc"] = run_gate(base, "landing", on_main, f"gate (landing) on {where.main_branch} {tip[:8]}")
        except Exception as e:      # said below; a stop (SystemExit) goes on up, where main's gate has no thread
            main_side["error"] = e
    beside = threading.Thread(target=run_main)
    if not pressed:
        beside.start()
    try:
        rc = run_gate(own, "landing", on_branch)
        if not pressed:
            beside.join()       # in here: a stop while main's gate alone still runs ends it too (#3171)
    except BaseException:
        check.stop_all()        # main's gate too, before the join waits on it (V167 MEDIUM 1)
        raise
    finally:
        if not pressed:
            beside.join()
    if rc:
        raise Red(f"the landing gate is red on the copy of {where.top}")
    if pressed:
        run_main()
    if "error" in main_side:
        raise Refused(f"main's gate at {tip[:8]}, run beside the branch's, did not finish: {main_side['error']}")
    if main_side["rc"] and not on_main:
        raise Refused(f"main's gate at {tip[:8]} exited {main_side['rc']} with no record of what ran: nothing to "
                      f"compare the branch with - gate main (land.py gate --tree <a copy of {where.main_tree}>)")
    skipped = sum(outcome == "skipped" for outcome in on_branch.values())
    if skipped and fence.inside():          # the fence's own among them, which no fence can run (Board #198 A)
        print(f"  {skipped} tests skipped; this gate ran inside a fence")
    n, m, lost = compared(on_main, on_branch)
    if n >= m and not lost:
        print(f"  the gate against {where.main_branch}: the branch passes {n} tests, {where.main_branch} {m}")
        return
    _narrowed("THE GATE", f"the branch passes {n} tests and {where.main_branch} {m}" + (
        f"; passed on {where.main_branch} and skipped, xfailed, deselected or not collected here {_listed(lost)}"
        if lost else ""), because_tests)


def _clone_at(where, folder, sha):
    """A clone of the main tree in `folder`, checked out detached at `sha` - the gate beside main's and the names
    before the hold's, one way made (mishmeret-verifier's #1048 NOTE 2)."""
    said(os.path.dirname(folder), "clone", "-q", "-s", "--no-checkout", where.main_tree, folder)
    said(folder, "checkout", "-q", "--detach", sha)
    return folder


def _branch_copy(where, folder):
    """THE BRANCH GATED ON A COPY THAT NO ONE EDITS (Board #182 A; notes/PLAN-182.md): an edit made in the worktree while
    its gate ran was read by the tests that came later, and a pass was then of no commit. The worktree taken whole into
    `folder`, not a clone of the branch: a clone lacks what git ignores, and the tests that read it are skipped there.
    Refused where a tracked file of the copy is not HEAD's: edited since `land` found the worktree clean."""
    head = said(where.top, "rev-parse", "HEAD")
    _whole(where.top, folder, "the worktree")
    # a worktree's .git is a file that leads to its own index and HEAD: the copy has a repository of its own instead
    os.unlink(os.path.join(folder, ".git"))
    said(os.path.dirname(folder), "clone", "-q", "-s", "--no-checkout", where.main_tree, folder + "-git")
    os.rename(os.path.join(folder + "-git", ".git"), os.path.join(folder, ".git"))
    said(folder, "update-ref", "--no-deref", "HEAD", head)
    said(folder, "reset", "-q")
    edited = said(folder, "diff", "--name-only", "HEAD").splitlines()
    if edited:
        raise Refused(f"{', '.join(edited)} edited in the worktree before the gate had its copy: commit it or set it "
                      "aside in a patch, then land again")
    for d, dirs, names in os.walk(folder):      # a link that leaves the worktree by a relative path leads there still
        at = os.path.join(where.top, os.path.relpath(d, folder))
        for p, n in ((os.path.join(d, n), n) for n in dirs + names):
            if os.path.islink(p) and not os.path.isabs(to := os.readlink(p)):
                if not os.path.normpath(os.path.join(d, to)).startswith(folder + os.sep):
                    os.unlink(p)
                    os.symlink(os.path.normpath(os.path.join(at, to)), p)
    return folder


def _listed(ids):
    return f"({len(ids)}): " + ", ".join(ids[:10]) + (" ..." if len(ids) > 10 else "")


def _narrowed(step, why, because_tests):
    """The narrowed suite's words, the gate beside main's and the names before the hold's (#1048 NOTE 2): refused
    unless `because_tests` carries the reviewer's words; said with them. A word for a path is none for this (Board
    #197 A: "Board #80 A", the drill's folder, had passed 33 renamed tests)."""
    if not because_tests:
        raise Refused(f"{why} - the suite narrowed: restore the tests, or land with the reviewer's words for them "
                      f"(--because-tests '<their words>')")
    print(f"  {step}, ON THE REVIEWER'S WORD ({because_tests}): {why}")


def collect_names(tree, record, label):
    """The landing set collected in `tree`, not run (`--collect-only`; pytest_record writes each id `collected` or
    `deselected`): its exit status."""
    return run_pytest(label, tree, [*GATE_SETS["landing"], "--collect-only"],
                      dict(os.environ, **GATE_ENV.get("landing", {})), record)


def _names_before_hold(where, because_tests, copy):
    """THE NAMES BEFORE THE HOLD (notes/PLAN-NAMES-CHECK.md; girsa-operator's #964, the reviewer's #89 A): a test the
    branch removed - deleted, renamed, moved, or deselected at its head - refused before main is held, by the gate's
    own compared(), in a collection's seconds rather than after both gates. The head (its worktree) and the branch's
    merge base with main (a clone in `copy`, removed with it) are collected side by side; main's tip only when the
    base collects a test the head does not (#1048 LOW 2). Main's side is each id collected at both the base and the
    tip, so main's newer test and main's own removal are not the branch's (the architect's #1045). It only refuses:
    a collection that fails decides nothing, and the gate beside main reads the rebased branch after it."""
    tip = said(where.main_tree, "rev-parse", where.main_branch)        # read again under the hold, by the gate
    base = said(where.top, "merge-base", "HEAD", tip)
    clone = os.path.join(copy, "names")
    records, failed = {"head": {}, "base": {}, "tip": {}}, []

    def collect(at, tree, sha):
        try:
            rc = collect_names(tree, records[at], f"names at the {at} {sha[:8]}")
        except Exception as e:      # run_pytest's refusal, a record unread, an OSError (#1062 LOW 1)
            rc = f"{type(e).__name__}: {e}"
        if rc:
            failed.append(f"the collection at the {at} {sha[:8]}: {rc}")
    _clone_at(where, clone, base)
    beside = threading.Thread(target=collect, args=("base", clone, base))
    beside.start()
    try:
        collect("head", where.top, said(where.top, "rev-parse", "HEAD"))
    except BaseException:
        check.stop_all()
        raise
    finally:
        beside.join()
    ids = lambda at: {i for i, v in records[at].items() if v == "collected"}
    if not failed and not ids("base") - ids("head"):
        print("  the names before the hold: the head collects every test the base does")
        return
    if not failed:
        said(clone, "checkout", "-q", "--detach", tip)
        collect("tip", clone, tip)
    if failed:      # an import error at the base, a timeout: the gates decide, as before this check
        print(f"  the names before the hold: {failed[0]} - it decides nothing, the gates do")
        return
    lost = compared({i: "passed" for i in ids("base") & ids("tip")}, records["head"])[2]
    if not lost:
        print(f"  the names before the hold: the head collects every test {where.main_branch} and the base both do")
        return
    _narrowed("THE NAMES", f"before the hold, the branch's head deselects or no longer collects tests "
                           f"{where.main_branch} {tip[:8]} and the branch's base {base[:8]} both collect "
                           f"{_listed(lost)}", because_tests)


def time_refusal(text, now=None):
    """The role guard's own check of a written time (`future_time_refusal`), on a message the guard never sees - a
    file the script commits (girsa-architect's Q7). `now` is the clock's, or a test's fixed one. The guard is this
    package's own (until the move, the main tree's copy, loaded by path)."""
    import role_guard
    return role_guard.future_time_refusal(text, now)


class Where:
    """Which tree the command runs in, read from git: its top, its git folder, the main clone and its branch."""

    def __init__(self, cwd):
        self.top = os.path.realpath(said(cwd, "rev-parse", "--show-toplevel"))
        self.git_dir = os.path.realpath(said(cwd, "rev-parse", "--absolute-git-dir"))
        common = said(cwd, "rev-parse", "--git-common-dir")
        common = os.path.realpath(common if os.path.isabs(common) else os.path.join(self.top, common))
        self.common = common
        self.main_tree = os.path.dirname(common)
        self.in_main = self.top == self.main_tree
        self.main_branch = said(self.main_tree, "symbolic-ref", "--short", "HEAD")


def session_refusal(role, where, verb):
    """Why ROLE may not run this, or None (girsa-verifier's MEDIUM 1: the guard never sees the git this script runs, so
    the role is the session's own, never an argument's alone). `config.session_role()`: the role a session was started
    as; the role guard refuses a command that sets it (girsa-operator's, Board #86)."""
    agent = config.session_role()
    if not agent:
        return ("this is no role's session (neither MISHMERET_ROLE nor CLAUDE_CODE_AGENT is set): land.py commits and "
                "lands for a role")
    if agent != role:
        return f"this session is {agent}, not {role}: a role commits and lands as itself"
    if where.in_main and (verb != "commit" or role != OPERATOR):
        return (f"the main tree is {OPERATOR}'s alone, and it only commits there"
                if verb == "commit" else "land runs in a role's worktree, never in the main tree")
    return None


def _staged(cwd):
    return sorted(filter(None, said(cwd, "diff", "--cached", "--name-only", "--no-renames").split("\n")))


# THE MAIN TREE'S ONE LOCK (notes/PLAN-LAND-RACE.md; girsa-verifier's FINDING, the first project, 2026-11-13 07:54:13:
# a main-tree commit's failure path reset HEAD in the second a notes landing's merge moved it, and the landing was
# undone): every git write land.py makes to the main tree - a commit's staging, its commit and its unstaging, a
# landing's merge and the check after it - is made under it, so no two interleave. Held for git's steps alone, never
# across a gate, so a wait is short; the kernel's (flock), so any exit releases it, SIGKILL too. It protects only
# between two processes that both run it: a tree on an older pin takes none until every tree's pin passes this piece.
LOCK = "mishmeret-land.lock"
LOCK_SAID_AFTER = 2         # seconds: then the waiter says, once, whom it waits for (girsa-verifier's LOW 3)


@contextlib.contextmanager
def main_lock(where, step):
    """The main tree's lock for `step` (its holder's process id and step written into the lock file)."""
    with open(os.path.join(where.common, LOCK), "a+", encoding="utf-8") as fh:
        start = time.time()
        while True:
            try:
                fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except BlockingIOError:
                if time.time() - start < LOCK_SAID_AFTER:
                    time.sleep(0.05)
                    continue
                fh.seek(0)
                print(f"  waiting for the main tree's lock ({LOCK}), held by {fh.read().strip() or 'a process'}",
                      flush=True)
                fcntl.flock(fh, fcntl.LOCK_EX)
                break
        fh.seek(0)
        fh.truncate()
        fh.write(f"process {os.getpid()}: {step}\n")
        fh.flush()
        yield


def commit(role, kind, message, names, tests=None, because=None, because_tests=None, cwd="."):
    where = Where(cwd)
    refusal = session_refusal(role, where, "commit")
    if refusal:
        raise Refused(refusal)
    # A CODE COMMIT ON A BRANCH NAMES ITS TESTS (notes/PLAN-AUDIT-FIXES.md, item 5: none ran without --tests, and where no
    # landing follows - this repository - no gate did either). `none` where no test can name the change
    # (girsa-architect, the first project's f6f25c9c), said in the message. In the main tree the gate runs instead.
    # A CODE COMMIT IN THE MAIN TREE has no head a verdict could name before it is made: the reviewer's words instead
    # (notes/PLAN-TEST-AUDIT-CODE.md item 6; mishmeret-architect's condition 7)
    if kind == "code" and where.in_main and LAND_VERDICT and not because:
        raise Refused(f"a code commit in the main tree has no head for {VERIFIER}'s verdict to name: commit it with "
                      f"the reviewer's words (--because '<their words>'), or land it from a branch with the verdict")
    untested = kind == "code" and not where.in_main and tests == "none"
    if kind == "code" and not where.in_main and not tests:
        raise Refused('a code commit on a branch names the tests its change touches: --tests "tests/..." - or '
                      '--tests none where no test can, which the message then says')
    if _staged(where.top):
        raise Refused(f"the index already holds {', '.join(_staged(where.top))} - stage nothing by hand: name the "
                      f"files here, and nothing of another's is swept in")
    head = said(where.top, "rev-parse", "HEAD")
    with open(message, encoding="utf-8") as fh:
        text = fh.read().strip()
    if untested:
        text = f"{text}\n\nNo test was run (--tests none)."
    for line, words in ((WORDS, because), (TEST_WORDS, because_tests)):
        if words:
            text = f"{text}\n\n{line % words}"
    # AN OLD MESSAGE (notes/PLAN-ACTION-JOURNAL.md; Board #202 A): by its words, since git changes the space round them
    for was in said(where.top, "log", "-200", "-z", "--pretty=format:%h %B").split("\0"):
        sha, *words = was.split()
        if words == text.split():
            raise Refused(f"this is {sha}'s message, word for word: most often the file still holds an old text. Write "
                          f"the new one under a fresh name")
    refusal = time_refusal(text)
    if refusal:
        raise Refused(refusal)
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", newline="\n", suffix=".txt", delete=False) as fh:
        fh.write(text + "\n")
    locked = (lambda step: main_lock(where, f"{role}'s commit, {step}")) if where.in_main else (
        lambda step: contextlib.nullcontext())
    try:
        with locked("staging"):
            added = git(where.top, "add", "--", *names)
            staged = _staged(where.top) if added.returncode == 0 else []
        if added.returncode != 0:
            raise Refused(f"git add: {added.stderr.strip()}")
        if staged != sorted(set(names)):
            raise Refused(f"staged {staged}, named {sorted(set(names))} - a name that is ignored, unchanged or "
                          f"misspelt stages nothing")
        rc, output = lane_check(where.top, role, doc_only=kind == "notes", because=because, message=fh.name,
                                because_tests=because_tests)
        print(output)
        if rc:
            raise Refused("the lane check refused")
        if kind == "code" and where.in_main:
            _held(where.main_tree, role, "a code commit in the main tree", lambda: _gated(where.top),
                  "the gate passed but the commit is NOT made, its names unstaged - commit again once main is free")
        elif kind == "code" and not untested:
            ran = {}
            rc = run_pytest("the tests named", where.top, shlex.split(tests), record=ran)
            if rc == 5:                             # pytest's "no tests collected" (found by the plan's rehearsal)
                raise Refused(f"--tests {tests!r} collected no test: name the tests the change touches")
            if rc:
                raise Red(f"the tests named exited {rc}")
            # A TEST RAN AND PASSED, read from the record of what ran (notes/PLAN-TEST-AUDIT-CODE.md items 1-2):
            # `--collect-only` or a skip-all exit 0 with none passed
            if "passed" not in ran.values():
                said_ = ", ".join(f"{n} {o}" for o, n in sorted(collections.Counter(ran.values()).items()))
                raise Refused(f"--tests {tests!r} passed no test (the record: {said_ or 'nothing ran'}): name the "
                              f"tests the change touches, or --tests none where no test can")
        with locked("committing"):
            if said(where.top, "rev-parse", "HEAD") != head or _staged(where.top) != staged:
                raise Refused("HEAD or the staged names moved while the checks ran")
            refusal = where.in_main and kind != "code" and _hold_refusal(role)   # a code one held main for its gate
            if refusal:
                raise Refused(refusal)
            done = git(where.top, "commit", "-q", "-F", fh.name)
        if done.returncode != 0:
            raise Refused(f"git commit: {(done.stderr or done.stdout).strip()}")
    except BaseException:
        # ITS OWN NAMES ALONE (notes/PLAN-LAND-RACE.md): a path reset writes the index and never HEAD - `git reset -q`
        # resolved HEAD at its start and wrote it at its end, undoing a merge made between the two
        with locked("unstaging"):
            unstaged = git(where.top, "reset", "-q", "--", *names)
        if unstaged.returncode != 0:
            print(f"  NOT UNSTAGED: {' '.join(names)} ({(unstaged.stderr or unstaged.stdout).strip()}) - unstage them: "
                  f"git reset -q -- {' '.join(shlex.quote(n) for n in names)}")
        raise
    finally:
        os.unlink(fh.name)                                # the message file, on every exit
    print(f"  committed {said(where.top, 'log', '--oneline', '-1')}")


def _gated(tree, name="landing"):
    if run_gate(tree, name):
        raise Red(f"the {name} gate is red in {tree}")


def _held(main_tree, role, why, step, finished):
    """`step` run under the Board's hold for ROLE, released on every exit. `finished`: what stands when the step passed
    and only the release failed - the caller's to say (a landing is on main; a main-tree commit is not made).
    A HOLD THE ROLE TOOK BY HAND IS ITS OWN (#102): this session's own hold is neither taken again - its why stays the
    role's (V109 NOTE 2) - nor released on any exit; the role releases it when done."""
    if own_hold(role):
        print(f"  main already held by {role} by hand - kept after {why!r}: release it yourself when done")
        return step()
    rc, output = board(main_tree, "hold", "--role", role, "--why", why)
    # land.py's own line, not the hold command's hint for a hand caller (#102: it read as the role's to release)
    print(f"  {output.split(' - release it after the landing')[0]}" + ("" if rc else " - land.py releases it"))
    if rc:
        raise Refused("the Board refused the hold")
    try:
        done = step()
    except BaseException:
        _release(main_tree, role)       # said when it fails; the step's own error is the one raised
        raise
    if _release(main_tree, role):
        raise Refused(f"main is still held after {why!r}: {finished}, and only the release failed (above) - run "
                      f"`board.py release --role {role}`")
    return done


def _release(main_tree, role):
    """The Board's release for ROLE, its status read: a failure is said, with the command that frees main."""
    rc, output = board(main_tree, "release", "--role", role)
    print(f"  {output}")
    if rc:
        print(f"  MAIN IS STILL HELD by {role}: the release failed (exit {rc}) - every later landing is refused until "
              f"`board.py release --role {role}` is run")
    return rc


STAMP = "land-rebase-%s.json"


# GIRSA-BUILDER'S CODE LANDING NAMES ITS PLAN (Board Q&A #62, gate 1, the reviewer's "go" of 2026-10-27, through
# girsa-operator: C11 was built and landed for stop marks no one could make, and no tool read its case). The range's
# lane check runs with it, so check_lane.py --plan reads its `## The case` at each such landing. The builder's alone
# (Board #99, the reviewer's "99 B"): the other roles' code landings, and any notes landing, need none - a plan they name
# is checked the same way; girsa-operator's same-day fixes are commits in the main tree, never a landing.
def named_plan(where, cwd, plan):
    """PLAN as a path in the worktree, committed at HEAD - refused when there is none."""
    if not plan:
        raise Refused(f"a code landing of {BUILDER} names its plan: --plan PLAN, the plan whose `## The case` this "
                      f"work serves (Board Q&A #62, gate 1; #99 B); a round on {VERIFIER}'s findings names its "
                      "piece's plan")
    rel = os.path.relpath(os.path.realpath(os.path.join(cwd, plan)), where.top)
    if git(where.top, "cat-file", "-e", f"HEAD:{rel}").returncode != 0:      # outside the tree too
        raise Refused(f"no plan at {plan} in the branch's HEAD: a plan is committed before its landing")
    return rel


def _patch_id(top, base, head):
    """`git diff BASE HEAD | git patch-id --verbatim`'s id, or None where git cannot give one. Verbatim: `--stable`
    drops whitespace, so a change of indentation alone - which can change what Python does - kept the verdict's id
    (V172 MEDIUM 2)."""
    diff = git(top, "diff", base, head)
    if diff.returncode != 0 or not diff.stdout:
        return None
    pid = subprocess.run(["git", "-C", top, "patch-id", "--verbatim"], input=diff.stdout, capture_output=True,
                         text=True)
    return pid.stdout.split()[0] if pid.returncode == 0 and pid.stdout.strip() else None


def verdict_refusal(where, role, because, head="HEAD"):
    """A CODE LANDING NEEDS THE VERIFIER'S WORD (notes/PLAN-TEST-AUDIT-CODE.md item 6; mishmeret-architect's conditions
    5 and 7): the Board's READY TO LAND (board.LANDS) from `land.verifier` to ROLE, typed with its head. It matches the
    newest commit C of the branch it can, by `git patch-id --verbatim` of the range from main up to it - the verified
    head itself, or the same change after a clean hand rebase - and every commit after C passes the lane check's
    doc-only test (V162 MEDIUM 2: a state or
    log commit after the verdict passes; a code fix goes back). THE LAST WORD COUNTS (Board #180 A): of the verifier's
    words that cover the branch so, whatever sha each names, the newest is READY TO LAND, or nothing lands. The
    verifier's own code landing takes the reviewer's words instead: no role verifies itself. `land.verdict` false: no
    check. None, or the refusal."""
    if not LAND_VERDICT:
        return None
    if role == VERIFIER:
        return None if because else (f"{role} verifies the others' code, not its own: land it with the reviewer's "
                                     f"words (--because '<their words>')")
    import board as board_py
    words = [(n, m["head"], m["verdict"]) for n, m in sorted(board_py.messages().items(), reverse=True)
             if m.get("role") == VERIFIER and m.get("to") == role and m.get("head")]                # newest first
    base = said(where.top, "merge-base", head, where.main_branch)
    commits = said(where.top, "rev-list", f"{base}..{head}").split()        # newest first
    ids, code, passed = {}, {}, None
    for at, c in enumerate(commits):
        ids.setdefault(_patch_id(where.top, base, c), at)
    for n, h, word in words:
        known = git(where.top, "merge-base", h, where.main_branch)
        since = known.stdout.strip()
        pid = known.returncode == 0 and _patch_id(where.top, since, h)
        if pid and pid not in ids:                  # documents on top of the code it names, written again since
            under = said(where.top, "rev-list", "-1", f"{since}..{h}", "--", ".", ":(exclude)*.md")
            pid = under and _patch_id(where.top, since, under)
        if not pid or pid not in ids:               # the verdict's own head has the same: one rule, no sha shortcut
            continue
        at = ids[pid]
        for x in commits[:at]:
            if x not in code:
                code[x] = lane_check(where.top, role, doc_only=True, rng=f"{x}^..{x}")[0]
        past = [x[:8] for x in commits[:at] if code[x]]
        if not past:
            return None if word == board_py.LANDS else (
                f"no READY TO LAND stands for this change: {VERIFIER}'s last word on it is {word} (#{n}, on {h[:8]}) - "
                f"answer #{n}, and send {VERIFIER} the head for its verdict")
        if word == board_py.LANDS and not passed:
            passed = (f"{VERIFIER}'s READY TO LAND names {commits[at][:8]}, and {', '.join(past)} after it change(s) "
                      f"more than documents: send {VERIFIER} the new head for its verdict")
    if passed:
        return passed
    # main merged in after the verdict moves the base, and the range's patch with it (mishmeret-verifier's #2937)
    n, under, word = next((w for w in words if w[1] in commits), (None, None, None))      # the newest, whatever it is
    if under:
        return (f"{VERIFIER}'s last word on a commit of this branch is {word} (#{n}, on {under[:8]}), but the change from "
                f"{where.main_branch} up to it is no longer the one it judged, as when {where.main_branch} is merged in "
                f"after it: send {VERIFIER} the new head for its verdict, then leave the branch alone (land rebases it)")
    return (f"no READY TO LAND from {VERIFIER} names this branch's head or a commit under it: a code landing needs "
            f"it - {VERIFIER} sends it typed: board.py send --role {VERIFIER} --to {role} --text-file F --verdict "
            f"'READY TO LAND' --head $(git rev-parse HEAD)")


def land(role, kind, cwd=".", accept=(), plan=None, because=None, because_tests=None):
    where = Where(cwd)
    refusal = session_refusal(role, where, "land")
    if refusal:
        raise Refused(refusal)
    # ONE DEFINITION OF MAIN'S BRANCH (girsa-architect, the first project's ae09078f5, on notes/PLAN-REF-HOOK.md): where
    # the config names it (`guard.main`, which the guards read), a main clone holding another is refused here - a
    # wrong or stale name met at the next landing, not left a hole in silence
    named = _CFG["guard"].get("main")
    if named and where.main_branch != named:
        raise Refused(f"the main clone has {where.main_branch} checked out, and the config's guard.main names {named} - "
                      f"one of them is wrong: tell {OPERATOR}, whose tree and config they are")
    if (kind == "code" and role == BUILDER) or plan:
        plan = named_plan(where, cwd, plan)
    if _rebasing(where):                # before the branch is read: mid-rebase, HEAD names no branch (the rehearsal)
        raise Refused("a rebase is still in progress: check the conflicts (land.py check-conflict), `git rebase "
                      "--continue`, then land again")
    branch = said(where.top, "symbolic-ref", "--short", "HEAD")
    if branch == where.main_branch:
        raise Refused(f"{branch} is the main branch: land a branch of your own")
    # not by `said`, which strips the first line's first column: whether the change is in the index or in the worktree
    status = git(where.top, "status", "--porcelain", "--untracked-files=no")
    if status.returncode:
        raise Refused(f"git status failed, so what is uncommitted here is not known:\n{status.stderr.rstrip()}")
    if status.stdout:
        raise Refused("the worktree has uncommitted changes: commit them (land.py commit) or set them aside in a "
                      f"patch. git status says:\n{status.stdout.rstrip()}")
    if kind == "code":
        refusal = verdict_refusal(where, role, because)
        if refusal:
            raise Refused(refusal)
        subject = said(where.top, "log", "-1", "--format=%s")[:120]
        named = f" (plan {plan})" if plan else ""            # the plan where every role reads it (girsa-verifier's LOW 1)
        copy = _copies_folder()
        try:
            _names_before_hold(where, because_tests, copy)  # inside the try: its clone goes with the folder (#1048)
            return _held(where.main_tree, role, f"{branch}{named}: {subject}",
                         lambda: _landing(role, kind, where, branch, accept, plan, because, because_tests, copy),
                         f"the branch is LANDED on {where.main_branch} - do not land it again")
        finally:    # after the release: a stop's grace before SIGKILL is ~1.5 s, a big clone's removal longer
            shutil.rmtree(copy, ignore_errors=True)
    return _landing(role, kind, where, branch, accept, plan, because, because_tests)


def _landing(role, kind, where, branch, accept=(), plan=None, because=None, because_tests=None, copy=None):
    # MAIN'S TIP UNDER THE LOCK, after the hold (notes/PLAN-HOLD-WAIT.md, item 4): a notes move checks the hold and
    # merges under it, so it either sees this landing's hold or is in this tip
    with main_lock(where, f"{role}'s landing of {branch}, reading {where.main_branch}"):
        tip = said(where.main_tree, "rev-parse", where.main_branch)
    # EVERY REPLAY CHECKED, HOWEVER IT WAS CONTINUED (girsa-verifier's MEDIUM 1 on the build: a stamp of the stop's files
    # failed open - a finished rebase onto a main that moved since looked like one taken back, and a second stop met by
    # a bare `git rebase --continue` was stamped by nothing). The stamp names the branch before its rebase and what it
    # was rebased onto; while HEAD holds that, every commit the rebase replayed is checked against the three versions
    # git merged it from (`replay_faults`), before a further rebase. A rebase that finishes in this call stopped nowhere,
    # so nothing in it was resolved by hand (its check after it was inert: a mutation removing it stayed green).
    stamp = _stamp(where)
    if stamp is not None and stamp.get("clean"):
        # A CLEAN STAMP (the last call's rebase finished, nothing resolved by hand) is dropped while the branch still
        # sits on what it was rebased onto - an amend since is no replay - and checked from there when a rebase run by
        # hand has moved it since (girsa-verifier's LOW 2 on step 3: a dropped stamp left such a rebase unchecked)
        onto = said(where.top, "merge-base", "HEAD", where.main_branch)
        stamp = None if onto == stamp["onto"] else dict(stamp, onto=onto)
    for file, names in _accepted(accept).items():
        if stamp is not None:
            stamp["accept"].setdefault(file, []).extend(names)
    if stamp is not None:
        _refuse_faults(where, stamp)
    stamp = {"before": said(where.top, "rev-parse", "HEAD"), "onto": tip,
             "accept": (stamp or {}).get("accept") or _accepted(accept)}
    _write_stamp(where, stamp)
    rebased = git(where.top, "rebase", where.main_branch)
    if rebased.returncode != 0:
        conflicted = sorted(filter(None, said(where.top, "diff", "--name-only", "--diff-filter=U").split("\n")))
        if not conflicted:
            raise Refused(f"the rebase stopped: {(rebased.stderr or rebased.stdout).strip()}")
        raise Refused("the rebase stopped on a conflict in " + ", ".join(conflicted) + ". Resolve each file, check it "
                      "(`land.py check-conflict " + " ".join(shlex.quote(f) for f in conflicted) + "`; a "
                      "conflict resolved by keeping both sides is checked function by function), `git add` them, "
                      "`git rebase --continue`, and land again - the landing checks every replayed commit itself. A "
                      f"code round goes back to {VERIFIER}.")
    if said(where.top, "merge-base", "HEAD", where.main_branch) != tip:
        raise Refused(f"the branch is not on {where.main_branch}'s tip after the rebase")
    # finished here, it stopped nowhere, and an earlier stop's replays were checked above: the stamp is marked clean
    # now, so a commit amended after a later refusal (the words, the lane, the gate) is not taken for one reworded at a
    # stop (the Mishmeret move's step 3: an unworded commit amended with the words was refused so), while a rebase run
    # by hand before the next call is still checked (above)
    _write_stamp(where, {"before": said(where.top, "rev-parse", "HEAD"), "onto": tip, "accept": {}, "clean": True})
    given = "".join(f"{option} {words!r} " for option, words in (("--because", because),
                                                                 ("--because-tests", because_tests)) if words)
    if given:
        bare = unworded(where.top, role, f"{tip}..HEAD", because, because_tests)
        if bare:
            raise Refused(f"{given}covers only the commits made under it (`commit` with the same option writes the "
                          f"reviewer's words into each); refused by the lane check without them: {', '.join(bare)}")
    rc, output = lane_check(where.top, role, doc_only=kind == "notes", rng=f"{tip}..HEAD", because=because,
                            plan=plan, because_tests=because_tests)
    print(output)
    if rc:
        raise Refused("the lane check refused the range")
    head = said(where.top, "rev-parse", "HEAD")
    if kind == "code":
        _gate_beside_main(where, tip, because_tests, copy)
        # A WORD SENT WHILE THE GATE RAN, most of a landing's time (mishmeret-verifier's MEDIUM 1, #2381). Asked of the
        # head before the rebase, the one the first read passed: a clean rebase may change the patch-id
        refusal = verdict_refusal(where, role, because, stamp["before"])
        if refusal:
            raise Refused(refusal)
    import board as board_py
    if board_py.my_door():
        _merge_by_the_hand(where, kind, branch, head, plan, because, because_tests)
    else:
        _merge(where, role, kind, branch, head, tip)
    os.unlink(_stamp_path(where))       # landed: nothing of this branch's rebases is left to check
    print(f"  LANDED {tip[:8]}..{head[:8]} on {where.main_branch}:")
    print("".join(f"    {line}\n" for line in said(where.top, "log", "--oneline", f"{tip}..{head}").split("\n")), end="")
    changed = set(filter(None, said(where.top, "diff", "--name-only", tip, head).split("\n")))
    loads = server_loads(where.top)
    restart = sorted(p for p in changed if p in loads or (SERVER and p.startswith(SERVER["page"])))
    print(f"  the servers load: {'restart - ' + ', '.join(restart) if restart else 'none of it changed'}")
    if kind == "code":
        _frozen_gate(where, copy)
    return head


def _merge_by_the_hand(where, kind, branch, head, plan, because, because_tests=None):
    """The merge asked of the hand (hand.land), for a session with a door: a fenced role cannot move main itself. A
    reply that did not come leaves main to say whether it landed."""
    import board as board_py
    try:
        did = board_py._ask_hand(board_py.my_door(), "land", {
            "branch": branch, "sha": head, "kind": kind, "plan": plan, "because": because,
            "session": board_py._session()[0],                              # a hand of an older pin takes no such words
            **({"because_tests": because_tests} if because_tests else {})}, reply=HAND_REPLY)
        for key in sorted(set(did) - {"landed"}):
            print(f"  the hand: {key} {did[key]}")
    except ValueError as e:
        if said(where.main_tree, "rev-parse", where.main_branch) != head:
            raise Refused(f"the hand did not land it, and {where.main_branch} is not at {head[:8]}: {e}") from None
        print(f"  the hand landed it, though its reply did not come: {e}")


def ask_hand(what, of=None):
    """One of the hand's small ones (hand.OWN), asked for by a session with a door."""
    import board as board_py
    door, key = board_py.my_door(), {"pin": "sha", "drop": "branch"}.get(what)
    if not door:
        raise Refused("this session has no door to the hand (MISHMERET_DOOR): it does this by git itself")
    if bool(key) != bool(of):
        raise Refused(f"hand {what} takes " + (f"a {key}" if key else "nothing more"))
    try:
        did = board_py._ask_hand(door, what, {key: of} if key else {}, reply=HAND_REPLY)
    except ValueError as e:
        raise Refused(str(e)) from None
    print("".join(f"  {k}: {', '.join(v) or 'none' if isinstance(v, list) else v}\n" for k, v in did.items()), end="")


def _merge(where, role, kind, branch, head, tip):
    # the check, the merge and the check after it one step under the main tree's lock (girsa-architect, the first
    # project's 4cbfa3a3: from the check before the merge, as a commit's last check and its commit are one)
    with main_lock(where, f"{role}'s landing of {branch}"):
        if said(where.top, "rev-parse", "HEAD") != head or said(where.main_tree, "rev-parse", where.main_branch) != tip:
            raise Refused(f"HEAD or {where.main_branch} moved while the gate ran: land again")
        refusal = kind != "code" and _hold_refusal(role)       # a code landing holds main itself
        if refusal:
            raise Refused(refusal)
        # THE TOKEN on this one git process alone (the test audit's item 5): the ref hook lets a role but the operator
        # move main only as a fast-forward to exactly this sha
        merged = git(where.main_tree, "merge", "--ff-only", branch, env=dict(os.environ, MISHMERET_LANDING=head))
        holds = merged.returncode == 0 and git(where.main_tree, "merge-base", "--is-ancestor", head,
                                               where.main_branch).returncode == 0
    if merged.returncode != 0:
        raise Refused(f"git merge --ff-only refused: {(merged.stderr or merged.stdout).strip()}")
    if not holds:       # the merge ran, and main was moved back after it (2026-11-13 07:54:13, the first project)
        raise Refused(f"the merge ran and {where.main_branch} no longer holds it - another command moved it back; the "
                      f"main tree may hold this branch's files, unstaged: tell {OPERATOR}, whose tree it is")


def _accepted(accept):
    """{file: [statement names]} from `--accept FILE::NAME` (a statement compared by hand) or `--accept FILE` (a file
    that is not Python, compared by hand: "*"); `--accept dropped:COMMIT` (a commit the rebase left out on purpose,
    named by its original's id) is kept under that key."""
    out = {}
    for item in accept:
        file, _sep, name = item.partition("::")
        out.setdefault(file, []).append(name or "*")
    return out


def _stamp_path(where):
    """The checked-out branch's own stamp (#1598: one for the worktree held the next branch to the last one's rebase);
    at a stopped rebase, where HEAD names no branch, the branch being rebased."""
    ref = git(where.top, "symbolic-ref", "HEAD").stdout.strip()
    for d in ("rebase-merge", "rebase-apply"):
        name = os.path.join(where.git_dir, d, "head-name")
        if not ref and os.path.exists(name):
            with open(name, encoding="utf-8") as fh:
                ref = fh.read().strip()
    return os.path.join(where.git_dir, STAMP % urllib.parse.quote(ref.removeprefix("refs/heads/"), safe=""))


def _stamp(where):
    """The stamp of this branch's last rebase while HEAD still holds what it was rebased onto, else None - a branch taken
    back before its rebase has nothing replayed to check, and its old stamp is dropped."""
    path = _stamp_path(where)
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as fh:
        stamp = json.load(fh)
    if git(where.top, "merge-base", "--is-ancestor", stamp["onto"], "HEAD").returncode != 0:
        os.unlink(path)
        return None
    return stamp


def _write_stamp(where, stamp):
    with open(_stamp_path(where), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(stamp, fh, indent=1)


def _refuse_faults(where, stamp):
    faults = replay_faults(where.top, stamp["before"], stamp["onto"], stamp.get("accept") or {})
    if faults:
        raise Refused("a replayed commit holds a resolution its three versions do not give:\n" + "\n".join(
            f"    {commit[:8]} {file}: {key}: {why}" for commit, file, key, why in faults) + "\nFix it - take the "
            f"branch back (`git reset --hard {stamp['before'][:8]}`) and land again - or, for what was compared by "
            "hand, land with `--accept FILE::NAME` (a file that is not Python: `--accept FILE`; a commit left out on "
            "purpose: `--accept dropped:COMMIT`, its id as named above).")


def replay_faults(top, before, onto, accept=None):
    """[(commit, file, statement, why)]: for every commit the rebase of `before` onto `onto` replayed (onto..HEAD, each
    matched to its original by author, date and subject), the files git could not merge cleanly - asked again of git
    (`merge-tree` with the original's parent as base, the replay's parent as ours, the original as theirs) - and, in
    each, what the replay holds against the three-way rule (`merged_statement_faults`)."""
    accept = accept or {}
    key = lambda c: said(top, "log", "-1", "--format=%aI%x00%ae%x00%s", c)
    fork = said(top, "merge-base", before, onto)
    originals = {key(c): c for c in said(top, "rev-list", f"{fork}..{before}").split()}
    show = lambda rev, name: (lambda run: run.stdout if run.returncode == 0 else None)(git(top, "show", f"{rev}:{name}"))
    faults = []
    replays = said(top, "rev-list", "--reverse", f"{onto}..HEAD").split()
    matched = {key(r) for r in replays}
    # A COMMIT THE REBASE LEFT OUT (found writing the test of (a)): a stop resolved to what main holds leaves the
    # replay empty, and git drops it - right where its change is already in the branch, a lost change where it is not
    head_tree = said(top, "rev-parse", "HEAD^{tree}")
    # A DROPPED COMMIT IS NAMED BY ONE ORIGINAL'S ID, 7 characters at least (girsa-verifier's LOW on the LOWs round:
    # `dropped:1` took every left-out original whose id starts with 1)
    dropped = set()
    for d in (k[len("dropped:"):] for k in accept if k.startswith("dropped:")):
        named = [c for c in originals.values() if c.startswith(d)]
        if len(d) >= 7 and len(named) == 1:
            dropped.add(named[0])
        else:
            faults.append((d or "(no id)", "(the accept)", f"dropped:{d}", f"names {len(named)} of the branch's "
                           "commits - give one commit's id as named above, 7 characters at least"))
    left_out = [c for k, c in originals.items() if k not in matched and c not in dropped]   # not dropped on purpose
    for original in left_out:
        kept = git(top, "merge-tree", "--write-tree", "--merge-base", f"{original}^", "HEAD", original)
        if kept.returncode != 0 or kept.stdout.split("\n")[0].strip() != head_tree:
            faults.append((original, "(the commit)", "left out by the rebase", "the branch does not hold its change"))
    # A REPLAY REWORDED AT ITS STOP (girsa-verifier's LOW 1 on the round, its case B): a new message matches no
    # original, so the replay would pass for new work and its original for one whose change the branch holds - while an
    # original is left out, a replay that matches none cannot be checked, and is refused
    unmatched = [r for r in replays if key(r) not in originals]
    if left_out and unmatched:
        faults += [(r, "(the commit)", "matches no original while one was left out",
                    "a commit reworded at its stop cannot be checked: take the branch back and land again, keeping "
                    "each message") for r in unmatched]
    for replay in replays:
        original = originals.get(key(replay))
        if original is None or original == replay:
            continue                    # a commit made after the rebase, or one the rebase did not move
        merged = git(top, "merge-tree", "--write-tree", "--name-only", "--merge-base", f"{original}^", f"{replay}^",
                     original)
        if merged.returncode not in (0, 1):
            raise Refused(f"git merge-tree: {(merged.stderr or merged.stdout).strip()}")
        if merged.returncode == 0:
            continue
        files = []
        for line in merged.stdout.split("\n")[1:]:
            if not line:
                break
            files.append(line)
        for file in files:
            allowed = accept.get(file, [])
            if not file.endswith(".py"):
                if "*" not in allowed:
                    faults.append((replay, file, "(the file)", "not Python: compared by hand, then --accept " + file))
                continue
            for k, why in merged_statement_faults(show(f"{original}^", file), show(f"{replay}^", file),
                                                  show(original, file), show(replay, file), allowed):
                faults.append((replay, file, k, why))
    return faults


def _uncommitted(tree):
    """The tracked files that differ from HEAD in `tree`, staged or not."""
    return set(filter(None, said(tree, "diff", "--name-only", "--no-renames", "HEAD").split("\n")))


def _content(path):
    try:
        with open(path, "rb") as fh:
            return fh.read()
    except FileNotFoundError:
        return None


_GONE = re.compile(r"cp: (.+?): (?:clonefile failed: )?No such file or directory")


def _copy_whole(src, dst):
    """`cp -c -R SRC DST` (APFS: a clone, instant), past A FILE GONE MID-COPY (notes/PLAN-FROZEN-COPY.md; #642, the
    watch's ring temp in Girsa): cp goes on and exits 1, and its failure is taken when every line it wrote is "No such
    file or directory" of a path - the source's or the copy's - no longer in SRC: the same copy a moment later. Any
    other line fails it, its words said. LC_ALL=C: the words are the C library's (the architect's #803). The files
    taken as gone, by their path in SRC."""
    r = subprocess.run(["cp", "-c", "-R", src, dst], capture_output=True, text=True, env={**os.environ, "LC_ALL": "C"})
    if r.returncode == 0:
        return []
    gone = []
    for line in r.stderr.splitlines():
        m = _GONE.fullmatch(line)
        rel = m and next((os.path.relpath(m.group(1), root) for root in (src, dst)
                          if m.group(1).startswith(root + os.sep)), None)
        if not rel or os.path.lexists(os.path.join(src, rel)):
            raise Refused(f"the copy of {src} for the gate failed: {r.stderr.strip()}")
        gone.append(rel)
    if not gone:                # failed without a word, or killed: never a whole copy (the verifier's MEDIUM 1, #825)
        raise Refused(f"the copy of {src} for the gate failed: cp exited {r.returncode}, saying nothing")
    return gone


def _just_read(tree):
    """Every file under `tree` marked as read now, the time it was written kept: a file's copy has its original's dates,
    and macOS removes from its temporary folders, at 03:35 and at midnight, what was not read for 3 days - the copy's
    .git/HEAD in the middle of a gate (#2337; notes/PLAN-LAND-DATES.md)."""
    now = time.time_ns()
    for d, _, names in os.walk(tree):
        for p in (os.path.join(d, n) for n in names):
            os.utime(p, ns=(now, os.lstat(p).st_mtime_ns), follow_symlinks=False)


def _whole(src, dst, name):
    """`src`, which `name` says in words, copied whole to `dst` for a gate, each file of the copy just read."""
    if sys.platform == "darwin":
        gone = _copy_whole(src, dst)
        if gone:
            print(f"  gone from {name} while it was copied, so not in the copy: {', '.join(gone)}")
    else:
        shutil.copytree(src, dst, symlinks=True)                        # untried on Linux (0II)
    _just_read(dst)


def _frozen_gate(where, copy):
    """The gate in main after a code landing, on a frozen copy of the main clone TAKEN WHOLE - the files the review
    server serves: its live rulings with the book files they were applied to, one pair (notes/PLAN-FROZEN-GATE.md; the
    first project's Board #495 and #1086: the copy had been reset to HEAD and the live ledger copied over it, so an
    uncommitted Apply's rows met book files that predate them, and the gate went red for no landing). Nothing written
    into the main tree; nothing moved while it was copied - every tracked file that differs from HEAD in either tree,
    and the ledger, the same in both (girsa-verifier's LOW 1: one `cp` copies file by file, beside a running Apply).
    Red: the merge stands, and the fix is the lander's - unless the copy held the main tree's own uncommitted files,
    which the red names (girsa-architect, the first project's 76974084). `copy`: an empty folder, removed by `land`
    after the hold is released (girsa-verifier's MEDIUM 1 on PLAN-LAND-SIGNAL.md)."""
    tree = os.path.join(copy, "main")
    _whole(where.main_tree, tree, "the main tree")
    theirs, seen = _uncommitted(where.main_tree), {}
    for rel in sorted(theirs | _uncommitted(tree) | ({LEDGER} if LEDGER else set())):
        seen[rel] = _content(os.path.join(where.main_tree, rel))
        if seen[rel] != _content(os.path.join(tree, rel)):
            raise Refused(f"{rel} changed in the main tree while it was copied: gate main again "
                          f"(land.py gate --tree <a copy of {where.main_tree}>)")
    if theirs:
        print(f"  the copy holds the main tree's uncommitted {', '.join(sorted(theirs))}")
    if run_gate(tree, "landing"):
        # A FILE MID-WRITE AT THE COPY, AND STILL AT THE COMPARE, passed it: both trees held the same half-written bytes
        # (girsa-verifier's gap on M12; notes/PLAN-KNOWN-GAPS.md, item 15). Such a write ends during the gate, so a red
        # whose compared files moved since is read against that write first
        moved = sorted(rel for rel in seen if _content(os.path.join(where.main_tree, rel)) != seen[rel])
        raise Red("LANDED, and the gate on main is red - " + (
            f"{', '.join(moved)} changed in the main tree during the gate: gate main again before the red is yours "
            f"(land.py gate --tree <a copy of {where.main_tree}>)" if moved else
            f"read it against {', '.join(sorted(theirs))}, the main tree's own, before it is yours" if theirs
            else "the fix is yours"))


def _rebasing(where):
    return any(os.path.isdir(os.path.join(where.git_dir, d)) for d in ("rebase-merge", "rebase-apply"))


# CHECK-CONFLICT: three-way, per top-level statement (girsa-verifier's MEDIUM 2). The base is the replayed commit's
# parent (REBASE_HEAD^), "ours" HEAD, "theirs" REBASE_HEAD - the three versions git itself merged.
def statements(source):
    """{key: ast dump} of a module's top-level statements: a function or class by its name, an assignment by its targets,
    any other statement by its own text; a repeat keyed with its count."""
    out = {}
    for node in ast.parse(source).body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            key = node.name
        elif isinstance(node, (ast.Assign, ast.AnnAssign, ast.AugAssign)):
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            key = "= " + ", ".join(ast.unparse(t) for t in targets)
        else:
            key = ast.unparse(node)[:200]
        n, base = 1, key
        while key in out:
            n += 1
            key = f"{base} ({n})"
        out[key] = ast.dump(node)
    return out


def merged_statement_faults(base, ours, theirs, resolved, accept=()):
    """[(key, why)]: each statement the resolved file does not hold as the three-way rule says."""
    b, o, t, r = (statements(s) if s is not None else {} for s in (base, ours, theirs, resolved))
    faults = []
    for key in sorted(set(b) | set(o) | set(t) | set(r)):
        bk, ok, tk, rk = b.get(key), o.get(key), t.get(key), r.get(key)
        if ok == tk:
            want = ok
        elif ok == bk:
            want = tk
        elif tk == bk:
            want = ok
        else:
            if key not in accept:
                faults.append((key, "changed on both sides (or deleted against changed): compare it by hand, then "
                                    "--accept it"))
            continue
        if rk != want:
            faults.append((key, "absent, where the merge keeps it" if rk is None else
                          "present, where one side deleted it and the other left it" if want is None else
                          "differs from the side that changed it"))
    return faults


def check_conflict(files, accept=(), cwd="."):
    """At a stopped rebase, each resolved file against the three versions git is merging (REBASE_HEAD^, HEAD,
    REBASE_HEAD) - said before `git rebase --continue`, so a wrong resolution is fixed at its stop; what `--accept`
    names (a statement, or a file that is not Python) is kept in the stamp for the landing, which checks every replayed
    commit again itself (`replay_faults`)."""
    where = Where(cwd)
    if not os.path.exists(os.path.join(where.git_dir, "REBASE_HEAD")):
        raise Refused("no rebase is stopped here (no REBASE_HEAD)")
    show = lambda rev, name: (lambda run: run.stdout if run.returncode == 0 else None)(
        git(where.top, "show", f"{rev}:{name}"))
    stamp_path = _stamp_path(where)
    stamp = None
    if os.path.exists(stamp_path):
        with open(stamp_path, encoding="utf-8") as fh:
            stamp = json.load(fh)
    red = False
    for name in files:
        with open(os.path.join(where.top, name), encoding="utf-8") as fh:
            resolved = fh.read()
        if not name.endswith(".py"):
            faults = [] if name in accept else [("(the file)", f"not Python - compare it by hand, then --accept {name}")]
            accepted = ["*"] if name in accept else []
        else:
            faults = merged_statement_faults(show("REBASE_HEAD^", name), show("HEAD", name), show("REBASE_HEAD", name),
                                             resolved, accept)
            accepted = [a for a in accept if a != name]
        for key, why in faults:
            print(f"  {name}: {key}: {why}")
        red = red or bool(faults)
        if not faults:
            print(f"  {name}: green")
        if stamp is not None and accepted:
            stamp.setdefault("accept", {}).setdefault(name, []).extend(accepted)
    if stamp is not None:
        _write_stamp(where, stamp)
    if red:
        raise Red("a resolved file is not what the three versions say")


def server_loads(repo):
    """{repository path}: what a running review server loads - review_server.py, the modules it imports, directly or
    through another, and the files it loads by path (`spec_from_file_location`: tools/export_corpus.py since 4194d974).
    START_HERE's restart rule is held to this by a test; a landing that changes one says "restart" (girsa-verifier's
    LOW 1 on this plan: one computation, not a second list).
    AN IMPORT IS LOOKED FOR IN EVERY CODE FOLDER, not pipeline/ alone: the server and the exporter put citations/ on
    sys.path for the notes' references, and its module went unseen until 959e1e23's landing said "none of it changed"
    (2026-10-27). A name in two folders counts both - a restart too many costs less than one missed."""
    if not SERVER or not os.path.isfile(os.path.join(repo, SERVER["entry"])):
        return set()                                    # a repository with no review server
    local = {}
    for folder in SERVER_CODE_FOLDERS:
        if os.path.isdir(os.path.join(repo, folder)):
            for f in sorted(os.listdir(os.path.join(repo, folder))):
                if f.endswith(".py"):
                    local.setdefault(f[:-3], []).append(f"{folder}/{f}")
    loads, frontier = {SERVER["entry"]}, [SERVER["entry"]]
    while frontier:
        path = frontier.pop()
        with open(os.path.join(repo, path), encoding="utf-8") as fh:
            tree = ast.parse(fh.read())
        for node in ast.walk(tree):
            found = []
            if isinstance(node, ast.Call) and getattr(node.func, "attr", getattr(node.func, "id", None)) \
                    == "spec_from_file_location":
                parts = [c.value for a in node.args[1:] for c in ast.walk(a)
                         if isinstance(c, ast.Constant) and isinstance(c.value, str)]
                if not (parts and parts[-1].endswith(".py")):
                    raise ValueError(f"a load by path in {path} that cannot be read: {ast.unparse(node)}")
                found = ["/".join(parts)]
            elif isinstance(node, ast.Import):
                found = [f for a in node.names for f in local.get(a.name.split(".")[0], ())]
            elif isinstance(node, ast.ImportFrom) and node.module:
                found = local.get(node.module.split(".")[0], [])
            for f in found:
                if f not in loads:
                    loads.add(f)
                    frontier.append(f)
    return loads


def _exit_on_signals():
    """SIGTERM (a stop: Claude Code's, to the command's group, SIGKILL ~1.5 s after) and SIGHUP end land.py as an exit
    does, so every `finally` and `except BaseException` runs - the hold released, the index reset. Their default ends
    the process at once: a stopped `land.py commit` had left the hold and its staged names (M07 item 6)."""
    signals = [s for s in (signal.SIGTERM, getattr(signal, "SIGHUP", None)) if s]     # no SIGHUP on Windows

    def ended(signum, frame):
        for s in signals:               # a second signal must not cut the cleanup short (girsa-verifier's LOW 3)
            signal.signal(s, signal.SIG_IGN)
        raise SystemExit(128 + signum)
    for s in signals:
        signal.signal(s, ended)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="verb", required=True)
    c = sub.add_parser("commit")
    c.add_argument("role")
    c.add_argument("kind", choices=("notes", "code"))
    c.add_argument("-F", dest="message", required=True, help="the commit message's file")
    c.add_argument("names", nargs="+")
    c.add_argument("--tests", action="append", help="a code commit on a branch: the tests the change touches (pytest's "
                   "arguments; each --tests is run, all in one pytest run), or `none` where no test can (said "
                   "in the message); not read in the main tree")
    c.add_argument("--because", help="the reviewer's words giving this work to ROLE outside its lane")
    c.add_argument("--because-tests", help="the reviewer's words for a test skipped or taken out, and for nothing else")
    lnd = sub.add_parser("land")
    lnd.add_argument("role")
    lnd.add_argument("kind", choices=("notes", "code"))
    lnd.add_argument("--plan", help=f"the plan this landing serves, committed - {BUILDER}'s code needs one "
                                    "(Board Q&A #62, #99 B)")
    lnd.add_argument("--accept", action="append", default=[], metavar="FILE::NAME",
                     help="a replayed statement compared by hand (a file that is not Python: FILE)")
    lnd.add_argument("--because", help="the reviewer's words the range's commits outside ROLE's lane were made under")
    lnd.add_argument("--because-tests", help="the reviewer's words for a test that main passes and the branch skips, "
                                             "renames or lacks, and for nothing else")
    k = sub.add_parser("check-conflict")
    k.add_argument("files", nargs="+")
    k.add_argument("--accept", action="append", default=[], help="a statement or a file compared by hand")
    g = sub.add_parser("gate")
    g.add_argument("--set", dest="name", choices=sorted(GATE_SETS), default="landing")
    g.add_argument("--tree", default=".")
    h = sub.add_parser("hand")
    h.add_argument("what", choices=("pin", "prune", "drop", "serve"))
    h.add_argument("of", nargs="?", help="the sha to pin, or the branch to drop")
    args = ap.parse_args(argv)
    tests = getattr(args, "tests", None)
    if tests and len(tests) > 1:
        # ONE PYTEST RUN (notes/PLAN-TESTS-APPEND.md; mishmeret-operator's #1302: a second --tests had replaced the
        # first in silence)
        if "none" in tests:
            ap.error("--tests none runs no test: not beside another --tests")
        try:
            words = [w for t in tests for w in shlex.split(t)]
        except ValueError as e:
            ap.error(f"--tests: {e}")
        option = next((w for w in words if w.startswith("-")), None)
        if option:
            ap.error(f"the --tests are one pytest run, so {option} in one applies to them all: "
                     f"give the files and the options in one --tests")
    _exit_on_signals()
    try:
        if args.verb == "commit":
            commit(args.role, args.kind, args.message, args.names, tests and " ".join(tests), args.because,
                   args.because_tests)
        elif args.verb == "land":
            began = time.time()
            land(args.role, args.kind, accept=args.accept, plan=args.plan, because=args.because,
                 because_tests=args.because_tests)
            # A LANDING IS A CORNER'S MOMENT (message #70; notes/PLAN-TIME-AND-CORNERS.md, item 5): set before the
            # landing began, the role's corner is shown to it - words, never a write
            rc, said = board(None, "corner", "--role", args.role, "--since", str(began))
            if rc == 0 and said:
                print(f"  {said}")
        elif args.verb == "check-conflict":
            check_conflict(args.files, args.accept)
        elif args.verb == "hand":
            ask_hand(args.what, args.of)
        else:
            return 1 if run_gate(os.path.realpath(args.tree), args.name) else 0
    except Refused as e:
        print(f"REFUSED: {e}")
        return 2
    except Red as e:
        print(f"RED: {e}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
