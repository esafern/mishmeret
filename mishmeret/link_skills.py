#!/usr/bin/env python3
"""The skills Mishmeret ships, linked into a project's tree (notes/PLAN-SKILLS-REACH.md; mishmeret-architect's
notes/design/shipped-skills-reach-2026-12-03.md, its (b)): each skill of this tree's `skills/` whose config parts the
project has is linked into FOLDER/.claude/skills/ - the folder a session is started in - before the session starts,
by agents.sh and by setup_project.py's start lines, so a pin bump moves them at the next start. Only a link is made,
replaced or removed, never a file or folder of the project's own; a `mishmeret-*` link to a skill this tree does not
ship, or whose parts the config lacks, is removed. It never stops a start: a fault is said and it exits 0.

    python3 link_skills.py [FOLDER]     # FOLDER: the tree's top (default: the folder this runs in)
    python3 link_skills.py --pi         # pi's --skill arguments for the same skills, on one line

A SessionStart hook was measured first (2026-12-03, Claude Code 2.1.334, a capture server): a skill linked during
SessionStart is not in that session's requests, and a link moved there to a newer pin's skill still sends the old one -
so the linking runs before the session, never in it."""
import os
import shlex
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import config  # noqa: E402

SKILLS = os.path.join(HERE, "skills")
# EACH SHIPPED SKILL AND THE CONFIG PARTS ITS PROCEDURE RUNS (config.PARTS): linked only where the project has them all,
# so a guard-only project is not handed a procedure for a script it does not have (the architect's condition 2)
NEEDS = {"mishmeret-landing": ("landing",), "mishmeret-sessions": ("sessions",),
         "mishmeret-status-report": ("board", "sizes", "start_reads"), "mishmeret-push-and-pin": (),
         "mishmeret-review": (),    # its rules hold without land.py, the parts naming it said (#27; MEDIUM 1)
         "mishmeret-mutations": ()}


def taken(cfg):
    """The shipped skills, by name, whose parts the config `cfg` has."""
    return [name for name, parts in NEEDS.items() if not config.lacking(parts, cfg)]


def link(top, cfg):
    """Link the skills `cfg` takes into `top`/.claude/skills/; remove each mishmeret-* link it does not take."""
    into = os.path.join(top, ".claude", "skills")
    want = taken(cfg)
    os.makedirs(into, exist_ok=True)
    for name in sorted(os.listdir(into)):
        t = os.path.join(into, name)
        if name.startswith("mishmeret-") and os.path.islink(t) and name not in want:
            os.unlink(t)
            print(f"skills: {name} is no longer shipped - its link removed" if name not in NEEDS else
                  f"skills: {name} needs parts this config lacks ({', '.join(NEEDS[name])}) - its link removed")
    for name in want:
        _place(into, name, os.path.join(SKILLS, name), "skills")


def _place(into, name, src, what):
    """`into`/`name` linked to `src` - a project's own file there left and said; one already right not written."""
    t = os.path.join(into, name)
    if os.path.lexists(t) and not os.path.islink(t):
        print(f"{what}: {t} is the project's own - left as it is, the shipped {name} not linked")
    elif not (os.path.islink(t) and os.readlink(t) == src):
        # several starts link one folder at once: moved over, never removed first; a name the removing loops do not
        # take (mishmeret-verifier's NOTE 1: `mishmeret-*.tmp` was another run's to remove, mid-move)
        tmp = os.path.join(into, f".{name}.{os.getpid()}.tmp")
        os.symlink(src, tmp)
        os.replace(tmp, t)


# THE SHARED BRIEF CORE (notes/PLAN-BRIEF-CORE.md item 1): the pin's mishmeret/briefs/*.md - the core and each kind's
# section - and its LESSONS.md, linked into `top`/.claude/briefs/ by the skills' rules. Every kind's file, not one
# role's: a tree is linked before any role starts in it. The folder is the linker's (git-ignored): each `.md` link there
# is its own, a file the project's, left and said. A pin with no core links nothing, silent unless a link goes; so does
# a config lacking a part the core needs (config.CORE_PARTS; notes/PLAN-CORE-GATE.md), each removal naming the parts.
BRIEFS = os.path.join(HERE, "briefs")
LESSONS = os.path.join(os.path.dirname(HERE), "LESSONS.md")


def link_briefs(top, cfg=None):
    """Link the pin's core, kind sections and lessons into `top`/.claude/briefs/; remove each `.md` link it lacks."""
    into = os.path.join(top, ".claude", "briefs")
    want = {}
    gone = config.lacking(config.CORE_PARTS, config.load() if cfg is None else cfg)
    if not gone and os.path.isfile(os.path.join(BRIEFS, "core.md")):
        want = {n: os.path.join(BRIEFS, n) for n in sorted(os.listdir(BRIEFS)) if n.endswith(".md")}
        if os.path.isfile(LESSONS):
            want["LESSONS.md"] = LESSONS
    if not want and not os.path.isdir(into):
        return
    os.makedirs(into, exist_ok=True)
    for name in sorted(os.listdir(into)):
        t = os.path.join(into, name)
        if name.endswith(".md") and os.path.islink(t) and name not in want:     # never another run's `.tmp`
            os.unlink(t)
            print(f"briefs: {name} needs parts this config lacks ({', '.join(gone)}) - its link removed" if gone else
                  f"briefs: {name} is not shipped at this pin - its link removed")
    for name, src in want.items():
        _place(into, name, src, "briefs")


def main(argv):
    try:
        if argv[1:] == ["--pi"]:
            print(" ".join(f"--skill {shlex.quote(os.path.join(SKILLS, n))}" for n in taken(config.load())))
        elif argv[1:] and argv[1].startswith("-"):      # --help, or an option it does not have: no folder's name
            print(__doc__)
        else:
            top = os.path.abspath(argv[1] if len(argv) > 1 else ".")
            os.listdir(top)         # a folder that is not there is said, not made
            cfg = config.load()
            link(top, cfg)
            link_briefs(top, cfg)
    except Exception as e:          # never stops a start (the architect's condition 3)
        print(f"skills: not linked - {type(e).__name__}: {e}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
