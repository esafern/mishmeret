"""THE MUTATION DRILL (notes/PLAN-MUTATION-DRILL.md; notes/design/mutation-drill-2026-12-15.md, conditions 1-8): every
stored mutation run again on one head of main, its result kept and compared with the last. A row now GREEN is a test
that no longer sees its rule - a finding.

    python3 -I drill.py FROZEN RUNS SCRATCH [--workers N] [--only FILE ...]

FROZEN is a copy of main's head that no one edits (`git clone -s <main clone> <scratch>/frozen`: it has a HEAD, and
no session works in it). Each JSON file's rows go through FROZEN's mishmeret/skills/mishmeret-mutations/mutate.py
`run()`, unchanged (the operator's #610), with the manifest's selection for the row's target; a row's fifth element,
where it must go red, is not read here. The manifest is FROZEN's
.claude/skills/mutation-drill/manifest.json - and each selection run once unmutated first. A row whose `old` is not found
exactly once in its target is listed apart, not run; so is one the manifest marks not run here, and one whose
selection fails unmutated (which fails the run). A row green under its selection runs again on the whole suite, then
CLONE's tests on a clone, before it counts GREEN; one either sees is RED, listed so its selection is widened in the
manifest before the next run (the architect's A, #665). Every pytest run has LIMIT, a script entry SCRIPT_LIMIT whole;
past it, TIMEOUT. A script entry runs as it is, with FROZEN as its TREE. A row's `line` in the result is the failing
test's node id, never a failure's free text, which goes to SCRATCH/said.txt (#705, #707: the result is committed).
Re-pointed and retired rows (condition 6) are FROZEN's .claude/skills/mutation-drill/overrides.json: {file: {row name:
{"old", "new"} or {"retired": why}}}. `--baselines` runs only the unmutated runs and says each (condition 2's check).

Writes RUNS/<date>-<main's short sha>.md, written()'s document, and prints its report: the counts, each GREEN by file
and row, then what changed since the newest earlier result in RUNS, read back by read(). Run it
under a Python with pytest (the config's), after the CPU check."""
import argparse
import concurrent.futures
import datetime
import glob
import itertools
import json
import os
import pathlib
import re
import shutil
import signal
import subprocess
import sys
import xml.etree.ElementTree as ET


HERE = (".claude", "skills", "mutation-drill")     # the skill's place in a tree (Board #80 A)
DEMO = "tests/test_visitor.py::test_the_demo_runs_to_its_end_and_leaves_nothing_behind"
# the tests a copy without .git cannot run (the demo needs a clone with an origin): a GREEN is run on them once, on a
# clone (#665 (a)); the whole suite on a copy without .git, at the round: these alone failed or were left out
CLONE = [DEMO, "tests/test_mutation_drill.py::test_the_manifest_names_every_stored_mutations_file",
         # the showcase's (notes/PLAN-DEMO-SHOWCASE.md): skipped on a copy without .git, so run here
         "tests/test_visitor.py::test_the_showcase_is_a_working_day_on_four_corners"]


def wide():
    """A GREEN under a row's selection is run again on the whole suite less CLONE before it counts: a derived selection
    may miss the test that sees the rule (the verifier's HIGH 1, #656: v14, v17, v18; the architect's A, #665)."""
    return ["tests", *[a for t in CLONE for a in ("--deselect", t)], "-q", "-x"]


# every pytest run's limit: a mutation can make a test loop, and one hang must not hold a worker for the night (the
# architect's #665 (b)); the whole suite serial takes about 6 minutes
LIMIT = 1200
SCRIPT_LIMIT = 3 * LIMIT     # a script entry runs its rows' pytest itself, a run each (#697 LOW 1)
DROP_ENV = ("MISHMERET_CONFIG", "MISHMERET_AS", "CLAUDE_PROJECT_DIR")


def noted(xml, frozen, call):
    """(exit, line, said) of call(), which runs pytest with `--junitxml=XML`. `line`, what the result keeps, is the
    first failing test's node id: it names the test, holds no path outside the tree, and stays the same from run to
    run; `said`, the run's free text (its first `E ` line, an exception's words), goes to SCRATCH's said.txt alone -
    a pass list, not a scrubber (#705 LOW 3, the architect's #707). Past LIMIT is TIMEOUT, an exception FAULT, and the
    run goes on (#656 LOW 1, #665 (b))."""
    if os.path.exists(xml):
        os.remove(xml)
    try:
        rc, said = call()
    except subprocess.TimeoutExpired:
        return "TIMEOUT", f"past {LIMIT} s", ""
    except Exception as e:
        return "FAULT", type(e).__name__, str(e)
    return rc, failed_node(xml, frozen), said


