"""The built `--core` and `--brief` entries under Claude Code (notes/PLAN-BRIEF-CORE.md's measure, THE HOOK'S OUTPUT, BY
TRANSCRIPT): a scratch copy of this tree's mishmeret/ with a placeholder core and builder section, a scratch project
with Mishmeret's config and a placeholder brief, and a `claude -p` session (haiku) whose two SessionStart entries -
matcher `compact`, as setup_project.py writes them - run the copy's board_hook.py as mishmeret-builder, then a real
`/compact` (`--resume ... "/compact"`). The transcript's hook_additional_context is read, never the model's answer:
at the start nothing, after the compaction the core's, the section's and the brief's headings and lines. Two short
model calls; nothing reaches the live Board (neither entry imports it).

    python3 notes/brief-core/check_core.py SCRATCH
"""
import glob
import json
import os
import shutil
import subprocess
import sys
import uuid

TREE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ROLE = "mishmeret-builder"
WRAP = r'''import json, os, subprocess, sys
data = json.load(sys.stdin)
data["agent_type"] = sys.argv[1]            # the session runs as this role, as `claude --agent ROLE` would
env = dict(os.environ, MISHMERET_CONFIG=sys.argv[2])
out = subprocess.run([sys.executable, sys.argv[3], sys.argv[4]], input=json.dumps(data), capture_output=True,
                     text=True, env=env)
sys.stdout.write(out.stdout)
'''
SAID = ("The shared core, .claude/briefs/core.md, handed back whole after the compaction:", "CORE-LINE",
        "Your builder section, .claude/briefs/builder.md, handed back whole", "BUILDER-LINE",
        f"Your brief, notes/BRIEF-{ROLE}.md, handed back whole", "BRIEF-LINE")


def contexts(sid):
    """Each hook_additional_context's text Claude Code recorded for the session `sid`, in order."""
    out = []
    for path in glob.glob(os.path.expanduser(f"~/.claude/projects/*/{sid}.jsonl")):
        for text in open(path, encoding="utf-8"):
            att = json.loads(text).get("attachment") or {}
            if att.get("type") == "hook_additional_context":
                content = att.get("content")
                out += [content] if isinstance(content, str) else list(content or ())
    return out


def main(scratch):
    pkg = os.path.join(scratch, "mishmeret")
    shutil.rmtree(pkg, ignore_errors=True)
    shutil.copytree(os.path.join(TREE, "mishmeret"), pkg, ignore=shutil.ignore_patterns("__pycache__", "skills"))
    os.makedirs(os.path.join(pkg, "briefs"))
    for name, text in (("core.md", "CORE-LINE: a placeholder core rule.\n"),
                       ("builder.md", "BUILDER-LINE: a placeholder builder rule.\n")):
        with open(os.path.join(pkg, "briefs", name), "w", encoding="utf-8") as fh:
            fh.write(text)
    proj = os.path.join(scratch, "proj")
    shutil.rmtree(proj, ignore_errors=True)
    os.makedirs(os.path.join(proj, ".claude"))
    os.makedirs(os.path.join(proj, "notes"))
    config = os.path.join(proj, ".claude", "mishmeret.json")
    shutil.copy(os.path.join(TREE, ".claude", "mishmeret.json"), config)
    with open(os.path.join(proj, "notes", f"BRIEF-{ROLE}.md"), "w", encoding="utf-8") as fh:
        fh.write("BRIEF-LINE: the builder's own.\n")
    wrap = os.path.join(scratch, "wrap.py")
    with open(wrap, "w", encoding="utf-8") as fh:
        fh.write(WRAP)
    command = lambda mode: " ".join((sys.executable, wrap, ROLE, config, os.path.join(pkg, "board_hook.py"), mode))
    settings = os.path.join(scratch, "settings.json")
    with open(settings, "w", encoding="utf-8") as fh:
        json.dump({"hooks": {"SessionStart": [{"matcher": "compact", "hooks": [
            {"type": "command", "command": command(mode), "timeout": 10}]} for mode in ("--core", "--brief")]}}, fh)
    work = os.path.join(scratch, "w")
    os.makedirs(work, exist_ok=True)
    sid = str(uuid.uuid4())
    seen = []
    for args in (["--session-id", sid, "Reply with the single word: ready"], ["--resume", sid, "/compact"]):
        run = subprocess.run(["claude", "-p", "--model", "haiku", "--settings", settings, *args], cwd=work,
                             stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=300)
        said = [c for c in contexts(sid) if c not in seen]
        seen += said
        hits = [s for s in SAID if any(s in c for c in said)]
        print(f"{args[2]!r} (exit {run.returncode}): {len(said)} hook contexts recorded (another hook's too, as the "
              f"user's plugins); of the {len(SAID)} expected texts, {len(hits)} in them"
              + "".join(f"\n  in: {s}" for s in hits))


if __name__ == "__main__":
    main(sys.argv[1])
