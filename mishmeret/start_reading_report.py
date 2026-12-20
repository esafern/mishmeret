#!/usr/bin/env python3
"""What each role reads at start, in bytes - a report, not a hook (Board #63 A, 2026-10-20: the architect's plan,
design-study/START-READING-ARCHITECT.md, section 6: "the operator's measurement kept as a tool and run after each
step").

    venv/bin/python .claude/hooks/start_reading_report.py            one line per role
    venv/bin/python .claude/hooks/start_reading_report.py --check    exit 1 on a faulty START READS line

Each role's brief (the config's `start_reads.briefs`, a glob; in Girsa .claude/roles/girsa-*.md) names what it reads
at every start on ONE line:

    START READS: START_HERE.md, LESSONS.md, WRITING.md, design-study/STATE-girsa-<role>.md

paths from the repository's root; a `*` names the newest file it matches (a builder's handover). Added to each role:
what Claude Code loads into every session by itself (the two CLAUDE.md files and the memory index). A log is never on
the line - a status file is read on demand, by item id, never at start (the plan's step 1). A brief without the line
has not moved yet and is reported so.

The brief handed back at a compaction (board_hook.py; notes/PLAN-BRIEF-HOOK.md) is found and fitted here, by the same
glob: `brief_of`, `handed_back`, each runner's cap in BRIEF_CAPS. A brief over Claude Code's cap with no owner's mark
that fits is reported, so its owner sees the hook hands back only its first lines.
"""
import glob
import os
import re
import sys

import config  # noqa: E402  (the project's config: mishmeret/config.py)

REPO = config.root()
TOKEN_BYTES = 3.6   # a rough rate for English prose; other alphabets run higher
BRIEFS = config.load()["start_reads"]["briefs"]           # the project's briefs, a glob from the root
LOGS = tuple(config.load()["start_reads"]["logs"])        # the project's logs, by file name: never on the line
LINE = re.compile(r"^START READS:\s*(.+)$", re.M)
# THE BRIEF HANDED BACK AT A COMPACTION (notes/PLAN-BRIEF-HOOK.md; mishmeret-architect's conditions 1, 6-10): each
# runner's cap on one hook's context, in characters, in this one place. Claude Code 2.1.349 records 10,000 whole and
# cuts from 10,001 to a 2 KB preview and a path (notes/brief-hook/measure_cut.py - run again for a release that may move
# it); its cap leaves a margin. pi cuts none (its test hands back about 58,000).
BRIEF_CAPS = {"claude": 9_500, "pi": None}
KEPT = "<!-- the part handed back after a compaction ends here -->"     # a line of its own, the owner's mark


def auto_loaded(repo, home=os.path.expanduser("~")):
    """[(name, path)] - what Claude Code puts into every session in this repository before its first message."""
    memory = os.path.join(config.transcripts(config.main_clone(repo)), "memory", "MEMORY.md")
    return [("CLAUDE.md", os.path.join(repo, "CLAUDE.md")), ("~/.claude/CLAUDE.md", os.path.join(home, ".claude",
            "CLAUDE.md")), ("the memory index", memory)]


def resolve(repo, name):
    """The file a START READS entry names (a `*` the newest match), or None."""
    if "*" in name:
        found = sorted(glob.glob(os.path.join(repo, name)), key=os.path.getmtime)
        return found[-1] if found else None
    path = os.path.join(repo, name)
    return path if os.path.isfile(path) else None


def brief_of(role, repo=REPO):
    """The role's brief: of the files the config's glob finds, the one named the role or ending `-<role>` (a second
    session's `agent_type` is its role); None for none or two."""
    return config.brief_file(BRIEFS, role, repo)


def _heading(rel, lines, n=None, what="Your brief"):
    if n is None:
        return f"{what}, {rel}, handed back whole after the compaction:\n\n"
    return (f"{what}'s first part, {rel}, lines 1-{n} of {len(lines)}, handed back after the compaction; read the "
            f"rest of it now, from line {n + 1}:\n\n")


def _fit(rel, lines, cap, what="Your brief"):
    """(how, n): the text whole ("whole", all its lines), its owner's kept part ("marked", the lines before KEPT), or
    its first whole lines ("first") - each with its heading within `cap` characters (None: no cap)."""
    if cap is None or len(_heading(rel, lines, None, what)) + len("".join(lines)) <= cap:
        return "whole", len(lines)
    marks = [i for i, line in enumerate(lines) if line.strip() == KEPT]
    if marks and len(_heading(rel, lines, marks[0], what)) + len("".join(lines[:marks[0]])) <= cap:
        return "marked", marks[0]
    n, size = 0, 0
    while n < len(lines) and len(_heading(rel, lines, n + 1, what)) + size + len(lines[n]) <= cap:
        size += len(lines[n])
        n += 1
    return "first", n