def load_run(frozen):
    """FROZEN's mutate.run, which copies the tree whole less .git (condition 2 as settled, the architect's #659; the
    operator's change to mutate.py, #662): tests read README.md, the root agents.sh and notes/ (#656)."""
    sys.path.insert(0, os.path.join(frozen, "mishmeret", "skills", "mishmeret-mutations"))
    import mutate
    mutate.LIMIT = LIMIT

    def run(scratch, selection, rel=None, old=None, new=None):
        xml = os.path.join(os.path.abspath(scratch), "junit.xml")      # beside the copy: mutate.run clears the copy
        args = [*selection, "--junitxml=" + xml]
        return noted(xml, frozen, lambda: mutate.run(frozen, scratch, args, rel, old, new)[:2])
    return run


def on_clone(frozen, scratch, tests, rel=None, old=None, new=None):
    """(exit, line, said) - noted() - of `tests` on a `git clone -s` of FROZEN, the mutation committed there: the tests a
    copy without .git cannot run (the demo needs a clone with an origin; #630, #665 (a))."""
    xml = os.path.join(os.path.abspath(scratch), "clone.xml")

    def call():
        work = os.path.join(scratch, "clone")
        shutil.rmtree(work, ignore_errors=True)
        subprocess.run(["git", "clone", "-q", "-s", frozen, work], check=True, capture_output=True)
        if rel:
            path = os.path.join(work, rel)
            src = open(path, encoding="utf-8").read()
            open(path, "w", encoding="utf-8").write(src.replace(old, new))
            subprocess.run(["git", "-C", work, "-c", "user.name=drill", "-c", "user.email=drill@example.org",
                            "commit", "-q", "-am", "the mutant"], check=True, capture_output=True)
        env = {k: v for k, v in os.environ.items() if k not in DROP_ENV}
        r = subprocess.run([sys.executable, "-m", "pytest", "-p", "no:cacheprovider", *tests, "-q", "-x",
                            "--junitxml=" + xml], cwd=work, env=env, capture_output=True, text=True,
                           stdin=subprocess.DEVNULL, timeout=LIMIT)
        return r.returncode, next((ln.strip() for ln in r.stdout.splitlines() if ln.startswith("E ")), "")
    return noted(xml, frozen, call)


def rows_of(frozen, entry, overrides):
    """[(name, target, old, new, selection, apart)] - `apart` the reason a row is not run, else None."""
    rows = json.load(open(os.path.join(frozen, entry["file"]), encoding="utf-8"))
    mine = overrides.get(entry["file"], {})
    out = []
    for r in rows:
        name, old, new = r[:3]
        target = (r[3] if len(r) > 3 else None) or entry.get("default")
        key = name.split()[0]
        o = mine.get(name) or mine.get(key) or {}
        if "retired" in o:
            out.append((name, target, old, new, None, "retired: " + o["retired"]))
            continue
        old, new = o.get("old", old), o.get("new", new)
        selection = (entry.get("selection") or {}).get(target)
        apart = (entry.get("not_run_here") or {}).get(key)
        if apart:
            apart = "not run here: " + apart
        elif not target or selection is None:
            apart = "no target or selection in the manifest"
        else:
            path = os.path.join(frozen, target)
            found = open(path, encoding="utf-8").read().count(old) if os.path.exists(path) else 0
            if found != 1:
                apart = f"not found once (found {found})"
        # -x: a RED row stops at its first failing test, as mutate.py's own runs do (a whole selection per row made
        # the trial 80 s a row)
        out.append((name, target, old, new, (selection or []) + entry.get("pytest", []) + ["-q", "-x"], apart))
    return out


