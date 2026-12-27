"""What the Board's page links as a path, counted on a record (notes/PLAN-BOARD-OPEN.md, The case): each path that the
page's texts name, and whether a file is there now, in its role's trees.

    python3 notes/board-open/measure.py CONFIG [CONFIG...]     # a project's config.json; its board_dir's record is read

The pattern is read from the page's own linkify, so what is counted is what is linked. It prints counts, never a path.
"""
import collections
import html
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SERVER = os.path.join(HERE, "..", "..", "mishmeret", "board_server.py")
# paths with no extension, which the page does not link: what it would add
BARE = re.compile(r"(?<![\w.@+/~:$*)}-])(?:~/|/[\w.@+-]+/)(?:[\w.@+-]+/)*[\w@+-]+(?![\w@+/.-])", re.A)


def pattern():
    """The page's own: JavaScript's `\\/` is `/`, and its `\\w` is ASCII's."""
    with open(SERVER, encoding="utf-8") as fh:
        js = re.search(r"const linkify = \(s, role\) => esc\(s\)\.replace\(/(.*)/g, \(m, url\)", fh.read()).group(1)
    # Python takes no lookbehind of two widths in one group: each its own
    head, tail = js.split("|&gt;)", 1)
    return re.compile(head + ")(?<!&gt;)" + tail, re.A)


def texts(e):
    """The texts of one record that the page passes to linkify."""
    kind = e.get("type")
    got = {"item": [e.get("body")] + [o.get("detail") for o in e.get("options") or []], "message": [e.get("text")],
           "qa": [e.get("answer")], "qa-more": [e.get("answer")], "landed": [e.get("summary")], "plan": [e.get("note")]}
    return [html.escape(t) for t in got.get(kind, ()) if t]


def state(p):
    return "file" if os.path.isfile(p) else "folder" if os.path.isdir(p) else "nothing there"


def main(argv):
    link = pattern()
    for path in argv:
        path = os.path.abspath(os.path.expanduser(path))
        with open(path, encoding="utf-8") as fh:
            cfg = json.load(fh)
        root = os.path.dirname(os.path.dirname(path))
        trees = {r["name"]: [os.path.expanduser(w) for w in r.get("worktrees") or [root]] for r in cfg["roles"]}
        n = named = 0
        count, bare = collections.Counter(), collections.Counter()
        with open(os.path.join(os.path.expanduser(cfg["board_dir"]), "board.jsonl"), encoding="utf-8") as record:
            for e in map(json.loads, record):
                own = texts(e)
                n += bool(own)
                hits = [m.group() for t in own for m in link.finditer(t) if not m.group(1)]
                named += bool(hits)
                for p in hits:
                    if p[0] in "~/":
                        count["from ~/ or /", state(os.path.expanduser(p))] += 1
                    elif e.get("role") not in trees:
                        count["relative", "another project's role, not linked"] += 1
                    else:
                        found = [t for t in trees[e["role"]] if os.path.isfile(os.path.join(t, p))]
                        first = trees[e["role"]][0]
                        count["relative", "file" if found else state(os.path.join(first, p))] += 1
                        count["(in a later tree of its role's)", "file"] += bool(found) and found[0] != first
                for t in own:
                    for m in BARE.finditer(t):
                        bare[state(os.path.expanduser(m.group()))] += 1
        print(f"{cfg['project']}: {n} records with text on the page, {named} name a path the page links")
        for (form, s), c in sorted(count.items()):
            print(f"  {form}: {s} {c}")
        print("  not linked, no extension: " + ", ".join(f"{s} {c}" for s, c in bare.most_common()))


if __name__ == "__main__":
    main(sys.argv[1:])