def _lines(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read().splitlines(keepends=True)


def handed_back(role, runner=None, repo=REPO):
    """What the compaction hook hands the role: its brief whole within the runner's cap ("pi <version>" is pi's, else
    Claude Code's), else its kept part or its first whole lines under a heading that says so - never "whole" for a
    part, never a text the runner cuts; a line when no one brief is found."""
    path = brief_of(role, repo)
    if path is None:
        return f"No brief handed back after the compaction: {BRIEFS} names no one file for {role}."
    rel, lines = os.path.relpath(path, repo), _lines(path)
    how, n = _fit(rel, lines, BRIEF_CAPS["pi" if str(runner or "").startswith("pi ") else "claude"])
    return _heading(rel, lines, None if how == "whole" else n) + "".join(lines[:n])


# THE SHARED CORE HANDED BACK (notes/PLAN-BRIEF-CORE.md item 2; mishmeret-architect's conditions 1, 6): the core and
# each of the role's kind sections, from the pin's own mishmeret/briefs/ (this file's tree), each under its own heading
# and fitted as the brief is, within one cap; a part that cannot fit is named, to be read. No core: said.
CORE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "briefs")
NAMED = "{what}, .claude/briefs/{name}, did not fit in what is handed back after the compaction: read it now.\n"


def core_back(role, runner=None, core_dir=None):
    """What `board_hook.py --core` hands the role after a compaction: the shared core and its kinds' sections."""
    said = config.no_core()                 # a part the core needs is lacking (notes/PLAN-CORE-GATE.md)
    if said:
        return said
    parts, missing = config.core_parts(role, core_dir or CORE_DIR)
    if not parts:
        return "No shared core at this pin (mishmeret/briefs/core.md): nothing more to read."
    core_dir = core_dir or CORE_DIR
    # a kind this pin ships no section for, said (mishmeret-verifier's LOW 2 on 7293ffb), within the cap
    absent = "".join(f"Your {k} section: none at this pin (mishmeret/briefs/{k}.md).\n" for k in missing)
    cap = BRIEF_CAPS["pi" if str(runner or "").startswith("pi ") else "claude"]
    out = ""
    for i, (what, name) in enumerate(parts):
        named = sum(len(NAMED.format(what=w, name=n)) for w, n in parts[i:])   # room to name this one and each after
        room = None if cap is None else cap - len(out) - named - len(absent)
        lines, rel = _lines(os.path.join(core_dir, name)), f".claude/briefs/{name}"
        how, n = _fit(rel, lines, room, what) if room is None or room > 0 else ("first", 0)
        out += (_heading(rel, lines, None if how == "whole" else n, what) + "".join(lines[:n]) if n
                else NAMED.format(what=what, name=name))
    return out + absent


# THE CORE ON EACH LINE AND NOT COPIED BACK (notes/PLAN-BRIEF-CORE.md item 5; mishmeret-architect's conditions 5, 6):
# where the tree has a core - its link, else its own mishmeret/briefs/ (Mishmeret itself, the gate's copy) - each
# brief's START READS line names the core and its own kinds' files and no other kind's, and shares no run of RUN words
# with the core or a kind file. With no core, one line says so, never a fault: a pin before the core fails no project.
RUN = 8
CORE_LINK = ".claude/briefs/core.md"
LINKED = ("core.md", "LESSONS.md") + tuple(f"{k}.md" for k in config.KINDS)     # link_skills.link_briefs's names


def core_of(repo):
    """The tree's core: its link, else its own mishmeret/briefs/core.md; None for neither."""
    return resolve(repo, CORE_LINK) or resolve(repo, os.path.join("mishmeret", "briefs", "core.md"))


def _shipped(core, name):
    """Whether a `.claude/briefs/` name not there yet is one the next start links (mishmeret-architect's NOTE on
    7293ffb): with no core, any of LINKED; else a file beside the core - none when it is the link, since the start
    that linked it linked all the pin ships - or the LESSONS.md of the tree holding the core (<tree>/mishmeret/briefs,
    or the project's own <repo>/.claude/briefs)."""
    if core is None:
        return True
    return os.path.isfile(os.path.join(os.path.dirname(core), name)) or (
        name == "LESSONS.md" and os.path.isfile(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(core))),
                                                             "LESSONS.md")))


def _runs(text):
    words = re.findall(r"\w+", text.lower())
    return [tuple(words[i:i + RUN]) for i in range(len(words) - RUN + 1)]