def run_script(frozen, entry, scratch):
    """A script entry's rows, from its own `name: rc=N` lines: 1 RED, 0 GREEN, NOT APPLIED / DOES NOT PARSE apart."""
    os.makedirs(scratch, exist_ok=True)
    head = {"file": entry["file"], "name": "(the script)", "target": None, "selection": None, "result": "FAULT"}
    # its own pytest runs have no limit: the script whole has SCRIPT_LIMIT, its group killed past it (#697 LOW 1)
    p = subprocess.Popen(["bash", os.path.join(frozen, entry["file"]), scratch, sys.executable, frozen],
                         stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, start_new_session=True)
    try:
        stdout, stderr = p.communicate(timeout=SCRIPT_LIMIT)
    except subprocess.TimeoutExpired:
        try:
            os.killpg(p.pid, signal.SIGKILL)
        except (ProcessLookupError, PermissionError):    # gone, or exiting (macOS's EPERM, #687)
            pass
        p.communicate()
        return [dict(head, result="TIMEOUT", line=f"past {SCRIPT_LIMIT} s", said="")]
    out = []
    for line in stdout.splitlines():
        m = re.match(r"(\S+): (?:rc=(\d+)|(NOT APPLIED|DOES NOT PARSE))(.*)", line)
        if not m:
            continue
        name, rc, said, rest = m.groups()
        result = said and "APART" or {"1": "RED", "0": "GREEN"}.get(rc, f"EXIT {rc}")
        out.append(dict(head, name=name, result=result, line=said or "", said=rest.strip()[:200]))
    return out or [dict(head, line=f"rc={p.returncode}", said=stderr.strip()[:200])]


def failed_node(xml, frozen):
    """The first failing test's node id from pytest's JUnit report `xml`, else "": the result's `line` - it names the
    test, holds no path outside the tree, and stays the same from run to run (#705 LOW 3, the architect's #707)."""
    try:
        cases = ET.parse(xml).getroot().iter("testcase")
    except (OSError, ET.ParseError):
        return ""
    for case in cases:
        if case.find("failure") is not None or case.find("error") is not None:
            parts = (case.get("classname") or "").split(".")
            for k in range(len(parts), 0, -1):     # the module's path, then any class
                if os.path.isfile(os.path.join(frozen, *parts[:k]) + ".py"):
                    return "::".join(["/".join(parts[:k]) + ".py", *parts[k:], case.get("name") or ""])
            return case.get("name") or ""
    return ""


def verdict(rc):
    return rc if rc in ("FAULT", "TIMEOUT") else "RED" if rc == 1 else "GREEN" if rc == 0 else f"EXIT {rc}"


def planned(frozen, only):
    """(the run, the rows not run with their results, the jobs) - a job (row, target, old, new, selection)."""
    manifest = json.load(open(os.path.join(frozen, *HERE, "manifest.json"), encoding="utf-8"))
    path = os.path.join(frozen, *HERE, "overrides.json")
    overrides = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else {}
    results, jobs, scripts = [], [], []
    for e in (e for e in manifest if not only or e["file"] in only):
        if e.get("script"):
            scripts.append(e)
            continue
        for name, target, old, new, selection, apart in rows_of(frozen, e, overrides):
            row = {"file": e["file"], "name": name, "target": target, "selection": selection}
            if apart:
                results.append(dict(row, result="APART", line=apart))
            else:
                jobs.append((row, target, old, new, selection))
    return load_run(frozen), results, jobs, scripts


def baselines(run, jobs, scratch, workers, frozen):
    """{selection: (exit, first line)} - each selection and the whole suite unmutated once, and CLONE's tests on a clone
    (keyed ("clone",) + CLONE): a red one would read every row of it RED (mutate.py's own baseline rule)."""
    selections = sorted({tuple(j[4]) for j in jobs} | {tuple(wide())})
    with concurrent.futures.ThreadPoolExecutor(workers) as pool:
        done = pool.map(lambda n: run(os.path.join(scratch, "base-%d" % n), list(selections[n])), range(len(selections)))
        said = dict(zip(selections, done))
    said[("clone",) + tuple(CLONE)] = on_clone(frozen, os.path.join(scratch, "clone-base"), CLONE)
    return said


