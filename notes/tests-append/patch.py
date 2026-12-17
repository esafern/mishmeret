"""The --tests fix's prototype (mishmeret-operator's #1302; Board #108 A), on a scratch copy of mishmeret/land.py:
every --tests kept and joined; `none` beside another refused; an option in one of two refused, named (the verifier's
NIT 1: a value shlex cannot split is argparse's error, not a traceback).
    python3 patch.py COPY/land.py"""
import sys

path = sys.argv[1]
src = open(path, encoding="utf-8").read()


def sub(old, new, count=1):
    global src
    assert src.count(old) == count, (old[:80], src.count(old))
    src = src.replace(old, new)


sub('    c.add_argument("--tests", help="a code commit on a branch: the tests the change touches '
    '(pytest\'s arguments), or "\n'
    '                                   "`none` where no test can (said in the message); not read in the main tree")\n',
    '    c.add_argument("--tests", action="append", help="a code commit on a branch: the tests the change touches '
    '(pytest\'s "\n'
    '                   "arguments; each --tests is run, all in one pytest run), or `none` where no test can (said "\n'
    '                   "in the message); not read in the main tree")\n')
sub("    args = ap.parse_args(argv)\n",
    "    args = ap.parse_args(argv)\n"
    "    tests = getattr(args, \"tests\", None)\n"
    "    if tests and len(tests) > 1:\n"
    "        # ONE PYTEST RUN (mishmeret-operator's #1302: a second --tests had replaced the first in silence)\n"
    "        if \"none\" in tests:\n"
    "            ap.error(\"--tests none runs no test: not beside another --tests\")\n"
    "        try:\n"
    "            words = [w for t in tests for w in shlex.split(t)]\n"
    "        except ValueError as e:\n"
    "            ap.error(f\"--tests: {e}\")\n"
    "        option = next((w for w in words if w.startswith(\"-\")), None)\n"
    "        if option:\n"
    "            ap.error(f\"the --tests are one pytest run, so {option} in one applies to them all: \"\n"
    "                     f\"give the files \"\n"
    "                     f\"and the options in one --tests\")\n")
sub("            commit(args.role, args.kind, args.message, args.names, args.tests, args.because)\n",
    "            commit(args.role, args.kind, args.message, args.names, tests and \" \".join(tests), args.because)\n")
open(path, "w", encoding="utf-8").write(src)
print("patched")
