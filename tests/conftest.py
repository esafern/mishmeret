"""Every test runs against a placeholder project (its config written here) and with stub `tmux`, `wezterm`, `claude`,
`osascript` and `launchctl` first on PATH - so no test reaches the real tmux server or WezTerm, starts Claude Code,
shows an alert or loads a launchd job (in Girsa, 2026-11-01: a test whose clone variable the moved code no longer read
reached the roles' live tmux session). A test that needs a stub to say something puts its own in front."""
import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.join(os.path.dirname(HERE), "mishmeret")
sys.path.insert(0, PKG)

COLOURS = {"operator": ("#ca8a04", "#9a7f2e", "#bfa66e"), "builder": ("#0891b2", "#3d8590", "#73aab2"),
           "verifier": ("#16a34a", "#4f8048", "#8fb487"), "ui-steward": ("#c46686", "#a75a80", "#c793ab"),
           "architect": ("#6a9bcc", "#4a6fa0", "#86a2c9")}


def project_config(root, **over):
    """The placeholder project's config: Girsa's role shapes under the prefix "ex-", its Board in `root`/board."""
    roles = [{"name": "ex-" + s, "short": s, "colour": c, "page_light": lt, "page_dark": dk, "corner": True,
              "tmux": True} for s, (c, lt, dk) in COLOURS.items()]
    roles.append({"name": "ex-demo-operator", "short": "demo-operator", "colour": "", "page_light": "",
                  "page_dark": "", "corner": False, "tmux": False})
    # port 1: no project's Board is there. It was a live one's, and a probe on this config stopped it (#2243)
    cfg = {"repository": "https://example.org/mishmeret.git", "mishmeret_commit": "0" * 40, "project": "Example",
           "roles": roles, "page_order": ["ui-steward", "architect", "operator", "verifier", "builder"],
           "operator": "ex-operator", "board_dir": os.path.join(str(root), "board"), "board_port": 1,
           "tmux_session": "ex", "tmux_conf": os.path.join(str(root), "tmux.conf"),
           "claude_projects": os.path.join(str(root), "projects"), "agent_files": ".claude/agents/{role}.md",
           "python": sys.executable, "launchd_prefix": "org.example", "state_dir": "scratch/state",
           "night": {"check_every": 1800, "you_idle": 900, "role_idle": 900, "landed_quiet": 120, "poll": 60,
                     "context_limit": 200000, "gap": 5, "finish_command": "/done-for-now",
                     "finish_exit_command": "/done-and-out", "finish_pause": 2},
           "sizes": {"warn_percent": 80, "files": {"RULES.md": [1000, "RULES-HISTORY.md"],
                                                   "docs/LANES.md": [2000, "docs/LANES-PLAN.md"]},
                     "status_file": "STATUS.md", "item_pattern": r"^(X[0-9]{2})\. ", "item_limit": 3000,
                     "item_home": "a new item", "state_files": "docs/STATE-ex-*.md", "state_limit": 600,
                     "state_home": "the role's log"},
           "start_reads": {"briefs": ".claude/roles/ex-*.md", "logs": ["STATUS.md", "STATUS-HISTORY.md"]},
           "effort": {"ex-operator": ["high", "bookkeeping"], "ex-builder": ["high", "the heaviest user"],
                      "ex-auditor": ["xhigh", "a one-off audit"]},
           "drafts": {"pattern": r"^draft_.*\.txt$", "check": "tools/check.py", "passed": "A draft: its rules are ex's.",
                      "failed": "the check failed on {path} - fix the draft:", "timeout": 20},
           "guard": {"homes": "homes.json", "fallback_roots": [os.path.join(str(root), "fallback-book")],
                     "trees": [os.path.join(str(root), "checkout")], "retired_remotes": ["retired"],
                     "checks": ["check_lane.py", "pytest", "check_words.py", "check_draft.py"], "precommit": ".claude/hooks/time_check.py",
                     "tools": {"mcp__ex-host__*": ["ex-operator", "ex-demo-operator"], "mcp__ex-browser__*": ["*"],
                               "ArtifactData": ["ex-operator"]}},
           "land": {"planned": "ex-builder", "verifier": "ex-verifier", "lane_check": "tools/lanes.py",
                    "ledger": "rulings.jsonl", "server": {"entry": "app/server.py", "folders": ["app", "lib", "tools"],
                                                          "page": "page/"},
                    "gate_sets": {"landing": ["tests/test_a.py", "tests/test_b.py"], "quick": ["tests/test_a.py"]},
                    "gate_env": {"quick": {"EX_QUICK": "1"}}, "hand_run": {"tests/test_slow.py": "by hand"},
                    "verdict": False},      # the placeholder landings land without one; its own tests turn it on
           "budget": {"warn_percent": 80}}
    cfg.update(over)
    return cfg


