"""The --tests fix's prototype (mishmeret-operator's #1302; Board #108 A), on a scratch copy of mishmeret/land.py:
every --tests kept and joined; `none` beside another refused; -F, --because and --plan given twice refused.
    python3 patch.py COPY/land.py"""
import sys

path = sys.argv[1]
src = open(path, encoding="utf-8").read()


def sub(old, new, count=1):
    global src
    assert src.count(old) == count, (old[:80], src.count(old))
    src = src.replace(old, new)


sub("def main(argv=None):\n",
    "class _Once(argparse.Action):\n"
    "    \"\"\"An option that takes one value, refused when given twice: argparse keeps the last and says nothing - "
    "two\n"
    "    --tests named, one run (mishmeret-operator's #1302).\"\"\"\n\n"
    "    def __call__(self, parser, namespace, value, option_string=None):\n"
    "        if getattr(namespace, self.dest) is not None:\n"
    "            parser.error(f\"{option_string} given twice: give it once\")\n"
    "        setattr(namespace, self.dest, value)\n\n\n"
    "def main(argv=None):\n")
sub('    c.add_argument("-F", dest="message", required=True, help=',
    '    c.add_argument("-F", dest="message", required=True, action=_Once, help=')
sub('    c.add_argument("--tests", help="a code commit on a branch: the tests the change touches '
    '(pytest\'s arguments), or "\n'
    '                                   "`none` where no test can (said in the message); not read in the main tree")\n'
    '    c.add_argument("--because", help=',
    '    c.add_argument("--tests", action="append", help="a code commit on a branch: the tests the change touches '
    '(pytest\'s "\n'
    '                   "arguments; each --tests is run), or `none` where no test can (said in the message); '
    'not read "\n'
    '                   "in the main tree")\n'
    '    c.add_argument("--because", action=_Once, help=')
sub('    lnd.add_argument("--plan", help=', '    lnd.add_argument("--plan", action=_Once, help=')
sub('    lnd.add_argument("--because", help=', '    lnd.add_argument("--because", action=_Once, help=')
sub("    args = ap.parse_args(argv)\n",
    "    args = ap.parse_args(argv)\n"
    "    tests = getattr(args, \"tests\", None)\n"
    "    if tests and len(tests) > 1 and \"none\" in tests:\n"
    "        ap.error(\"--tests none runs no test: not beside another --tests\")\n"
    "    if tests and len(tests) > 1 and any(w.startswith(\"-\") for t in tests for w in shlex.split(t)):\n"
    "        ap.error(\"the --tests are one pytest run, so an option in one (-k) narrows them all: \"\n"
    "                 \"give the files and the options in one --tests\")\n")
sub("            commit(args.role, args.kind, args.message, args.names, args.tests, args.because)\n",
    "            commit(args.role, args.kind, args.message, args.names, tests and \" \".join(tests), args.because)\n")
open(path, "w", encoding="utf-8").write(src)
print("patched")
