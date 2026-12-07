"""--help and a missing argument on usage_tokens.py and role_usage.py (message #81, Girsa's #80; notes/PLAN-HELP.md):
each stopped on a traceback, rc 1. Now argparse's: --help exit 0; a missing or bad argument its usage and one line
naming it, exit 2, no traceback."""
import os
import subprocess
import sys

from conftest import PKG


def run(script, *args):
    out = subprocess.run([sys.executable, os.path.join(PKG, script), *args], capture_output=True, text=True,
                         stdin=subprocess.DEVNULL, timeout=60)
    return out.returncode, out.stdout, out.stderr


def test_usage_tokens_and_role_usage_say_their_help_and_a_missing_argument(tmp_path):
    rc, out, err = run("usage_tokens.py", "--help")
    assert rc == 0 and out.startswith("usage: usage_tokens.py") and "transcript" in out, (rc, out, err)
    rc, out, err = run("role_usage.py", "--help")
    assert rc == 0 and out.startswith("usage: role_usage.py") and "closing PATH" in out, (rc, out, err)
    for script, args, line in (
            ("usage_tokens.py", ["x.jsonl", "2026-12-01"], "the following arguments are required: end"),
            ("usage_tokens.py", [], "the following arguments are required: transcript, start, end"),
            ("role_usage.py", ["2026-13-45"], "argument day: not a date, YYYY-MM-DD: '2026-13-45'"),   # a date's check
            ("role_usage.py", ["--help-me"], "unrecognized arguments: --help-me"),
            ("role_usage.py", ["closing"], "role_usage.py closing: error: the following arguments are required: path"),
            ("role_usage.py", ["context"], "role_usage.py context: error: the following arguments are required: path"),
            ("role_usage.py", ["synthetic-after", "p"], "the following arguments are required: epoch"),
            ("role_usage.py", ["synthetic-after", "p", "x"], "argument epoch: invalid float value: 'x'")):
        rc, out, err = run(script, *args)
        assert rc == 2 and err.strip().splitlines()[-1].endswith(line) and "Traceback" not in err, (script, args, rc, err)
    # the night run's commands, given their arguments, as before
    assert run("role_usage.py", "context", str(tmp_path / "none.jsonl"))[:2] == (0, "0\n")
    assert run("role_usage.py", "closing", str(tmp_path / "none.jsonl"))[:2] == (1, "\n")
