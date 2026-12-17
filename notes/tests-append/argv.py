"""land.py's main() on each argv, commit() and land() stubbed: what each is handed, or argparse's refusal.
    python3 -I argv.py TREE"""
import importlib.util
import io
import os
import sys
import contextlib

tree = sys.argv[1]
sys.path.insert(0, os.path.join(tree, "mishmeret"))
spec = importlib.util.spec_from_file_location("land", os.path.join(tree, "mishmeret", "land.py"))
land = importlib.util.module_from_spec(spec)
spec.loader.exec_module(land)
got = []
land.commit = lambda *a, **kw: got.append(("commit", a[4], a[5]))
land.land = lambda *a, **kw: got.append(("land", kw.get("plan"), kw.get("because")))
C = ["commit", "r", "code", "-F", "m.txt", "a.py"]
L = ["land", "r", "code"]
CASES = [C + ["--tests", "tests/test_a.py"],
         C + ["--tests", "tests/test_a.py", "--tests", "tests/test_b.py"],
         C + ["--tests", "tests/test_a.py -k x", "--tests", "tests/test_b.py"],
         C + ["--tests", "tests/test_a.py", "--tests", "tests/test_b.py -q"],
         C + ["--tests", "tests/test_a.py tests/test_b.py -k x"],
         C + ["--tests", "tests/test_a.py -k 'x", "--tests", "tests/test_b.py"],
         C + ["--tests", "none"],
         C + ["--tests", "none", "--tests", "tests/test_b.py"],
         C + ["--tests", "none", "--tests", "none"],
         C,
         C + ["-F", "n.txt", "--tests", "none"],
         C + ["--tests", "none", "--because", "a", "--because", "b"],
         L + ["--plan", "p.md"],
         L + ["--plan", "p.md", "--plan", "q.md"],
         L + ["--because", "a", "--because", "b"]]
for argv in CASES:
    got.clear()
    err = io.StringIO()
    try:
        with contextlib.redirect_stderr(err):
            land.main(argv)
        out = f"handed {got[-1] if got else None}"
    except SystemExit as e:
        out = f"exit {e.code}: {err.getvalue().strip().splitlines()[-1] if err.getvalue().strip() else ''}"
    print(f"{' '.join(argv[3:] if argv[0] == 'commit' else argv[3:]) or '(none)':70} {out[:110]}")