def minimal_config(**over):
    """A project that takes the guard alone (notes/PLAN-GUARD-ONLY.md): the six fields it needs, no part."""
    cfg = {"repository": "https://example.org/mishmeret.git", "mishmeret_commit": "0" * 40, "project": "Example",
           "roles": [{"name": "ex-operator"}, {"name": "ex-builder"}], "operator": "ex-operator", "guard": {}}
    cfg.update(over)
    return cfg


# A STUB TMUX'S SEND-KEYS, ONE LINE A SEND (message #79): term_send types `-t P -l TEXT`, then `-t P Enter` in a call of
# its own; this records the pair as the one line "send-keys -t P TEXT Enter" the tests read. A send that is one call
# again records a line of its own text alone, so the tests reading the typed line fail.
TYPED = 'if [ "$4" = -l ]; then printf "%s" "send-keys -t $3 $5"; else echo " $4"; fi'


def tty_of(cmd, typed=None):
    """A stub tmux's `display-message ... #{pane_tty}` answer (#47: term_cmd reads the tty's foreground process): a
    tty named for `cmd`, which the `ps` stub below answers as that process - and, given the file TYPED writes to,
    `node` once a start (`cd '...`) was typed into that pane ($4), as a started session leaves its shell."""
    started = f"grep -qs -- \"-t $4 cd '\" '{typed}' && echo /dev/stub-node || " if typed else ""
    return f"{started}echo /dev/stub-{cmd}"


# the placeholder project's draft check (its `drafts.check`): a draft holding "BAD" fails, with a line naming it
DRAFT_CHECK = 'import sys\ntext = open(sys.argv[1], encoding="utf-8").read()\nif "BAD" in text:\n' \
              '    print("BAD found in the draft")\n    sys.exit(1)\n'


def write_project(root, **over):
    """A project at `root`: its .claude/mishmeret.json. Returns the config's path."""
    os.makedirs(os.path.join(str(root), ".claude"), exist_ok=True)
    p = os.path.join(str(root), ".claude", "mishmeret.json")
    with open(p, "w", encoding="utf-8") as fh:
        json.dump(project_config(root, **over), fh)
    return p


REPO = tempfile.mkdtemp(prefix="mishmeret-project-")
os.environ["MISHMERET_CONFIG"] = write_project(REPO)
os.makedirs(os.path.join(REPO, "tools"))
with open(os.path.join(REPO, "tools", "check.py"), "w", encoding="utf-8") as fh:
    fh.write(DRAFT_CHECK)
for k in [k for k in os.environ if k.startswith("MISHMERET_") and k != "MISHMERET_CONFIG"]:
    del os.environ[k]
os.environ["MISHMERET_TEST_SLOTS"] = os.path.join(REPO, "slots")      # or a test would take, or make, the machine's own
os.environ["MISHMERET_TEST_COPIES"] = os.path.join(REPO, "copies")    # or a landing cut short would leave its there
# the role of the session running the suite: the Board refuses another role's writes under it (notes/PLAN-AUDIT-FIXES.md,
# item 3), and a test that needs one sets its own
os.environ.pop("CLAUDE_CODE_AGENT", None)
# and its session (notes/PLAN-HOLD-SESSION.md): a hold records the session it is taken in; a test that needs one sets it
os.environ.pop("CLAUDE_CODE_SESSION_ID", None)
os.environ.pop("CLAUDE_PID", None)
os.environ.pop("CLAUDE_CONFIG_DIR", None)       # a fenced role's own home, which a stub `claude` would be given

STUBS = os.path.join(REPO, "stub-bin")
os.makedirs(STUBS)
for name in ("tmux", "wezterm", "claude", "osascript", "launchctl"):
    with open(os.path.join(STUBS, name), "w", encoding="utf-8") as fh:
        fh.write("#!/bin/sh\nexit 0\n" if name != "claude" else "#!/bin/sh\necho '[]'\n")
    os.chmod(os.path.join(STUBS, name), 0o755)
with open(os.path.join(STUBS, "ps"), "w", encoding="utf-8") as fh:   # tty_of's ttys answered; any other, the real ps
    fh.write('#!/bin/sh\na="$*"\ncase "$a" in *"-t stub-"*) echo "S+ ${a##*-t stub-}" ;; *) exec /bin/ps "$@" ;; esac\n')
os.chmod(os.path.join(STUBS, "ps"), 0o755)
os.environ["PATH"] = STUBS + os.pathsep + os.environ["PATH"]
