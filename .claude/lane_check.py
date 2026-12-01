#!/usr/bin/env python3
"""This project's lane check (its config's `land.lane_check`), run by `land.py commit` and `land.py land` from the
repository's top:

    python3 .claude/lane_check.py ROLE [--doc-only] [--because WORDS] [--range A..B] [--plan PLAN]

`--range`, a landing's commits (land.py land: the range, and each commit for its `--because` words), read as the staged
paths are; without it, the staged paths. `--plan`, the builder's code landing: fails when the plan's first `##` section
is not `## The case` (the builder's brief). Each role lands its own work (notes/PLAN-LANE-RANGE.md: until this took
`--range`, no role here could).

Fails (exit 1) on a path outside ROLE's lane in `.claude/lanes.txt` - reported, not failed, under `--because`,
the reviewer's words the commit message then carries; on a path not a `.md` under `--doc-only`; and, on every commit,
whatever its paths (this repository is PUBLIC), on an added line holding a personal address, a name or address from
the local roster, or this machine's home folder - counted by file, the text never shown - and on a line of the commit's
message so holding one, the file land.py names in MISHMERET_COMMIT_MESSAGE (notes/PLAN-AUDIT-FIXES.md, item 2; unset,
no message is read). The roster is
`.claude/roster.local.json` in the MAIN clone, untracked ({"reviewers": {id: {"display", "email"}}}, a Girsa roster's
shape); without it the names go unchecked and the report says so. An option with no value is refused (exit 2)."""
import fnmatch
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PERSONAL_ADDRESS = re.compile(r"[._%+-]*[A-Za-z0-9][A-Za-z0-9._%+-]*@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}")
NOT_PERSONAL = re.compile(r"(?i)@(?:example\.(?:com|org|net)|[a-z]+\.example)\b|noreply@anthropic\.com"
                          r"|^ID\+login@users\.noreply\.github\.com$")


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True, check=True).stdout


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
    added, path, hunk = {}, None, False
    for line in git(*diff, "-U0", "--no-color", "--no-renames").splitlines():
        # a "+++ " line is a header only before the file's first @@: an added line "++ x" reads "+++ x" too, and was
        # left unscanned, the file's next lines filed under it (notes/PLAN-KNOWN-GAPS.md, item 9)
        if line.startswith("diff --git "):
            hunk = False
        elif line.startswith("@@"):
            hunk = True
        elif not hunk and line.startswith("+++ "):
            path = line[6:]
        elif hunk and line.startswith("+") and path:
            if carries(line):
                added[path] = added.get(path, 0) + 1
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