def drill(frozen, runs, scratch, workers=3, only=None):
    sha = subprocess.run(["git", "-C", frozen, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    date = datetime.date.today().isoformat()
    os.makedirs(runs, exist_ok=True)
    out = os.path.join(runs, f"{date}-{sha[:7] or 'nohead'}.md")
    earlier = [p for p in sorted(glob.glob(os.path.join(runs, "*.md"))) if p != out]
    last = read(earlier[-1]) if earlier else None       # before the run: one it cannot read costs no night
    print("to be compared with", earlier[-1] if earlier else f"nothing: no record in {runs}", flush=True)
    run, results, jobs, scripts = planned(frozen, only)
    for e in scripts:
        results += run_script(frozen, e, os.path.join(scratch, "script-" + e["file"].replace("/", "_")))
    baseline = baselines(run, jobs, scratch, workers, frozen)
    whole = wide()
    wide_ok = baseline[tuple(whole)][0] == 0
    clone_ok = baseline[("clone",) + tuple(CLONE)][0] == 0

    def one(i, job):
        row, target, old, new, selection = job
        work = os.path.join(scratch, "w%d" % (i % workers))
        rc, line, said = run(work, selection, target, old, new)
        if rc == 0 and wide_ok and selection != whole:
            rc, line, said = run(work, whole, target, old, new)
            if rc != 0:   # seen, but not by its selection: said, so the manifest's selection is widened (#665 (c))
                return dict(row, result=verdict(rc), wide=True, line="only the whole suite sees it: " + line, said=said)
        if rc == 0:       # the tests the copy cannot run, once on a clone; else apart, never GREEN (#665 (a))
            if not clone_ok:
                return dict(row, result="APART", line="green on the whole suite; the clone's tests fail unmutated")
            rc, line, said = on_clone(frozen, work, CLONE, target, old, new)
            if rc != 0:
                return dict(row, result=verdict(rc), wide=True, line="only a clone's tests see it: " + line, said=said)
        return dict(row, result=verdict(rc), line=line, said=said)

    with concurrent.futures.ThreadPoolExecutor(workers) as pool:
        ok = [j for j in jobs if baseline[tuple(j[4])][0] == 0]
        for j in jobs:
            if baseline[tuple(j[4])][0] != 0:
                rc, line, said = baseline[tuple(j[4])]
                results.append(dict(j[0], result="APART", line=f"its selection fails unmutated (exit {rc}): {line}",
                                    said=said))
        # one scratch per worker: the jobs are dealt so no two running at once share one
        for k in range(0, len(ok), workers):
            results += list(pool.map(lambda a: one(*a), [(k + n, j) for n, j in enumerate(ok[k:k + workers])]))
    for name, key, ok_ in (("WIDE", tuple(whole), wide_ok), ("CLONE", ("clone",) + tuple(CLONE), clone_ok)):
        if not ok_:
            results.append({"file": "(the whole suite)" if name == "WIDE" else "(a clone)", "name": name,
                            "target": None, "selection": list(key), "result": "FAULT",
                            "line": "fails unmutated, so no GREEN was checked on it: " + baseline[key][1],
                            "said": baseline[key][2]})
    with open(os.path.join(scratch, "said.txt"), "w", encoding="utf-8") as fh:     # read here, never committed
        for r in results:
            if r.get("said"):
                fh.write(f"{r['file']} | {r['name']} | {r['said']}\n")
    pytest = subprocess.run([sys.executable, "-m", "pytest", "--version"], capture_output=True, text=True)
    record = {"main": sha, "date": date, "python": sys.version.split()[0],
              "pytest": (pytest.stdout or pytest.stderr).strip(), "rows": results}
    pathlib.Path(out).write_text(written(record, last), encoding="utf-8")     # made whole before the file is opened
    return read(out), last, out


ROWS = "\n## Every row\n"


def written(record, last):
    """The record as a document, since a notes landing takes a `.md` alone (notes/PLAN-DRILL-RECORD.md): its head,
    report()'s words, then each row under its file's heading, a JSON list on one line - result, name, line, and "wide"
    where it is. Each line of the last two is indented: Markdown renders nothing in it, and none is a heading."""
    out = [f"# The mutation drill of {record['date']}, on main {record['main'][:9]}", "",
           *(f"- {k}: {record[k]}" for k in ("main", "date", "python", "pytest")), "", "## The report", "",
           *("    " + ln for ln in report(record, last).split("\n")), ROWS]
    for name, rows in itertools.groupby(sorted(record["rows"], key=lambda r: r["file"]), lambda r: r["file"]):
        out += [f"### {name}", "", *("    " + json.dumps([r["result"], r["name"], r["line"]] + ["wide"] * bool(
            r.get("wide")), ensure_ascii=False) for r in rows), ""]
    return "\n".join(out)


def read(path):
    """written()'s record in the one file PATH, read back: its rows by file, a row's target and selection not among
    them - planned() on a clone at the record's main gives those. A run made in parts is joined by this pair: each
    part read, their rows written as one record (mishmeret-verifier's #2709)."""
    with open(path, encoding="utf-8") as fh:
        head, found, body = fh.read().partition(ROWS)
    record, name = dict(re.findall(r"^- (\w+): (.*)$", head, re.M), rows=[]), None
    if not found or not {"main", "date"} <= set(record):     # a README, an empty file: said here, not by report()
        raise ValueError(f"{path} is no record of the drill, or not a whole one: take it out of its folder")
    for ln in body.split("\n"):         # not splitlines(): JSON leaves U+2028 and U+0085 in a row as they are
        if ln.startswith("### "):
            name = ln[4:]
        elif ln.strip():
            result, row, line, *wide = json.loads(ln)
            record["rows"].append(dict({"file": name, "name": row, "result": result, "line": line},
                                       **({"wide": True} if wide else {})))
    return record


def report(record, last):
    rows = record["rows"]
    count = lambda what: sum(1 for r in rows if r["result"] == what)
    lines = [f"main {record['main'][:9]}, Python {record['python']}, {record['pytest']}",
             f"rows {len(rows)}: RED {count('RED')}, GREEN {count('GREEN')}, apart {count('APART')}, "
             f"EXIT {sum(1 for r in rows if r['result'].startswith('EXIT'))}, faults {count('FAULT')}, "
             f"timeouts {count('TIMEOUT')}"]
    for what in ("GREEN", "EXIT", "FAULT", "TIMEOUT", "APART"):
        for r in rows:
            if r["result"].startswith(what):
                lines.append(f"  {r['result']:8} {r['file']} | {r['name']} | {r['line']}")
    wide = [r for r in rows if r.get("wide")]
    if wide:
        lines.append(f"seen only by the whole suite or a clone ({len(wide)}) - widen their selections in the manifest "
                     "before the next run (#665 (c)):")
        lines += [f"  {r['result']:8} {r['file']} | {r['name']} | {r['line']}" for r in wide]
    if last:
        before = {(r["file"], r["name"]): r["result"] for r in last["rows"]}
        now = {(r["file"], r["name"]): r["result"] for r in rows}
        lines.append(f"since {last['date']} ({last['main'][:9]}):")
        for k in sorted(now):
            if k in before and before[k] != now[k]:
                lines.append(f"  {before[k]} -> {now[k]}  {k[0]} | {k[1]}")
        lines += [f"  added  {k[0]} | {k[1]}" for k in sorted(set(now) - set(before))]
        lines += [f"  gone   {k[0]} | {k[1]}" for k in sorted(set(before) - set(now))]
    return "\n".join(lines)


def main(argv):
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("frozen")
    p.add_argument("runs")
    p.add_argument("scratch")
    p.add_argument("--workers", type=int, default=3)
    p.add_argument("--only", nargs="*")
    p.add_argument("--baselines", action="store_true",
                   help="run each selection and the whole suite unmutated only, and say each (condition 2's check)")
    a = p.parse_args(argv)
    frozen, scratch = os.path.abspath(a.frozen), os.path.abspath(a.scratch)
    if a.baselines:
        run, _, jobs, _ = planned(frozen, a.only)
        said = sorted(baselines(run, jobs, scratch, a.workers, frozen).items())
        for sel, (rc, line, free) in said:
            print(f"{'passed' if rc == 0 else f'EXIT {rc}':8} {' '.join(sel)}  {line} {free[:150]}".rstrip())
        red = sum(r[0] != 0 for _, r in said)
        print(f"selections {len(said)} (the whole suite and the clone's among them), red {red}")
        return 1 if red else 0
    record, last, out = drill(frozen, os.path.abspath(a.runs), scratch, a.workers, a.only)
    print(report(record, last))
    print("written", out, "- each failure's own words:", os.path.join(scratch, "said.txt"))
    bad = lambda r: r["result"] in ("GREEN", "FAULT", "TIMEOUT") or r["result"].startswith("EXIT") or \
        r["line"].startswith("its selection fails unmutated")
    return 1 if any(bad(r) for r in record["rows"]) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
