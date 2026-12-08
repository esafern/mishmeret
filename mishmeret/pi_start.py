#!/usr/bin/env python3
"""The one line that starts a role under pi (notes/PLAN-PI-FIRST-CLASS.md, item 1; mishmeret-architect's condition
14): agents.sh's pi_line and setup_project.py's printed start both build it here, so the two cannot drift.

pi has no --agent and runs no Claude Code hook, so the line gives it: Mishmeret's guard extension and no other
(`--no-extensions`), the role as `--role` and `--name`; from the agent file its `model:` as --model and its `effort:` as
--thinking, the file itself appended to the system prompt (its body names the brief, and the appended prompt outlives
pi's /new - measured, notes/pi-first-class/measured.md), and its `initialPrompt` as the first message; each of the
project's `.claude/commands/*.md` as a prompt template (`/finish-and-exit` is then pi's command too); the skills; and
the folder its presence file goes in (`--presence`, where the project has the sessions part).

usage:  python3 pi_start.py ROLE     the line for ROLE in the project the config names, from its root
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SAFE = re.compile(r"[\w@%+=:,./~-]+")       # a word the shell reads as itself: left bare, so a leading ~ expands


def word(s):
    """`s` as one shell word."""
    return s if SAFE.fullmatch(s) else "'" + s.replace("'", "'\\''") + "'"


def read(path):
    """A file's text, or None when it cannot be read."""
    try:
        with open(path, encoding="utf-8") as fh:
            return fh.read()
    except OSError:
        return None


def front(text):
    """{key: value} of an agent file's frontmatter lines."""
    m = re.match(r"---\n(.*?)\n---", text or "", re.S)
    out = {}
    for row in m.group(1).splitlines() if m else ():
        key, sep, value = row.partition(":")
        if sep and key.strip() not in out:
            out[key.strip()] = value.strip()
    return out


def line(role, pin, agent=None, text=None, commands=(), skills=(), presence=None, show=lambda p: p):
    """The pi start line for `role`: `pin` the Mishmeret tree whose pi_guard.ts it loads, `agent` its agent file and
    `text` that file's text (None: none, or not readable - nothing appended), `commands` the prompt templates, `skills`
    the skill folders, `presence` its presence folder; `show` writes a path as the line shows it (setup_project.py's
    `~`)."""
    f = front(text)
    w = ["pi", "--no-extensions", "--name", role, "--role", role, "-e", show(os.path.join(pin, "pi_guard.ts"))]
    if f.get("model"):
        w += ["--model", f["model"].split()[0]]
    if f.get("effort"):
        w += ["--thinking", f["effort"].split()[0]]
    if agent and text is not None:
        w += ["--append-system-prompt", show(agent)]
    for c in commands:
        w += ["--prompt-template", show(c)]
    for s in skills:
        w += ["--skill", show(s)]
    if presence:
        w += ["--presence", show(presence)]
    first = f.get("initialPrompt", "")
    if len(first) > 1 and first[0] == first[-1] == '"':
        first = first[1:-1]
    return " ".join(word(x) for x in w) + (" " + word(first) if first else "")


def parts(cfg, root, shipped=None):
    """(agent file, commands, skills, presence) of a project: its config `cfg`, its tree `root`; `shipped`, the shipped
    skills' folder (this checkout's, or setup_project.py's pin's - one list for both: mishmeret-verifier's NOTE 3 on
    f9ce22e). A relative state_dir is taken from `root`."""
    import link_skills
    agent = os.path.join(root, cfg["agent_files"]) if "agent_files" in cfg and cfg["agent_files"] else None  # V84 LOW 1
    folder = os.path.join(root, ".claude", "commands")
    commands = sorted(os.path.join(folder, n) for n in (os.listdir(folder) if os.path.isdir(folder) else ())
                      if n.endswith(".md"))
    # the shipped skills by their tree, each the config's parts take; the project's own one by one, its mishmeret-*
    # links left out (no skill twice: girsa-verifier's NOTE 2 on notes/PLAN-SHIPPED-SKILLS.md)
    skills = [os.path.join(shipped or link_skills.SKILLS, n) for n in link_skills.taken(cfg)]
    own = os.path.join(root, ".claude", "skills")
    skills += sorted(os.path.join(own, n) for n in (os.listdir(own) if os.path.isdir(own) else ())
                     if os.path.isdir(os.path.join(own, n)) and not os.path.islink(os.path.join(own, n)))
    sd = cfg["state_dir"] if "state_dir" in cfg else None
    presence = os.path.join(root, os.path.expanduser(sd), "pi-sessions") if sd else None
    return agent, commands, skills, presence


def main(argv):
    if len(argv) != 1:
        print("usage: pi_start.py ROLE", file=sys.stderr)
        return 2
    sys.path.insert(0, HERE)
    import config
    cfg, root = config.load(), config.root()
    agent, commands, skills, presence = parts(cfg, root)
    agent = agent and agent.replace("{role}", argv[0])
    print(line(argv[0], HERE, agent, read(agent) if agent else None, commands, skills, presence))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