def core_faults(role, rel, text, names, core):
    """The faults of one brief against the core at `core`: the core or a kind not named right, a run copied back."""
    faults, folder = [], os.path.dirname(core)
    if CORE_LINK not in names:
        faults.append(f"{role}: its START READS line does not name the shared core, {CORE_LINK}")
    own = set(config.kinds(role)) if role in config.role_names() else set()
    for k in config.KINDS:
        named, shipped = f".claude/briefs/{k}.md" in names, os.path.isfile(os.path.join(folder, f"{k}.md"))
        if named and k not in own:
            faults.append(f"{role}: its START READS line names .claude/briefs/{k}.md, another kind's section")
        elif shipped and k in own and not named:
            faults.append(f"{role}: its START READS line lacks its own section, .claude/briefs/{k}.md")
    shipped = set()
    for name in sorted(os.listdir(folder)):
        if name.endswith(".md") and (name == "core.md" or name[:-3] in config.KINDS):
            shipped.update(_runs(open(os.path.join(folder, name), encoding="utf-8").read()))
    copied = [r for r in dict.fromkeys(_runs(text)) if r in shipped]
    if copied:
        faults.append(f"{role}: {rel} shares {len(copied)} runs of {RUN} words with the shared core - name the core "
                      f"instead of copying it (the first: \"{' '.join(copied[0])}\")")
    return faults


def report(repo=REPO, home=os.path.expanduser("~"), pin_core=False):
    """(lines, faults): one line per role; each fault a sentence naming the brief and the entry. `pin_core`: the core
    this file's own tree ships in place of the project's link - setup_project.py's check at a pin move, run from the
    new pin before any start links it (mishmeret-verifier's MEDIUM 1 on 7293ffb)."""
    lines, faults = [], []
    gone = config.lacking(config.CORE_PARTS, config.load())     # no core for it, by link or pin (PLAN-CORE-GATE.md)
    core = None if gone else (os.path.join(CORE_DIR, "core.md") if os.path.isfile(os.path.join(CORE_DIR, "core.md"))
                              else None) if pin_core else core_of(repo)
    if gone:
        lines.append(f"(the shared core: this config lacks the parts it needs ({', '.join(gone)}) - none is linked, "
                     "and the START READS lines are not checked against it)")
    elif core is None and pin_core:
        lines.append(f"(the shared core: this pin ships none ({CORE_DIR}/core.md) - the START READS lines are not "
                     "checked against it)")
    elif core is None:
        lines.append(f"(the shared core is not linked - no {CORE_LINK} and no mishmeret/briefs/core.md in this tree: "
                     "the START READS lines are not checked against it)")
    auto = sum(os.path.getsize(p) for _, p in auto_loaded(repo, home) if os.path.isfile(p))
    lines += [f"(not counted - {name} not found at {p})" for name, p in auto_loaded(repo, home) if not os.path.isfile(p)]
    for brief in sorted(glob.glob(os.path.join(repo, BRIEFS))):
        role = os.path.basename(brief)[:-3]
        rel, cap = os.path.relpath(brief, repo), BRIEF_CAPS["claude"]
        if _fit(rel, _lines(brief), cap)[0] == "first":      # condition 9: the owner sees it
            lines.append(f"{role}: {len(''.join(_lines(brief))):,} characters, over the hook's {cap:,}: mark the part "
                         f"handed back after a compaction ({KEPT}), or shorten it")
        found = LINE.findall(open(brief, encoding="utf-8").read())
        if not found:
            lines.append(f"{role:20} not moved yet (no START READS line in its brief)")
            continue
        if len(found) > 1:
            faults.append(f"{role}: {len(found)} START READS lines - one only")
        if core:
            who = next((r for r in config.role_names() if role == r or role.endswith("-" + r)), role)
            faults += core_faults(who, rel, open(brief, encoding="utf-8").read(),
                                  [n.strip() for n in found[0].split(",") if n.strip()], core)
        total, parts = auto + os.path.getsize(brief), []
        for name in (n.strip() for n in found[0].split(",") if n.strip()):
            if os.path.basename(name) in LOGS:
                faults.append(f"{role}: {name} is a log - read it on demand, by item id, never at start")
            path = resolve(repo, name)
            linked = os.path.dirname(name) == os.path.dirname(CORE_LINK)
            if linked and os.path.basename(name) not in LINKED:
                faults.append(f"{role}: {name} is not a file Mishmeret links (core.md, a kind's, LESSONS.md)")
            # no start links one where the config lacks a part (mishmeret-verifier's LOW 1 on the gate, #1552)
            if path is None and linked and not gone and _shipped(core, os.path.basename(name)):
                parts.append(f"{name} not linked yet")      # a link each start makes, ignored by git: not a fault
                continue
            if path is None:
                faults.append(f"{role}: {name} names no file")
                continue
            size = os.path.getsize(path)
            total += size
            parts.append(f"{name} {size / 1000:.1f}")
        lines.append(f"{role:20} {total / 1000:5.0f} KB (~{total / TOKEN_BYTES / 1000:.0f}k tokens): automatic "
                     f"{auto / 1000:.1f}, brief {os.path.getsize(brief) / 1000:.1f}, " + ", ".join(parts))
    return lines, faults


def main(argv):
    lines, faults = report(pin_core="--pin-core" in argv)
    print("\n".join(lines + ["FAULT " + f for f in faults]))
    return 1 if ("--check" in argv and faults) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
