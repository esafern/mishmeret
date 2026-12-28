#!/usr/bin/env python3
"""The role guard: a PreToolUse hook on every tool (the matcher `*`) for every session in this repository
(`.claude/settings.json`) - the file tools since 2026-10-09 (FILE_TOOLS below), every tool since notes/PLAN-EVERY-TOOL.md
(PASSES, `guard.tools`; a hook on the old matcher sees Bash and the file tools alone, and judges them as before).

The reviewer, 2026-10-01: "i want each role to have tools explicitly set so we can prevent certain activities", then
"yes go on your tool and role recomm." A role's tool list can take Bash away but cannot stop one command inside it,
so this stops what the roles plan gives to the operator alone (`.claude/agents/LANES.md`; START_HERE "Working in
parallel"):
  * `git push` - pushing is the operator's, on the reviewer's word; and the operator never pushes `--all`,
    `--mirror`, a force or a delete, in any form (PUSH_LONG below), nor to `old-origin` (the retired repository);
  * CHANGING THE MAIN TREE through git - it is the operator's alone; every other role works in its own worktree and
    lands through land.py (`land.py land`), whose fast-forward of main is the one change it makes there - a `git
    merge` typed in the main tree is refused (THROUGH_LAND) (girsa-verifier's probe, 2026-10-01: commit, update-ref,
    merge --no-ff, cherry-pick, revert and reset --hard had all passed the first version).
  * STOPPING THE LIVE TMUX SERVER OR WEZTERM'S PANES - for every role, the operator too (below, TMUX_KILL, WEZ_KILL).
  * LANDING AS ANOTHER ROLE through land.py, which runs git where this hook cannot see it (below, _calls), or on
    another Board than the project's (LAND_FIELDS); and
    a `git commit` or a landing `git merge` in this repository run any other way (below, THROUGH_LAND).
  * A GIT VERB THAT IS NOT GIT'S OWN - an alias or an add-on - for every role (GIT_VERBS); and WRITING A GUARDED
    REPOSITORY'S CONFIG (`git config`, `git remote add`), or the global one, for every role, the operator too.

WHAT IT READS: the command, and the text of a shell script it runs (`bash x.sh`, `sh x.sh`, `./x.sh`, its path from
a variable the same command sets) with the `.sh` files that script sources and the functions of theirs it calls -
commits here are made by script. Only git in COMMAND POSITION counts (a line's start, or after ; & | ( ` or $(, after
the shell's keywords then, do, else, elif, if, while, until, ! and {, and after a case arm's pattern; git also written
`\\git`, "git" or 'git', behind its own options, and its verb quoted or escaped), and never what stands inside quotes
or a heredoc's body: `grep "git push"` and a commit message saying "never git push --all" are words, not commands
(the builder's and the verifier's probes). It
is a guard on the ordinary forms, not a sandbox: `bash -c "..."`'s argument and git behind a wrapper of WRAP's list
(timeout, nohup, env, sudo..., and Mishmeret's own runners, RUNNERS: `check.py ... -- git push`), or by a path, are
read; git hidden in a variable, behind a wrapper the list does not name (a runner copied under another name, or its
script in a variable; Python's long options before it), another interpreter or a deeper script is not; nor a
script (SCRIPT) run behind a wrapper or an assignment (`nohup bash push.sh`; mishmeret-architect's #938, B).
Anything it cannot judge runs - but a verb it cannot read (`git $V` with V set elsewhere) is not git's own, and is refused.

WHO: the hook input's `agent_type` - the agent a session was started as (`claude --agent girsa-builder`). A SUBAGENT
(the input carries an `agent_id`) is no role, whatever its type (`role_of`; M07 item 2). A session started without one is guarded like any role other than the operator (the reviewer, 2026-10-04, "do a and b to prevent
future misuse": an external session told to work on a branch checked it out in the main clone, blocking every landing
and putting its page under the running servers) - the main clone and the corpus roots are the operator's alone; a one-off
session works in a worktree, where nothing is refused. Hooks in an agent file's own frontmatter
do not run for a session started as that agent (probed 2026-10-01, Claude Code 2.1.286: an inline --agents hook and
a settings hook ran, an agent file's did not) - hence the settings file.

usage:  python3 "$CLAUDE_PROJECT_DIR/.claude/hooks/role_guard.py" [ROLE]   (ROLE overrides agent_type, for a probe)
        python3 .claude/hooks/role_guard.py --tools   (each tool an agent file grants that it refuses as unknown)
Exit 2 refuses the command and says why; exit 0 lets it run. Needs only Python's standard library.
"""
import ast
import bisect
import fnmatch
import functools
import glob
import itertools
import json
import os
import re as _re
import shlex
import stat
import subprocess
import sys
import types
import unicodedata
import warnings

import config


# A PATTERN IS COMPILED AT ITS FIRST USE (notes/PLAN-HOOK-COST.md): each call of a tool runs this file anew, and to compile
# every pattern at its start took most of the call's time, 0.2 s and more. So `re` here is Python's own but for compile.
class _Late:
    """What re.compile gives in this file. `needs`: words, one of which every match holds (read by `_found`)."""

    def __init__(self, pattern, flags=0, needs=""):
        self.pattern, self._flags, self.needs = pattern, flags, needs.split()

    @functools.cached_property
    def _made(self):
        return _re.compile(self.pattern, self._flags)

    def __getattr__(self, name):
        return getattr(self._made, name)


re = types.SimpleNamespace(**{**vars(_re), "compile": _Late})


# THE PROJECT'S OWN (its .mishmeret/config.json, read by config.py): the operator, the roles' tmux session, the role
# whose code landing names a plan, and the `guard` table - the corpus roots' list and its fallback, the other trees
# whose main tree is the operator's, the remotes never pushed to, the checks whose status decides a commit
_CFG = config.load()
OPERATOR = _CFG["operator"]
LANDING = "land" in _CFG        # absent (config.PARTS): no landing tool - git commits and merges as it is
PLANNED = _CFG["land"]["planned"] if LANDING else None
# THE BOARD'S WORDS ONLY WITH A BOARD (notes/PLAN-PROJECT-SETUP.md, item 3; girsa-architect's Q4): a refusal sends a
# role to its owner as a Board REQUEST; a project with no Board part has none, and its live session gave the words
# back as its advice. There, it asks the owner - whose session may be none (the reviewer's `!`).
BOARD = "board_dir" in _CFG
GUARD = _CFG["guard"]


def ask(owner, request="a REQUEST"):
    """How a refusal sends a role to `owner`: the Board's `request`, or with no Board, the owner itself."""
    return f"send {owner} {request}" if BOARD else f"ask {owner} (its session, or the reviewer where none plays it)"
# ONE SHELL WORD in the masked text, its quoted parts kept as quotes around spaces (notes/PLAN-KNOWN-GAPS.md, item 1):
# with `\S+` a quoted word ended at its first space, so `git -C "." push`, `X="a b" git push` and the like matched
# nothing and every rule let them through. It ends at an unquoted separator, as the shell's does (else `R=x; S=y; git`
# read as one prefix and lost the assignments), and holds a $(...) or `...` (`X=$(pwd) git push`), and an escaped
# character, which the mask leaves as a backslash and a space (`git \push`: notes/PLAN-KNOWN-GAPS-SEVEN.md, item 17)
WORD = r"""(?:"[^"]*"|'[^']*'|\$\([^()]*\)|`[^`]*`|\\.|[^\s"';&|()<>`])+"""
# COMMAND POSITION (M07 item 1, notes/PLAN-GUARD-KEYWORDS.md): after a separator, and after any run of the shell's
# keywords - `if true; then git push; fi`, `{ git push; }`, `! git push` had gone through every check built on it
BASE_BOUNDARY = r"(?:[;&|(`]|\$\(|\$\{(?=\s)|^)\s*"     # a separator before `^`: STARTS keeps the first that matches
KEYWORDS = ("if", "!", "then", "else", "elif", "do", "while", "until", "{", "coproc")
KEYWORD = r"(?:(?:" + "|".join(KEYWORDS) + r")\s+)"
# A CASE ARM (notes/PLAN-KNOWN-GAPS-SEVEN.md, item 5): after `in`, `;;`, `;&` or `;;&`, a pattern - its words, `|`
# between them - and its `)`. `case x in x) git push origin main;; esac` had gone through every check built on BOUNDARY;
# an arm may not run, so a cd in one is read as a cd after a keyword (KEYWORD_CD)
CASE_PATTERN = r"\(?\s*" + WORD + r"(?:\s*\|\s*" + WORD + r")*\s*\)"
CASE_ARM = r"(?:\bin|;;&?|;&)\s+" + CASE_PATTERN + r"\s*"
# A FUNCTION'S BODY (found at notes/PLAN-PROTECTED-REFS.md's build, in girsa-verifier's LOW 1 case `f(){ git tag -f
# "$@"; }`): after a definition's `()` or `function NAME`, before its `{` or `(`. `f(){ git push --force origin main;
# }; f` had gone through every check built on BOUNDARY; a body may not run, so a cd in one is read as after a keyword
FUNC = r"(?:\b(?:function|coproc)\s+[\w.:-]+\s*(?:\(\s*\)\s*)?|\(\s*\)\s*)(?=[{(])"     # coproc NAME { ... } too
# A REDIRECTION before a command's words, or among its assignments and wrappers (mishmeret-architect's #558 condition 5:
# `2>&1 env "MISHMERET_ROLE=<another>" ...` had been read from `2>&1`): stepped over at every start and in PREFIX
REDIR = r"\d*(?:<<<|<<-?|&>>?|>>?&?|<&?|<>|>\|)\s*" + WORD
LEADING = r"(?:" + KEYWORD + "|" + REDIR + r"\s+)"
# AN UNQUOTED EXPANSION THAT MAY BE EMPTY before the command (#558 condition 5): bash drops it and runs the next word -
# `$(true) git push origin main`; PREFIX's readers step over one, the word reader reads the statement both ways
EXPANSION = r"(?:\$(?:\w+|[*@!])|\$\{[^}\s]*\}|\$\([^()]*\)|`[^`]*`)+"
BOUNDARY = r"(?:" + BASE_BOUNDARY + "|" + CASE_ARM + "|" + FUNC + ")(?:" + LEADING + "|" + EXPANSION + r"\s+)*"
# THE WORD READER'S STARTS, from BOUNDARY's own parts (#558 condition 2: one definition of where a command starts - a
# case arm's and a function body's first word had been read by PREFIX's readers alone). Every place one ends, looked
# for at every place it may begin; a function's `()` before a group's `(` so `f() {` is not read as a group
STARTS = re.compile(r"(?=((?:" + CASE_ARM + "|" + FUNC + "|" + BASE_BOUNDARY + ")" + LEADING + "*))", re.M)
REDIR_AT = re.compile(r"(?<![^\s;&|(])" + REDIR)
# the names the guard reads in command position: `mask` gives each back however it is quoted or escaped (`\name`,
# `"name"`, `g"it"`, a path holding it), as the shell runs it - and every wrapper PREFIX reads (notes/PLAN-WRAPPER-HOLE.md
# item 2: `"nohup" git push` had hidden the git), and SCRIPT's heads, `source` and `.` (notes/PLAN-SCRIPT-AND-CD.md;
# mishmeret-architect's #1294 condition 3: `"builtin" cd`, `"source" push.sh`, `\source push.sh` had been let through).
# A test holds it to WRAP_NAMES and SCRIPT's heads
SHELLS = ("bash", "sh", "zsh", "dash", "ksh")
NAMES = ("git", "tmux", "wezterm", "claude", "pi", "pkill", "killall", "taskkill", "cp", "cd",
         *SHELLS, "eval", "trap", "env", "time", "command", "builtin", "exec", "nice", "sudo", "xargs",    # land.py and board.py: _calls reads them
         "doas", "nohup", "setsid", "stdbuf", "caffeinate", "ionice", "taskpolicy", "arch", "unbuffer", "chronic",
         "uv", "watch", "timeout", "gtimeout", "chrt", "flock", "script", "source", ".")
# MISHMERET'S OWN RUNNERS (mishmeret-verifier's #907; mishmeret-architect's #913 conditions 1-2;
# notes/PLAN-CHECK-WRAPPER-HOLE.md): a shipped script that runs `-- COMMAND` is a wrapper - the words after its `--`
# are a command every rule reads, through PREFIX (RUNNER, below). One list: a test fails on a shipped usage line taking
# `-- COMMAND` whose script it lacks. Its names are given back by the mask, so a quoted script is read too
RUNNERS = ("check.py", "slots.py")
RUN_NAMES = frozenset(NAMES + RUNNERS)      # read at run time: a later NAMES (the file tools' kinds) is another name's
# the programs that the rules on files know by name: given back by the mask too, quoted or escaped
# (notes/PLAN-PROGRAM-NAMES.md)
FILE_NAMES = re.compile(r"ln|cp|install|rsync|mv|rm|unlink|rmdir|tee|curl|wget|g?sed|perl|ruby|g?awk|truncate|find|dd"
                        r"|e?grep|fgrep|rg|tar|zip|ditto|python[\d.]*|node|cat|pushd|popd")
# for the patterns that read the original text
SHELL = r"""(?:\\|["'])?(?:\S*/)?(?:""" + "|".join(SHELLS) + r""")["']?"""
# what may stand before git and still run it (girsa-verifier's probe of 78b8088): assignments, and the WRAPPERS - each
# a program that runs the rest of its line as a command, with its options (an option's argument too), bare or by a path
# (/usr/bin/nohup). `timeout 60 git push` is git's push: timeout, nohup, stdbuf and the rest had let it through every
# rule (mishmeret-operator's message #67, mishmeret-architect's probe; notes/PLAN-GUARD-WRAPPERS.md). timeout, gtimeout
# and chrt take a duration after their options (`60`, `1m`, `$T`, `inf`), flock and script a file. One list, for git,
# tmux, pkill and wezterm alike. AN OPTION'S ARGUMENT, A DURATION OR A FILE (_ARG) IS NEVER AN OPTION, AN ASSIGNMENT OR
# A WRAPPER (mishmeret-verifier's MEDIUM 1 on 7f50d2f): were it either, `stdbuf -oL stdbuf -oL ...` parsed two ways per
# repeat and a command no rule refuses took twice as long with each - 20 s at 22 repeats, past the hook's 15 s.
# `builtin` runs a builtin in the shell itself, as `command` does (`builtin cd`, `builtin .`; PLAN-SCRIPT-AND-CD.md)
WRAP_NAMES = ("env", "time", "command", "builtin", "exec", "nice", "sudo", "doas", "xargs", "nohup", "setsid", "stdbuf",
              "caffeinate", "ionice", "taskpolicy", "arch", "unbuffer", "chronic", "watch")
_ANY_WRAPPER = r"(?:\S*/)?(?:g?timeout|chrt|flock|script|" + "|".join(WRAP_NAMES) + r")(?![^\s;&|()<>])"
# A RUNNER: an interpreter or none (the script run directly) - a python by any name or path, a variable, or a quoted
# word (the mask's `"   "` for `"$PY"`) - with its options as Python takes them (a flag cluster, -W or -X and its
# argument at its end: the review's LOW 2 on 97cd24c), then the runner's script by any path, after Python's own `--`
# or not, or `-m <package.>NAME`, -m attached or ending a flag cluster (`-mNAME`, `-Im NAME`: mishmeret-verifier's
# LOW 1 on c67da5c, #972), its own words, and its `--`. Its words end at the first `--`, so it parses one way.
# ONE SCAN OF A PATH: a head led by a path (a python, or the script run directly) reads its path in WRAP's own
# `(?:\S*/)?`, a bare head (a variable, a quoted word, -m) none - as a separate alternative, its two path scans at
# every command start had made every PREFIX reader a third slower on the first project's record
# (notes/PLAN-CHECK-WRAPPER-HOLE.md, The build)
_RUN_NAME = r"(?:" + "|".join(map(re.escape, RUNNERS)) + r")(?![^\s;&|()<>])"
_RUN_M = (r"-[bBdEiIOPqRsSuvx]*m\s*(?:\w+\.)*(?:" + "|".join(re.escape(n[:-3]) for n in RUNNERS)
          + r")(?![^\s;&|()<>])")
_RUN_SCRIPT = r"(?:(?:--\s+)?(?:\S*/)?" + _RUN_NAME + "|" + _RUN_M + ")"
_PY_OPT = r"""-(?:[bBdEiIOPqRsSuvx]+(?![^\s;&|()<>])|[bBdEiIOPqRsSuvx]*[WX](?:[^\s;&|()<>]+|\s+""" + WORD + "))"
_PY_OPTS = r"(?:\s+" + _PY_OPT + r")*\s+"
_RUN_PATHED = r"(?:python[\d.]*" + _PY_OPTS + _RUN_SCRIPT + "|" + _RUN_NAME + ")"
_RUN_BARE = r"""(?:(?:\$\{?\w+\}?|"[^"]*"|'[^']*')""" + _PY_OPTS + _RUN_SCRIPT + "|" + _RUN_M + ")"
_RUN_HEAD = r"(?:(?:\S*/)?" + _RUN_PATHED + "|" + _RUN_BARE + ")"
_RUN_REST = r"(?:\s+(?!--(?![^\s;&|()<>]))" + WORD + r")*\s+--(?![^\s;&|()<>])"
RUNNER = _RUN_HEAD + _RUN_REST
# AN ASSIGNMENT AS BASH READS ONE (notes/PLAN-ENV-GAP.md): `X=1`, `X+=1`; `X[0]=1`, `X=(1 2)` and `X=$((1+2))` are one
# plain word by the time a pattern reads them (`_opaque`). Each but the first had stopped PREFIX, and a git after one
# ran past every rule. What `env` and `sudo` take besides, `_env_given` gives back
SET_NAME = r"[A-Za-z_]\w*\+?="
SET = SET_NAME + r"(?:" + WORD + r")?"
# AN UNQUOTED EXPANSION THAT MAY BE EMPTY, after a wrapper or an assignment as at a start (EXPANSION in BOUNDARY):
# `nohup $(true) git push`, `X=1 $V git push`. Only straight before an assignment or a name the guard reads, on its
# line, so `X=1 $PY -m pytest` keeps its program; never an option's argument too, so it parses one way
_NAMED = r"(?:" + "|".join(n for n in NAMES if n != ".") + r")(?![^\s;&|()<>])"
_EMPTY = (EXPANSION + r"(?=[ \t]+(?:" + EXPANSION + r"[ \t]+)*(?:" + SET_NAME + r"|(?:\S*/)?" + _NAMED + "))")
_ARG = r"(?!-|" + SET_NAME + "|" + _EMPTY + "|" + _ANY_WRAPPER + "|" + _RUN_HEAD + r")" + WORD
_OPTS = r"(?:\s+-" + WORD + r"(?:\s+" + _ARG + r")?)*"
# timeout's duration, flock's and script's file: an expansion too (`timeout $T`). ONE PARSE: after a last option with no
# argument it is not followed by an expansion that may be empty - `timeout -k 5 $T git` reads `5` as the option's
_OWN = r"(?!-|" + SET_NAME + "|" + _ANY_WRAPPER + "|" + _RUN_HEAD + r")" + WORD
_OWN = (r"(?:(?:" + _OPTS + r"\s+-" + WORD + r"\s+" + _OWN + r")?\s+" + _OWN
        + "|" + _OPTS + r"\s+-" + WORD + r"\s+" + _OWN + r"(?!\s+" + _EMPTY + "))")
# `uv run PROGRAM` (notes/PLAN-UV-SUPPORT.md): uv's options by name, before `run` and after it, as `uv help run` of
# 0.13.13 lists them - those that take a value, those that take none. AN OPTION IN NEITHER, a later uv's, is read both
# ways, and its value is _ARG: as WORD it parsed two ways per repeat (mishmeret-verifier's #2820). `-m`: _uv_run
UV_ARG = frozenset("""--allow-insecure-host --cache-dir --color --config-file --config-setting
    --config-settings-package --default-index --directory --env-file --exclude-newer --exclude-newer-package --extra
    --extra-index-url --find-links --fork-strategy --group --index --index-strategy --index-url --keyring-provider
    --link-mode --no-binary-package --no-build-isolation-package --no-build-package --no-editable-package --no-extra
    --no-group --no-sources-package --only-group --package --prerelease --prerelease-package --project --python
    --python-platform --refresh-package --reinstall-package --resolution --upgrade-group --upgrade-package --with
    --with-editable --with-requirements -C -P -f -i -p -w""".split())
UV_FLAG = frozenset("""-- --active --all-extras --all-groups --all-packages --compile-bytecode --exact --frozen
    --gui-script --help --isolated --locked --managed-python --no-binary --no-build --no-build-isolation --no-cache
    --no-config --no-default-groups --no-dev --no-editable --no-env-file --no-index --no-managed-python --no-progress
    --no-project --no-python-downloads --no-require-build-hashes --no-sources --no-sync --offline --only-dev --quiet
    --refresh --reinstall --require-build-hashes --script --system-certs --upgrade --verbose
    -U -h -n -q -s -v""".split())
_UV_V, _UV_F, _UV_M = (r"(?:" + "|".join(sorted(names)) + r")(?![^\s;&|()<>])"
                       for names in (UV_ARG, UV_FLAG, ("-m", "--module")))
_UV_OPTS = (r"(?:\s+(?:" + _UV_V + r"\s+" + WORD + "|" + _UV_F + r"|--[\w-]+=(?:" + WORD + r")?"
            + r"|(?!--[\w-]+=|" + _UV_V + "|" + _UV_F + "|" + _UV_M + ")-" + WORD + r"(?:\s+" + _ARG + r")?))*")
_UV = r"uv" + _UV_OPTS + r"\s+run(?![^\s;&|()<>])" + _UV_OPTS + r"(?=\s+(?:" + REDIR + r"\s+)*(?![-;&|()<>])\S)"
# a wrapper's path never starts as an assignment: `X=/bin/env` parses one way. env's lone `-` is its -i
WRAP = (r"(?:(?!" + SET_NAME + r")(?:\S*/)?(?:" + _UV + r"|(?:g?timeout|chrt|flock|script)" + _OWN
        # script's log named as an assignment is, `script f+= git push`, where no option's argument is read before it
        + r"|script(?:\s+-\w+)*\s+" + SET
        + r"|env" + _OPTS + r"(?:\s+-(?=\s)" + _OPTS + r")*"
        + r"|(?:" + "|".join(n for n in WRAP_NAMES if n != "env") + r")" + _OPTS
        + "|" + _RUN_PATHED + _RUN_REST + ")|" + _RUN_BARE + _RUN_REST + ")")
PREFIX = r"(?:(?:" + SET + "|" + _EMPTY + "|" + WRAP + "|" + REDIR + r")\s+)*"
# WHO READS THROUGH PREFIX, over the mask (mishmeret-architect's condition 3, notes/PLAN-WRAPPER-HOLE.md): each pattern
# below compiles it, and reads a quoted or escaped wrapper's word as the mask gives it back (_give_back). A test holds
# this list to the file's own patterns. Read by the word reader instead (_statements): env's -S, -C and sudo's -D
# (_wrapped, through shell_c), a role variable set (_sets), and board.py's and land.py's calls (_calls).
PREFIX_READERS = ("GIT", "DASHED", "CP", "HANDOVER_PROG", "INTERPRETER", "READS_UNDER", "CLAUDE_MCP", "RUNS",
                  "TMUX_KILL", "PKILL", "WEZ_KILL", "CLAUDE", "SCRIPT", "SCRIPT_AT", "SOURCE", "STDIN_SHELL", "PIPED_TO_SHELL",
                  "PREFIX_AT")
# THE PATTERNS ON A COMMAND'S START THAT DO NOT READ PREFIX, each with its reason (notes/PLAN-SCRIPT-BEHIND-WRAPPER.md
# item 2; #938 condition 2): the test that holds PREFIX_READERS fails on a pattern built on a boundary in neither
PREFIX_NOT_READ = {
    "STARTS": "where a statement starts, for the word reader (_statements), which reads every word after it",
    "CD": "MOVE_PREFIX, bash's own rule (notes/PLAN-SCRIPT-AND-CD.md): a cd behind `time`, assignments, "
          "redirections, `command` or `builtin` moves the shell and is read; behind the rest of PREFIX (`env cd`, "
          "`nohup cd`) it runs in a child and moves nothing",
    "KEYWORD_CD": "as CD, after a keyword"}
# git's own options before the verb: those with a spaced argument, then any other word starting with `-`. THE VERB IS
# ONE WORD, read as the shell reads it (notes/PLAN-KNOWN-GAPS-SEVEN.md, item 17): as `[a-z][\w-]*` a quoted or escaped
# one (`git "push"`, `git \push`) matched nothing and every rule let it through; it is on git's line, not the next
GIT = re.compile(BOUNDARY + PREFIX + r"(?:\S*/)?git"
                 r"((?:\s+-[Cc]\s+" + WORD + r"|\s+--(?:git-dir|work-tree|namespace|config-env|attr-source)\s+" + WORD
                 + r"|\s+-" + WORD + r")*)[ \t]+(?!-)(" + WORD + r")([^;&|\n]*)", re.M, needs="git")
SHELL_C = re.compile(r"(?<![\w-])" + SHELL + r"\s+(?:-\w+\s+)*-c\s+(\"(?:[^\"\\]|\\.)*\"|'[^']*')"
                     r"|(?<![\w-])" + SHELL + r"(?:\s+-\w+)*\s*<<<\s*(\"(?:[^\"\\]|\\.)*\"|'[^']*')"
                     # eval's words and trap's string are a command too (girsa-verifier's LOW 1 on 110415f: `eval "git
                     # push --force origin main"` and `trap 'git reset --hard' EXIT` passed every rule)
                     r"|(?<![\w-])eval\s+((?:[^;&|\n\"']|\"(?:[^\"\\]|\\.)*\"|'[^']*')+)"
                     r"|(?<![\w-])trap\s+(?:--\s+)?(\"(?:[^\"\\]|\\.)*\"|'[^']*'|[^\s;&|]+)", re.S)
# a heredoc that a shell reads as its script (girsa-verifier, 2026-10-11): `bash <<'EOF'`, `sh -s <<EOF`, `. /dev/stdin
# <<EOF`, or `cat <<EOF | bash` - its body is commands, not words. Behind PREFIX, as every wrapper is read
# (notes/PLAN-SCRIPT-AND-CD.md; mishmeret-architect's #1294 condition 2: `nohup bash <<'EOF'`, `cat <<'EOF' | nohup
# bash` had been let through, and `builtin` in WRAP_NAMES alone would have split the two lists)
# A SHELL THAT READS ITS INPUT AS COMMANDS (notes/PLAN-SHELL-FORMS.md): its options, a redirection of its output among
# them, then nothing, `-`, or the script's own words after -s or /dev/stdin; `bash x.sh` reads its input as x.sh does
_PLAIN = r"[^\s;&|<>()]+"
_OUT = r"\d*(?:&>>?|>>?&?|>\|)\s*" + _PLAIN
_FED = (SHELL + r"(?:\s+(?:[-+]\w*[oO]\s+\w+|[-+]\w+|--(?:rcfile|init-file)\s+" + _PLAIN + r"|--[a-z][\w-]*|" + _OUT
        + r"))*(?:\s+(?:--?(?=\s|$)|-\w*s\w*(?=\s)|/dev/(?:stdin|fd/0)(?!\S))(?:\s+(?:" + _OUT + "|" + _PLAIN + "))*)?")
STDIN_SHELL = re.compile(r"^\s*" + PREFIX + r"(?:" + _FED + r"|(?:source|\.)\s+/dev/(?:stdin|fd/0))\s*$")
PIPED_TO_SHELL = re.compile(r"\|&?\s*" + PREFIX + _FED + r"\s*(?:$|[;&|)])")


def shell_arg(m):
    """The command text of a SHELL_C match: `bash -c '...'`'s argument, `bash <<< '...'`'s string, eval's words as the
    shell joins them, or trap's command; or a wrapper's (_Sub)."""
    if isinstance(m, _Sub):
        return m.text
    if m.group(3) is not None:
        return " ".join(_split(m.group(3)))
    text = m.group(1) or m.group(2) or m.group(4)
    if len(text) > 1 and text[0] == text[-1] == '"':    # bash's double quotes drop the \ before " \ $ ` (A12's build)
        return re.sub(r'\\([\\"$`])', r"\1", text[1:-1])
    return _unquote(text)


def shell_c(command, masked):
    """The SHELL_C matches standing in command text: not in a heredoc body, a quote or a comment the mask blanked (a
    probe's own heredoc quoting `bash -c '...'` is words - 2026-10-13, the check-status guard refused the operator's
    probe of it)."""
    lead = lambda m: m.start() + (command[m.start()] in "\\\"'")       # the name's first letter: a quote before it
    return ([m for m in SHELL_C.finditer(command) if masked[lead(m)] == command[lead(m)]]   # is given back blank
            + [_Sub(m.start(), s) for m in SHELL_HEAD.finditer(command) if masked[lead(m)] == command[lead(m)]
               for s in [_shell_string(m, command, masked)] if s is not None]
            + list(_wrapped(command, masked)) + list(_shell_given(command, masked)))


# A SHELL'S WORDS, READ AS ENV'S ARE (mishmeret-architect's #558 condition 12): SHELL_C reads `-c` after separate `-x`
# options and one quoted string, so `bash -lc '...'`, `bash -o pipefail -c '...'`, `bash -c -- '...'`, `bash -c $'...'`
# and a string of joined quotes (`'a'\''b'`, in trap's and `<<<`'s too) had not been read
QUOTED = re.compile(r"\$'(?:[^'\\]|\\.)*'|\"(?:[^\"\\]|\\.)*\"|'[^']*'|\\.", re.S)
SHELL_HEAD = re.compile(r"(?<![\w-])(?:" + SHELL + r"(?=\s+[-+]|\s*<<<)|trap(?=\s))")


def _shell_string(m, command, masked):
    """The command string a SHELL_HEAD match runs, as one word the shell gives (R7), or None."""
    rest = QUOTED.sub(lambda q: q.group(0).replace("\n", " "), command[m.end():])     # the mask keeps a quote's newline
    e = next((x.start() for x in re.finditer(r"[;&|\n]", masked[m.end():])
              if x.group(0) != "\n" or rest[x.start()] == "\n"), len(rest)) + m.end()
    return _shell_text(m.group(0), _shell_words(command[m.end():e], masked[m.end():e]))


COMMENT = re.compile(QUOTED.pattern + r"|(?<![^\s;&|()])#[^\n]*", re.S)


def _shell_given(command, masked):
    """What each statement gives a shell, eval or trap it runs, by the word reader (notes/PLAN-SHELL-FORMS.md), which
    takes what the patterns above do not: a quoted option or name (`bash '-c' '...'`, `\\eval '...'`), a continuation
    before the string, a substitution's end after it (`X="$(bash -lc '...')"`), and a comment holding a quote."""
    bare = COMMENT.sub(lambda m: " " * len(m.group(0)) if m.group(0)[0] == "#" and not masked[m.start():m.end()].strip()
                       else m.group(0), command)
    for start, at, end, _, tx, jn in _segments(bare, masked):
        i = at - start                          # tx and jn begin at the statement's start
        i += len(jn[i:]) - len(jn[i:].lstrip())
        i += re.match(PREFIX, jn[i:]).end()
        while i > at - start and jn[i - 1] == " " and tx[i - 1] in "\"'\\":
            i -= 1
        said = _shell_words(tx[i:], jn[i:])
        name = os.path.basename(said[0]) if said else ""
        if name == "eval":
            text = " ".join(said[2 if said[1:2] == ["--"] else 1:])
        elif name == "trap" or name in SHELLS:
            here = masked.find("<<<", start + i, end)       # the word reader drops a redirection
            fed = _shell_words(bare[here + 3:end], masked[here + 3:end])[:1] if here >= 0 else []
            text = _shell_text(name, said[1:] + ["<<<" + x for x in fed])
        else:
            continue
        if text:
            yield _Sub(start, text)


def _shell_text(name, words):
    """The command string among `words`, a shell's or trap's own, or None: the word after bash's options when one holds
    `c` (`-o`, `+o`, `-O`, `+O` and --rcfile take an argument; `--` ends them), `<<<`'s word where the shell reads its
    input, or trap's first."""
    if name == "trap":
        words = words[1:] if words[:1] == ["--"] else words
        return words[0] if words else None
    j, c, s = 0, False, False
    while j < len(words):
        a = words[j]
        if a in ("--", "-"):
            j += 1
            break
        if a.startswith("--"):
            j += 2 if a in ("--rcfile", "--init-file") else 1
        elif len(a) > 1 and a[0] in "-+" and not a.startswith("<<<"):
            c, s = c or (a[0] == "-" and "c" in a[1:]), s or (a[0] == "-" and "s" in a[1:])
            j += 2 if re.search(r"[oO]", a[1:]) else 1
        elif not c and re.fullmatch(EXPANSION, a):      # it may be empty: `bash $X -c '...'`
            j += 1
        else:
            break
    if not c and (s or words[j:j + 1] in (["/dev/stdin"], ["/dev/fd/0"])):      # the words after are the script's own
        j = next((k for k in range(j, len(words)) if words[k].startswith("<<<")), len(words))
    if j < len(words) and words[j].startswith("<<<"):
        return words[j][3:] or (words[j + 1] if j + 1 < len(words) else None)
    if c and j < len(words) and re.fullmatch(EXPANSION, words[j]):      # `bash -c $X '...'`: either word may be it
        return "\n".join(words[j:j + 2])
    return words[j] if c and j < len(words) else None


# A cd after a keyword may stand in a branch that does not run (girsa-verifier's MEDIUM 1 on 2324302: `if false; then
# cd <worktree>; fi; git reset --hard` from the main tree had lost its refusal): it is not where the next command runs
# (CD, on today's boundary), only where git may (KEYWORD_CD, read by _git_trees beside it). The other readers
# (_dir_before) take the first place, where the shell was: a keyword's cd before a script, a shell string, land.py or
# a write target is judged there (mishmeret-architect's #1294 B; README's Limits). The path (found while
# building M07 item 1, each let through from a worktree into the main tree): it ends at a separator (`cd <main>; ls;
# git reset --hard` had been judged at `<main>;`), it may be quoted (in the masked text a quoted path had read as a
# lone quote), it comes after cd's options (`cd -P <main>`, `cd -- <main>`), and `pushd` goes there too; one word of
# quoted and plain parts (`cd "$R"/book`: item 1 of notes/PLAN-KNOWN-GAPS.md). With no path, and `popd` (item 4 of
# notes/PLAN-KNOWN-GAPS-SEVEN.md: a bare cd and a popd had not been read, `cd -` had been a folder named "-")
CD_TO = r"""(cd|pushd|popd)(?![\w.-])(?:\s+(?:-[LPe@]+|--))*(?:\s+((?:"[^"]*"|'[^']*'|[^\s;&|)`"'<>])+))?"""
# A CD BEHIND A PREFIX, READ BY BASH'S OWN RULE (notes/PLAN-SCRIPT-AND-CD.md; mishmeret-architect's #1294 condition 4,
# measured in /bin/bash 3.2.57 - notes/script-and-cd/moves.py, and a test runs each form there): `time` (with -p) first
# and bare, then assignments and redirections, then `command` (with -p) or `builtin`, redirections among them - a cd
# behind these moves the shell, a plain cd to every reader. Behind anything else (`env`, `nohup`, `\time`, `X=1 time`,
# `command time`, `command X=1`) it runs in a child and moves nothing: no cd. `[ \t]`, not `\s`: a newline ends the
# statement, and a cd on the next line is a plain one (`\time` + newline + `cd <main>`; found by the probe)
MOVE_PREFIX = (r"(?:time(?:[ \t]+-p)?[ \t]+)?(?:(?:" + SET + "|" + REDIR + r")[ \t]+)*"
               r"(?:(?:command(?:[ \t]+-p)?|builtin)[ \t]+(?:" + REDIR + r"[ \t]+)*)*")
CD = re.compile(BASE_BOUNDARY + MOVE_PREFIX + CD_TO, re.M)
KEYWORD_CD = re.compile(r"(?:" + BASE_BOUNDARY + KEYWORD + "+|(?:" + CASE_ARM + "|" + FUNC + ")" + KEYWORD + "*)"
                        + MOVE_PREFIX + CD_TO, re.M)
# THE SCRIPT A COMMAND RUNS, read one level in by refusal(), the two check rules and the tmux rule - behind an
# assignment, a wrapper, a redirection or a runner's `--` as bare (PREFIX; notes/PLAN-SCRIPT-BEHIND-WRAPPER.md, #938 B:
# `nohup bash push.sh` had gone unread). One pattern (notes/PLAN-SCRIPT-AND-CD.md; mishmeret-architect's condition 1):
# the prefix (1), a shell and its flags (2, 3) or `source`/`.` (4), the script's word (5) - WORD, the guard's one shell
# word, so a quoted path is read (`bash "push.sh"`). Its word is never an assignment: PREFIX would otherwise give back
# the last one, `MISHMERET_AS=agents.sh`. Matched at BOUNDARY and at each statement's start too (scripts_run)
SCRIPT_RUN = ("(" + PREFIX + r")(?:(?:(bash|sh|zsh)((?:\s+-\w+)*)|(source|\.))\s+)?(?!" + SET_NAME + r")("
              + WORD + ")")
SCRIPT = re.compile(BOUNDARY + SCRIPT_RUN, re.M)
SCRIPT_AT = re.compile(SCRIPT_RUN)


def scripts_run(command, masked):
    """(the match, the script's path as the shell gives it, its start) for each `.sh` the command runs. SCRIPT's
    matches do not overlap, and the mask keeps a quote's newline, so a WORD begun inside a blanked multi-line quote
    could swallow the statements after it (mishmeret-verifier's MEDIUM 1 on #103's plan): SCRIPT_AT is matched at each
    statement's start too, each word read once. A shell's `-n` (any flag cluster holding n) reads, runs nothing."""
    if ".sh" not in _UNQUOTED.sub("", command):
        return
    found = [*_found(SCRIPT, command, masked), *(SCRIPT_AT.match(_flat_at(command, masked, s), s)
                                                 for s, _ in _statements(command, masked))]
    seen = set()
    for m in sorted((m for m in found if m), key=lambda m: m.start(5)):
        if m.span(5) in seen or re.search(r"-\w*n", m.group(3) or ""):
            continue
        seen.add(m.span(5))
        a, b = m.span(5)
        word = _word(command[a:b])
        if word.endswith(".sh"):
            yield m, _expand(word, command[:a]), a
ASSIGN = re.compile(r"(?<![\w$])([A-Za-z_]\w*)=(\"[^\"]*\"|'[^']*'|[^\s;&|]+)")
HEREDOC = re.compile(r"<<-?\s*(['\"]?)([A-Za-z_]\w*)\1")
# what a role other than the operator may not run against the main tree, and the forms of them that change nothing
# tools/land.py (the landing script, Board #85 A step 2) runs git add, commit and merge as Python subprocesses, which
# this hook never sees, and takes the role as its second word (`land.py commit ROLE ...`, `land.py land ROLE ...`).
# The reviewer, 2026-10-26, Board #86 A (girsa-verifier's MEDIUM 1 on the script's plan): refused - a land.py commit or
# land naming a role other than the session's own; a command that sets MISHMERET_ROLE or CLAUDE_CODE_AGENT, the
# variables land.py reads for the session's role (config.session_role); and land.py commit in the main tree for any
# session but the operator's.
LAND_AS_ROLE = ("commit", "land")
# every config field read from the environment over the project's file (config.load: MISHMERET_<FIELD>) - land.py's
# Board, root and Python among them (mishmeret-architect's condition 1) - and MISHMERET_CONFIG, the file itself, which
# config.path() reads first (mishmeret-verifier's #517 MEDIUM 2: a copy with its own Board, or "verdict": false)
LAND_FIELDS = re.compile(r"(MISHMERET_(?:CONFIG|" + "|".join(n.upper() for n, t in config.FIELDS.items()
                                                            if t in (str, int)) + r"))\+?=")


def _land_moved(sets, here):
    """The first of `sets` - (name, its value, the text before it) - that moves land.py off the project's own config,
    run in `here`, or None. MISHMERET_CONFIG naming the config of the tree land.py runs in is what config.path() finds
    there without it (the operator's 4 such commands on the record, `$PWD/.claude/mishmeret.json` in a pin's worktree:
    $PWD is `here`)."""
    own = {os.path.realpath(os.path.join(here, p)) for p in (os.path.join(".mishmeret", "config.json"),
                                                             os.path.join(".claude", "mishmeret.json"))}
    said = lambda value, before: _expand(re.sub(r"\$\{?PWD\}?(?!\w)", lambda _: here, value), before)
    return next((name for name, value, before in sets if not (
        name == "MISHMERET_CONFIG" and os.path.realpath(os.path.join(here, said(value, before))) in own)), None)
# config.ROLE_VARS, both names; and land.py's token to the ref hook (the test audit's item 5, condition 2)
ROLE_SET = r"(CLAUDE_CODE_AGENT|MISHMERET_ROLE|MISHMERET_LANDING)\+?="     # V172 LOW 1: +=
SETS_AGENT = re.compile(r"(?<![\w$])" + ROLE_SET)
SETS_WORD = re.compile(ROLE_SET)
DECLARES = ("env", "export", "declare", "typeset", "local", "readonly")


ASSIGNS = re.compile(SET_NAME)


@functools.lru_cache(maxsize=16)
def _segments(command, masked):
    """THE WORD READER (notes/PLAN-WRAPPER-HOLE.md, mishmeret-architect's condition 2): each statement of the command
    text - not a heredoc body's line, a comment or a quote's inside, which the mask blanks - as (its start, where its
    first word starts, its end, its words as the shell gives them): a continuation is a space, its lead's group or
    keyword is not a word, `$'...'` is decoded. Its first word starts BEFORE A QUOTE OR A BACKSLASH THE GIVE-BACK BLANKED
    (mishmeret-verifier's #517 HIGH 1: `"env" "MISHMERET_ROLE=x"` read from after its opening quote left the closing
    one open, and every later word kept its quotes). Kept for the command's other readers (#517 MEDIUM 3: five read
    each statement). The words are not expanded: a reader expands what it reads (`_expand`, with the text before).
    A COMMAND SUBSTITUTION'S BODY IS A STATEMENT OF ITS OWN, and in the statement around it the substitution is one
    word, `$___`, its quotes left whole (mishmeret-verifier's #530 HIGH 1: shlex read `echo "$(env "X=1" python3
    board.py send ...)"` from the first `"` to the next as one word, and the call inside was not found; its #539 HIGH 1:
    cutting the statement at the `$(` left `env "X=1" python3 x.py "` with a quote unpaired, and every word kept its
    quotes). Each statement as (its start, where its first word starts, its end, its words, its text and its mask as
    read - the substitutions in it as `$___`, its redirections as spaces). A statement starts where STARTS says (#558
    condition 2); one whose first word is an unquoted expansion is read again from its next word (condition 5)."""
    text, joined = command.replace("\\\n", "  "), masked.replace("\\\n", "  ")
    subs = _substitutions(text, joined)
    out = set()
    for a, b in [(0, len(joined))] + [(body, close) for _, body, close, _ in subs]:
        tx, jn = list(text[a:b]), list(joined[a:b])
        for o, _, _, c in subs:
            if a <= o and c <= b:
                tx[o - a:c - a] = jn[o - a:c - a] = "$" + "_" * (c - o - 1)
        asis = "".join(tx), "".join(jn)
        for tx, jn in {_opaque(*asis, braces=False), asis}:      # `${X:-"Y=1"}` is a word; both readings (`_levels`)
            tx, jn = list(tx), list(jn)
            for r in REDIR_AT.finditer("".join(jn)):      # in the mask: a quoted `>` is no redirection
                tx[r.start():r.end()] = jn[r.start():r.end()] = " " * (r.end() - r.start())
            tx, jn = "".join(tx), "".join(jn)
            # a body's own quoted names given back (#564's grid: `"$(\env -S '...')"`), and a word's round one
            jn = _env_given(tx, _give_back(tx, jn))
            for at in {m.end(1) for m in STARTS.finditer(jn)}:
                e = next((m.start() for m in re.finditer(r"[;&|\n]", jn[at:])), len(jn) - at) + at
                while 0 < at < e and jn[at - 1] == " " and tx[at - 1] in "\"'\\":
                    at -= 1
                words = tuple(_shell_words(tx[at:e], jn[at:e]))
                if not words:
                    continue
                out.add((a + at, a + at, a + e, words, tx[at:e], jn[at:e]))
                if text[a + at] in "$`" and joined[a + at] == text[a + at] and len(words) > 1:    # empty: absent
                    nxt = re.match(r"\S+\s+", jn[at:e]).end() + at
                    out.add((a + nxt, a + nxt, a + e, tuple(_shell_words(tx[nxt:e], jn[nxt:e])), tx[nxt:e], jn[nxt:e]))
    return tuple(sorted(out))


CASE_WORD = re.compile(r"(?<![\w-])(case|esac)(?![\w-])")


def _arith(text, i):
    """Whether the `$((` at text[i] is arithmetic: the `(` it opens second closes on `))` (#558 condition 3: else it is
    `$(` holding a subshell, `$((git push) )`)."""
    depth = 0
    for j in range(i + 2, len(text)):
        depth += {"(": 1, ")": -1}.get(text[j], 0)
        if not depth:
            return text.startswith(")", j + 1)
    return True


# bash 5.3's `${ git push; }` and `${| git push; }`, a substitution run in the shell itself
FUNSUB = re.compile(r"(?<!\$)\$\{[\s|]")
FUNSUB_END = re.compile(r"[;&\n]\s*\}")


def _substitutions(text, joined, groups=False):
    """Each command substitution the mask shows, as (where it opens, its body's start, its body's end, where it ends):
    a `$(` to its own `)`, counting the `(` inside and a `case` arm's `)` (#558 conditions 3, 7); or an unescaped
    backtick to the next. Each seen in the mask is the shell's: a quote's inside is blank there. `$((` closing on
    `))` is arithmetic, not a body. A process substitution, `<(...)` or `>(...)`, is one too: `git log <(git push)`.
    An escaped backtick's body is `_levels`' to find. `${ ...; }` is one, to its own `}`; and, with `groups`, each
    `( )`."""
    out, opened, ticks, i = [], [], [], 0
    while i < len(joined):
        c = joined[i]
        if c in "$<>" and joined.startswith("(", i + 1) and not (c == "$" and joined.startswith("((", i + 1)
                                                                 and _arith(joined, i)):
            opened.append([i, 0, 0, None])      # where it opens, its count of `(` inside, of `case`, of `{` (a `${ `'s)
            i += 2
            continue
        if FUNSUB.match(joined, i):
            opened.append([i, 0, 0, 0])
            i += 2
            continue
        if opened and opened[-1][3] is not None and c in "{}":
            opened[-1][3] += 1 if c == "{" else -1
            if opened[-1][3] < 0:
                o = opened.pop()[0]
                out.append((o, o + 2, i, i + 1))
            i += 1
            continue
        if groups and c == "(":
            opened.append([i, 0, 0, None])
            i += 1
            continue
        if opened and c == "(":
            opened[-1][1] += 1
        elif opened and c == ")":
            if opened[-1][1]:
                opened[-1][1] -= 1
            elif not opened[-1][2]:             # else a case arm's `)`
                o = opened.pop()[0]
                out.append((o, o + 2, i, i + 1))
        elif opened and CASE_WORD.match(joined, i) and (i == 0 or not re.match(r"[\w-]", joined[i - 1])):
            word = CASE_WORD.match(joined, i)
            opened[-1][2] = max(0, opened[-1][2] + (1 if word.group(1) == "case" else -1))
            i = word.end()
            continue
        elif c in "`\\":
            n = len(text[i:]) - len(text[i:].lstrip("\\"))         # a backslash run: an escaped backtick is text
            if text.startswith("`", i + n) and not n:
                if ticks:
                    o = ticks.pop()
                    out.append((o, o + 1, i, i + 1))
                else:
                    ticks.append(i)
            i += n + 1 if text.startswith("`", i + n) else max(n, 1)
            continue
        i += 1
    return out


# A WORD THAT HOLDS BLANKS OR SEPARATORS AND RUNS NOTHING ITSELF: `${Y:-a b}`; arithmetic, an array's value, a
# subscript. What bash does not read as one hides the command after it: `$${` is bash's own id and a brace
_DOLLAR = r"(?<!\$)(?:\$\$)*\$"
BRACES = re.compile(_DOLLAR + r"\{")
ARITH = re.compile(_DOLLAR + r"(?:\(\(|\[)")      # before OPAQUE: an array may hold one, `X=($((1+1)) 2)`
OPAQUE = re.compile(r"(?<![\w$./-])[A-Za-z_]\w*(?:\+?=\(|\[)")
# what may stand before an assignment, a keyword or another one: `echo a[; git push; echo b]=c` holds no subscript, nor
# does a redirection's `>&a[`
ASSIGNED_AT = re.compile(r"(?:^|(?<![<>])[;&|(\n])\s*(?:(?:then|do|else|elif|if|while|until|time|!|\{)\s+)*"
                         r"(?:[A-Za-z_][^\s=]*=\S*\s+)*$")


def _opaque(tx, jn, braces=True):
    """The text and its mask with each such word written as one plain word of its length, in both: `X=$((1+2)) git
    push`, `X=(a b) git push`, `X[1 + 1]=2 git push` had each ended PREFIX inside the word. What a substitution in one
    runs is read on its own (`_levels`). A `${` ends at the first `}` that no `${` inside it takes, as bash reads it."""
    t, j = list(tx), list(jn)
    for pattern in (BRACES, ARITH, OPAQUE)[not braces:]:
        src, i = "".join(j), 0
        while m := pattern.search(src, i):
            a = m.end() - (2 if src.startswith("((", m.end() - 2) else 1)
            kind, i, depth, e = src[a], m.end(), 0, None
            close = {"(": ")", "{": "}", "[": "]"}[kind]
            for k in range(a, len(src)):
                depth += (src[k] == kind and (kind != "{" or src[k - 1] == "$")) - (src[k] == close)
                if not depth:
                    e = k + 1
                    break
            if e is None:
                continue
            inside = src[a + 1:e - 1]
            if src[a - 1] == "=" and re.search(r"[;&|<>()]", inside):    # no array: bash drops the line, runs the next
                continue
            if kind == "[" and src[m.start()] != "$" and (
                    not re.match(r"\+?=", src[e:e + 2])
                    or re.search(r"[;&|<>()\n]", inside) and not (_paired(inside)      # else a case arm's `)`
                                                                 and ASSIGNED_AT.search("".join(j[:m.start()])))):
                continue
            i = e
            if kind != "{" or re.search(r"[\s;&|()<>\"'`\\]", inside):
                t[a:e] = j[a:e] = "_" * (e - a)
    return "".join(t), "".join(j)


def _paired(s):
    """Whether each `)` in `s` closes a `(` of its own."""
    return min(itertools.accumulate((c == "(") - (c == ")") for c in s), default=0) >= 0


GLUED = re.compile(_NAMED)      # straight after a substitution: `true` in backticks, then git, is git
TICKED = re.compile(r"\\`((?:[^`\\]|\\(?!`))*)\\`")      # an escaped backtick's pair, inside a backtick's body


@functools.lru_cache(maxsize=64)
def _levels(command, masked):
    """EACH SUBSTITUTION IS A STATEMENT OF ITS OWN, FOR EVERY PATTERN (notes/PLAN-ENV-GAP.md): (the mask, from, to) for
    the command and for each `$(...)`, backtick and `<(...)` in it, a substitution inside that stretch written as one
    word (`$___`), the opaque words as one, env's words given back. A pattern had scanned the one mask from match to
    match, so `git log "$(git push origin main)"` matched the log with the push in its words, and never read the
    push; and a word holding a nested substitution ended PREFIX inside itself.
    EACH STRETCH TWICE, its opaque words folded and then as written: bash can run what such a word holds, by
    `"${X[@]}"` or `bash -c "${Y:-true; git push}"` (#1987 HIGH 6), so a fold adds a reading and takes none away."""
    text, joined = command.replace("\\\n", "  "), masked.replace("\\\n", "  ")
    subs = _substitutions(text, joined)
    if r"\\\`" not in text:             # a third level of backticks: TICKED would pair the wrong two
        subs += [(m.start(), m.start() + 2, m.end() - 2, m.end()) for m in TICKED.finditer(joined)]
    at_depth, open_ = {}, []
    for o, b, c, e in sorted(subs, key=lambda x: (x[0], -x[3])):
        while open_ and open_[-1] <= o:
            open_.pop()
        at_depth.setdefault(len(open_), []).append((o, b, c, e))
        open_.append(e)
    out = []
    for d in range(len(at_depth) + 1):
        tx, jn = list(text), list(joined)
        for o, _, _, e in at_depth.get(d, ()):
            tx[o:e] = jn[o:e] = "$" + "_" * (e - o - 1)
            if e - o > 2 and (o == 0 or joined[o - 1] in " \t\n;&|()`") and GLUED.match(joined, e):
                tx[e - 1] = jn[e - 1] = " "         # it may print nothing: the name after it is the command's
        spans = at_depth[d - 1] if d else [(0, 0, len(joined), len(joined))]
        flats = {}
        for fold in (_opaque, lambda t, j: (t, j)):
            flat = list(jn)
            for _, b, c, _ in spans:
                t, j = fold("".join(tx[b:c]), "".join(jn[b:c]))
                flat[b:c] = _env_given(t, _give_back(t, j))
            flats["".join(flat)] = 1
        out += [(flat, o, c) for flat in flats for o, _, c, _ in spans]
    return tuple(out)


@functools.lru_cache(maxsize=512)       # the rules ask one line the same patterns, and `_twice` asks each again (#2148)
def _found(pattern, command, masked):
    """`pattern`'s matches in the command and in each substitution of its own (`_levels`), in order."""
    return tuple(sorted((m for flat, a, b in _levels(command, masked)
                         if not pattern.needs or any(flat.find(w, a, b) >= 0 for w in pattern.needs)
                         for m in pattern.finditer(flat, a, b)),
                        key=lambda m: m.start()))


NAME_REST = re.compile(r"[^\s;&|()<>]*")


def _after_name(command, m):
    """Where the words after `m`'s program (its group 3) start: past what is left of a name in quotes (`"rm" x`)."""
    return NAME_REST.match(command, m.start(3)).end()


@functools.lru_cache(maxsize=512)       # every command of a line looks for the cds before it (#2148)
def _in(pattern, text):
    """`pattern`'s matches in `text`."""
    return tuple(pattern.finditer(text))


def _flat_at(command, masked, at):
    """The mask as the innermost stretch of `_levels` that holds position `at` gives it."""
    return min((x for x in _levels(command, masked) if x[1] <= at <= x[2]), key=lambda x: x[2] - x[1])[0]


def _statements(command, masked):
    """Each statement as (its start, its words): `_segments`'."""
    return [(start, words) for start, _, _, words, _, _ in _segments(command, masked)]


UNSET = re.compile(r"(?:\$(?:\w+|[*@!])|\$\{[^}]*\})+")      # a word that is expansions alone


def _env_words(words, j):
    """env's options and assignments from words[j]: (the folders its -C/--chdir go to, its -S/--split-string's text or
    None, the index of its command). An option with an argument takes it attached, in a cluster's tail (`-iS...`) or
    as the next word (#501 LOW 1). `--` ends the options, not the assignments (#558 condition 1)."""
    chdir, split = [], None
    while j < len(words):
        a = words[j]
        if a == "--":
            return chdir, split, _past_assignments(words, j + 1)
        if a.startswith("--"):
            name, eq, value = a.partition("=")
            if name in ("--chdir", "--split-string", "--unset", "--argv0") and not eq:
                j += 1
                value = words[j] if j < len(words) else ""
            chdir += [value] if name == "--chdir" else []
            split = value if name == "--split-string" else split
        elif a.startswith("-") and len(a) > 1:
            for k, c in enumerate(a[1:], 1):
                if c in "uCPSa":                # each takes an argument
                    value = a[k + 1:]
                    if not value:
                        j += 1
                        value = words[j] if j < len(words) else ""
                    chdir += [value] if c == "C" else []
                    split = value if c == "S" else split
                    break
        elif a != "-":      # env takes any `x=y` (notes/PLAN-ENV-GAP.md), after an expansion that may be empty too:
            nxt = next((w for w in words[j:] if not UNSET.fullmatch(w)), "")        # `env $Z X=1 ...`
            if nxt.startswith("-") or "=" not in nxt:       # its command: `env $PY -m x`
                break
        j += 1
    return chdir, split, j


def _past_assignments(words, j):
    return next((k for k in range(j, len(words)) if "=" not in words[k]), len(words))


def _sudo_words(words, j):
    """sudo's options from words[j]: (the folders its -D/--chdir go to, the index of its command) (#504 LOW 1). Its
    `VAR=value` after the options, `--` or not, are assignments (sudo(8); #558 conditions 1, 6)."""
    chdir = []
    while j < len(words) and words[j].startswith("-"):
        a = words[j]
        if a == "--":
            return chdir, _past_assignments(words, j + 1)
        if a.startswith("--"):
            name, eq, value = a.partition("=")
            if name in ("--chdir", "--chroot", "--close-from", "--group", "--host", "--prompt", "--role", "--type",
                        "--command-timeout", "--other-user", "--user") and not eq:
                j += 1
                value = words[j] if j < len(words) else ""
            chdir += [value] if name == "--chdir" else []
        else:
            for k, c in enumerate(a[1:], 1):
                if c in "CDghprRtTUu":          # each takes an argument
                    value = a[k + 1:]
                    if not value:
                        j += 1
                        value = words[j] if j < len(words) else ""
                    chdir += [value] if c == "D" else []
                    break
        j += 1
    return chdir, _past_assignments(words, j)


def _uv_run(words):
    """What uv runs, of the words after `uv`: (the folders its --directory names, each reading of its command - none
    with no `run`). An option in neither of uv's lists is read with the next word as its value and without it."""
    dirs, runs, seen, todo = [], [], set(), [(0, False)]
    while todo:
        at = i, ran = todo.pop()
        if at in seen or i >= len(words):
            continue
        seen.add(at)
        w = words[i]
        if ran and (w in ("-m", "--module") or not w.startswith("-")):
            runs.append((["python"] if w.startswith("-") else []) + words[i:])
        elif w == "run":
            todo.append((i + 1, True))
        elif w.startswith("-"):
            name, eq, value = w.partition("=")
            takes = name in UV_ARG and not eq
            if name == "--directory":
                dirs.append(value if eq else "".join(words[i + 1:i + 2]))
            if not (takes or eq or w in UV_FLAG) and not "".join(words[i + 1:i + 2]).startswith("-"):
                todo.append((i + 2, ran))
            todo.append((i + 1 + takes, ran))
    return dirs, runs


class _Sub:
    """A command a wrapper's words hold, judged as `bash -c`'s argument is (shell_c): env's split string, or the
    command after env's -C, sudo's -D or uv's --directory with a cd to that folder before it (#501 MEDIUM 3, LOW 1;
    #504 LOW 1)."""
    def __init__(self, at, text):
        self.at, self.text = at, text

    def start(self):
        return self.at

    def end(self):
        return self.at


def _wrapped(command, masked):
    """The _Sub of each statement whose wrappers - env's, sudo's, uv's - say more than PREFIX reads. The variables it
    sets reach it as refusal()'s `inherited` (#517 MEDIUM 1)."""
    for start, _, chdir, split, rest in _leads(command, masked):
        if split is not None:
            sub = "env " + split + "".join(" " + shlex.quote(x) for x in rest)
        elif chdir and rest:
            sub = shlex.join(rest)
        else:
            continue
        cds = "".join(f"cd {shlex.quote(_expand(d, command[:start]))} && " for d in chdir)
        yield _Sub(start, cds + sub)


def _leads(command, masked):
    """Each statement as (its start, the assignments it and its env's make, the folders env's and sudo's -C/-D go to,
    env -S's text or None, the words they run or None). Each env or sudo is found in PREFIX's own match of the
    statement's lead, so a wrapper before it with its options (`nice -n 5 env -C`, `nohup "env" "X=1"`) is stepped over
    as every rule steps over it; its words from there by the word reader. uv's --directory, or its UV_WORKING_DIR, is a
    folder too; a second reading of uv's options is a lead of its own."""
    for start, at, _, words, tx, jn in _segments(command, masked):
        at -= start                             # tx and jn begin at the statement's start
        k = at + len(jn[at:]) - len(jn[at:].lstrip())
        # and a uv that PREFIX leaves as the program: `uv run -m NAME`
        lead = re.match(PREFIX + r"(?:(?:\S*/)?uv(?![^\s;&|()<>]))?", jn[k:]).group(0)
        chdir, split, rest, more = [], None, None, []
        sets = [w for w in itertools.takewhile(ASSIGNS.match, words)]
        for w in re.finditer(r"(?<!\S)(?:\S*/)?(env|sudo|uv)(?![^\s;&|()<>])", lead):
            i = k + w.start()
            while i > at and jn[i - 1] == " " and tx[i - 1] in "\"'\\":
                i -= 1
            said = _expanded(command, start, _shell_words(tx[i:], jn[i:]))
            if w.group(1) == "uv":
                c, runs = _uv_run(said[1:])
                if runs:
                    # one folder, the last named (uv 0.13.13, run)
                    chdir += (c or [x.partition("=")[2] for x in sets if x.startswith("UV_WORKING_DIR=")]
                              or ["."] * (w.end() == len(lead)))[-1:]     # PREFIX left it: a quoted `run`
                    rest, *more = runs
                continue
            if w.group(1) == "env":
                c, s, j = _env_words(said, 1)
                split = s if s is not None else split
            else:
                c, j = _sudo_words(said, 1)
            sets += [x for x in said[1:j] if ASSIGNS.match(x)]
            chdir, rest = chdir + c, said[j:]
        yield start, sets, chdir, split, rest
        for run in more:
            yield start, [], chdir, None, run


def _sets(command, masked, word=None):
    """The role variable a statement sets in its leading words as the shell reads them - an assignment, or env's,
    export's and their kin's - or None. QUOTED OR ESCAPED TOO (mishmeret-verifier's #442 LOW 1: `env "X=1"`, `export
    X\\=1` are spaces or a backslash in the mask, where SETS_AGENT looks); a quoted `NAME=` an echo or a grep holds is
    no assignment (26 such commands on the records, none setting one), nor is a line the mask blanked whole - a heredoc
    body's (rule 45 on the round: a Python line `env=dict(env0, CLAUDE_CODE_AGENT="...")` in one). Read by the word
    reader (#453 LOW 1): after a group or a keyword, across a continuation, past env's option arguments, and every word
    of export's and its kin's. `word` (SETS_WORD by default) is the name's pattern."""
    return next((name for name, _, _ in _set_words(command, masked, word or SETS_WORD)), None)


@functools.lru_cache(maxsize=16)
def _assigned(command):
    """The command's assignments, read once: (where each ends, [(name, value)]) (#517 MEDIUM 3)."""
    found = [(m.end(), (m.group(1), m.group(2))) for m in ASSIGN.finditer(command)]
    return [e for e, _ in found], [nv for _, nv in found]


def _expanded(command, at, words):
    """`words` of the statement at `at`, each with a `$` expanded as the shell would (the command's assignments
    before it, `${X:-...}`) and split at spaces (#558 condition 6: `V="X=1"; env $V`); else as they are. An
    assignment keeps its value as written: its reader expands it where it runs (`_land_moved`'s $PWD)."""
    ends, pairs = _assigned(command)
    before = pairs[:bisect.bisect_right(ends, at)]
    return [y for x in words for y in (_expand(x, None, before).split() if "$" in x and not ASSIGNS.match(x)
                                       else [x])]


def _set_words(command, masked, word):
    """Each (name, value, the statement's start) a statement sets whose name `word` matches, read as `_sets` reads.
    A word with a `$` is expanded first, as `_calls` expands (#558 condition 6: `V="X=1"; env $V`, `env ${X:-"X=1"}`)."""
    said = lambda xs, start: _expanded(command, start, xs)
    for start, words in _statements(command, masked):
        i = 0
        while i < len(words):
            w = words[i]
            if w in ("command", "builtin") and i + 1 < len(words) and words[i + 1] in DECLARES[1:]:
                i += 1
                continue
            if os.path.basename(w) == "env" or w in DECLARES[1:]:      # sudo's: `_leads` (its PREFIX lead)
                rest = said(words[i + 1:], start)
                j = len(rest) if w in DECLARES[1:] else _env_words(rest, 0)[2]      # export's: every word
                for x in rest[:j]:
                    if word.match(x):
                        yield word.match(x).group(1), x[word.match(x).end():], start
                break
            if not ASSIGNS.match(w):
                break
            if word.match(w):
                yield word.match(w).group(1), w[word.match(w).end():], start
            i += 1
    for start, sets, _, _, _ in _leads(command, masked):      # env's after another wrapper: `nohup env X=1`
        for x in said(sets, start):
            if word.match(x):
                yield word.match(x).group(1), x[word.match(x).end():], start


def _sets_agent(command, masked):
    return _sets(command, masked)


def _calls(command, masked, name):
    """Each statement word that is `name` (board.py, land.py) as the shell runs it - quoted, split by quotes, a variable
    the command sets, or with one in it (#453 MEDIUM 1, NOTE 1; V179 NOTE 1) - with its verb, the next word: (the
    statement's start, the verb, the words after it, expanded)."""
    # the command's assignments read once, each statement's those ending before it (#517 MEDIUM 3: every word of every
    # statement was expanded, each reading every assignment before it - 7,594 times in one script)
    ends, pairs = _assigned(command)
    for at, words in _statements(command, masked):
        before = pairs[:bisect.bisect_right(ends, at)]
        for i, w in enumerate(words[:-1]):
            # only a word that can end in `name` is expanded: it does, or its last part holds a variable (`$B.py`,
            # `${N}.py`: mishmeret-verifier's #530 LOW 2)
            if (w.endswith(name) or "$" in w.rsplit("/", 1)[-1]) and os.path.basename(
                    _expand(w, None, before)) == name:
                yield at, words[i + 1], [_expand(x, None, before) for x in words[i + 2:]]
                break
# THE SCRIPT IS THE ONLY WAY IN (the reviewer, 2026-10-26: "add the extra guard"; the landing plan's section 6): in this
# repository - its main clone or a linked worktree, not a copy and not a corpus root - `git commit` is refused for every
# role, and `git merge` in the main tree (a landing) too, but `git merge --abort`: land.py commit and land.py land do
# both, with the lane check, the gate and the hold. A session with no role keeps its commits in a worktree (it cannot
# name a role to land.py).
THROUGH_LAND = {"commit": "`land.py commit ROLE notes|code -F MESSAGE NAME...`",
                "merge": f"`land.py land ROLE notes|code` ({PLANNED}'s code: `--plan PLAN`), from your worktree"
                } if LANDING else {}
# ...and the other git commands that make a commit on main, which CHANGES_MAIN already refuses every other role there:
# refused to the operator too in this repository's main tree (girsa-verifier's LOW on 23be3451; the reviewer, Board #87
# A), but each one's --abort.
OPERATOR_THROUGH_LAND = {"revert", "cherry-pick", "am", "rebase", "commit-tree", "update-ref"} if LANDING else set()
# GIT'S COMMANDS, EACH PLACED (notes/PLAN-GIT-CLASSIFICATION.md; the first project's Board #302 A): every name of git's
# own list in one of four sets, so the next git's command fails a test until it is placed. Only CHANGES_MAIN decides a
# refusal (where `reset --hard` is refused); the two last sets are labels. CHANGES_MAIN: what writes the checked-out
# branch, the index or the files of the tree it runs in - the guard's first 18; #302's eight (history, replay,
# symbolic-ref, read-tree, update-index, checkout-index, sparse-checkout, filter-branch), which had passed in the main
# tree; and 27 more the classification found (each in the plan).
CHANGES_MAIN = frozenset("""
commit update-ref cherry-pick revert rebase am reset stash checkout switch restore clean rm mv add apply pull merge
history replay symbolic-ref read-tree update-index checkout-index sparse-checkout filter-branch
stage bisect merge-file merge-index merge-one-file merge-octopus merge-ours merge-recursive merge-recursive-ours
merge-recursive-theirs merge-resolve merge-subtree mergetool checkout--worker rerere submodule submodule--helper subtree
fast-import p4 cvsimport archimport quiltimport cvsexportcommit cvsserver receive-pack refs
""".split())
# a rule of their own: push (the operator's), config and remote (item 6b of notes/PLAN-KNOWN-GAPS-SEVEN.md); and,
# refused for every role, a push by a verb other than `git push`, and a verb running git commands this guard cannot read
OWN_RULES = frozenset({"push", "config", "remote", "send-pack", "http-push", "for-each-repo"})
REFUSED_VERBS = {"send-pack": "pushes without `git push`, whose forms the push rule reads - the operator pushes with "
                              "`git push origin <branch>`",
                 "http-push": "pushes without `git push`, whose forms the push rule reads - the operator pushes with "
                              "`git push origin <branch>`",
                 "for-each-repo": "runs a git command in each repository a config key lists, a command this guard "
                                  "cannot read - run it in each repository by name"}
# no checked-out branch, index or tree - but the shared repository's refs, tags, objects and config are in this one
# (girsa-architect's caution on #302; the reviewer's Board #304 for a later piece)
WRITES_ELSEWHERE = frozenset("""
archive backfill branch bugreport bundle clone commit-graph commit-tree credential credential-cache
credential-cache--daemon credential-netrc credential-osxkeychain credential-store daemon diagnose difftool
difftool--helper fetch fetch-pack format-patch fsmonitor--daemon gc hash-object hook http-backend http-fetch imap-send
index-pack init init-db instaweb interpret-trailers mailsplit maintenance merge-tree mktag mktree multi-pack-index notes
pack-objects pack-refs prune prune-packed reflog remote-ext remote-fd remote-ftp remote-ftps remote-http remote-https
repack replace send-email shell tag unpack-file unpack-objects update-server-info upload-archive upload-archive--writer
upload-pack web--browse worktree write-tree
""".split())
READS = frozenset("""
annotate blame cat-file check-attr check-ignore check-mailmap check-ref-format cherry column count-objects describe diff
diff-files diff-index diff-pairs diff-tree fast-export fmt-merge-msg for-each-ref format-rev fsck fsck-objects
get-tar-commit-id grep help jump last-modified log ls-files ls-remote ls-tree mailinfo merge-base name-rev
pack-redundant patch-id pickaxe range-diff repo request-pull rev-list rev-parse sh-i18n--envsubst shortlog show
show-branch show-index show-ref status stripspace url-parse var verify-commit verify-pack verify-tag version whatchanged
""".split())
# a form of a CHANGES_MAIN verb that changes nothing there (`_leaves_it`)
LEAVES_IT = {"merge": ("--ff-only",), "stash": ("list", "show"), "apply": ("--check", "--stat", "--numstat"),
             "history": ("--dry-run",), "replay": ("--ref-action=print",), "merge-file": ("-p", "--stdout"),
             "read-tree": ("-n", "--dry-run"),
             "sparse-checkout": ("list", "check-rules"), "bisect": ("log", "visualize", "view", "help"),
             "submodule": ("status", "summary"), "refs": ("list", "verify")}
FIRST_WORD = ("stash", "sparse-checkout", "bisect", "submodule", "refs")      # LEAVES_IT's form there is the subcommand
# THE OPERATOR'S PUSH NEVER FORCES OR DELETES, in any form (the builder's review, M07 item 4: `+main`, `-uf`, `:main`
# and `--delete` had gone through; girsa-verifier on its plan: a quoted `"-f"` and a prefix `--del` too). Git takes a
# unique prefix of a long option as the option (gitcli(7)), so a prefix of one of these is refused, and `--a`,
# `--d`, `--p` with it - git takes those as ambiguous or as a force. `--force` itself is a prefix of the two below.
PUSH_LONG = ("--all", "--branches", "--mirror", "--delete", "--prune", "--force-with-lease", "--force-if-includes")


def _long(word, options):
    """True when `word` is a long option of `options`, or a prefix of one, as git takes a unique prefix (gitcli(7))."""
    opt = word.split("=", 1)[0]
    return len(opt) > 2 and opt[:2] == "--" and any(o.startswith(opt) for o in options)


def push_forces(word):
    """True when `word`, as the shell gives it to git push, forces or deletes: a `+` or `:` refspec, a long option of
    PUSH_LONG or a prefix of one, or a short cluster holding f or d (copy_refusal's reading; after an `o`, the rest is
    `-o`'s argument)."""
    return (word.startswith(("+", ":")) or _long(word, PUSH_LONG)
            or (word[:1] == "-" and word[1:2] != "-" and bool({"f", "d"} & set(word[1:].split("o", 1)[0]))))


# GIT'S OWN COMMANDS (notes/PLAN-KNOWN-GAPS-SEVEN.md, item 6a; girsa-architect's B): `git --list-cmds=main` on git
# 2.56.1, the four sets above. A verb not among them is refused for every role, in every tree - an alias (`git -c
# alias.p='push --force' p`) or an add-on on PATH runs what this guard cannot read. A test fails when the running git
# lists a name not here, and when a name is in two sets.
GIT_VERBS = CHANGES_MAIN | OWN_RULES | WRITES_ELSEWHERE | READS
# GIT'S DASHED PROGRAMS (the cloud audit's M2-3, the reviewer's #130 A; notes/PLAN-PUSH-HOOK.md): git runs each of its
# commands as a program of its own, `$(git --exec-path)/git-<verb>`, and every git rule read `git <verb>` alone - a
# dashed push, reset or commit passed them all. A word in command position whose last part is `git-<verb>`, a verb of
# git's own (an add-on such as git-lfs is not), quoted or not, is read as `git <verb>`: rewritten in place with its
# length kept, spaces before it, so every span the rules read holds. A line's start is tried before BOUNDARY's `$(`:
# there `$(git --exec-path)/git-push` had been read from inside its substitution, as `git`
DASHED = re.compile(r"(?:^\s*|" + BASE_BOUNDARY + "|" + CASE_ARM + "|" + FUNC + ")(?:" + LEADING + "|" + EXPANSION
                    + r"\s+)*" + PREFIX + "(" + WORD + r")(?=\s|$|[;&|)])", re.M)


# a word as the shell joins it, for its name alone: quotes, backslashes and a `$'...'`'s `$` taken off (the verifier's
# MEDIUM 1 on 666a61d: `"$(git --exec-path)/g"it-push` and `g\it-push` had passed the fast path and the name)
_UNQUOTED = re.compile(r"\$(?=[\"'])|[\"'\\]")


def dashed(command):
    """`command` with each of git's dashed programs in command position written `git <verb>` (DASHED)."""
    if "git-" not in _UNQUOTED.sub("", command):
        return command
    out, end, masked = [], 0, mask(command)
    for m in _found(DASHED, command, masked):
        if m.start(1) < end:                    # inside a word rewritten already, with it
            continue
        raw = command[m.start(1):m.end(1)]
        name = _UNQUOTED.sub("", raw).rsplit("/", 1)[-1]
        if name.startswith("git-") and name[4:] in GIT_VERBS:
            out += [command[end:m.start(1)]]
            end = m.end(1)
            # what a substitution in the word runs is kept, as an assignment's value where the word stands:
            # `"$(git push; git --exec-path)/git-log"`
            held = [x for x in _substitutions(command, masked) if m.start(1) <= x[0] and x[3] <= end]
            out += [f"_=$({dashed(command[b:c])}) " for o, b, c, e in held
                    if not any(x[1] <= o and e <= x[2] for x in held)]
            out += [f"git {name[4:]}".rjust(len(raw))]
    return "".join(out) + command[end:] if out else command


def _own_index(value):
    """True when a GIT_INDEX_FILE value names a tree's own index (`.git/index`, a worktree's under `.git/worktrees/`,
    `$GIT_DIR/index`) - no temporary one (girsa-verifier's LOW 1 on notes/PLAN-GIT-CLASSIFICATION.md) - or may: a
    command substitution is unknown, so taken as the tree's own, but a `$(mktemp ...)` (its LOW 1 on 6575743:
    `$(git rev-parse --git-dir)/index` is .git/index; the record's 5 substitutions are all mktemp's)."""
    if "$(" in value or "`" in value:
        return not re.fullmatch(r"(?:\$\(\s*mktemp\b[^()`]*\)|`\s*mktemp\b[^`]*`)(?:/[^$`]*)?", value.strip())
    return "GIT_DIR" in value or (os.path.basename(value.rstrip("/")) == "index" and ".git" in value.split("/"))


def _temp_index(command, masked, m):
    """True when the GIT match `m` runs on a temporary index: GIT_INDEX_FILE set on git's own line, or exported
    earlier in the command and not unset since (`export GIT_INDEX_FILE=<scratch>; git read-tree $P; ...; unset
    GIT_INDEX_FILE` - the record's form), and naming no tree's own index."""
    setting = r"(?<![\w$])GIT_INDEX_FILE=(" + WORD + ")"
    on_line = list(re.finditer(setting, masked[m.start():m.start(1)]))
    if on_line:
        at = m.start() + on_line[-1].start(1)
    else:
        earlier = list(re.finditer(setting, masked[:m.start()]))
        unset = [u.end() for u in re.finditer(r"(?<![\w-])unset\s+(?:-v\s+)?GIT_INDEX_FILE(?!\w)", masked[:m.start()])]
        if not earlier or earlier[-1].end() < max(unset, default=-1):
            return False
        at = earlier[-1].start(1)
    end = re.match(WORD, masked[at:])
    return not _own_index(_word(command[at:at + (end.end() if end else 0)]))


def _leaves_it(verb, rest, command, masked, m, trees):
    """True when this form of a CHANGES_MAIN verb changes no branch, index or file of the tree it runs in: help, the
    forms LEAVES_IT names, and the few below. `rest`: the words after the verb, as masked; `trees`: the ones it may
    use (`_git_trees`)."""
    rest = [w for w in rest if not re.match(r"\d*[<>]", w)]            # a redirection is no word of git's
    if rest[:1] and rest[0] in ("-h", "--help"):
        return True
    if verb in FIRST_WORD:
        return bool(rest[:1]) and rest[0] in LEAVES_IT[verb]
    # -u writes the work tree, whatever index it writes (girsa-verifier's MEDIUM 1 on notes/PLAN-GIT-CLASSIFICATION.md)
    if verb == "read-tree" and any(w[:1] == "-" and w[1:2] != "-" and "u" in w for w in rest):
        return False
    if verb in ("read-tree", "update-index") and _temp_index(command, masked, m):
        return True                         # a temporary index: the tree's own is untouched
    if verb == "read-tree" and any(w.startswith("--index-output=") for w in rest):
        return True
    if verb == "update-index" and rest and all(w in ("--refresh", "--really-refresh", "-q") for w in rest):
        return True                         # the stat cache only, as `git status` refreshes it
    if verb == "symbolic-ref":
        return not any(w in ("-d", "--delete") for w in rest) and len([w for w in rest if w[:1] != "-"]) <= 1
    if verb == "checkout-index":            # into a folder outside the tree; a relative prefix is a string before
        prefixes = [w[len("--prefix="):] for w in rest if w.startswith("--prefix=")]   # each path (its MEDIUM 1)
        inside = lambda p: any((os.path.normpath(p) + "/").startswith(os.path.normpath(t) + "/") for t in trees)
        return "--temp" in rest or bool(prefixes) and all(os.path.isabs(p) and not inside(p) for p in prefixes)
    return any(w in rest for w in LEAVES_IT.get(verb, ()))
# THE REPOSITORY'S CONFIG IS WRITTEN BY NO ROLE in a guarded tree (item 6b; girsa-architect's B): the main clone and
# every worktree share it, and a key there changes what every role's git does - an alias, `remote.<name>.mirror`, a
# push refspec, a URL - while the file tools are refused that same file. `git config` in any form but these reads, and
# `git remote`'s writes; the options whose value is the next word, so it is not read as a key
CONFIG_READS = ("--get", "--get-all", "--get-regexp", "--get-urlmatch", "--get-color", "--get-colorbool", "--list")
CONFIG_WRITES = ("--add", "--unset", "--unset-all", "--replace-all", "--rename-section", "--remove-section", "--edit")
CONFIG_VALUED = ("-f", "--file", "--blob", "--type", "--default", "--comment", "--value", "--url")
REMOTE_WRITES = ("add", "set-url", "rename", "remove", "rm", "set-branches")
# ...and on the operator's push, no config from its own line (item 6c): these keys choose where a push goes or what it
# sends (`-c remote.origin.mirror=true`, `-c push.default=matching`, a bare push's `branch.<name>.pushRemote`)
PUSH_CONFIG_KEYS = ("remote.", "url.", "alias.", "branch.", "push.")
# ...and in a guarded repository, for every role, no key that switches off or moves git's hooks, nor another config
# before git (GIT_CONFIG..., HOME=, XDG_CONFIG_HOME=: a global config elsewhere) - the reference-transaction hook
# guards the refs whatever writes them (notes/PLAN-REF-HOOK.md; girsa-architect's measure: `-c core.hooksPath=/dev/null`
# and GIT_CONFIG_COUNT passed it)
# ...and `hook.`: git's configured hooks, whose `hook.<event>.enabled=false` git documents as switching off every hook
# of the event (2.56.1 still ran the hooks folder's: mishmeret-architect's measure, push-word-2026-12-20.md)
HOOK_KEYS = ("core.hookspath", "include.", "includeif.", "hook.")
OTHER_CONFIG = re.compile(r"(?<![\w$])(GIT_CONFIG\w*|HOME|XDG_CONFIG_HOME)=")
# ...where it reaches git: on git's own prefix (OTHER_CONFIG there), an `export`, or an assignment that is a statement
# of its own (HOME is exported already) - not one that prefixes another command (rule 45: `HOME=<x> bash -c '...'; git
# show` by girsa-verifier had been refused)
_SETS = r"(?:\s+[A-Za-z_]\w*=(?:" + WORD + r")?)*"
OTHER_CONFIG_SET = (re.compile(r"(?<![\w$-])export(?:\s+-\w+)*(?:\s+" + WORD + r")*?\s+" + OTHER_CONFIG.pattern),
                    re.compile(r"(?:^|[;&|(\n])\s*(?:[A-Za-z_]\w*=(?:" + WORD + r")?\s+)*" + OTHER_CONFIG.pattern
                               + r"(?:" + WORD + r")?" + _SETS + r"\s*(?=[;&|)\n]|$)"))


def _config_writes(verb, words):
    """True when `git config` or `git remote` with these words (as the shell gives them) writes the config: a write
    option or subcommand, or a key with a value; `remote` add, set-url, rename, remove or set-branches."""
    words = [w for w in words if not re.match(r"\d*[<>]", w)]          # a redirection is no word of git's
    if verb == "remote":
        sub = [w for w in words if w not in ("-v", "--verbose")][:1]
        return bool(sub) and sub[0] in REMOTE_WRITES
    plain, i = [], 0
    while i < len(words):
        w = words[i]
        if w == "-e" or _long(w, CONFIG_WRITES):
            return True
        if w == "-l" or _long(w, CONFIG_READS):
            return False
        if w in CONFIG_VALUED:
            i += 2
            continue
        if not w.startswith("-"):
            plain.append(w)
        i += 1
    if plain[:1] and plain[0] in ("get", "list"):
        return False
    return (bool(plain[:1]) and plain[0] in ("set", "unset", "rename-section", "remove-section", "edit")) or len(plain) > 1


def _push_config(lead, opts, keys=PUSH_CONFIG_KEYS):
    """The config git's line sets that `keys` name (the operator's push: PUSH_CONFIG_KEYS): `-c KEY=...` or
    `--config-env KEY=...` among git's options (as the shell gives them), or a GIT_CONFIG... assignment in `lead`."""
    found = re.findall(r"(?<![\w$])GIT_CONFIG\w*=", lead)
    words = _split(opts)
    for i, w in enumerate(words):
        key = (words[i + 1] if i + 1 < len(words) else "") if w in ("-c", "--config-env") else \
            w[2:] if w.startswith("-c") else w[13:] if w.startswith("--config-env=") else ""
        if key.lower().startswith(keys):
            found.append(f"{w} {key}" if w in ("-c", "--config-env") else w)
    return found


def mask(text, runs=True):
    """`text` with what stands inside quotes and every heredoc body turned to spaces, its length kept - so a span
    found in the mask reads the same span of the original. One pass, the quotes and the heredocs together: a heredoc
    opened outside quotes masks its body from the next line to the line that is its tag alone. Until 2026-10-11 the
    tag was looked for in the text already masked, where a quoted tag (`<<'EOF'`, the form every role writes) had
    become spaces - so such a body was read as commands (found by the tmux check's first probe). A comment - `#` at a
    word's start, outside quotes - is masked to its line's end: an apostrophe in a script's comment ("the role's")
    had opened a quote that hid or showed the lines after it, by the count of apostrophes above them; a `#` after an
    escaped character (`a\\ #b`) is not a word's start. A heredoc that a shell reads as its script (STDIN_SHELL,
    PIPED_TO_SHELL) is NOT masked: its body is commands (girsa-verifier's MEDIUM on bba1587e). A "$(...)" or "`...`"
    inside "..." is commands too (item 2 of notes/PLAN-KNOWN-GAPS.md) - but with `runs=False`, for the rules that read
    a pipeline's status, its body is masked once it is closed: a pipe in a check's argument (`pytest -k "$(echo $t |
    sed x)"`) is not the check's pipe (the guard run on the transcripts, girsa-verifier's rule 45)."""
    out, quote, i, n, pending, escaped = list(text), None, 0, len(text), [], -1
    # each "$(...)" or "`...`" opened inside "..." or a heredoc's body: [its closer, its open parentheses, where it
    # opens, the quote it goes back to, its count of `case` open inside]
    subs = []
    # AN UNQUOTED HEREDOC'S BODY (#558 condition 4: `<<EOF` runs its `$(...)` and backticks - a push in one had been
    # blanked as words) is a state of its own, "H": a backslash escapes, a quote is itself, a substitution is commands
    bodies, h_start, h_stop, h_after = [], n, n, n

    def next_body(i):
        nonlocal quote, h_start, h_stop, h_after
        h_start = h_stop = h_after = n
        while bodies:
            j, stop, after, quoted = bodies.pop(0)
            if not quoted:
                quote, h_start, h_stop, h_after = "H", j, stop, after
                return j
            for k in range(j, stop):
                if text[k] != "\n":
                    out[k] = " "
            i = after
        return i
    while i < n:
        c = text[i]
        # THE BODY ENDS AT ITS TAG'S LINE, whatever opened inside it: bash reads the lines first, then expands them -
        # a `'` in a backtick of a body (`a `b'c` d`) had run past the tag and hidden the commands after it (rule 45)
        if i >= h_stop:
            quote, subs = None, [s for s in subs if s[2] < h_start]
            i = next_body(h_after)
            continue
        if quote:
            # AN ESCAPED CHARACTER IS NOT THE CLOSING QUOTE (girsa-verifier, 2026-11-10, HIGH): the quote closed at the
            # first quote character, escaped or not, so the string's real closing quote OPENED one, and the rest of the
            # command - or of a script - was masked: `echo "a \" b"; git push origin main` was let through. In "..."
            # and in $'...' a backslash and the character after it are words; in '...' a backslash is itself.
            if c == "\\" and quote != "'" and i + 1 < n:
                out[i] = " "
                if text[i + 1] != "\n":
                    out[i + 1] = " "
                i += 2
                continue
            # A COMMAND INSIDE "$(...)" OR "`...`" RUNS (notes/PLAN-KNOWN-GAPS.md, item 2): `echo "$(git push origin
            # main)"` had been masked as words. Its body is read as commands to its own `)` or backtick, and the "..."
            # goes on after it; `$((` closing on `))` is arithmetic, still words (#558 condition 3)
            if quote in '"H' and (c == "`" or (text.startswith("$(", i) and not (text.startswith("$((", i)
                                                                                and _arith(text, i)))):
                subs.append(["`" if c == "`" else ")", 0, i, quote, 0])
                quote = None
                i += 1 if c == "`" else 2
                continue
            if quote in '"H' and FUNSUB.match(text, i) and FUNSUB_END.search(text, i):      # `echo "${ git push; }"`
                subs.append(["}", 0, i, quote, 0])
                quote = None
                i += 2
                continue
            if quote != "H" and c == quote[-1]:
                quote = None
            elif c != "\n":
                out[i] = " "
        elif subs and (subs[-1][0] == c == "`" or (subs[-1][0] == ")" and c == ")" and not subs[-1][1]
                                                   and not subs[-1][4])):
            _, _, start, quote, _ = subs.pop()
            if not runs and not subs:           # the outermost one closed: its body words, for the pipe rules
                for k in range(start, i + 1):
                    if text[k] != "\n":
                        out[k] = " "
        elif subs and subs[-1][0] == "}" and c in "{}":
            subs[-1][1] += 1 if c == "{" else -1
            if subs[-1][1] < 0:
                quote = subs.pop()[3]
        elif subs and subs[-1][0] == ")" and c in "()":
            if c == "(":
                subs[-1][1] += 1
            elif subs[-1][1]:                   # else a case arm's `)` (#558 condition 7)
                subs[-1][1] -= 1
        elif subs and CASE_WORD.match(text, i) and (i == 0 or not re.match(r"[\w-]", text[i - 1])):
            word = CASE_WORD.match(text, i)
            subs[-1][4] = max(0, subs[-1][4] + (1 if word.group(1) == "case" else -1))
            i = word.end()
            continue
        elif c == "#" and (i == 0 or (text[i - 1] in " \t\n;&|()" and i - 1 != escaped)):
            while i < n and text[i] != "\n":
                out[i] = " "
                i += 1
            continue
        elif c in "'\"":
            # $'...' is a kind of its own: a backslash escapes in it, as it never does in '...'. THE `$` THAT OPENS IT
            # IS A LONE ONE (girsa-verifier's MEDIUM on 0cff45c): `$$` is the shell's own id and the quote after it a
            # plain '...' - read as $'...', `echo $$'a\'; git push origin main` lost its refusal; and an escaped `$`
            # opens nothing. So the dollars straight before the quote are counted, an escaped one not: an odd run
            # ends in a lone `$`.
            j = i
            while j and text[j - 1] == "$" and j - 1 != escaped:
                j -= 1
            quote = "$'" if c == "'" and (i - j) % 2 else c
        elif c == "\\" and i + 1 < n:
            if text[i + 1] != "`":      # an escaped backtick stays: one inside a backtick body opens one (#558, 7)
                out[i + 1] = " "
            if text[i + 1] == "\n":     # a line continuation is the space the shell makes of it (item 17's sibling:
                out[i] = " "            # `git \<newline> push` had hidden the verb from every rule)
            escaped = i + 1
            i += 1
        elif c == "<" and text.startswith("<<", i) and not text.startswith("<<<", i):
            m = HEREDOC.match(text, i)
            if m:
                nl = text.rfind("\n", 0, i) + 1
                while nl > 1 and out[nl - 1] == " ":        # a continuation: the statement began a line up
                    nl = text.rfind("\n", 0, nl - 1) + 1
                done = _levels(text[nl:i], "".join(out[nl:i]))[0][0]        # the line as every pattern reads it
                start = max(done.rfind(ch) for ch in ";&|(\n") + 1
                eol = text.find("\n", m.end())
                rest = text[m.end():n if eol < 0 else eol]
                if not (STDIN_SHELL.match(done[start:]) or STDIN_SHELL.match(text[nl + start:i])  # `"bash" <<EOF` too
                        or PIPED_TO_SHELL.search(rest) or "|" in rest and PIPED_TO_SHELL.search(
                            _levels(rest, mask(rest.replace("<<", "  ")))[0][0])):
                    pending.append((m.group(2), bool(m.group(1))))
                i = m.end()
                continue
        elif c == "\n" and pending:         # the bodies of the heredocs opened on this line, in order
            j = i + 1
            for tag, quoted in pending:
                end = re.compile(r"^\s*%s\s*$" % re.escape(tag), re.M).search(text, j)
                bodies.append((j, end.start() if end else n, end.end() if end else n, quoted))
                j = end.end() if end else n
            pending = []
            i = next_body(i + 1)
            continue
        i += 1
    return _give_back(text, "".join(out))


def _give_back(text, masked):
    """`masked` with each word standing in command text and written quoted or escaped given back as the shell reads
    it, where it is a NAME, an assignment or an option (notes/PLAN-WRAPPER-HOLE.md item 1: in `env "X=1" git push`,
    `nice "-n" 5`, `g"it" push`, `env $'X=1'` the mask's blank had stopped PREFIX, and no rule read the git). In place
    when taking its quotes out leaves the one word, so a span found in the mask reads the same span of the original
    (`git "--work-tree=<main>"`: _git_trees reads the value there); else its value from the word's start, padded. A
    role variable's name is given back as underscores: SETS_AGENT must not read an echo's text, and `_sets_agent`
    reads the words. A word holding a command (`"$(...)"`, a backtick) is left as the mask has it."""
    out = list(masked)
    for w in WORD_AT.finditer(masked):
        span = w.group(0)
        if not re.search(r"[\"'\\]", span) or "$(" in span or "`" in span or re.match(r"[A-Za-z_]\w*\+?=|-", span):
            continue            # (an assignment's name or an option's dash the mask shows: read as it is, `X="a b"`)
        said = _shell_words(text[w.start():w.end()], span)
        if len(said) != 1:
            continue
        v = said[0]
        name = os.path.basename(v)
        if not ((name in RUN_NAMES or FILE_NAMES.fullmatch(name)) and re.fullmatch(r"(?:[\w.~/-]|\$\w+|\$\{\w+\})+", v)
                or re.match(r"[A-Za-z_]\w*\+?=|-", v)):
            continue
        given = re.sub(r"[\"'\\]", " ", text[w.start():w.end()])
        if given.split() != [v]:
            given = re.sub(r"[\s;&|()<>\"'`\\]", "_", v).ljust(len(span))
        given = re.sub(r"[;&|()<>`\n]", "_", given)         # the shell's no separator here: it stood in quotes
        role_var = re.match(r"(\s*)" + ROLE_SET, given)
        if role_var:
            given = given[:role_var.start(2)] + "_" * len(role_var.group(2)) + given[role_var.end(2):]
        if len(given) == len(span):
            out[w.start():w.end()] = given
    return "".join(out)


_SET_WORD = re.compile(r"\s*[A-Za-z_]\w*\+?=(?:" + WORD + r")?\s*")


def _env_given(text, masked):
    """`masked` with each word env or sudo takes as an assignment, and PREFIX reads as none, given back as one
    (notes/PLAN-ENV-GAP.md): env takes any `x=y` (`env 'A%=1' git push`, `env A-B=1`, `V=X=1; env $V`), so the git after
    it ran past every rule. Which words are env's, `_env_words` says; the name and the value's quotes and separators
    become `_`. Its caller has written each substitution as one word (`_levels`)."""
    if not re.search(r"env|sudo", masked):
        return masked
    bare = REDIR_AT.sub(lambda r: " " * len(r.group(0)), masked)
    words, out, said, first, stop = list(WORD_AT.finditer(bare)), list(masked), [], 0, 0
    for i, w in enumerate(words):
        reads = {"env": _env_words, "sudo": _sudo_words}.get(os.path.basename(w.group(0)))
        if not reads:
            continue
        if i >= stop:                           # each statement's words read once, its later env's too
            stop = next((k for k in range(i + 1, len(words)) if re.search(
                r"[;&|()`\n]", bare[words[k - 1].end():words[k].start()])), len(words))
            said, first = [_env_value(text, x) for x in words[i:stop]], i
        for k in range(i + 1, min(stop, first + reads(said, i + 1 - first)[-1])):      # `env -u;` wants a word more
            x, v = words[k], said[k - first]
            span = x.group(0)
            if "=" not in v or v.startswith("-") or _SET_WORD.fullmatch(span):
                continue
            given = re.sub(r"[^\w=$./:-]", "_", span)
            name = given.partition("=")[0] if "=" in given else ""
            given = "_" + (re.sub(r"\W", "_", name)[1:] + given[len(name):] if name else "=" + given[2:])
            if len(given) == len(span) and _SET_WORD.fullmatch(given):
                out[x.start():x.end()] = given
    return "".join(out)


def _env_value(text, w):
    """The word `w` (a match in the mask) as env is handed it, a variable the command sets expanded where no `=`
    stands before it."""
    raw = text[w.start():w.end()]
    said = _shell_words(raw, w.group(0)) if re.search(r"[\\'\"]", raw) else [raw]
    v = said[0] if len(said) == 1 else w.group(0)
    if "$" not in v or "=" in v.partition("$")[0]:
        return v
    ends, pairs = _assigned(text)
    return _expand(v, None, pairs[:bisect.bisect_right(ends, w.start())])


# bash's ANSI-C quoting, `$'...'`: decoded, then quoted for shlex (mishmeret-verifier's #501 MEDIUM 2(b): shlex read
# `$'X=1'` as `$X=1`; #504 LOW 2: `$'X=\x27'`, decoded to `X='`, must not open a quote)
ANSI_C = re.compile(r"\$'((?:[^'\\]|\\.)*)'", re.S)


def _ansi(m):
    body = re.sub(r"\\[eE]", r"\\x1b", m.group(1))
    try:
        return shlex.quote(body.encode("latin-1", "backslashreplace").decode("unicode_escape"))
    except (UnicodeDecodeError, ValueError):
        return shlex.quote(m.group(1))


def _shell_words(s, masked):
    """`s`'s words as the shell gives them, `masked` its mask (the same length): a `$'...'` standing in command text
    (its `$` not blanked inside a quote or a comment) decoded, then `_split`."""
    spots = _ansi_spots(s)
    s = ANSI_C.sub(lambda m: _ansi(m) if m.start() in spots else m.group(0), s)
    return _split(s)


def _ansi_spots(s):
    """Where a `$'` opens in `s`'s command text, read from `s`'s own quotes - `s` starts in command text (a statement,
    a region, a shell's words). Not from the mask: its give-back writes a word's value over the word, so a `$'\\''`
    inside a `bash -c '...'` string and a given-back `$'--role'` looked alike there (the grid's run, #564)."""
    spots, quote, i = set(), None, 0
    while i < len(s):
        c = s[i]
        if quote in (None, '"', "$'") and c == "\\":
            i += 2
            continue
        if quote is None and c in "'\"":
            dollars = len(s[:i]) - len(s[:i].rstrip("$"))
            quote = "$'" if c == "'" and dollars % 2 else c
            if quote == "$'":
                spots.add(i - 1)
        elif quote is not None and c == quote[-1]:
            quote = None
        i += 1
    return spots


def _unquote(s):
    return s[1:-1] if len(s) > 1 and s[0] == s[-1] and s[0] in "\"'" else s


def _word(s):
    """A shell word as the shell reads it, its quotes taken off whatever their mix (`"$X"/sub`, `'a b'`)."""
    try:
        parts = shlex.split(s)
    except ValueError:
        return _unquote(s)
    return parts[0] if len(parts) == 1 else _unquote(s)


def _split(s):
    """`s`'s words as the shell gives them, quotes taken off; split at spaces when it leaves a quote open."""
    try:
        return shlex.split(s)
    except ValueError:
        return s.split()


def _expand(path, text, assigned=None):
    """`path` with ~ and the shell variables the same command sets before it (`S=...; bash $S/x.sh`), then the
    environment's. UNTIL IT STOPS CHANGING (girsa-verifier's MEDIUM 1 on notes/PLAN-KNOWN-GAPS.md): a value naming an
    earlier variable (`R=<main>; S="$R"; cd "$S"`) had stayed a name, and the cd was let through. `assigned`: the
    assignments of the text before, read already (`_calls`), else read from `text`."""
    assigned = ASSIGN.findall(text) if assigned is None else assigned
    for _ in range(8):                      # each round follows one more link; a loop of names stops here
        was = path
        for name, value in assigned:
            # `${S:?}`, `${S:-x}`, `${S=x}`: the value, the variable set (A12's build: a cd to "${S:?}"/copy was unread)
            path = re.sub(r"\$\{%s:?[-?=][^}]*\}" % re.escape(name), lambda _: _unquote(value), path)
            path = path.replace("${%s}" % name, _unquote(value)).replace("$" + name, _unquote(value))
        if path == was:
            break
    # the environment's `${X:-default}` and `${X:?}` as the shell reads them (A12's build: `C=${TMPDIR:-/tmp}/p;
    # cd "$C"`)
    path = re.sub(r"\$\{(\w+):?([-?=])([^}]*)\}",
                  lambda v: os.environ.get(v.group(1)) or (v.group(3) if v.group(2) in "-=" else v.group(0)), path)
    return os.path.expanduser(os.path.expandvars(path))


# The trees only the operator changes through git: THIS repository's main clone - the project's root, from its config
# (config.root()) - and each book's corpus root, read from the one list of homes (Girsa's pipeline/book_homes.json)
# (a new book's root is one line there; the reviewer's go, 2026-10-23, on girsa-builder's REQUEST). Not a linked
# worktree of either, and not a copy (`cp -c -R`, every rehearsal), which carries its own .git. The reviewer,
# 2026-10-02: "guard - (a)" - girsa-verifier's finding: the first version took any tree whose git dir is its common dir
# for the main tree, which is every repository that is not a linked worktree, so a role could not reset its own
# rehearsal copy with git.
HOOK_REPO = config.root()
# When the list cannot be read, the root it held before it was the source - the guard never opens wider for a
# broken file.
FALLBACK_CORPUS_ROOTS = tuple(GUARD.get("fallback_roots", ()))
# THE OTHER TREES WHOSE MAIN TREE IS THE OPERATOR'S (design-study/STEP-MISHMERET-MOVE-PLAN.md in Girsa, step 4): the
# Mishmeret checkout - its worktrees anyone's, its pins (`<tree>/.pins/<sha>`) no one's (`pin_of`)
TREES = tuple(GUARD.get("trees", ()))
# REPOSITORIES NO ROLE OF THIS PROJECT CHANGES, IN ANY TREE (Board #153 B: "the guard refuses every tree of Girsa,
# worktrees included"): their main clone and every linked worktree - one git common dir - to every role, the operator
# too. A copy (`cp -c -R`, its own .git) is another repository and is not refused; a read never is.
FOREIGN = tuple(GUARD.get("foreign", ()))     # absent (config.OPTIONAL): none


def corpus_roots(path=None):
    """Every home's root in the project's list of homes (`guard.homes`, Girsa's pipeline/book_homes.json; this
    repository's own among them, which HOOK_REPO also names).
    FALLBACK_CORPUS_ROOTS is added beside the well-formed roots when any home has no root, and is all there is when
    the file is missing, unreadable or not the list's shape - a broken entry never drops a good one (girsa-verifier's
    LOW on 71175b1d)."""
    if not path and "homes" not in GUARD:       # the project keeps no list of homes (config.OPTIONAL)
        return FALLBACK_CORPUS_ROOTS
    try:
        with open(path or config.expand(GUARD["homes"]), encoding="utf-8") as fh:
            homes = json.load(fh)["homes"]
        roots = tuple(h["root"] for h in homes if isinstance(h, dict) and isinstance(h.get("root"), str) and h["root"])
        whole = len(roots) == len(homes)
    except (OSError, ValueError, KeyError, TypeError):
        return FALLBACK_CORPUS_ROOTS
    return roots if roots and whole else roots + tuple(r for r in FALLBACK_CORPUS_ROOTS if r not in roots)


CORPUS_ROOTS = corpus_roots()


def _linked(path):
    """What _git_dirs gives for `path`, a linked worktree's top, read from the files that git itself reads there; None for
    any other folder, or where they are not as `git worktree add` leaves them. A loop over the pins, each such a tree,
    was a start of git for each, seconds on a busy machine (#2992)."""
    try:
        with open(os.path.join(path, ".git"), encoding="utf-8") as fh:
            own = re.fullmatch(r"gitdir: (/[^\n]*/\.git/worktrees/[^/\n]+)\n", fh.read())
        with open(os.path.join(own.group(1), "commondir"), encoding="utf-8") as fh:
            common = os.path.join(own.group(1), fh.read().rstrip("\n"))
        if os.path.isfile(os.path.join(own.group(1), "HEAD")) and os.path.isfile(os.path.join(common, "HEAD")):
            return os.path.realpath(own.group(1)), os.path.realpath(common)
    except (OSError, ValueError, AttributeError):       # no such file, no text, no match
        pass
    return None


@functools.lru_cache(maxsize=None)      # a loop over many trees asks of each once
def _git_dirs(path):
    """(git dir, common dir) of the repository `path` is in, both resolved; None when it is not in one. A git that does
    not answer, or cannot be started, is no such answer: it raises, and the call is refused as the guard's own fault."""
    linked = None if "GIT_DIR" in os.environ else _linked(path)
    if linked:
        return linked
    out = subprocess.run(["git", "-C", path, "rev-parse", "--path-format=absolute", "--git-dir", "--git-common-dir"],
                         capture_output=True, text=True, timeout=10)
    lines = out.stdout.splitlines()
    if out.returncode != 0 or len(lines) != 2:
        return None
    return tuple(os.path.realpath(line) for line in lines)


def guarded_git_dirs():
    """The git dirs of the trees in the comment above: this repository's, and each corpus root's and TREES' that
    exists."""
    found = (_git_dirs(root) for root in (HOOK_REPO,) + tuple(os.path.expanduser(r) for r in CORPUS_ROOTS + TREES))
    return {dirs[1] for dirs in found if dirs}


def _running_pin():
    """(the `.pins` folder, the pin) this guard itself runs from - `<checkout>/.pins/<sha>/mishmeret/role_guard.py`, by
    its own file's real path, no config read (notes/PLAN-A12-GAPS.md, V125 MEDIUM 2) - or (None, None)."""
    parts = os.path.realpath(__file__).split(os.sep)
    if len(parts) > 4 and parts[-4] == ".pins":
        return os.sep.join(parts[:-3]), os.sep.join(parts[:-2])
    return None, None


def pins_folders():
    """{each `.pins` folder the guard reads: True when it is one of TREES' - its config's operator removes a whole pin
    there - False for the one the guard runs from outside them (a checkout this config holds foreign or not at all)}."""
    out = {os.path.join(os.path.realpath(os.path.expanduser(t)), ".pins"): True for t in TREES}
    running, _ = _running_pin()
    if running:
        out.setdefault(running, False)
    return out


def pin_of(path):
    """The pin `path` is in - `<tree>/.pins/<sha>` of one of TREES, or of the `.pins` the guard runs from - or None. By
    path alone, no git (the shim finds a pin the same way): a pin is the code every hook runs, so nothing is written
    into one, by any role."""
    real = os.path.realpath(os.path.expanduser(path))
    for folder in pins_folders():
        pins, named = folder + os.sep, _as_named(real, folder)
        if named.startswith(pins) and named[len(pins):]:
            return pins + named[len(pins):].split(os.sep)[0]
    return None


def _fold(name):
    """`name` as a volume that ignores case and Unicode form, this Mac's, compares it."""
    return unicodedata.normalize("NFD", name).casefold()


def _as_named(path, folder):
    """`path`, its head spelled as `folder` is where the two are one folder - by the file, as the sensitive rule asks."""
    parts, n = path.split(os.sep), folder.count(os.sep) + 1
    head = os.sep.join(parts[:n])
    if head != folder and _fold(head) == _fold(folder) and _identity(head) and _identity(head) == _identity(folder):
        return os.sep.join([folder] + parts[n:])
    return path


def pin_refusal(pin):
    return (f"refused by the role guard [pin]: {pin} is a pinned Mishmeret tree - every hook runs its code, so no role, the "
            "operator too, changes it: a change is a new Mishmeret commit, its own pin made from it, and the "
            "project's `mishmeret_commit` set to that sha")


def foreign_tree(path):
    """The entry of FOREIGN, or of this machine's own list (config.foreign_local), whose repository `path` is in - its
    main clone or any linked worktree - or None. An entry that is this project's own repository is a fault: it would
    refuse every role its own tree with no word of why (mishmeret-architect's condition 2)."""
    dirs = _git_dirs(path)
    if not dirs:
        return None
    local, at = config.foreign_local()
    for repo in FOREIGN + local:
        theirs = _git_dirs(os.path.expanduser(repo))
        if theirs and theirs[1] == dirs[1]:
            own = _git_dirs(HOOK_REPO)
            if own and own[1] == dirs[1]:
                where, mend = (config.path(), "") if repo in FOREIGN else (at, f" - {config.FOREIGN_MEND}")
                raise config.ConfigError(f"{where}: guard.foreign names {repo}, this project's own repository{mend}")
            return repo
    return None


def foreign_refusal(repo):
    listed = "its config's `guard.foreign`" if repo in FOREIGN else f"`guard.foreign` in {config.foreign_local()[1]}"
    return (f"refused by the role guard [foreign]: this is a tree of {repo}, a repository no role of this project changes "
            f"({listed}) - not its main clone, not any worktree of it; " + ask("its own roles"))


def is_main_tree(path, guarded=None):
    """True when `path` is inside a guarded tree's own working tree (not a linked worktree of it, not a copy), False
    in any other repository, None when not in one. `guarded`: the git dirs to guard (default `guarded_git_dirs()`)."""
    dirs = _git_dirs(path)
    if dirs is None:
        return None
    git_dir, common = dirs
    return git_dir == common and common in (guarded_git_dirs() if guarded is None else guarded)


def is_project_tree(path):
    """True when `path` is in THIS repository - its main clone or a linked worktree of it - and not in a copy (its own
    .git) or a corpus root, where git commits are made by hand."""
    dirs, own = _git_dirs(path), _git_dirs(HOOK_REPO)
    return bool(dirs and own and dirs[1] == own[1])


def in_guarded_repo(path):
    """True when `path` is in a guarded tree's repository - its main tree or any linked worktree, one common git dir -
    whose config they all read."""
    dirs = _git_dirs(path)
    return bool(dirs and dirs[1] in guarded_git_dirs())


def _read(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return fh.read()
    except (OSError, UnicodeDecodeError):       # a binary file is no text to read (#86: a venv's python as `-F`)
        return None


def _bare_time(text, masked, c):
    """False when a CD or KEYWORD_CD match's prefix holds a `time` the mask gave back from a quoted or escaped word
    (`\\time`, `"time"`): that is /usr/bin/time, a child, and the cd moves nothing (MOVE_PREFIX). Its first `time` word
    is MOVE_PREFIX's: a keyword is never `time`, and an assignment's value follows its `=`."""
    t = re.search(r"(?:^|[\s;&|(`])(time)(?=[ \t])", masked[c.start():c.start(1)])
    if not t:
        return True
    a = c.start() + t.start(1)
    return text[a:a + 4] == "time" and text[a - 1:a] not in ("\\", "\"", "'")


def _places_before(text, masked, at, base, keyword_cds=True):
    """Each directory a command at position `at` may run in: every cd before it, in order, from where the one before
    it left (girsa-verifier's MEDIUM 2 on 828abdc: `cd ~/work && cd <the project> && git reset --hard` had been judged
    at `<cwd>/<the project>`). A keyword-led cd (KEYWORD_CD) may not run, so the place it leaves stays one too. Each
    place is kept with the one before it and pushd's stack (notes/PLAN-KNOWN-GAPS-SEVEN.md, item 4): `cd -` goes back,
    a bare cd home, `popd` to the stack's top, a bare `pushd` swaps the two."""
    # in the mask, and in the stretch `at` stands in as every pattern reads it (`X=$((1+2)) cd <main>`), each cd once
    seen = dict.fromkeys((_flat_at(text, masked, at)[:at], masked[:at]))
    read = lambda p: {c.start(1): c for s in seen for c in _in(p, s) if _bare_time(text, masked, c)}.values()
    cds = sorted([(c, False) for c in read(CD)] + [(c, True) for c in read(KEYWORD_CD)] * keyword_cds,
                 key=lambda cd: cd[0].start(1))
    spans = _substitutions(text, masked, groups=True) if cds else ()
    apart = [x for x in cds if not _in_child(x[0], masked, spans, at)]
    _READING["differs"] |= len(apart) < len(cds)
    cds = apart if _READING["apart"] else cds
    states = [(base, None, ())]             # (a place, the place before it, pushd's stack)
    for c, maybe in cds:
        verb, word = c.group(1), c.group(2) and _word(text[c.start(2):c.end(2)])
        paths = _folders(word, text, masked, at) if word else [word]
        moved = []
        for path, (here, before, stack) in itertools.product(paths, states):
            # shortcut: with no cd before it on the line, a `cd -` or `popd` goes where the shell was before the
            # command, which the hook's input does not hold - the place is kept; upgrade if the input ever carries it
            if verb == "popd":
                moved.append((stack[0], here, stack[1:]) if stack else (here, before, stack))
            elif path == "-" or (verb == "pushd" and not path):     # bash: `pushd -` is a pushd to the place before
                back = before if path == "-" else (stack[:1] or [None])[0]
                rest = stack if verb == "cd" else (here,) + (stack if path == "-" else stack[1:])
                moved.append((back, here, rest) if back else (here, before, stack))
            else:
                for there in _globbed(os.path.join(here, path)) if path else [os.path.expanduser("~")]:
                    moved.append((there, here, (here,) + stack if verb == "pushd" else stack))
        states = list(dict.fromkeys(states + moved if maybe else moved))
    return list(dict.fromkeys(here for here, _, _ in states))


def _dir_before(text, masked, at, base):
    """The directory the cds before position `at` went to, each from where the one before it left, or `base`."""
    return _places_before(text, masked, at, base, keyword_cds=False)[0]


# A CD IN A SHELL OF ITS OWN MOVES NO ONE AFTER IT (notes/PLAN-SHELL-FORMS.md, HIGH 5): `cd <main>; N=$(cd /tmp && ls);
# git reset --hard` had been judged in /tmp. THE WHOLE LINE IS READ TWICE, every cd followed and then these left out,
# and refused when either reading is (mishmeret-verifier's #2043 MEDIUM 1): what is a shell of its own is not always
# read right (`ls | { cd <main> && git reset --hard; }`, zsh's last part of a pipe), and the second reading takes no
# refusal away. Not cd by cd: 20 relative `(cd x)` would give 2^20 places
_READING = {"apart": None, "differs": False}      # None: outside a rule, every cd followed
LIST_END = re.compile(r"\|\||&&|[;\n|)`]|(?<![<>])&(?!>)|(?<![\w$])\{(?=\s)|\}")


def _twice(rule):
    @functools.wraps(rule)
    def read(*args, **kwargs):
        if _READING["apart"] is not None:       # a rule within a rule, a `bash -c`'s: the reading it stands in
            return rule(*args, **kwargs)
        _READING.update(apart=False, differs=False)
        try:
            why = rule(*args, **kwargs)
            if not why and _READING["differs"]:
                _READING["apart"] = True
                why = rule(*args, **kwargs)
            return why
        finally:
            _READING["apart"] = None
    return read


def _list_ends(masked, at, spans):
    """The operators after `at` at its own level: none inside a subshell, a substitution or a `{ }` it stands before."""
    depth = 0
    for x in LIST_END.finditer(masked, at):
        if any(at <= o <= x.start() < e for o, _, _, e in spans):
            continue
        depth += {"{": 1, "}": -1}.get(x.group(0), 0)
        if depth < 0:
            return
        if not depth and x.group(0) != "}":
            yield x


def _in_child(c, masked, spans, at):
    """Whether the cd `c` runs in a shell of its own that `at` does not stand in: a subshell or a substitution (but
    `${ ...; }`), a pipe's part, a list in the background."""
    p = c.start(1)
    if any(o <= p < e and not o <= at < e and masked[o:o + 2] != "${" for o, _, _, e in spans):
        return True
    if c.group(0).lstrip()[:1] == "|" and masked[c.start() - 1:c.start()] != "|":
        end = next(_list_ends(masked, c.start() + 1, spans), None)
        return bool(end) and end.start() <= at
    ends = _list_ends(masked, c.end(), spans)
    end = next(ends, None)
    if end and end.group(0) == "|":
        return True
    while end and end.group(0) in ("&&", "||", "|"):
        end = next(ends, None)
    return bool(end) and end.group(0) == "&" and end.start() <= at


BRACE_LIST = re.compile(r"(?<!\$)\{([^{}]*,[^{}]*)\}")


def _braces(word, most=None):
    """`word` once for each choice of its brace lists (`~/work/{a,b}`), else `[word]`: so too past `most` choices, since
    each list multiplies them (#2941). A folder's reader gives no `most`: a word left as it is names no tree (#2944)."""
    out, todo = [], [word]
    while todo:
        w = todo.pop()
        b = BRACE_LIST.search(w)
        if not b:
            out.append(w)
            continue
        todo += [w[:b.start()] + part + w[b.end():] for part in reversed(b.group(1).split(","))]
        if most and len(out) + len(todo) > most:
            return [word]
    return out


def _folders(word, command, masked, at):
    """Each folder that `word`, in a command at `at`, may name: one for each word that a loop before it lists, whether
    `word` holds the loop's variable or one set from it (`D=<x>/$t`), and for each choice of a brace list. A name that
    cannot be read stays as it is, which is no repository."""
    names = [word]
    for _ in range(2):
        names = [_expand(n, command[:at]) for w in names
                 for n in (_loop_words(w, command, masked, at) if "$" in w else [w])]
    return list(dict.fromkeys(b for n in names for b in _braces(n)))


def _globbed(path):
    """The folders that a glob names now, or `[path]`."""
    return [p for p in glob.glob(path) if os.path.isdir(p)] or [path] if GLOBBY.search(path) else [path]


def _git_trees(command, masked, m, cwd):
    """The trees a GIT match may use - each place it may run in, its work tree and its repository's (once, when they
    are the same). A command is a tree's when any of them is (girsa-architect on 46b378b: `--git-dir=<main>/.git
    --work-tree=. commit` commits onto the main clone's branch). The places: `_places_before` - each with its `-C`
    taken from it. The work tree: `--work-tree` or
    GIT_WORK_TREE= before git, else the place; the repository's: `--git-dir` or GIT_DIR= (its parent if it ends in
    .git), else the place."""
    # each argument found in the masked text as one WORD (item 1: a quoted one, `-C "<main>"`, had hidden the command),
    # then read in the original as the shell reads it
    a, before = m.start(1), command[:m.start()]
    opts, lead = masked[a:m.end(1)], masked[m.start():a]
    said = lambda at, g: _folders(_word(command[at + g.start(1):at + g.end(1)]), command, masked, m.start())
    # the match begins at an assignment before git, whose `${ cd <main>; }` moves the shell: read before git's own words
    _READING["differs"] |= bool(re.search(r"\b(?:cd|pushd|popd)\b", lead))
    places = _places_before(command, masked, a if _READING["apart"] else m.start(), cwd)
    # a relative -C from where the cd went (girsa-verifier's MEDIUM on db7b0ff), and EVERY -C from where the one before
    # it left, as git takes them (notes/PLAN-KNOWN-GAPS-SEVEN.md, item 3: `git -C /work -C book` had read /work)
    for c in re.finditer(r"(?<!\S)-C\s+(" + WORD + ")", opts):
        places = [p for place in places for name in said(a, c) for p in _globbed(os.path.join(place, name))]
    named = {}
    for flag, var in (("--work-tree", "GIT_WORK_TREE"), ("--git-dir", "GIT_DIR")):
        f = re.search(flag + r"(?:=|\s+)(" + WORD + ")", opts)
        v = re.search(r"(?<![\w$])" + var + r"=(" + WORD + ")", lead)
        named[flag] = said(a, f) if f else said(m.start(), v) if v else [None]
    trees = []
    for place, *names in itertools.product(places, named["--work-tree"], named["--git-dir"]):
        work, repo = (name and os.path.join(place, name).rstrip("/") for name in names)
        trees += [work or place, (os.path.dirname(repo) if os.path.basename(repo) == ".git" else repo) if repo else place]
    return tuple(dict.fromkeys(trees))


def _config_refusal(command, masked, m, cwd, verb, guarded):
    """For a GIT match whose `verb` writes the config (`_config_writes`): the reason to refuse it, for every role - a
    `--global` or `--system` write from anywhere, since every repository reads that file; else one in a guarded tree's
    repository or a foreign one, a `-f` file's by the folder it is in - or None."""
    words = _split(command[m.start(3):m.end(3)])
    if verb == "config" and any(_long(w, ("--global", "--system")) for w in words):
        return ("refused by the role guard [git-config]: a `git config --global` or `--system` write is read by every repository on "
                "this machine, the guarded ones too - a change to it is the reviewer's own command: `! git config ...` "
                "in the operator's pane")
    named = [words[i + 1] for i, w in enumerate(words[:-1]) if w in ("-f", "--file")] + \
            [w[len("--file="):] for w in words if w.startswith("--file=")]
    trees = _git_trees(command, masked, m, cwd)
    if verb == "config" and named:          # the file's own folder, from where the command's cds and -C left
        trees = tuple(os.path.dirname(os.path.join(t, _expand(named[0], command[:m.start()]))) for t in trees)
    for where in trees:
        pin, repo = pin_of(where), foreign_tree(where)
        if pin:
            return pin_refusal(pin)
        if repo:
            return foreign_refusal(repo)
        if guarded(where):
            return (f"refused by the role guard [git-config]: `git {verb}` here writes the config of a guarded tree's repository, "
                    "which its main clone and every worktree read - a key there changes what every role's git does "
                    "(an alias, a mirror, where a push goes), and the file tools are refused that file too; a change "
                    f"to it is the reviewer's own command: `! git {verb} ...` in the operator's pane")
    return None


# A REF IS JUDGED BY THE REPOSITORY, NOT THE FOLDER (notes/PLAN-PROTECTED-REFS.md; the first project's Board #304 A, and
# #310 A): a branch or a tag is the shared repository's, read by the main clone and every worktree, so a command that
# moves one is judged by the ref it moves, wherever in that repository it runs - not in a copy, which has its own refs.
# Main's branch (the one checked out in the main clone) is the operator's; each ref `guard.refs` names is its owner's
# alone; the branch checked out in a role's worktree (`roles[].worktrees`) is that role's, and so is the worktree - and
# the operator's too, for its cleanups and rewrites on the reviewer's word (#310 A). A branch checked out nowhere is
# no one's (girsa-architect's Q1: its named cost).
REFS = dict(GUARD.get("refs", {}))      # {ref glob: owner role}; absent (config.OPTIONAL): none
# ...and main's branch by its name too, `guard.main` (girsa-verifier's MEDIUM 1 on notes/PLAN-REF-HOOK.md: read from the
# main clone's HEAD alone, a detached or mid-rebase main clone left it no one's and a builder's script rewound it); and
# git's object replacements the operator's alone, as `git replace` is (its LOW 1: one made main read as another commit)
MAIN_REF = "refs/heads/" + GUARD["main"] if "main" in GUARD else None     # absent (config.OPTIONAL): HEAD's alone
REPLACE = "refs/replace/*"
WORKTREES = {os.path.realpath(os.path.expanduser(w)): r["name"] for r in _CFG["roles"] for w in r.get("worktrees", ())}
REF_VERBS = ("update-ref", "tag", "branch", "checkout", "switch", "worktree", "symbolic-ref", "fetch", "pull", "push")
# each verb's options whose value is the next word (or, short, the rest of its word): long, short letters
VALUED = {"update-ref": (("--message",), "m"),
          "tag": (("--message", "--file", "--local-user", "--cleanup", "--trailer", "--sort", "--format", "--contains",
                   "--no-contains", "--points-at", "--merged", "--no-merged", "--color"), "mFu"),
          "branch": (("--set-upstream-to", "--sort", "--format", "--contains", "--no-contains", "--points-at",
                      "--merged", "--no-merged", "--color"), "u"),
          "checkout": (("--orphan", "--conflict", "--pathspec-from-file"), "bB"),
          "switch": (("--create", "--force-create", "--orphan", "--conflict"), "cC"),
          "worktree": (("--reason", "--orphan"), "bB"),
          "fetch": (("--depth", "--deepen", "--shallow-since", "--shallow-exclude", "--jobs", "--upload-pack",
                     "--refmap", "--server-option", "--negotiation-tip", "--filter"), "jo"),
          "pull": (("--depth", "--deepen", "--shallow-since", "--shallow-exclude", "--jobs", "--upload-pack",
                    "--refmap", "--server-option", "--negotiation-tip", "--strategy", "--strategy-option",
                    "--filter"), "jsXo"),
          "push": (("--push-option", "--receive-pack", "--exec", "--repo"), "o")}
# a part of a name the guard cannot read - a substitution, a variable the command does not set, a brace list - may be
# any name: read as `*`, and refused where it may cover a protected ref (girsa-verifier's LOW 1 on the plan)
UNREAD = re.compile(r"\$\{[^}]*\}|\$\([^()]*\)|`[^`]*`|\$\w+|\$[@*#?!$0-9-]|\{[^{}]*(?:,|\.\.)[^{}]*\}")


def _checked_out(where):
    """[(worktree, refs/heads/<branch> or None)] of the repository `where` is in, the main clone first - or None when
    git cannot say (the guard never opens wider for what it cannot read). It raises as _git_dirs does."""
    out = subprocess.run(["git", "-C", where, "worktree", "list", "--porcelain"], capture_output=True, text=True,
                         timeout=10)
    if out.returncode != 0:
        return None
    found = []
    for line in out.stdout.splitlines():
        if line.startswith("worktree "):
            found.append([os.path.realpath(line[len("worktree "):]), None])
        elif line.startswith("branch ") and found:
            found[-1][1] = line[len("branch "):]
    return [tuple(f) for f in found] or None


def _head(where):
    """The branch checked out where `where` is (refs/heads/...), "HEAD" when detached, None when git cannot say. It
    raises as _git_dirs does."""
    out = subprocess.run(["git", "-C", where, "rev-parse", "--symbolic-full-name", "HEAD"], capture_output=True,
                         text=True, timeout=10)
    return out.stdout.strip() if out.returncode == 0 and out.stdout.strip() else None


def worktree_owner(path):
    """The role whose worktree (`roles[].worktrees`) `path` is in, or None - a worktree's own git dir too,
    `<main>/.git/worktrees/<name>`, by its `gitdir` file (girsa-verifier's LOW 2 on 110415f: `git
    --git-dir=<that> reset` from outside every tree had moved the worktree's branch)."""
    real = os.path.realpath(path)
    admin = re.match(r"(.*/\.git/worktrees/[^/]+)(?:/|$)", real)
    if admin:
        try:
            with open(os.path.join(admin.group(1), "gitdir"), encoding="utf-8") as fh:
                real = os.path.dirname(os.path.realpath(fh.read().strip()))
        except OSError:
            pass
    return next((r for w, r in WORKTREES.items() if (_as_named(real, w) + os.sep).startswith(w + os.sep)), None)


@functools.lru_cache(maxsize=None)
def _refs_there(where):
    """Every ref of the repository `where` is in, by its full name; none where there is no repository. It raises as
    _git_dirs does."""
    return subprocess.run(["git", "-C", where, "for-each-ref", "--format=%(refname)"], capture_output=True, text=True,
                          timeout=10).stdout.split()


def _owner(ref, listing):
    """(role, kind) - the role that may move `ref` and why: "main" (main's branch, the operator's), "refs" (a
    `guard.refs` ref, its owner's alone), "replace" (an object replacement, the operator's alone), "worktree" (the
    branch checked out in a role's worktree) - or None. A ref's file is one file in any case, so a name is compared
    folded; but under a `guard.refs` glob only where the ref is there already: `Verified-x` is no `v*`."""
    same = _fold(ref)
    if same in [_fold(r) for r in (listing[0][1], MAIN_REF) if r]:
        return OPERATOR, "main"
    for pattern, owner in REFS.items():
        if fnmatch.fnmatchcase(ref, pattern) or same == _fold(pattern) or (
                fnmatch.fnmatchcase(same, _fold(pattern)) and any(
                    _fold(r) == same and fnmatch.fnmatchcase(r, pattern) for r in _refs_there(listing[0][0]))):
            return owner, "refs"
    if fnmatch.fnmatchcase(same, REPLACE):
        return OPERATOR, "replace"
    for path, r in listing[1:]:
        if r and _fold(r) == same and worktree_owner(path):
            return worktree_owner(path), "worktree"
    return None


def may_move(role, owner, kind, forward=False):
    """True when `role` may move a ref `_owner` gives to (`owner`, `kind`) - THE ONE RULE OF WHO MOVES WHICH REF, the Bash
    guard's on the words it reads and git's reference-transaction hook's on what git is about to write (ref_hook.py;
    girsa-architect's follow-up at the first project's 350e01e37: one function, two callers). A `guard.refs` ref and a
    replacement are their owner's alone; a role's branch its own and the operator's (#310 A); main's branch the
    operator's, but a landing's fast-forward is any role's, and only the hook can tell one (`forward`: a fast-forward
    to exactly the sha land.py's token names, from a hook of ref_hook.VERSION 2; any fast-forward from an older one)."""
    return role == owner or (role == OPERATOR and kind == "worktree") or (kind == "main" and forward)


def _overlap(a, b):
    """True when the ref globs (or names) `a` and `b` may name one ref."""
    pa, pb = a.split("*")[0], b.split("*")[0]
    return a == b if "*" not in a + b else pa.startswith(pb) or pb.startswith(pa)


def _owners(name, kind, listing):
    """Each (ref, role, kind) the written `name` may be: as given (`refs/...`), or a short name of kind heads, tags or
    either (None); a glob every protected ref it may cover."""
    found = []
    for ref in [name] if _fold(name).startswith("refs/") else [f"refs/{k}/{name}" for k in ((kind,) if kind else ("heads", "tags"))]:
        if "*" not in ref:
            o = _owner(ref, listing)
            found += [(ref, *o)] if o else []
            continue
        for r in list(REFS) + [REPLACE] + [r for _, r in listing if r] + ([MAIN_REF] if MAIN_REF else []):
            o = _overlap(r, ref) and _owner(r.replace("*", "x") if "*" in r else r, listing)
            found += [(r, *o)] if o else []
    return found


def _git_words(command, masked, m):
    """git's words after the verb, as the shell gives them: each WORD of the masked text read in the original and
    expanded (`_expand`), one the shell splits (an unquoted variable holding spaces) split, no redirection; ending at
    the `)` or backtick that closes a substitution the git call stands in (the prototype's 3 false refusals) - not at
    one inside its words (girsa-verifier's LOW 1)."""
    a, span, before = m.start(3), masked[m.start(3):m.end(3)], command[:m.start()]
    in_tick, depth, i, end = masked[:m.start(2)].count("`") % 2 == 1, 0, 0, len(span)   # its boundary's own too
    while i < len(span):
        ch = span[i]
        if ch == "`":
            if in_tick:
                end = i
                break
            close = span.find("`", i + 1)
            i = close if close > i else len(span)
        elif ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
            if depth < 0:
                end = i
                break
        i += 1
    words = []
    for w in re.finditer(WORD, span[:end]):
        lead = span[:w.start()].rstrip()
        if re.search(r"[<>]&?$", lead) or (span[w.end():w.end() + 1] in ("<", ">") and w.group().isdigit()):
            continue                        # a redirection's target, or its descriptor
        raw = command[a + w.start():a + w.end()]
        val = _expand(_word(raw), before)
        split = "$" in raw and not re.search(r"[\"'`]|\$\(", raw) and re.search(r"\s", val)
        words += val.split() if split else [val]
    return words


def _parse(words, verb):
    """(the options given, each a short letter `-x` or a long one without its value; the values of the valued ones as
    [(option, value)]; the other words, with "--" kept where it stands)."""
    long_valued, short_valued = VALUED.get(verb, ((), ""))
    flags, values, rest, i = [], [], [], 0
    while i < len(words):
        w = words[i]
        if w in ("-", "--") or not w.startswith("-"):      # git's names go on after `--` (the review's MEDIUM 2)
            rest.append(w)
        elif w.startswith("--"):
            opt = w.split("=", 1)[0]
            flags.append(opt)
            if "=" in w:
                values.append((opt, w.split("=", 1)[1]))
            elif _long(opt, long_valued) and i + 1 < len(words):
                values.append((opt, words[i + 1]))
                i += 1
        else:                               # a cluster (`-fam x`): up to a letter whose value follows (the review's MEDIUM 2)
            for j, c in enumerate(w[1:]):
                flags.append("-" + c)
                if c in short_valued:
                    if j == len(w) - 2:
                        values.append(("-" + c, words[i + 1] if i + 1 < len(words) else ""))
                        i += 1
                    else:
                        values.append(("-" + c, w[j + 2:]))
                    break
        i += 1
    return flags, values, rest


def _has(flags, *options):
    """True when an option of `options` is given: itself, or a long one by a unique prefix as git takes it."""
    return any(f == o or _long(f, (o,)) for f in flags for o in options)       # the push rule's reading (Lesson 60)


# WHAT A PIN OR A FOREIGN REPOSITORY LETS THROUGH (notes/PLAN-RELATIONSHIPS.md step 5; measure 3: the rule there had
# read CHANGES_MAIN's verbs alone, so a tag, a push, a fetch, a pin's worktree passed): READS; the verbs that write only
# outside it (READS_OUT); and the read forms of the others that have one - a list, a show, a get. Every other form is a
# write, a fetch too (girsa-architect's D3: with a refspec it moves any ref)
READS_OUT = frozenset({"archive", "bugreport", "diagnose", "difftool", "format-patch"})


def _reads_only(verb, words, leaves_it):
    """True when `git VERB WORDS` only reads the repository it runs in; `leaves_it()` decides a CHANGES_MAIN verb's
    (its forms that change nothing, _leaves_it)."""
    flags, _, rest = _parse(words, verb)
    names = [w for w in rest if w != "--"]
    if verb in READS or verb in READS_OUT or _has(flags, "-h", "--help"):
        return True
    if verb == "branch":
        return not _has(flags, "-d", "-D", "--delete", "-m", "-M", "--move", "-c", "-C", "--copy", "-u",
                        "--set-upstream-to", "--unset-upstream", "--edit-description", "-f", "--force", "-t",
                        "--track", "--no-track", "--create-reflog") and (
            not names or _has(flags, "-l", "--list", "--contains", "--no-contains", "--merged", "--no-merged",
                              "--points-at"))
    if verb == "tag":
        return not _has(flags, "-d", "--delete", "-f", "--force", "-a", "--annotate", "-s", "--sign", "-u",
                        "--local-user", "-m", "--message", "-F", "--file", "-e", "--edit", "--create-reflog") and (
            not names or _has(flags, "-l", "--list", "-v", "--verify", "--contains", "--no-contains", "--merged",
                              "--no-merged", "--points-at"))
    if verb == "worktree":
        return names[:1] == ["list"]
    if verb == "notes":
        return names[:1] in ([], ["list"], ["show"])
    if verb == "reflog":
        return names[:1] not in (["delete"], ["expire"], ["drop"], ["write"])
    if verb == "remote":
        return names[:1] in ([], ["show"], ["get-url"])
    if verb == "config":
        return not _config_writes(verb, words)
    if verb == "symbolic-ref":
        return len(names) == 1 and not _has(flags, "-d", "--delete")
    return verb in CHANGES_MAIN and leaves_it()


def _written(verb, words, xargs):
    """(the refs the command writes as [(name, kind)], why the guard cannot read them or None). kind: heads, tags,
    None (either), deleted (a branch deleted), HEAD (the branch checked out where it runs), or wt (a worktree, by its
    path)."""
    flags, values, rest = _parse(words, verb)
    if _has(flags, "-h", "--help"):
        return [], None
    deleting = verb == "branch" and _has(flags, "-d", "-D", "--delete")
    if xargs and deleting:
        return [("*", "deleted")], None
    if xargs and verb in REF_VERBS and not (verb == "checkout" and "--" in rest):     # after --, paths (its NOTE 2)
        return [], "takes more of its words from its input (xargs)"
    names = [w for w in rest if w != "--"]
    if verb == "update-ref":
        if _has(flags, "--stdin"):
            return [], "reads the refs it moves from its input"
        head = names[:1] == ["HEAD"] and not _has(flags, "--no-deref")
        return [(names[0], "HEAD" if head else None)] if names else [], None
    if verb == "tag":
        writes = _has(flags, "-f", "--force", "-d", "--delete", "-a", "--annotate", "-s", "--sign", "-m", "--message",
                      "-F", "--file", "-u", "--local-user", "-e", "--edit", "--create-reflog")
        reads = _has(flags, "-l", "--list", "-v", "--verify", "--contains", "--no-contains", "--points-at", "--merged",
                     "--no-merged", "-n", "--sort", "--format", "--column", "-i", "--ignore-case")
        if not names or (reads and not writes):
            return [], None
        return [(n, "tags") for n in (names if _has(flags, "-d", "--delete") else names[:1])], None
    if verb == "branch":
        if deleting:
            return [(n, "deleted") for n in names], None
        if _has(flags, "-m", "-M", "--move"):
            return ([("HEAD", "HEAD")] if len(names) == 1 else []) + [(n, "heads") for n in names[:2]], None
        if _has(flags, "-c", "-C", "--copy"):
            return [(names[-1], "heads")] if names[:2] else [], None     # a copy reads its first name (the review's NIT 1)
        reads = _has(flags, "-l", "--list", "-a", "--all", "-v", "--verbose", "--contains", "--no-contains", "--merged",
                     "--no-merged", "--points-at", "--show-current", "--format", "--sort", "--column", "-u",
                     "--set-upstream-to", "--unset-upstream", "--edit-description")
        return ([(names[0], "heads")] if names and not (reads and not _has(flags, "-f", "--force")) else []), None
    if verb in ("checkout", "switch"):
        made = [v for o, v in values if o in ("-b", "-B", "-c", "-C", "--create", "--force-create", "--orphan")]
        paths = rest.index("--") if "--" in rest else len(rest)
        second = [(rest[0], "heads")] if _has(flags, "--ignore-other-worktrees") and rest[:paths] and not made else []
        return [(n, "heads") for n in made] + second, None
    if verb == "worktree" and names[:1] == ["add"]:
        made = [v for o, v in values if o in ("-b", "-B")]
        forced = _has(flags, "-f", "--force") and len(names) > 2 and not made
        return [(n, "heads") for n in made] + ([(names[2], "heads")] if forced else []), None
    if verb == "worktree" and names[:1] in (["remove"], ["move"]) and len(names) > 1:
        return [(names[1], "wt")], None
    if verb == "symbolic-ref":
        if len(names) > 1 and names[0] == "HEAD":
            return [(names[1], None)], None     # a branch checked out here a second time (the review's MEDIUM 2)
        return [(names[0], None)] if len(names) > 1 and _fold(names[0]).startswith("refs/") else [], None
    if verb in ("fetch", "pull", "push"):
        if verb == "push" and not (names and (names[0] == "." or names[0].startswith(("/", "~", "./", "../")))):
            return [], None                 # a push to a remote is the push rule's
        specs, dst = names[1:], []
        for k, s in enumerate(specs):
            if s == "tag" and k + 1 < len(specs):
                dst.append(("refs/tags/" + specs[k + 1], None))
            elif ":" in s and s.split(":", 1)[1]:
                dst.append((s.split(":", 1)[1], None))
        forced = _has(flags, "-f", "--force") or any(s.startswith("+") for s in specs)
        tags = verb != "push" and (_has(flags, "--prune-tags", "-P")
                                   or forced and _has(flags, "--tags", "-t"))
        return dst + ([("refs/tags/*", None)] if tags else []), None
    if verb == "rebase" and _has(flags, "--update-refs"):
        return [], "moves every branch that points into the commits it rebases"
    if verb in ("filter-branch", "fast-import"):
        return [], "writes whatever refs its arguments or its input name"
    if verb == "replay" and ("--ref-action", "print") not in values:
        return [], "moves the refs its range reaches (all but `--ref-action=print`)"
    return [], None


def _ref_refusal(role, verb, command, masked, m, cwd, guarded):
    """For a GIT match: the reason to refuse it as `role` - a ref or a worktree another role's, a form the guard
    cannot read, a repository-wide write - or None."""
    words = _git_words(command, masked, m)
    flags, _, rest = _parse(words, verb)
    names = [w for w in rest if w != "--"]
    if verb == "maintenance" and names[:1] in (["register"], ["unregister"], ["start"], ["stop"]):
        return ("refused by the role guard [git-maintenance]: `git maintenance register`, `start` and their undoing write the global "
                "config, which every repository on this machine reads - the reviewer's own command: `! git "
                "maintenance ...` in the operator's pane")
    places = _git_trees(command, masked, m, cwd)
    trees = [t for t in places if guarded(t)]
    if verb in ("init", "init-db") and _has(flags, "--separate-git-dir"):
        named = [os.path.join(t, n) for t in places for n in names[:1]]
        if trees or any(guarded(p) for p in named if os.path.isdir(p)):
            return ("refused by the role guard [separate-git-dir]: `git init --separate-git-dir` in a guarded tree moves the repository "
                    "its main clone and every worktree share - no role's, the reviewer's own command")
    if not trees:
        return None
    moved = verb not in READS | {"clone", "init", "init-db"} and (
        _push_config("", command[m.start(1):m.end(1)], HOOK_KEYS)
        + [a.group(1) + "=" for a in OTHER_CONFIG.finditer(masked, m.start(), m.start(1))]
        + [a.group(1) + "=" for p in OTHER_CONFIG_SET for a in p.finditer(masked[:m.start()])])
    if moved:
        return (f"refused by the role guard [hooks-off]: `git {verb}` here with {', '.join(moved)} may switch off or move git's "
                "hooks - the reference-transaction hook guards main's branch and the `guard.refs` refs, whatever "
                "writes them; run git with the repository's own config, or the reviewer runs it: `! git ...`")
    # THE PUSH'S ONE SWITCH FOR ITS HOOK (#126 A part 1, every role; notes/PLAN-PUSH-HOOK.md): `--no-verify`, or a
    # prefix git takes for it (`--no-veri`; `--no-v` is ambiguous, refused all the same), anywhere on the line
    if verb == "push" and any(_long(w, ("--no-verify",)) for w in words):
        return ("refused by the role guard [hooks-off]: `git push --no-verify` skips the pre-push hook, which judges every "
                "push of this repository - push without it; a push the hook refuses is the reviewer's own: `! git push "
                "--no-verify ...`")
    if role != OPERATOR:
        wide = (verb == "replace" and bool(words) and not _has(flags, "-l", "--list", "--format")
                or verb == "reflog" and names[:1] in (["delete"], ["expire"], ["drop"])
                or verb == "gc" and _has(flags, "--prune")
                or verb == "prune" and not _has(flags, "-n", "--dry-run"))
        if wide:
            return (f"refused by the role guard [shared-repository]: `git {verb}` here changes the shared repository's objects or the "
                    f"history of its refs, for every worktree - the operator's ({OPERATOR}), on the reviewer's word")
    xargs = bool(re.search(r"(?<![\w-])xargs(?![\w-])", masked[m.start():m.start(1)]))
    refs, unreadable = _written(verb, words, xargs)
    if unreadable and role != OPERATOR:
        return (f"refused by the role guard [unread-ref]: `git {verb}` here {unreadable}, and a ref in this repository is judged by "
                f"the ref it moves - name each ref, or ask the operator ({OPERATOR})")
    for where in trees:
        listing = _checked_out(where) if refs else []
        for name, kind in refs:
            name = UNREAD.sub("*", name.lstrip("+"))
            if kind == "wt":
                if "*" in name:
                    if role != OPERATOR and WORKTREES:
                        return (f"refused by the role guard [worktree-name]: `git {verb}` here names a worktree by a part the guard "
                                "cannot read - name the worktree")
                    continue
                # a worktree by its path, or by a unique last part of it, as git takes it (the review's MEDIUM 2)
                path = os.path.realpath(os.path.join(where, name))
                tail = _fold(os.sep + os.path.normpath(name).lstrip(os.sep))
                owner = next((r for w, r in WORKTREES.items() if _fold(w) == _fold(path)), None) or next(
                    (r for w, r in WORKTREES.items() if _fold(w).endswith(tail)), None)
                if owner and role not in (owner, OPERATOR):
                    return (f"refused by the role guard [others-worktree]: {name} is {owner}'s worktree - its own, and the operator's to "
                            f"remove or move on the reviewer's word; {ask(owner)}")
                continue
            if listing is None:
                if role != OPERATOR:
                    return (f"refused by the role guard [unread-ref]: `git {verb}` here moves a ref, and git could not list this "
                            "repository's worktrees to say whose it is - try again, or ask the operator")
                continue
            if kind == "HEAD":               # detached, "HEAD" is no one's
                name, kind = _head(where), None
                if name is None:
                    if role != OPERATOR:
                        return (f"refused by the role guard [checked-out-branch]: `git {verb}` here moves the branch checked out here, and "
                                "git could not say which it is - name the ref")
                    continue
            for ref, owner, why in _owners(name, "heads" if kind == "deleted" else kind, listing):
                if may_move(role, owner, why):
                    continue
                # git itself refuses to delete a branch checked out in any worktree (measured, git 2.56.1) - main's and
                # each role's - so a deletion by names the guard cannot read is judged by `guard.refs` alone (the
                # build's rule 45: a builder's `... | xargs git branch -d` of its own merged branches)
                if kind == "deleted" and "*" in name and why != "refs":
                    continue
                whose = {"main": "main's branch", "refs": f"a ref `guard.refs` gives to {owner}",
                         "replace": "an object replacement, as `git replace` makes",
                         "worktree": f"the branch checked out in {owner}'s worktree"}[why]
                return (f"refused by the role guard [protected-ref]: `git {verb}` here {'may move' if '*' in name else 'moves'} {ref}, "
                        f"{whose} - {owner}'s alone, from any worktree of this repository"
                        + (" (and the operator's, on the reviewer's word)" if why == "worktree" else "")
                        + f"; name another ref, or {ask(owner)}")
    return None


@_twice
def refusal(role, command, cwd, main_tree=is_main_tree, read=_read, depth=0, project_tree=is_project_tree,
            guarded=in_guarded_repo, inherited=()):
    """None to let `command` run as `role` from `cwd`, or the reason to refuse it. `inherited`: the config variables
    (LAND_FIELDS: name, value) the command around this one set - a `bash -c` or a script runs with them (#517 MEDIUM
    1: `MISHMERET_BOARD_DIR=<a Board> bash -c 'python3 land.py land ...'` had judged the two apart)."""
    command = dashed(command)                   # `git-push` is `git push` (M2-3)
    masked = mask(command)
    land_sets = list(inherited) + [(name, value, command[:at])
                                   for name, value, at in _set_words(command, masked, LAND_FIELDS)]
    if depth == 0:                          # one level into a script the command runs
        for m, path, a in scripts_run(command, masked):
            here = _dir_before(command, masked, a, cwd)
            body = _as_run(_script(here, path, read), m, command)
            if body:
                why = refusal(role, body, here, main_tree, read, depth + 1, project_tree, guarded, land_sets)
                if why:
                    return f"{why} (in the script {path})"
    for m in shell_c(command, masked):          # `bash -c "..."`: the quoted argument is a command, read as one
        for arg, here in itertools.product(         # for each word of a loop around it, in each place it may run
                _loop_words(shell_arg(m), command, masked, m.start()),
                _places_before(command, masked, m.start(), cwd)):
            why = refusal(role, arg, here, main_tree, read, depth, project_tree, guarded, land_sets)
            if why:
                return why
    no_role = (f" (this session was started without a role: for the main clone start it as {OPERATOR}; a one-off "
               "session works in a worktree of its own, not a role's)") if role == NO_ROLE else ""
    for m in _found(GIT, command, masked):
        verb, rest = _expand(_word(command[m.start(2):m.end(2)]), command[:m.start()]), m.group(3).split()
        if verb == "subtree":
            # SUBTREE READ AS WHAT IT DOES (M2-3, #130 A): `push` is a push, every push rule's; `add`, `merge`, `pull`
            # and `split --rejoin` make a commit, `split -b|--branch <name>` moves a branch - each judged as the
            # command that does the same, in its place; a plain `split` prints a sha
            words = _split(command[m.start(3):m.end(3)])
            sub = next((w for w in words if w in ("add", "merge", "pull", "push", "split")), None)
            if sub == "push":
                verb = "push"
            # its options stuck (`-bmain`) or a prefix (`--bra`, `--rej`), as git's subtree takes them (the verifier's
            # LOW 1 on 666a61d, measured on git 2.56.1)
            branch = next((w.split("=", 1)[1] for w in words if "=" in w and _long(w, ("--branch",))), None) or next(
                (w[2:] for w in words if w[:2] == "-b" and len(w) > 2), None) or next(
                (b for a, b in zip(words, words[1:]) if a == "-b" or _long(a, ("--branch",))), None) \
                if sub == "split" else None
            same = (["commit"] if sub in ("add", "merge", "pull") or sub == "split"
                    and any(_long(w, ("--rejoin",)) for w in words) else []) \
                + ([f"branch -f {shlex.quote(branch)}"] if branch else [])
            for form in same:
                why = refusal(role, command[:m.start(2)] + form + command[m.end(3):], cwd, main_tree, read, 1,
                              project_tree, guarded, land_sets)
                if why:
                    return f"{why} (as `git subtree {sub}` does)"
        if verb not in GIT_VERBS:
            return (f"refused by the role guard [git-alias]: `git {verb}` is not one of git's own commands - an alias or an add-on "
                    "runs what this guard cannot read; write the git command it stands for" + no_role)
        if verb in REFUSED_VERBS or (verb == "submodule" and rest[:1] == ["foreach"]):
            # for every role, the operator too (notes/PLAN-GIT-CLASSIFICATION.md; `submodule foreach` for the same
            # reason as for-each-repo - girsa-verifier's NOTE 2 on the plan)
            why = REFUSED_VERBS.get(verb) or ("runs a shell command in each submodule, a command this guard cannot "
                                              "read - run it in each submodule by name")
            return f"refused by the role guard [git-verb]: `git {verb}` {why}" + no_role
        if verb in ("config", "remote") and _config_writes(verb, _split(command[m.start(3):m.end(3)])):
            why = _config_refusal(command, masked, m, cwd, verb, guarded)
            if why:
                return why + no_role
        why = _ref_refusal(role, verb, command, masked, m, cwd, guarded)
        if why:
            return why + no_role
        # a pin or a foreign repository: EVERY WRITE refused to every role, merge --ff-only too - not only a change of
        # its checked-out tree (notes/PLAN-RELATIONSHIPS.md step 5: a tag, a push, a fetch, a pin's worktree had passed)
        if not _reads_only(verb, _git_words(command, masked, m), lambda: verb != "merge" and _leaves_it(
                verb, rest, command, masked, m, _git_trees(command, masked, m, cwd))):
            for where in _git_trees(command, masked, m, cwd):
                pin = pin_of(where)                                 # a pin: refused to every role, merge --ff-only too
                if pin:
                    return pin_refusal(pin)
                repo = foreign_tree(where)                          # so is any tree of a foreign repository
                if repo:
                    return foreign_refusal(repo)
        if verb in THROUGH_LAND and "--abort" not in rest:
            trees = _git_trees(command, masked, m, cwd)
            in_main = any(map(main_tree, trees))
            if ((verb == "commit" or in_main) and not (role == NO_ROLE and not in_main)
                    and any(map(project_tree, trees))):
                return (f"refused by the role guard [through-land]: `git {verb}` in this repository goes through {THROUGH_LAND[verb]}"
                        + no_role)
        if role == OPERATOR and verb in OPERATOR_THROUGH_LAND and "--abort" not in rest:
            if any(main_tree(w) and project_tree(w) for w in _git_trees(command, masked, m, cwd)):
                return (f"refused by the role guard [main-tree-commit]: `git {verb}` in the main tree makes a commit no gate saw - make the "
                        "change in a worktree and land it with `land.py land`, or commit its result with "
                        "`land.py commit`")
        if verb == "push":
            if role != OPERATOR:
                return (f"refused by the role guard [push]: pushing is the operator's ({OPERATOR}), on the reviewer's "
                        f"word - {ask(OPERATOR, 'a LANDED or a REQUEST')} instead" + no_role)
            retired = GUARD.get("retired_remotes", [])
            set_here = _push_config(command[m.start():m.start(1)], command[m.start(1):m.end(1)])
            if set_here:
                return ("refused by the role guard [push-config]: the operator's push takes no config from its own line (found "
                        f"{', '.join(set_here)}) - a remote., url., alias., branch. or push. key, or GIT_CONFIG..., "
                        "changes where a push goes or what it sends; push the branch to origin by name")
            # the words as given: masked, a quoted word is spaces
            bad = [w for w in _split(command[m.start(3):m.end(3)]) if w in retired or push_forces(w)]
            if bad:
                return ("refused by the role guard [push-force]: the operator never pushes --all, --mirror, a force or a delete"
                        + (f", nor to {' or '.join(retired)}" if retired else "")
                        + f" (found {' '.join(bad)}) - push the branch to origin by name; a delete on a remote runs "
                        "only as the reviewer's own command: `! git push origin --delete <branch>` in the operator's "
                        "pane")
        elif (verb == "stash" and not (rest[:1] and rest[0] in LEAVES_IT["stash"])
              and any(map(project_tree, _git_trees(command, masked, m, cwd)))):
            return ("refused by the role guard [stash]: `git stash` in this repository - its stash list is shared by the main "
                    "clone and every worktree, so a pop can take another role's work - set the work aside as a patch: `git diff > <file>.patch`" + no_role)
        elif verb in CHANGES_MAIN and role != OPERATOR:
            # another role's worktree, its branch, index and files (girsa-verifier's MEDIUM 1 on
            # notes/PLAN-PROTECTED-REFS.md: a reset there moved its branch, a `checkout --detach` left it no one's);
            # `merge --ff-only` moves its branch too, as in a pin
            leaves = _leaves_it(verb, rest, command, masked, m, _git_trees(command, masked, m, cwd))
            owner = next((o for o in map(worktree_owner, _git_trees(command, masked, m, cwd)) if o and o != role), None)
            if owner and not (leaves and verb != "merge"):
                return (f"refused by the role guard [others-worktree]: `git {verb}` would change {owner}'s worktree - its branch, index "
                        f"and files are its own (and the operator's, on the reviewer's word); work in your own "
                        f"worktree, or {ask(owner)}" + no_role)
            if leaves:
                continue
            if any(map(main_tree, _git_trees(command, masked, m, cwd))):
                return (f"refused by the role guard [main-tree]: `git {verb}` would change the main tree or a root the "
                        "project lists, which are the operator's alone - work in your worktree or a copy and land with `git "
                        f"merge --ff-only`, or {ask(OPERATOR, 'a HANDOFF')}" + no_role)
    sets = SETS_AGENT.search(masked)
    sets = sets.group(1) if sets else _sets_agent(command, masked)
    if sets:
        why = ("land.py sets it on its own merge alone, the token by which the ref hook lets main move"
               if sets == "MISHMERET_LANDING" else
               "the session's start sets it to the session's role, and land.py lands as that role")
        return (f"refused by the role guard [role-variable]: a command may not set {sets} - {why}" + no_role)
    # land.py and board.py found by the word reader (notes/PLAN-WRAPPER-HOLE.md item 4a): quoted, split by quotes, a
    # variable the command sets or one inside its path, its verb quoted too
    for at, verb, words in _calls(command, masked, "land.py"):
        if verb not in LAND_AS_ROLE:
            continue
        here = _dir_before(command, masked, at, cwd)
        # land.py runs git where this hook cannot see it: a Mishmeret session's commit reached Girsa this way (d87aa497)
        repo = foreign_tree(here)
        if repo:
            return foreign_refusal(repo)
        named = words[0] if words else ""
        if named != role:
            return (f"refused by the role guard [land-role]: `land.py {verb}` names the role {named or '(none)'}, and this session "
                    f"is {role} - a role commits and lands only as itself" + no_role)
        # ITS BOARD IS THE LIVE ONE (mishmeret-architect's condition 1, #499): land.py reads the verifier's verdict and
        # takes the hold on the Board config.load names, and a MISHMERET_<FIELD> the command sets is read over every
        # field - a scratch Board holding a typed READY TO LAND row let code land with no verifier's verdict
        moved = _land_moved(land_sets, here)
        if moved and project_tree(here):
            return (f"refused by the role guard [land-board]: `land.py {verb}` with {moved} set in the same command would read "
                    "its verdict and its hold from another config than the project's - land with the project's own; a "
                    "rehearsal runs in a copy" + no_role)
        if verb == "commit" and role != OPERATOR and main_tree(here):
            return ("refused by the role guard [land-main-tree]: `land.py commit` in the main tree is the operator's alone - commit in "
                    "your worktree and land with `land.py land`" + no_role)
        owner = worktree_owner(here)
        if verb == "commit" and role != OPERATOR and owner and owner != role:
            return (f"refused by the role guard [others-branch]: `land.py commit` here commits onto {owner}'s branch, in its worktree - "
                    "commit in your own" + no_role)
    # A VERDICT ON THE BOARD LETS CODE LAND (notes/PLAN-TEST-AUDIT-CODE.md item 7; mishmeret-architect's condition 6):
    # board.py's as_self reads the environment, which `env -u` empties, so `send` and `ask` naming another role than
    # the session's - from the hook input - are refused here, as land.py's are; its other verbs are not (an inbox read
    # or a hold as another role is common, the architect measured). `miss` too (notes/PLAN-MISS-ROWS.md, the verifier's
    # MEDIUM 1): a row about a role's conduct is written only as oneself, as a verdict is
    for at, verb, words in _calls(command, masked, "board.py"):
        # the words as the shell gives them (mishmeret-verifier's #442 MEDIUM 1: "--role", --ro\le, $R found in the
        # mask were none), so a quoted text stays one word and its `--role X` is no option (V172 NIT 1); $'--role' too
        if verb not in ("send", "ask", "miss"):
            continue
        named = [w[len("--role="):] if w.startswith("--role=") else nxt
                 for w, nxt in zip(words, words[1:] + [""]) if w == "--role" or w.startswith("--role=")]
        other = next((n for n in named if n != role), None)
        if other is not None:
            return (f"refused by the role guard [land-role]: `board.py {verb}` names the role {other or '(none)'}, "
                    f"and this session is {role} - a role sends, asks and writes a miss only as itself (a verifier's "
                    f"verdict on the Board lets code land)" + no_role)
    return None


NO_ROLE = "a session with no role"

# A REHEARSAL COPY IS OF THE MAIN CLONE, NEVER OF A WORKTREE (LANES.md; 2026-10-02: a worktree's .git is a file pointing
# into the main repository, so a copy of it shares that worktree's index and HEAD - girsa-verifier's `git checkout <rev>
# -- tests/` in such a copy staged into its worktree; the reviewer's sweep for missing gates, 2026-10-27). Refused for
# every role: a recursive `cp` whose source is a linked worktree's top folder (a `.git` that is a file).
CP = re.compile(BOUNDARY + PREFIX + r"(?:\S*/)?cp(?=\s)([^;&|\n]*)", re.M, needs="cp")


def _home_as_tilde(path):
    home = os.path.expanduser("~")
    return "~" + path[len(home):] if path == home or path.startswith(home + os.sep) else path


@_twice
def copy_refusal(command, cwd, is_worktree=lambda p: os.path.isfile(os.path.join(p, ".git"))):
    """None, or the reason to refuse a recursive copy of a linked worktree."""
    masked = mask(command)
    for m in _found(CP, command, masked):
        words = command[m.start(1):m.end(1)].split()
        opts = [w for w in words if w.startswith("-")]
        paths = [w for w in words if not w.startswith("-")]
        if not any(o in ("--recursive", "--archive") or (not o.startswith("--") and set(o[1:]) & {"R", "r", "a"})
                   for o in opts):
            continue
        here = _dir_before(command, masked, m.start(), cwd)
        for src in paths[:-1]:
            path = os.path.join(here, _expand(_unquote(src), command[:m.start(1)]))    # an assignment may lead it
            if is_worktree(path.rstrip("/") or "/"):
                return (f"refused by the role guard [worktree-copy]: `cp` of {src}, a linked worktree - its .git is a file pointing "
                        "into the main repository, so git in the copy changes that worktree; "
                        f"a rehearsal copies the main clone: `cp -c -R {_home_as_tilde(HOOK_REPO)} <copy>`")
    return None


# THE EDIT TOOL, NOT THE SHELL (notes/PLAN-EVERY-TOOL.md, item 5; the reviewer's Q4, 2026-11-27: every role, a file git
# tracks in a guarded tree). A file changed by `sed -i` is no file tool's call: the main tree's and a pin's rules, a
# project's draft check and the Edit tool's read-before-edit never see it. Refused for every role, the operator too: an
# in-place edit - sed or gsed with -i, -I or --in-place, perl or ruby with -i, by any path to the program - of a file
# git tracks in a guarded tree, or, where it cannot name the file (xargs, a variable the command does not set, a
# substitution), run from such a tree (girsa-architect's Q-C). A scratch file, or one git does not track, is not
# refused. `bash -c "..."`'s argument is read as a command (girsa-verifier's NOTE 2 on 040eb11). AN INTERPRETER'S
# INLINE WRITE too (notes/PLAN-A12-GAPS.md item 3, the operator's #142; the reviewer's Board #43 A at its counted
# cost): python, perl, ruby or node fed `-c`/`-e` or a heredoc whose text opens a file for writing - its path a
# literal, or a name bound once to one. Not read: a whole-file write (a redirect, tee, cp, `cat >`), `awk -i inplace`,
# find's -exec, a script file's own write, a path built in code or an unread name; a subshell's `(cd DIR; sed -i
# ...)` is judged by the folder before it (`_dir_before`, as copy_refusal's).
REDIRECT = re.compile(r"\d*(?:>>?|<<?|&>>?)&?")                              # a redirect's word, its target attached or not
# a command's words are shell words, so a subshell's `)` ends them (`(python3 tools/x.py)`); each pattern is a lookahead,
# so a `$( )` inside another command's words is read too (`x=$(python3 tools/x.py)`, `echo $(grep -r t ~/.config)`) -
# mishmeret-verifier's V134 MEDIUM 1
# a redirect is one of them too, read and then dropped (`_no_redirects`): `grep -r t 2>/dev/null ~/.config` (V134 round)
# The in-place and hand-over rules read them so too (notes/PLAN-A12-GAPS.md item 7, V148 MEDIUM 1): to the line's end,
# a closing `)` or backtick stayed on the last word (`(rm ~/Downloads/f)`) and a quoted script's newline ended the words
# before its file (a multi-line `sed -i '' '1i\`)
ARGS = r"((?:[ \t]+(?:" + REDIRECT.pattern + r"[ \t]*)?" + WORD + r")*)"
ARG_LETTERS = {"sed": "efl", "perl": "eEMmIFxCdD", "ruby": "eEIrCxFKW"}     # a cluster's letter that takes the rest
SCRIPT_LETTERS = {"sed": "ef", "perl": "eE", "ruby": "e"}                    # the code itself, not a file to edit


AWK_ARGS = ("-f", "-v", "-F", "-i", "-l", "-E", "--file", "--assign", "--field-separator", "--include", "--load",
            "--exec")


def _awk_in_place_files(words):
    """gawk's `-i inplace` (notes/PLAN-A12-GAPS.md item 4: 0 on the record of both projects, so it joins [in-place]):
    the files it edits - its words after the program text (or every one, with -f) - or None when not in place."""
    inplace, files, program, k = False, [], False, 0
    while k < len(words):
        w = words[k]
        if w in ("-i", "--include") and words[k + 1:k + 2] == ["inplace"]:
            inplace = True
            k += 1
        elif w in ("-iinplace", "--include=inplace"):
            inplace = True
        elif w in AWK_ARGS:
            program = program or w in ("-f", "--file", "-E", "--exec")
            k += 1
        elif not w.startswith("-") or w == "-":
            if program:
                files.append(w)
            program = True
        k += 1
    return files if inplace else None


def _in_place_files(prog, words):
    """None when `words` (the program's, quotes off) edit nothing in place; else the words that name its files."""
    in_place, files, script, take = False, [], False, None
    for w in words:
        if (r := REDIRECT.match(w)) or take == "redirect":
            take = "redirect" if r and r.end() == len(w) else None     # `>` alone: its target is the next word
            continue
        if take == "suffix" and not (w == "" or w.startswith(".")):
            take = None                         # GNU sed's bare -i: the word is its code or a file
        if take:                                # the word an option before it takes
            script, take = script or take == "script", None
            continue
        if w == "--in-place" or w.startswith("--in-place="):
            in_place = in_place or prog == "sed"
        elif w.startswith("-") and len(w) > 1 and not w.startswith("--"):
            for at, ch in enumerate(w[1:], 1):
                if ch == "i" or (ch == "I" and prog == "sed"):
                    in_place = True
                    if prog == "sed" and w == "-i":     # BSD sed's -i takes the next word as its suffix: '' or .bak
                        take = "suffix"
                    break
                if ch in ARG_LETTERS[prog]:
                    if at == len(w) - 1:
                        take = "script" if ch in SCRIPT_LETTERS[prog] else "arg"
                    elif ch in SCRIPT_LETTERS[prog]:
                        script = True
                    break
        elif not script:
            script = True                       # the first other word is the code (sed) or the script (perl, ruby)
        else:
            files.append(w)
    return files if in_place else None


SUBSTITUTED = re.compile(r"\$\([^()]*\)|`[^`]*`")
FOR_LIST = re.compile(r"\bfor\s+([A-Za-z_]\w*)\s+in\s+([^;\n]*)")


def _loop_words(name, text, masked, at):
    """`name` once for each word of the list a `for VAR in LIST` before `at` gives a variable it holds (each loop
    before it, in order), its `${VAR:?...}` or `${VAR:-...}` read as `$VAR` - else `[name]`. Another variable's default
    stays: `_expand` reads it."""
    names = [name]
    for f in FOR_LIST.finditer(masked[:at]):
        var = re.compile(r"\$(?:\{%s(?::?[-?=][^}]*)?\}|%s(?!\w))" % (f.group(1), f.group(1)))
        listed = _expand(text[f.start(2):f.end(2)], text[:f.start()])
        # a word that cannot be read (`$(git ls-files)`) leaves the name as it is, beside the words that can
        words = [b for w in _split(SUBSTITUTED.sub("$", listed)) for b in _braces(w)] or ["$"]
        names = [x for n in names for x in ([n if "$" in w or UNREAD.search(w) else var.sub(lambda _, w=w: w, n)
                                             for w in words] if var.search(n) else [n])]
    return names


def _tracked(path):
    """None when git does not track `path` (a file) in the repository its folder is in, else (its path from the
    repository's top, True when git takes it as binary) - one `git ls-files --eol` (rule reach 1b's condition 2:
    `i/-text` is git's own judgment of a binary). It raises as _git_dirs does."""
    r = subprocess.run(["git", "-C", os.path.dirname(path), "ls-files", "--eol", "--full-name", "--",
                        os.path.basename(path)], capture_output=True, text=True, timeout=10)
    info, tab, name = r.stdout.partition("\n")[0].partition("\t")
    return (name, info.startswith("i/-text")) if r.returncode == 0 and tab else None


# RULE REACH 1b, A TRACKED FILE IS CHANGED BY THE FILE TOOLS (notes/PLAN-TRACKED-WRITES.md; the architect's design,
# notes/design/tracked-writes-2026-12-18.md): under the config's `guard.tracked_writes` alone (absent: off, as
# today), a text file git tracks in a guarded tree is not rewritten by a redirect, tee, cp and the rest, nor by inline
# Python - the harm on the record is a script's rewrap of four briefs (#997). Its `generated` globs, paths from the
# repository's top, are the files a program writes on purpose: any writer.
TRACKED_WRITES = GUARD.get("tracked_writes")       # absent (config.OPTIONAL): off


def _text_tracked(path, tracked, generated):
    """True when `path` is a file git tracks as text, not under a `generated` glob."""
    known = os.path.isfile(path) and tracked(path)
    return bool(known) and not known[1] and not any(_glob_names(known[0], g) for g in generated)


def tracked_write_refusal(command, cwd, guarded, tracked, generated):
    """None, or the reason to refuse a write of a text file git tracks in a guarded tree by anything but the file
    tools: write_targets' CONTENT, inline Python's readable starts among them (`starts`; its whole paths are the
    in-place rule's EDITS). A name it cannot read is judged by the folder its readable start names; Python's with no
    readable start is let through."""
    how = ("change a tracked file through the Write or Edit tool, which the guard and the file's checks see; a file a "
           "program writes on purpose is listed in the config's `guard.tracked_writes.generated`")
    for prog, kind, path in write_targets(command, cwd, starts=True):
        if kind != CONTENT:
            continue
        if (u := UNREAD.search(path)):
            folder = os.path.dirname(path[:u.start()])
            if guarded(folder):
                return (f"refused by the role guard [tracked-write]: {_said(prog)} writes a file whose name this guard "
                        f"cannot read whole ({_home_as_tilde(path)}), in a guarded tree - {how}")
            continue
        for p in ([path] if prog == A_REDIRECT else glob.glob(path) or [path]):
            if guarded(os.path.dirname(p)) and _text_tracked(p, tracked, generated):
                return (f"refused by the role guard [tracked-write]: {_said(prog)} writes {_home_as_tilde(p)}, a text "
                        f"file git tracks in a guarded tree - {how}")
    return None


def in_guarded_or_foreign(path):
    """in_guarded_repo, or any tree of a foreign repository: the in-place rule reads one as it reads a guarded tree
    (notes/PLAN-RELATIONSHIPS.md step 5, measure 3: a repository moved from `guard.trees` to `guard.foreign` had lost the
    rule - 9 `sed -i` on the record newly let through)."""
    return in_guarded_repo(path) or bool(foreign_tree(path))


@_twice
def inplace_refusal(command, cwd, guarded=in_guarded_or_foreign, tracked=_tracked, listed=None):
    """None, or the reason to refuse an in-place edit of a file git tracks in a guarded tree: an in-place editor's (sed,
    perl or ruby -i) or an interpreter's inline write (notes/PLAN-A12-GAPS.md item 3) - write_targets' EDITS; and,
    under `guard.tracked_writes` (`listed`, else the config's), tracked_write_refusal - its `generated` files take any
    writer, an in-place one too."""
    listed = TRACKED_WRITES if listed is None else listed
    generated = tuple((listed or {}).get("generated", ()))
    for prog, kind, path in write_targets(command, cwd):
        if kind != EDITS:
            continue
        # a name it cannot read whole is judged by the folder its readable start names (`$S/x$i.txt` the scratch
        # folder S is; `"$f"` the folder it runs in); xargs's or no name at all, by that folder
        if (u := UNREAD.search(path)):
            if guarded(os.path.dirname(path[:u.start()])):
                return (f"refused by the role guard [in-place]: `{prog}` edits files in place that this guard cannot "
                        "name, in a guarded tree - change a tracked file through the Edit tool, which the guard and "
                        "the file's checks see; a scratch copy may be edited by any means")
            continue
        for p in glob.glob(path) or [path]:
            if os.path.isfile(p) and guarded(os.path.dirname(p)) and (known := tracked(p)) \
                    and not any(_glob_names(known[0], g) for g in generated):
                return (f"refused by the role guard [in-place]: `{prog}` edits {_home_as_tilde(p)} in place, a file "
                        "git tracks in a guarded tree - change it through the Edit tool, which the guard and the "
                        "file's checks see; a scratch copy may be edited by any means")
    return tracked_write_refusal(command, cwd, guarded, tracked, generated) if listed is not None else None


# THE REVIEWER'S FILES IN A HAND-OVER FOLDER (message #66, the Board #34: "A - A link may be re-pointed or removed by any
# role"; notes/PLAN-DOWNLOADS.md). The roles hand the reviewer a file as a link in ~/Downloads to a draft in their own
# tree, and re-point it at each revision (158 `ln -sf` on the record); a file or a folder there is the reviewer's.
# Refused for every role, the operator too, in a folder of the config's `guard.handover`: a NAME changed - made over,
# moved or removed (ln, mv, rm, unlink, rmdir) - that is now a file or a folder, not followed, or that is a hand-over
# folder or a folder holding one; CONTENT written (cp, install, rsync, tee, a redirect, curl -o or -O, wget -O, an
# in-place sed, perl or ruby - _in_place_files' files - and truncate: V94 LOW 1; and the file tools) where it lands,
# links followed, on a file or a folder already there - a recursive copy merging into a
# folder there too (V90 LOW 1); rsync --delete into one. A link's name, a new name and every read pass. A name the
# guard cannot read, its readable start in such a folder, is refused. Not read: find -delete or -exec, unzip -o or tar
# -x into it, xargs, an interpreter's or a script's own writes, ditto, dd, wget with no -O (it makes `<name>.1`).
HANDOVER = tuple(os.path.realpath(os.path.expanduser(f)) for f in GUARD.get("handover", ()))  # absent: none
HANDOVER_PROG = re.compile(BOUNDARY + "(" + PREFIX + r")(?:\S*/)?(ln|cp|install|rsync|mv|rm|unlink|rmdir|tee|curl|wget"
                           r"|g?sed|perl|ruby|g?awk|truncate|find|dd)(?=\s)" + ARGS, re.M,
                           needs="ln cp install rsync mv rm unlink tee curl wget sed perl ruby awk truncate find dd")
REDIRECT_TO = re.compile(r"(?:&>>?|>>|>\||(?<![<>&=-])>)(?!&)[ \t]*(" + WORD + ")")
NAMES, CONTENT = "names", "content"
OPT_ARGS = {"cp": "t", "mv": "t", "ln": "t", "install": "tmogS", "rsync": "eTf", "curl": "oHdXAeburTwFKxEmyYzCQ",
            "wget": "aoeOPTtUwYQ", "truncate": "sr"}


def _within(path, folders):
    """The hand-over folder `path` (links followed) is, or is in - or None."""
    return next((f for f in folders if path == f or path.startswith(f + os.sep)), None)


def _name_refusal(prog, path, folders):
    """A NAME `prog` changes: refused when it is now a file or a folder in a hand-over folder, or holds one."""
    real = os.path.realpath(path)
    held = next((f for f in folders if os.path.lexists(path) and not os.path.islink(path)     # a link's name is its own
                 and (f == real or f.startswith(real.rstrip(os.sep) + os.sep))), None)
    if held:
        return (f"refused by the role guard [handover]: `{prog}` would remove or move {_home_as_tilde(path)}, which is or "
                f"holds the hand-over folder {_home_as_tilde(held)} - the reviewer's (the config's `guard.handover`)")
    folder = _within(os.path.realpath(os.path.dirname(path.rstrip(os.sep)) or os.sep), folders)
    try:
        kind = os.lstat(path).st_mode       # a trailing / follows a link: `rm -r link/` is the folder it points to
    except OSError:
        return None
    if folder and not stat.S_ISLNK(kind):
        return (f"refused by the role guard [handover]: `{prog}` would change {_home_as_tilde(path)}, a "
                f"{'folder' if stat.S_ISDIR(kind) else 'file'} in {_home_as_tilde(folder)} - a file or folder there is "
                "the reviewer's (the config's `guard.handover`); a link there may be re-pointed or removed, and a new "
                "name made; copy "
                "a download out with `cp`, the file staying")
    return None


def content_refusal(prog, path, folders=None):
    """CONTENT written at `path`: refused where it lands, links followed, on a file or a folder in a hand-over folder."""
    folders = HANDOVER if folders is None else folders
    real = os.path.realpath(path)
    folder = _within(real, folders)
    if folder and os.path.exists(real):
        return (f"refused by the role guard [handover]: `{prog}` would write into {_home_as_tilde(real)}, "
                f"{'a folder' if os.path.isdir(real) else 'a file'} already in {_home_as_tilde(folder)}"
                f"{' (through the link ' + _home_as_tilde(path) + ')' if real != os.path.abspath(path) else ''} - a file "
                "or folder there is the reviewer's (the config's `guard.handover`); write a new name, or re-point a link")
    return None


def _args(prog, words):
    """(options, path words) of `prog`'s words, an option's argument kept with it, a redirect and its target dropped."""
    opts, paths, take, ended = [], [], False, False
    for w in words:
        if (r := REDIRECT.match(w)) or take == "redirect":
            take = "redirect" if r and r.end() == len(w) else False
        elif take:
            opts[-1] += " " + w
            take = False
        elif w == "--" and not ended:
            ended = True
        elif w.startswith("-") and len(w) > 1 and not ended:
            opts.append(w)
            letters = OPT_ARGS.get(prog, "")
            take = (not w.startswith("--") and w[-1] in letters) or (w.startswith("--") and "=" not in w and w in (
                "--target-directory", "--output", "--output-document", "--exclude", "--include", "--rsh", "--mode"))
        else:
            paths.append(w)
    return opts, paths


def _opt(opts, short, long):
    """The argument of `-<short>` or `--<long>` in `opts` (attached, `=`, or the next word), or None."""
    for o in opts:
        head, _, rest = o.partition(" ")
        if long and (head == long or head.startswith(long + "=")):
            return rest or head.partition("=")[2]
        if short and not head.startswith("--") and short in head[1:]:
            after = head[head.index(short, 1) + 1:]
            return after or rest
    return None


def _landing(prog, opts, paths, here):
    """[(kind, path)] the copy, link or move changes: its destination's name or content, a folder taking each source's
    base name; mv's sources too; a source ending in / (BSD cp -R, rsync) judged by each name it holds."""
    target = _opt(opts, "t", "--target-directory") if prog in ("cp", "mv", "ln", "install") else None
    srcs = paths if target else paths[:-1]
    dest = target or (paths[-1] if len(paths) > 1 else ".")
    if prog == "ln" and len(paths) == 1 and not target:
        srcs = paths
    dest = os.path.join(here, dest)
    kind = CONTENT if prog in ("cp", "install", "rsync") else NAMES
    plain = prog == "ln" and any(not o.startswith("--") and set(o[1:]) & {"n", "h", "T"} or o == "--no-dereference"
                                 for o in opts)
    out = [(NAMES, os.path.join(here, s)) for s in srcs] if prog == "mv" else []
    into = os.path.isdir(dest) and not (plain and os.path.islink(dest)) or target
    for s in srcs:
        base = os.path.basename(s.rstrip("/"))
        if into:
            out.append((kind, os.path.join(dest, base)))
        else:
            out.append((kind, dest))
        source = os.path.join(here, s)
        if kind == CONTENT and s.endswith("/") and os.path.isdir(source):
            out += [(kind, os.path.join(dest, n)) for n in os.listdir(source)]
    return out


# ONE READER OF WRITE TARGETS (notes/PLAN-A12-GAPS.md item 1, mishmeret-architect's condition 8): each path a command
# writes and how - a NAME changed (rm, unlink, rmdir, mv's source and target, ln, find -delete, `git worktree
# remove|move`), CONTENT written (cp, install, rsync, tee, truncate, a redirect, curl -o, wget -O, dd of=), EDITS (an
# in-place editor's files, an interpreter's inline write - the in-place rule reads these alone), or DELETES (rsync
# --delete's destination, the names under it its source lacks). The hand-over, in-place and pin rules each judge them.
# A name it cannot read stays in the path (UNREAD finds it): xargs's names, and an in-place editor naming no file, as
# the folder the command runs in (`$xargs`, `$unnamed`).
EDITS, DELETES = "edits", "deletes"
A_REDIRECT = "a redirect"
INTERPRETER = re.compile(BOUNDARY + "(" + PREFIX + r")(?:\S*/)?(python[\d.]*|perl|ruby|node)(?=\s)" + ARGS, re.M,
                         needs="python perl ruby node")
CODE_FLAGS = {"perl": ("-e", "-E"), "ruby": ("-e",), "node": ("-e", "--eval", "-p", "--print")}


def _heredoc_body(text, at):
    """The body of the heredoc opened at `at`: from the line after its own, past the bodies of those opened before it on
    that line, to its tag alone on a line."""
    eol = text.find("\n", at)
    if eol < 0:
        return ""
    j = eol + 1
    for h in HEREDOC.finditer(text, text.rfind("\n", 0, at) + 1, eol):
        end = re.compile(r"^\s*%s\s*$" % re.escape(h.group(2)), re.M).search(text, j)
        if h.start() == at:
            return text[j:end.start() if end else len(text)]
        j = end.end() if end else len(text)
    return ""


def interpreter_texts(command, masked):
    """Each (program, its inline code, where it starts) - python fed `-c` or a heredoc (`python3 - <<'EOF'`), perl and
    ruby `-e`, node `-e`/`--eval`/`-p`, or any of them a heredoc with no script named (A12's condition 9: the one
    finder; the guard keys landed without one). A script file it runs is not read."""
    out = []
    for m in _found(INTERPRETER, command, masked):
        prog, span = m.group(2), command[_after_name(command, m):m.end(3)]
        words, codes, script, k = _split(span), [], False, 0
        python = prog.startswith("python")
        while k < len(words):
            w = words[k]
            short = w.startswith("-") and not w.startswith("--") and len(w) > 1
            if python and (w == "-c" or (short and w.endswith("c"))):
                codes += words[k + 1:k + 2]
                break
            if not python and (w in CODE_FLAGS[prog] or (prog == "perl" and short and w[-1] in "eE")):
                codes += words[k + 1:k + 2]     # perl's -ne, -pe: the cluster's last letter takes the code
                k += 2
                continue
            if not (w == "-" or w.startswith(("-", "<")) or REDIRECT.match(w)):
                script = True                   # a script file: its own writes are not read
                break
            k += 1
        here = HEREDOC.search(command, m.start(3), m.end(3))
        if not codes and not script and here:
            codes.append(_heredoc_body(command, here.start()))
        # where its program starts: an assignment PREFIX took into the match (`V=<folder>` on the line before) is read
        out += [(prog, code, m.start(2)) for code in codes if code]
    return out


PY_OPENERS = ("io", "codecs", "builtins", "os")


def _py_parse(text):
    """Python `text`'s tree, or None when it does not parse."""
    try:
        with warnings.catch_warnings():         # a text's own escapes warn on stderr, which the hook keeps clean
            warnings.simplefilter("ignore")
            return ast.parse(text)
    except (SyntaxError, ValueError):
        return None


def _py_write_nodes(tree):
    """The path expression of each call in `tree` that opens a file for writing: open(p, 'w'|'a'|'x'|'+' ...),
    Path(p).open('w'), .write_text, .write_bytes."""
    for n in ast.walk(tree):
        if not isinstance(n, ast.Call):
            continue
        f, mode, path = n.func, None, None
        kw = {k.arg: k.value for k in n.keywords}
        if isinstance(f, ast.Attribute) and f.attr in ("write_text", "write_bytes"):
            path, mode = f.value, "w"
        elif (isinstance(f, ast.Name) and f.id == "open") or (
                isinstance(f, ast.Attribute) and f.attr == "open"
                and isinstance(f.value, ast.Name) and f.value.id in PY_OPENERS):
            path = n.args[0] if n.args else kw.get("file")
            mode = n.args[1] if len(n.args) > 1 else kw.get("mode")
        elif isinstance(f, ast.Attribute) and f.attr == "open":                     # Path(p).open('w')
            path = f.value
            mode = n.args[0] if n.args else kw.get("mode")
        if isinstance(mode, ast.Constant) and isinstance(mode.value, str):
            mode = mode.value
        if path is not None and isinstance(mode, str) and set(mode) & set("wax+"):
            yield path


def _py_writes(text):
    """The paths Python `text` opens for writing (_py_write_nodes) that it reads whole (_py_write_starts' complete
    ones): a literal, each value a name is given, an f-string, `+`, `/` or os.path.join of such - every project's
    (the architect's condition 5, #1443: one reader, many rules)."""
    return [t for t, complete in _py_write_starts(text) if complete]


def _py_values(node, given, depth=0):
    """[(text, complete)] a Python path expression can name - each value a name is given, an f-string's, `+`'s, `/`'s,
    `%`'s or os.path.join's parts read in turn up to the first it cannot read (complete False) - or None when it has
    no readable start (sys.argv[N], os.environ[...], a call's value, a loop's variable)."""
    if depth > 6:
        return None
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return [(node.value, True)]
    if isinstance(node, ast.Name):
        values = given.get(node.id, ())
        out = [v for x in values if x is not None for v in (_py_values(x, given, depth + 1) or [])]
        if None in values:      # also stored by a loop, `+=`, a parameter: its assignments are readable starts alone
            out = [(t, False) for t, _ in out]
        return out or None
    if isinstance(node, ast.JoinedStr):
        return _py_concat([p if isinstance(p, ast.Constant) else p.value for p in node.values], given, depth)
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
        return _py_concat([node.left, node.right], given, depth)
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Div):                  # Path("notes") / "x.md"
        return _py_concat([node.left, ast.Constant("/"), node.right], given, depth)
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Mod) and isinstance(node.left, ast.Constant) \
            and isinstance(node.left.value, str):
        return [(node.left.value.split("%")[0], False)]
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
        f = node.func
        if f.attr == "join" and isinstance(f.value, ast.Attribute) and f.value.attr == "path":
            parts = []
            for i, a in enumerate(node.args):
                parts += ([ast.Constant("/")] if i else []) + [a]
            return _py_concat(parts, given, depth)
        if f.attr == "expanduser" and not node.args:                                   # Path('~/x').expanduser()
            vs = _py_values(f.value, given, depth + 1)
            return [(os.path.expanduser(t), c) for t, c in vs] if vs else None
    if isinstance(node, ast.Call) and len(node.args) == 1 and not node.keywords:
        f = node.func
        name = f.attr if isinstance(f, ast.Attribute) else f.id if isinstance(f, ast.Name) else None
        if name in ("Path", "PurePath", "PosixPath", "str", "abspath", "realpath", "expanduser"):
            vs = _py_values(node.args[0], given, depth + 1)
            return [(os.path.expanduser(t) if name == "expanduser" else t, c) for t, c in vs] if vs else None
    return None


def _py_concat(parts, given, depth):
    outs = [("", True)]
    for p in parts:
        vs = _py_values(p, given, depth + 1)
        nxt = []
        for t, c in outs:
            if not c:
                nxt.append((t, c))
            elif vs is None:
                nxt.append((t, False))
            else:
                nxt += [(t + u, cu) for u, cu in vs]
        outs = nxt[:16]
    return outs if any(t for t, _ in outs) or all(c for _, c in outs) else None


def _py_write_starts(text):
    """[(text, complete)] each path Python `text` opens for writing can name (_py_values), each name read as every
    value it is given (rule reach 1b's (ii), the verifier's measured reading in #1437): the complete ones are
    `_py_writes`', every project's; a readable start (complete False) is judged by its folder under
    `guard.tracked_writes` alone (write_targets' `starts`)."""
    tree = _py_parse(text)
    if tree is None:
        return []
    given, plain = {}, set()
    for n in ast.walk(tree):
        if isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name):
            given.setdefault(n.targets[0].id, []).append(n.value)
            plain.add(id(n.targets[0]))
    for n in ast.walk(tree):            # a loop's, `+=`'s or an unpacked store: a value it cannot read (a parameter is
        if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store) and id(n) not in plain:     # its function's own)
            given.setdefault(n.id, []).append(None)
    return [v for node in _py_write_nodes(tree) for v in (_py_values(node, given) or [])]


QUOTED_PATH = r"""(?:'([^']*)'|"([^"]*)"|\$?(\w+))"""
OTHER_WRITES = {
    "perl": (re.compile(r"\bopen\s*\(?\s*(?:my\s+)?[\$\w]+\s*,\s*(['\"])\s*(?:\+?>>?|\+<)\s*\1\s*,\s*" + QUOTED_PATH),
             re.compile(r"\bopen\s*\(?\s*(?:my\s+)?[\$\w]+\s*,\s*(['\"])\s*(?:\+?>>?|\+<)\s*([^'\"\s][^'\"]*)\1"),
             re.compile(r"(?:\bmy\s+)?\$(\w+)\s*=(?!=)\s*(['\"])([^'\"]*)\2")),
    "ruby": (re.compile(r"\b(?:File|IO)\.(?:write|binwrite)\(\s*" + QUOTED_PATH),
             re.compile(r"\bFile\.open\(\s*" + QUOTED_PATH + r"\s*,\s*['\"][^'\"]*[wa+]"),
             re.compile(r"(?:^|[;\s])(\w+)\s*=(?!=)\s*(['\"])([^'\"]*)\2")),
    "node": (re.compile(r"\.(?:writeFileSync|appendFileSync|writeFile|appendFile)\(\s*" + QUOTED_PATH),
             None, re.compile(r"\b(?:const|let|var)\s+(\w+)\s*=\s*(['\"`])([^'\"`]*)\2")),
}


def _other_writes(prog, text):
    """The literal paths perl, ruby or node `text` writes, a name bound once to a literal read as it."""
    first, second, binding = OTHER_WRITES[prog]
    bound = {}
    for b in binding.finditer(text):
        bound[b.group(1)] = None if b.group(1) in bound else b.group(3)
    out = []
    for pattern in (first, second):
        for w in (pattern.finditer(text) if pattern else ()):
            groups = w.groups()[-3:] if pattern is not OTHER_WRITES["perl"][1] else (w.group(2), None, None)
            literal = next((g for g in groups[:2] if g is not None), None)
            path = literal if literal is not None else bound.get(groups[2]) if groups[2] else None
            if path:
                out.append(path)
    return out


# CHECK.PY'S LOG (notes/PLAN-CHECK-WRAPPER-HOLE.md item 5; the review's LOW 3 on 97cd24c): check.py truncates it, a
# write no rule had read. Each runner in a statement's lead (as `_leads` finds env there), its words before its `--`
RUN_WORDS = re.compile(r"(?<!\S)(" + _RUN_HEAD + r")((?:\s+(?!--(?![^\s;&|()<>]))" + WORD + r")*)\s+--(?![^\s;&|()<>])")


def _check_logs(command, masked):
    """(where its statement starts, its LOG as written) for each check.py a statement's lead runs, its words read as
    check.py's main reads them: `[LOG] [-n N]`; another runner's words are its own (`slots.py run`)."""
    for start, at, _, _, tx, jn in _segments(command, masked):
        at -= start
        k = at + len(jn[at:]) - len(jn[at:].lstrip())
        lead = re.match(PREFIX, jn[k:]).group(0)
        for r in RUN_WORDS.finditer(lead):
            if not re.search(r"(?:^|[\s/.]|-[bBdEiIOPqRsSuvx]*m)check(?:\.py)?$", r.group(1).rstrip()):
                continue
            i, j = k + r.start(2), k + r.end(2)
            head = _shell_words(tx[i:j], jn[i:j])
            if len(head) >= 2 and head[-2] == "-n" and head[-1].isdigit():
                head = head[:-2]
            if len(head) == 1 and not head[0].startswith("-"):
                yield start, head[0]


def write_targets(command, cwd, starts=False):
    """Each (program, kind, path) `command` writes, from `cwd`: the reader every write rule judges (the comment
    above). `starts`: with inline Python's readable starts too, CONTENT ending `$unread` - the tracked-write rule's
    alone (rule reach 1b's policy, the architect's condition 5)."""
    command = dashed(command)       # `git-worktree move` is `git worktree move`: [pin] reads it here (#1707 MEDIUM 2)
    masked = mask(command)
    for m in _found(HANDOVER_PROG, command, masked):
        prog = m.group(2)
        here = _dir_before(command, masked, m.start(), cwd)
        words = []
        for w in _split(command[_after_name(command, m):m.end(3)]):
            words += _loop_words(w, command, masked, m.start()) if "$" in w else [w]
        words = [_expand(w, command[:m.start(3)]) for w in words]
        editor = prog.lstrip("g") if prog.lstrip("g") in ARG_LETTERS or prog.lstrip("g") == "awk" else None
        if editor:                              # sed, perl, ruby, awk: only the files an in-place edit names
            files = _awk_in_place_files(words) if editor == "awk" else _in_place_files(editor, words)
            if files is None:
                continue
            for p in files or ["$unnamed"]:
                yield editor, EDITS, os.path.join(here, p)
            if "xargs" in m.group(1).split():
                yield editor, EDITS, os.path.join(here, "$xargs")
            continue
        if "xargs" in m.group(1).split():       # `... | xargs rm`: its names come from its input, unread
            kind = NAMES if prog in ("rm", "unlink", "rmdir", "mv", "find") else CONTENT
            yield prog, kind, os.path.join(here, "$xargs")
        opts, paths = _args(prog, words)
        if prog in ("rm", "unlink", "rmdir"):
            changed = [(NAMES, p) for p in paths]
        elif prog in ("tee", "truncate"):
            changed = [(CONTENT, p) for p in paths]
        elif prog == "find":                    # -delete removes names under each starting folder
            starts = []
            for w in words:
                if w.startswith(("-", "(", "!")):
                    break
                starts.append(w)
            changed = [(NAMES, p) for p in starts or ["."]] if "-delete" in words else []
        elif prog == "dd":
            changed = [(CONTENT, w[3:]) for w in words if w.startswith("of=")]
        elif prog == "curl":
            out = _opt(opts, "o", "--output")
            urls = [p for p in paths if "://" in p]
            remote = any(not o.startswith("--") and "O" in o[1:] or o.startswith("--remote-name") for o in opts)
            header = any(not o.startswith("--") and "J" in o[1:] or o == "--remote-header-name" for o in opts)
            changed = [(CONTENT, out)] if out else []
            if remote and header:
                changed.append((CONTENT, "$header"))                            # the server names it: unreadable
            elif remote:
                changed += [(CONTENT, os.path.basename(u.split("?")[0].rstrip("/"))) for u in urls]
        elif prog == "wget":
            out = _opt(opts, "O", "--output-document")
            changed = [(CONTENT, out)] if out and out != "-" else []
        else:
            if prog == "rsync" and paths and any(o.startswith("--delete") or o.startswith("--del ") or o == "--del"
                                                 for o in opts):
                yield prog, DELETES, os.path.join(here, paths[-1])
            changed = _landing(prog, opts, paths, here)
        for kind, path in changed:
            yield prog, kind, os.path.join(here, path)
    for prog, code, at in interpreter_texts(command, masked):     # item 3: an interpreter's inline write
        here = _dir_before(command, masked, at, cwd)
        for path in (_py_writes(code) if prog.startswith("python") else _other_writes(prog, code)):
            yield prog, EDITS, os.path.join(here, _expand(path, command[:at]) if "$" in path else path)
        for t, complete in (_py_write_starts(code) if starts and prog.startswith("python") else ()):
            if not complete:
                yield prog, CONTENT, os.path.join(here, _expand(t, command[:at]) if "$" in t else t) + "$unread"
    for m in _found(GIT, command, masked):      # `git worktree remove|move <path>`: the worktree's name
        verb = _word(command[m.start(2):m.end(2)])
        if verb != "worktree":
            continue
        _, _, rest = _parse(_git_words(command, masked, m), verb)
        names = [w for w in rest if w != "--"]
        if names[:1] in (["remove"], ["move"]) and len(names) > 1:
            for where in _git_trees(command, masked, m, cwd):
                yield f"git worktree {names[0]}", NAMES, os.path.join(where, _expand(names[1], command[:m.start()]))
    for m in REDIRECT_TO.finditer(masked):
        name = _expand(_word(command[m.start(1):m.end(1)]), command[:m.start()])
        yield A_REDIRECT, CONTENT, os.path.join(_dir_before(command, masked, m.start(), cwd), name)
    for at, log in _check_logs(command, masked):
        yield "check.py", CONTENT, os.path.join(_dir_before(command, masked, at, cwd), _expand(log, command[:at]))
    for m in shell_c(command, masked):          # `bash -c "..."`: its argument is a command
        yield from write_targets(shell_arg(m), _dir_before(command, masked, m.start(), cwd), starts)


def _said(prog):
    return prog if prog == A_REDIRECT else f"`{prog}`"


@_twice
def handover_refusal(command, cwd, folders=None):
    """None, or the reason to refuse a command that changes a file or a folder in a hand-over folder."""
    folders = HANDOVER if folders is None else folders
    if not folders:
        return None
    for prog, kind, path in write_targets(command, cwd):
        if kind == DELETES:
            dest = os.path.realpath(path)
            if _within(dest, folders):
                return (f"refused by the role guard [handover]: `rsync --delete` into {_home_as_tilde(dest)} removes "
                        "the names its source lacks - a file or folder there is the reviewer's (the config's "
                        "`guard.handover`)")
            continue
        if (u := UNREAD.search(path)):
            if _within(os.path.realpath(os.path.dirname(path[:u.start()]) or os.sep), folders):
                return (f"refused by the role guard [handover]: {_said(prog)} names a path in a hand-over folder that "
                        f"the guard cannot read ({_home_as_tilde(path)}) - write the name plainly")
            continue
        for p in ([path] if prog == A_REDIRECT else glob.glob(path) or [path]):
            why = content_refusal(prog, p, folders) if kind != NAMES else _name_refusal(prog, p, folders)
            if why:
                return why
    return None


# A PIN CHANGED BY A COMMAND (notes/PLAN-A12-GAPS.md item 2; mishmeret-architect's conditions 1-4, 10-12; the reviewer's
# Board #43 A), by path, whatever the writer - the file tools' [pin] line drawn for the shell. The pins: TREES' `.pins`
# and the one this guard runs from. CONTENT written into a pin (links followed), or a name inside one: refused to every
# role. A pin itself, `.pins`, or a folder holding it, removed or moved (a NAME: rm, rmdir, unlink, find -delete, xargs,
# mv's source, ln's target, `git worktree remove|move`): the operator's alone, where its config's TREES hold the
# checkout (its prune, #109); every role's, the operator too, under a config holding the checkout foreign or not at all;
# and the pin the guard runs from, no role's - its removal locks the project out, the undo included. A name the guard
# cannot read whole, its readable start in `.pins` or a pin: refused to a non-operator. A removed pin fails closed (the
# shim exits 2). Not read: a pin changed from inside an interpreter (`shutil.rmtree`), a script's own removal.
def _pin_place(path, folders):
    """(`.pins` folder, what `path` is there): "inside" a pin's files, "pin", "pins" (the folder), "holds" (a folder
    holding it) - or (None, None)."""
    for f in folders:
        named, top = _as_named(path, f), path.rstrip(os.sep)
        if named == f:
            return f, "pins"
        if named.startswith(f + os.sep):
            return f, "inside" if os.sep in named[len(f) + 1:] else "pin"
        if _as_named(f, top).startswith(top + os.sep):
            return f, "holds"
    return None, None


@_twice
def pin_command_refusal(command, cwd, role=None):
    """None, or the reason to refuse a command that writes into a pin, or removes or moves one, `.pins`, or a folder
    holding it (the comment above)."""
    folders = pins_folders()
    if not folders:
        return None
    _, running = _running_pin()
    for prog, kind, path in write_targets(command, cwd):
        if (u := UNREAD.search(path)):
            start = os.path.realpath(os.path.dirname(path[:u.start()]) or os.sep)
            folder, place = _pin_place(start, folders)
            # the operator's own prune alone (V150 MEDIUM 1): a name removed in a `.pins` its config's trees hold - not
            # content into a pin, a name inside one, nor a `.pins` held foreign or not at all
            own = role == OPERATOR and kind in (NAMES, DELETES) and place == "pins" and folders[folder]
            if place in ("pins", "pin", "inside") and not own:
                return (f"refused by the role guard [pin]: {_said(prog)} names a path in {_home_as_tilde(start)}, a "
                        "pinned Mishmeret folder, that the guard cannot read - write the name plainly: no role writes "
                        "into a pin, and only the operator of the config whose trees hold it removes one; "
                        f"{ask(OPERATOR)}")
            continue
        for p in ([path] if prog == A_REDIRECT else glob.glob(path) or [path]):
            name = kind in (NAMES, DELETES) and not p.endswith(os.sep)    # a link's own name, not where it points
            real = (os.path.join(os.path.realpath(os.path.dirname(p.rstrip(os.sep)) or os.sep), os.path.basename(p))
                    if name else os.path.realpath(p))
            folder, place = _pin_place(real, folders)
            if not place or (place in ("pins", "holds") and kind not in (NAMES, DELETES)):
                continue
            if kind not in (NAMES, DELETES) or place == "inside":
                return (f"refused by the role guard [pin]: {_said(prog)} would write into {_home_as_tilde(real)}, "
                        "inside a pinned Mishmeret tree - every hook runs its code, so no role, the operator too, "
                        "changes it: a change is a new Mishmeret commit and its own pin")
            if running and (_as_named(running, real.rstrip(os.sep)) + os.sep).startswith(real.rstrip(os.sep) + os.sep):
                return (f"refused by the role guard [pin]: {_said(prog)} would remove or move {_home_as_tilde(real)}, "
                        f"which is or holds {_home_as_tilde(running)}, the pin this guard runs from - with it gone "
                        "every hook fails closed and the undo is refused too; no role, the operator too, removes it")
            if role != OPERATOR or not folders[folder]:
                return (f"refused by the role guard [pin]: {_said(prog)} would remove or move {_home_as_tilde(real)}, "
                        f"which is or holds a pinned Mishmeret tree in {_home_as_tilde(folder)} - "
                        + (f"the operator's ({OPERATOR}) to remove; {ask(OPERATOR)}" if folders[folder] else
                           "a checkout this project holds foreign or not at all, whose pins its own operator removes"))
    return None


# THE PROJECT'S SECRETS AND ITS GATED SCRIPTS (the reviewer's "plan role-guards"; notes/PLAN-GUARD-KEYS.md - the first
# project's spaceship CLI; mishmeret-architect's answer, conditions 1-7). `guard.sensitive_paths`: files no session
# reads or writes - a role, a subagent, a session with no role - by the file tools (pi's `read` among them), Grep (its
# folder holding one) and Glob (its pattern naming one), or a command naming one anywhere in its text, an interpreter's
# and a mention's too: `~`, $HOME, ${HOME} or the absolute spelling, a glob word, or a name read against the folder the
# command runs in. Matched by the file - st_dev and st_ino, links followed (this Mac's volume ignores case:
# `~/.CLAUDE.JSON` is the file) - and a name that does not exist case-folded. A folder holding one, only for a program
# that reads what is under it: grep -r, rg, cp -R, rsync -r, tar, zip -r, ditto, find with -exec or into xargs; ls and
# a bare find list names. An entry ending in `/` is a folder, and every path under it is closed, there or not
# (notes/PLAN-SECRETS.md, its limits too); the lists of the projects in `projects` are kept as well. Where
# ~/.claude.json is listed, `claude mcp get` (Claude Code 2.1.345 prints a server's headers whole, 2.1.346 redacted -
# kept refused, for a version that prints them) and `add` with a header are the operator's. `guard.scripts`: a
# repository script its listed roles alone run - by python, bash, uv run, a path, or `-m` and its dotted name -
# compared by the file, a link read as the script. NOT READ: a name the guard cannot read whole, a path built in code
# (`Path.home() / ...`), a relative link by another name, a copy of the script, an import, runpy, a script that runs
# it. It stops a mistaken read, not a determined one: every session runs as one user.
SENSITIVE = tuple(os.path.expanduser(p) for p in GUARD.get("sensitive_paths", ()))      # absent: none
# The runners' own logins, closed in every project; a config adds to them and takes none off (Board #56 A).
LOGINS = ("~/.pi/agent/auth.json", "~/.pi/agent/auth.json?*", "~/.pi/agent/mcp-auth.json",
          "~/.pi/agent/mcp-auth.json?*", "~/.claude/.credentials.json")
NOT_YET = (os.path.expanduser("~/.claude.json"),)      # another project's entry that is not taken over (Board #216)
SCRIPTS = GUARD.get("scripts", {})                                                       # absent: none
GLOBBY = re.compile(r"[*?\[]")
PATHISH = re.compile(r"[^\s'\"`;|&<>(),=]+")
# a word the shell reads as another: `"$HOME"/.claude.json`, an escaped character, a brace list
QUOTED_WORD = re.compile(r"""(?<![^\s;&|()<>=])(?=[^\s;&|()<>]*["'\\{])""" + WORD)
READS_UNDER = re.compile("(?=" + BOUNDARY + "(" + PREFIX + r")(?:\S*/)?(e?grep|fgrep|rg|cp|rsync|tar|zip|ditto|find)"
                         r"(?![^\s;&|()<>])" + ARGS + ")", re.M, needs="grep rg cp rsync tar zip ditto find")
CLAUDE_MCP = re.compile("(?=" + BOUNDARY + "(" + PREFIX + r")(?:\S*/)?claude\s+mcp\s+(get|add-json|add)(?![^\s;&|()<>])"
                        + ARGS + ")", re.M, needs="mcp")
RUNS = re.compile("(?=" + BOUNDARY + "(" + PREFIX + r")(" + WORD + ")" + ARGS + ")", re.M)
# `find D | xargs cat` reads under D, and with stages between: `find D -print | sort | xargs cat` (V134 round, LOW 1)
XARGS_AFTER = re.compile(r"(?:[ \t]*\|(?!\|)[^|;&\n]*)*?[ \t]*\|(?!\|)[ \t]*(?:\S*/)?xargs(?![^\s;&|()<>])")
GREP_ARGS = {"-e", "-f", "-m", "-A", "-B", "-C", "-g", "-t", "-T", "--regexp", "--file", "--max-count", "--glob",
             "--type", "--type-not", "--include", "--exclude", "--exclude-dir", "--context", "--after-context",
             "--before-context"}
PYTHON = re.compile(r"python[\d.]*")


@functools.lru_cache(maxsize=None)
def _listed():
    """Every entry this project's guard keeps: the runners' logins, its own, and those of each project in `projects`,
    or its last readable commit's (config.neighbor_secrets). With neither, ConfigError."""
    others = [p for name in _CFG.get("projects") or {} for p in config.neighbor_secrets(name)]
    return tuple(dict.fromkeys([*map(os.path.expanduser, LOGINS), *SENSITIVE,
                                *(p for p in map(os.path.expanduser, others) if p not in NOT_YET)]))


def _sensitive_targets(listed=None):
    """The listed paths, (path, its identity or None): a glob entry by what it matches now; a folder's, which ends in
    `/`, with each file, folder and link that stands in it now, as its globs gave them."""
    listed = _listed() if listed is None else listed
    there = [q for p in listed for q in (glob.glob(p) if GLOBBY.search(p) else [p])]
    there += [os.path.join(d, x) for q in there if q.endswith(os.sep) for d, dirs, files in os.walk(q)
              for x in dirs + files]
    return [(q, _identity(q)) for q in there]


def _identity(path):
    try:
        st = os.stat(path)
        return st.st_dev, st.st_ino
    except (OSError, ValueError):
        return None


def sensitive_of(path, targets):
    """The target `path` is - by the file, links followed, when it exists; else by its name, case-folded - or None."""
    ident = _identity(path)
    name = os.path.normpath(path).casefold()
    return next((t for t, tid in targets if not t.endswith(os.sep) and (
        (ident is not None and ident == tid) or (ident is None and name == os.path.normpath(t).casefold()))),
        None) or _under(path, [t for t in targets if t[0].endswith(os.sep)])


def _under(path, folders):
    """The listed folder that `path` is under, there or not: each folder above its real place, and above the path as it
    is written (a link that stands in the folder), by identity; a listed folder that is not there, by its name. The
    folder itself is not under it: `ls` of it lists names."""
    if not folders:
        return None
    try:
        ways = {os.path.realpath(path), os.path.abspath(path)}
    except (OSError, ValueError):
        return None
    for at in ways:
        while os.path.dirname(at) != at:
            at = os.path.dirname(at)
            ident = _identity(at)
            for t, tid in folders:
                if ident == tid if ident and tid else _fold(at) == _fold(os.path.realpath(t)):
                    return t
    return None


def _reals(targets):
    """The targets that are there, (path, its real one, case-folded), for `_holds`: read once, since a glob may give it
    thousands of folders. What is not there is held by none."""
    return [(t, os.path.realpath(t).casefold()) for t, tid in targets if tid]


def _holds(folder, reals):
    """The target in `folder` (links followed), or None."""
    real = os.path.realpath(folder).casefold().rstrip(os.sep) + os.sep
    return next((t for t, at in reals if at.startswith(real)), None)


def _sensitive_says(path, how):
    return (f"refused by the role guard [sensitive]: {how} {_home_as_tilde(path)}, which is closed to every "
            "session (the `guard.sensitive_paths` of this project or of one it names, or Mishmeret's own list) - no "
            "model reads or writes it: its own tool reads it in its own process, and the reviewer's terminal writes it")


def sensitive_tool_refusal(tool, tool_input, cwd, listed=None):
    """None, or the reason to refuse a file tool, Grep or Glob reaching a sensitive path."""
    targets = _sensitive_targets(listed)
    if not targets:
        return None
    at = lambda key: os.path.join(cwd, os.path.expanduser(tool_input.get(key) or "."))
    if tool in ("Read", "Write", "Edit", "NotebookEdit"):
        key = "notebook_path" if tool == "NotebookEdit" else "file_path"
        hit = tool_input.get(key) and sensitive_of(at(key), targets)
        return _sensitive_says(hit, f"{tool} names") if hit else None
    if tool == "Grep":                          # it reads content: a folder holding one too
        hit = sensitive_of(at("path"), targets) or _holds(at("path"), _reals(targets))
        return _sensitive_says(hit, "Grep would read") if hit else None
    if tool == "Glob":                          # it lists names: only a pattern naming one
        root = at("path")
        pats = {os.path.join(r, os.path.expanduser(tool_input.get("pattern") or "")) for r in (root, os.path.realpath(root))}
        hit = sensitive_of(root, targets) or next((t for t, _ in targets for n in {os.path.normpath(t), os.path.realpath(t)}
                                                   for pat in pats if _glob_names(n, os.path.normpath(pat))), None)
        return _sensitive_says(hit, "Glob names") if hit else None
    if tool in SHELL_TOOLS:
        return None

    def strings(v):
        if isinstance(v, (dict, list)):
            return [s for x in (v.values() if isinstance(v, dict) else v) for s in strings(x)]
        return [v] if isinstance(v, str) else []
    # any other tool may send a file out (Artifact), by a key of its own: each short string of its input that is a path
    for s in strings(tool_input):
        hit = s and "\n" not in s and len(s) < 1024 and sensitive_of(os.path.join(cwd, os.path.expanduser(s)), targets)
        if hit:
            return _sensitive_says(hit, f"{tool} names")
    return None


def _glob_names(path, pattern):
    """True when Glob's `pattern` matches `path`, case-folded: `*` within one folder, `**` across any number."""
    p, q = path.casefold().split(os.sep), pattern.casefold().split(os.sep)

    def at(i, j):
        if j == len(q):
            return i == len(p)
        if q[j] == "**":
            return any(at(k, j + 1) for k in range(i, len(p) + 1))
        return i < len(p) and fnmatch.fnmatchcase(p[i], q[j]) and at(i + 1, j + 1)
    return at(0, 0)


@_twice
def sensitive_refusal(command, cwd, role=None, listed=None):
    """None, or the reason to refuse a command that names a sensitive path, reads a folder holding one, or asks
    `claude mcp` for a server's headers."""
    targets = _sensitive_targets(listed)
    if not targets:
        return None
    masked = mask(command)
    folders = [t for t in targets if t[0].endswith(os.sep)]
    names = {os.path.basename(t).casefold() for t, _ in targets if not t.endswith(os.sep)}
    # a relative name reaches into a listed folder by the name of what stands there now or by the folder's own; each such
    # word is looked up through every cd before it, which is slow, so no other word is
    bases = {os.path.basename(t[:-1]).casefold() for t, _ in folders}
    # each path-like piece, and each word holding a quote, an escape or a brace list as the shell reads it whole (V134
    # LOW 1: `"$HOME"/.claude.json`). A list inside quotes is text: a JSON's had doubled the words at each (#2941)
    found = [(m.start(), m.end(), m.group(), False) for m in PATHISH.finditer(command)]
    found += [(m.start(), m.end(), w, True) for m in QUOTED_WORD.finditer(command)
              for whole in [_word(m.group())] if whole and not any(c.isspace() for c in whole)
              for w in (_braces(whole, 4096) if BRACE_LIST.search(masked, m.start(), m.end()) else [whole])]
    for start, end, tok, quoted in found:
        relative = not tok.startswith(("/", "~", "$"))
        named = (os.path.basename(tok.rstrip(os.sep)).casefold() in names
                 or not bases.isdisjoint(tok.casefold().split(os.sep)[:-1]))
        if relative and not (GLOBBY.search(tok) or named):
            continue                            # a bare word runs from PATH, a relative path needs its name
        word = _expand(tok, command[:start])
        unread = UNREAD.search(word) or re.search(r"[$`]", word)
        if unread:                              # `FOLDER/$f`: the part that is read says the folder
            said = word[:unread.start()] + "x"
            hit = folders and os.sep in said and _under(said if os.path.isabs(said) else os.path.join(
                _dir_before(command, masked, start, cwd), said), folders)       # asked where it stands only if it must
            if hit:
                return _sensitive_says(hit, "this command names a file in")
            continue
        # the shell expands a glob in its own words alone: inside quotes or a heredoc, `.*` is an interpreter's text
        # and a word whole: `"$D".[!.]*` is one word, its start a name the guard cannot read
        shell_glob = (not quoted and GLOBBY.search(word) and masked[start:end] == tok
                      and (start == 0 or command[start - 1] in " \t\n;&|(<>"))
        if relative and not (shell_glob or named):
            continue
        if not os.path.isabs(word):
            word = os.path.join(_dir_before(command, masked, start, cwd), word)
        for p in (glob.glob(word) if shell_glob else [word]):
            hit = sensitive_of(p, targets)
            if hit:                             # V134 NOTE 1: a mention has a way round
                return (_sensitive_says(hit, "this command names") + ". If the path is only text in a message or a "
                        "note, write the text with the Write tool and pass its file (`git commit -F FILE`, "
                        "`board.py send --text-file FILE`)")
    # a file written, moved or taken out in a listed folder, or the folder itself
    for prog, _, path in write_targets(command, cwd) if folders else ():
        hit = next(filter(None, (_under(os.path.join(p, "x"), folders) for p in _globbed(path))), None)
        if hit:
            return _sensitive_says(hit, f"{_said(prog)} would change what is in")
    reals = _reals(targets)
    for m in _found(READS_UNDER, command, masked):
        prog = m.group(2)
        a = _after_name(command, m)
        words = [_expand(w, command[:a]) for w in _no_redirects(command, masked, a, m.end(3))]
        letters = set("".join(w[1:] for w in words if w.startswith("-") and not w.startswith("--")))
        longs = {w.split("=")[0] for w in words if w.startswith("--")}
        deep = (prog in ("rg", "tar", "ditto")
                or (prog.endswith("grep") and (letters & {"r", "R"} or longs & {"--recursive", "--dereference-recursive"}))
                or (prog in ("cp", "rsync") and (letters & {"r", "R", "a"} or longs & {"--recursive", "--archive"}))
                or (prog == "zip" and ("r" in letters or "--recurse-paths" in longs))
                or (prog == "find" and (any(w in ("-exec", "-execdir", "-ok", "-okdir") for w in words)
                                        or XARGS_AFTER.match(masked, m.end(3)))))       # V134 LOW 4
        if not deep:
            continue
        # an option's argument is no path: `grep -r -e "$HOME" docs/` searches docs/ for the home folder's name
        paths = [w for k, w in enumerate(words) if not w.startswith("-") and not (
            k and (prog == "rg" or prog.endswith("grep")) and words[k - 1] in GREP_ARGS)]
        if (prog == "rg" or prog.endswith("grep")) and not (letters & {"e", "f"} or longs & {"--regexp", "--file"}):
            paths = paths[1:] or ["."]          # the first word is the pattern; with none after it, the folder it runs in
        here = _dir_before(command, masked, m.start(), cwd)
        for p in (p for w in paths for x in (_loop_words(w, command, masked, m.start()) if "$" in w else [w])
                  if not UNREAD.search(x) for p in _globbed(os.path.join(here, os.path.expanduser(x)))):
            hit = os.path.isdir(p) and _holds(p, reals)
            if hit:
                return (_sensitive_says(hit, f"`{prog}` would read") + ". To search a clone: `git -C <the clone> "
                        "grep`; to copy one: `git clone`")
    if role != OPERATOR and sensitive_of(os.path.expanduser("~/.claude.json"), targets):
        for m in _found(CLAUDE_MCP, command, masked):
            verb, rest = m.group(2), command[m.start(3):m.end(3)]
            if verb == "get" or re.search(r"(?<!\S)(?:-H|--header)(?![^\s=])", rest) or (
                    verb == "add-json" and "header" in rest.casefold()):
                return (f"refused by the role guard [sensitive]: `claude mcp {verb}` shows or writes a server's headers in "
                        "~/.claude.json, which the project closes to every session (the config's `guard.sensitive_paths`) "
                        f"- the operator's alone; {ask(OPERATOR)}")
    for m in shell_c(command, masked):
        why = sensitive_refusal(shell_arg(m), _dir_before(command, masked, m.start(), cwd), role, listed)
        if why:
            return why
    return None


def _no_redirects(command, masked, start, end):
    """`command[start:end]`'s words as the shell gives them, its redirects taken out (`2>/dev/null`, `> /tmp/o`) - found
    in the masked text, so a `>` inside quotes is a word's - and a line continued by a backslash read on, as the mask
    has it (mishmeret-verifier's #2427: the newline had been read as the word that stands there)."""
    s = list(command[start:end])
    for r in re.finditer(r"(?<!\S)" + REDIRECT.pattern + r"[ \t]*" + WORD, masked[start:end]):
        s[r.start():r.end()] = " " * (r.end() - r.start())
    for r in re.finditer(r"\\\n", command[start:end]):
        if masked[start + r.start() + 1] == " ":
            s[r.start():r.end()] = "  "
    return _split("".join(s))


def _py_script(words):
    """What python (or a shell) runs from its words: ("path", word), ("module", name), or None (-c, or nothing)."""
    i = 0
    while i < len(words):
        w = words[i]
        if w in ("-m", "--module"):
            return ("module", words[i + 1]) if i + 1 < len(words) else None
        if w.startswith("-m") and len(w) > 2:
            return ("module", w[2:])
        if w == "-c" or (w.startswith("-") and not w.startswith("--") and w[1:2] not in ("W", "X") and "c" in w[1:]):
            return None                         # the code itself: shell_c and the text's own reading
        i += 2 if w in ("-W", "-X") else 1
        if not w.startswith("-"):
            return ("path", w)
    return None


def _runs(command, cwd):
    """Each file a command runs as a program or a script, a module as its file in the folder it runs in."""
    masked, out = mask(command), []
    for m in _found(RUNS, command, masked):
        prog, words = _word(command[m.start(2):m.end(2)]), _no_redirects(command, masked, m.start(3), m.end(3))
        base = os.path.basename(prog)
        if PYTHON.fullmatch(base) or base in ("bash", "sh", "zsh"):
            runs = [_py_script(words)]
        else:
            runs = [("path", prog)] if "/" in prog else []      # a bare name runs from PATH
        if "uv" in masked[m.start(1):m.end(2)]:     # a file behind `uv run` is a script though its name is bare
            said = _no_redirects(command, masked, m.start(1), m.end(3))
            for i in range(len(_no_redirects(command, masked, m.start(1), m.end(2)))):
                for ran in _uv_run(said[i + 1:])[1] if os.path.basename(said[i]) == "uv" else ():
                    runs.append(_py_script(ran[bool(PYTHON.fullmatch(os.path.basename(ran[0]))):]))
        here = _dir_before(command, masked, m.start(), cwd)
        for run in runs:
            if run and not UNREAD.search(run[1]):
                out.append(os.path.join(here, run[1].replace(".", os.sep) + ".py" if run[0] == "module"
                                        else _expand(run[1], command[:m.start(3)])))
    for m in shell_c(command, masked):
        out += _runs(shell_arg(m), _dir_before(command, masked, m.start(), cwd))
    return out


def listed_script(path, scripts=None):
    """The `guard.scripts` key `path` is - the file, links followed, at that path from the root of one of this project's
    trees (its main clone or a worktree) - or None."""
    scripts = SCRIPTS if scripts is None else scripts
    real = os.path.realpath(path)
    if not scripts or not os.path.isfile(real):
        return None
    for key in scripts:
        rel = os.path.normpath(key)
        if real.casefold().endswith((os.sep + rel).casefold()):
            top = real[:len(real) - len(rel) - 1]
            dirs, ours = _git_dirs(top), _git_dirs(HOOK_REPO)
            if dirs and ours and dirs[1] == ours[1] and os.path.exists(os.path.join(top, ".git")):
                return key
    return None


@_twice
def script_refusal(command, cwd, role=None, scripts=None):
    """None, or the reason to refuse `role` a script `guard.scripts` gives to other roles."""
    scripts = SCRIPTS if scripts is None else scripts
    if not scripts:
        return None
    for path in _runs(command, cwd):
        key = listed_script(path, scripts)
        if key and role not in scripts[key]:
            return (f"refused by the role guard [script]: {key} is run by {' and '.join(scripts[key])} alone (the config's "
                    f"`guard.scripts`), and this session is {role or 'no role'} - {ask(scripts[key][0])}")
    return None

# THE LIVE TMUX SERVER IS NO ROLE'S TO STOP (the reviewer, 2026-10-11, the Board #14: "A - Add the guard"). Every role
# runs in a pane of the "girsa" tmux server, so $TMUX is set in its shell, and tmux follows $TMUX ahead of TMUX_TMPDIR:
# on 2026-10-11 at 17:51 the operator's test of agents.sh ran `TMUX_TMPDIR=<its folder> tmux kill-server`, meant for a
# throwaway server, and stopped the live one with all five roles in it, none landed. Refused for every role: tmux
# kill-server, and kill-session or kill-window on the "girsa" session (or with no target, which is the pane's own
# session; or a target this guard cannot read, as "$SESSION") - unless the command reaches a server of its own: a socket
# named with -S outside the live servers' folder, or $TMUX cleared (`env -u TMUX`, `TMUX=`, an earlier `unset TMUX`) AND
# TMUX_TMPDIR set for it (as a prefix, or an earlier `export`) to a folder that is there. -L NAME ALONE IS NO SERVER OF
# ITS OWN: each project's has such a name in the live folder (the config's `tmux_socket`; notes/PLAN-TMUX-SERVERS.md,
# step 2), and which names are taken is not this guard's to know. One level into a script the command runs, which
# inherits that command's environment (`env -u TMUX TMUX_TMPDIR=<folder> bash agents.sh` may test agents.sh --restart).
# The forms tmux itself takes count (girsa-verifier's LOW on bba1587e): the aliases killw and killp, a unique prefix
# (kill-serv, kill-sess), kill-pane (one role's pane); a target is read as another session only when it names one outright
# (not %N, @N, $N or ":1", which point into the server the command reaches). `pkill` / `killall` naming tmux is refused
# outright. Not covered: tmux behind a variable or another interpreter, or `kill <pid>` of the server.
# WEZTERM'S LIVE PANES THE SAME (notes/PLAN-TERMINAL-ADAPTER.md, item 6; girsa-architect's Q3): a role's pane under
# WezTerm holds WEZTERM_UNIX_SOCKET, which `wezterm cli` follows, and with none it finds the running window - so `wezterm
# cli kill-pane` reaches every role's pane, its own with no --pane-id. Refused for every role, the operator too, unless
# the command sets WEZTERM_UNIX_SOCKET to a socket of its own (a prefix, `env`, an earlier `export`; not empty, not the
# variable itself), into a script too. pkill, killall or taskkill naming wezterm is refused outright: it matches by
# name, which no socket narrows - a test server is stopped by its pid. wezterm 20240203 has no other kill verb, and
# takes no prefix of one. Not covered, as tmux's: wezterm behind a variable or a shell function, `kill <pid>`.
TMUX_PREFIX = PREFIX      # one list of wrappers (it was a second copy of PREFIX's)
TMUX_KILL = re.compile(BOUNDARY + "(" + TMUX_PREFIX + r")(?:\S*/)?tmux((?:\s+-(?:[2CDlNuvV]+|[cfLST]\s*" + WORD + r"))*)\s+"
                       r"(?!-)([^;&|\n]+)", re.M, needs="tmux")       # tmux's own commands (_tmux_calls)
KILL_VERBS = ("kill-server", "kill-session", "kill-window", "kill-pane")
KILL_ALIASES = {"killw": "kill-window", "killp": "kill-pane"}
PKILL = re.compile(BOUNDARY + TMUX_PREFIX + r"(?:\S*/)?(?:pkill|killall|taskkill)(?![\w-])([^;&|\n]*)", re.M,
                   needs="pkill killall taskkill")
WEZ_KILL = re.compile(BOUNDARY + "(" + TMUX_PREFIX + r")(?:\S*/)?wezterm(?:\.exe)?(?:\s+(?:-n|--skip-config|--config(?:-file)?"
                      r"(?:=|\s+)" + WORD + r"))*\s+cli(?:\s+(?:--no-auto-start|--prefer-mux|--class(?:=|\s+)" + WORD
                      + r"))*\s+kill-pane(?![\w-])", re.M, needs="wezterm")
WEZ_EXPORT = re.compile(r"(?<![\w-])export\s+WEZTERM_UNIX_SOCKET=")


def _kill_verb(word):
    """The tmux kill command `word` names (an alias, or a unique prefix - an ambiguous one read as kill-server), or
    None."""
    if word in KILL_ALIASES:
        return KILL_ALIASES[word]
    hits = [v for v in KILL_VERBS if v.startswith(word)] if word.startswith("kill-") and len(word) > 5 else []
    return hits[0] if len(hits) == 1 else ("kill-server" if hits else None)
# absent (config.PARTS): no roles' session, the live server still guarded
ROLES_SESSION = _CFG["tmux_session"] if "tmux_session" in _CFG else None


def _prefix_line(prefix):
    """(the lines before `prefix`'s last unescaped newline, the prefix after it): PREFIX reads a newline as a space,
    but the shell ends a statement there (mishmeret-verifier's MEDIUM 2 on notes/PLAN-SCRIPT-AND-CD.md: `env -u TMUX
    TMUX_TMPDIR=<t>` + newline + `tmux kill-server` had been let through as a test server's, and kills the live one)."""
    cut = [m.end() for m in re.finditer(r"(?<!\\)\n", prefix)]
    return (prefix[:cut[-1]], prefix[cut[-1]:]) if cut else ("", prefix)


def _live_tmux(path):
    """True when the socket `path` is in the live tmux servers' FOLDER: the default one, or the one of the server that $TMUX
    names. By the folder, not a list of names (notes/PLAN-TMUX-SERVERS.md, step 2): each project's server has a socket of
    its own name there (the config's `tmux_socket`), another project's too."""
    uid = getattr(os, "getuid", int)()
    live = [f"/tmp/tmux-{uid}/default", os.environ.get("TMUX", "").split(",")[0]]
    return os.path.dirname(os.path.realpath(path)) in [os.path.dirname(os.path.realpath(p)) for p in live if p]


def _own_tmux_folder(word, command, masked, at, cwd):
    """True when TMUX_TMPDIR=`word` gives the command at `at` a server of its own. TMUX SAYS NOTHING OF A FOLDER THAT IS
    NOT THERE and goes to /tmp, the live server (#2360, measured: a missing one, an empty value, a list of two): so it is
    there when the command is judged, or made by a `mkdir` before it, and not removed since; nor is it the live server's
    own. A variable that nothing before it names is empty: each command has a shell of its own, and one set in the last
    command is not set in this one (mishmeret-verifier's MEDIUM 1, #2377)."""
    place = lambda w, i: os.path.realpath(os.path.join(_dir_before(command, masked, i, cwd), _expand(w, command[:i])))
    said = re.sub(r"\$(?:([A-Za-z_]\w*)|\{([A-Za-z_]\w*)\})", lambda v: v.group(0) if re.search(
        r"(?<![\w$])(?<!\$\{)%s\b" % (v.group(1) or v.group(2)), command[:at]) else "", _expand(_word(word), command[:at]))
    unread = bool(re.search(r"[$`]", said))     # mktemp's: there, till a removal or a move names it in the same words
    if unread:
        place = lambda w, i: re.sub(r"\$\{(\w+)\}", r"$\1", _word(w))
    folder = place(word if unread else said, at)
    if not said or _live_tmux(os.path.join(folder, f"tmux-{getattr(os, 'getuid', int)()}", "default")):
        return False
    there, up = unread or os.path.isdir(folder), [folder]
    while up[-1] != os.path.dirname(up[-1]):
        up.append(os.path.dirname(up[-1]))
    for start, words in _statements(command, masked):
        words = [w for w in (x.strip("()") for x in words) if w not in ("", "{", "command")]
        verb = os.path.basename(words[0]) if words else ""
        paths = [place(w, start) for w in words[1:] if not w.startswith("-")]
        if start >= at:
            continue
        if unread and words and re.match(re.escape(words[0].split("=")[0]) + r"(?!\w)", folder[1:]) and "=" in words[0]:
            there = True                        # its variable given another folder
        elif verb == "mkdir":
            there = there or any((p + os.sep).startswith(folder + os.sep) for p in paths)
        elif verb in ("rmdir", "mv") or verb == "rm" and any(re.match(r"-\w*[rR]|--recursive", w) for w in words):
            gone = paths[:-1] if verb == "mv" else paths            # one of them the folder, or a folder it is in
            there = there and not any(fnmatch.fnmatchcase(u, p) or u == p for u in up for p in gone)
    return there


def _own_tmux_env(prefix, command, masked, at, cwd):
    """True when the command at `at`, with this `prefix` (its assignments and env), runs tmux with $TMUX cleared AND
    TMUX_TMPDIR set to a folder of its own (_own_tmux_folder) - so it reaches a server there, never the roles' one. The
    prefix's own line alone; in the lines before it an `export` or `unset` still counts."""
    head, prefix = _prefix_line(prefix)
    before = masked[:at] + head
    cleared = (re.search(r"(?<![\w-])env\s+(?:-\S+\s+)*-u\s*TMUX(?!\w)", prefix)
               or re.search(r"(?<![\w$])TMUX=(?:\s|$|\"\"|'')", prefix)
               or re.search(r"(?<![\w-])unset\s+(?:-v\s+)?TMUX(?!\w)", before))
    exports = [WORD_AT.match(command[:at] + head, e.end())
               for e in re.finditer(r"(?<![\w-])export\s+TMUX_TMPDIR=", before)]
    sets = (re.findall(r"(?<![\w$])TMUX_TMPDIR=(" + WORD + ")?", prefix)
            or [x.group(0) if x else "" for x in exports])
    return bool(cleared and sets and _own_tmux_folder(sets[-1], command, masked, at, cwd))


def _own_wez_env(prefix, command, masked, at):
    """True when the command at `at`, with this `prefix`, runs wezterm with WEZTERM_UNIX_SOCKET set to a socket of its
    own: the prefix's value, else the last `export` before it - not empty, and not the variable itself. The prefix's
    own line alone (_prefix_line)."""
    prefix = _prefix_line(prefix)[1]
    exports = [WORD_AT.match(command, e.end()) for e in WEZ_EXPORT.finditer(masked[:at])]
    sets = re.findall(r"(?<![\w$])WEZTERM_UNIX_SOCKET=(" + WORD + ")?", prefix) or [x.group(0) if x else "" for x in exports]
    value = sets[-1] if sets else ""
    return bool(_word(value)) and "WEZTERM_UNIX_SOCKET" not in value


# the project's shell shim, by its form (`HELPER.py --sh NAME`), not by the helper's name - a project's own file
SHELL_SHIM = re.compile(r'\.py"?\s+--sh\s+([\w.-]+\.sh)\b')
HERE = os.path.dirname(os.path.abspath(__file__))


SOURCE = re.compile(BOUNDARY + PREFIX + r"(?:source|\.)\s+", re.M)     # behind a wrapper too (`builtin source`)
WORD_AT = re.compile(WORD)


def _script(here, path, read):
    """The text the shell runs for the script `path`, from `here`, or None. A SCRIPT MOVED TO MISHMERET IS READ WHERE IT
    RUNS (design-study/STEP-MISHMERET-MOVE-PLAN.md in Girsa, step 2): a project's shell shim (`.claude/mishmeret_shim.py
    --sh NAME`) runs Mishmeret's NAME from the pinned tree - the tree this guard runs from - so the guard reads that;
    read as the shim, `agents.sh --restart`'s kill-session would be hidden. A script not found here leaves the shim
    itself. Then what it sources (_sourced), each library cut to what runs (_called)."""
    path = os.path.join(here, path)
    body = read(path)
    m = SHELL_SHIM.search(body or "")
    moved = m and read(os.path.join(HERE, m.group(1)))
    if moved:
        path, body = os.path.join(HERE, m.group(1)), moved
    libs = []
    if body:
        _sourced(body, path, here, read, {path}, libs)
    return body and _called(body, libs)


def _sourced(body, path, here, read, seen, libs):
    """Each `.sh` file `body`, the script at `path`, sources (`. FILE`, `source FILE`), and theirs, each once, onto
    `libs` - A SCRIPT IS READ WITH WHAT IT SOURCES (notes/PLAN-TERMINAL-ADAPTER.md, item 5): the session scripts' tmux
    calls moved into term.sh, which agents-lib.sh sources, so agents.sh read alone hid its kill from the tmux rule. A
    relative path is the shell's own, from `here`; another file the shell may source (`. venv/bin/activate`,
    /dev/stdin) is not read."""
    for m in _found(SOURCE, body, mask(body)):
        w = WORD_AT.match(body, m.end())
        word = _word(w.group(0)) if w else ""
        name = _expand(word, body[:m.start()])
        if re.search(r"[$`]", name):
            # shortcut: a folder the guard cannot read ("$HERE", "$(dirname "$0")") is taken for the script's own, as
            # each session script's is; a library sourced by a variable from another folder is read wrong or not at all
            name = os.path.join(os.path.dirname(path), word.rsplit("/", 1)[-1])
        lib = os.path.normpath(os.path.join(here, name))
        if lib.endswith(".sh") and not re.search(r"[$`]", lib) and lib not in seen:
            seen.add(lib)
            text = read(lib)
            if text:
                libs.append(text)
                _sourced(text, lib, here, read, seen, libs)


FUNC_DEF = re.compile(r"(?:^|[;&|\n])[ \t]*(?:function[ \t]+([\w.:-]+)[ \t]*(?:\(\s*\))?|([\w.:-]+)[ \t]*\(\s*\))\s*\{",
                      re.M)


def _defs(masked):
    """Each function `masked` (a file's mask) defines outside another: (name, start, end), its definition to its
    closing brace. From a body whose braces do not close, nothing more is taken for a function: the rest stays read."""
    out, i = [], 0
    for m in FUNC_DEF.finditer(masked):
        if m.start() < i:
            continue
        depth, j = 1, m.end()
        while j < len(masked) and depth:
            depth += {"{": 1, "}": -1}.get(masked[j], 0)
            j += 1
        if depth:
            break
        out.append((m.group(1) or m.group(2), m.start(), j))
        i = j
    return out


def _outside(text, spans):
    """`text` without the (start, end) `spans`, which are in order."""
    out, i = [], 0
    for s, e in spans:
        out.append(text[i:s])
        i = e
    return "".join(out) + text[i:]


def _called(body, libs, runs=None):
    """`body`, then each of `libs` with a function cut out unless what runs names it - the script (or `runs`, when the
    libraries are sourced by a command: notes/PLAN-SCRIPT-AND-CD.md, mishmeret-architect's #1294 condition 1), a
    library's own top-level code, a function so named - as the shell runs a sourced function only when called. So
    agents-morning.sh, which sources term.sh for its capture and never calls its kill, is not read as killing (rule 45:
    20 of the first project's runs of it). A library is read after the script, as its functions run once it is sourced.
    Not read: a function called by a name the guard cannot read (`"$verb"_kill`, `"f"`), or only from a trap's string
    or an eval's words, which the mask blanks (girsa-verifier's NOTE 1 on 7e797dd: none in the scripts or on the
    record)."""
    cut = [(text, mk, _defs(mk)) for text, mk in ((text, mask(text)) for text in libs)]
    runs = [mask(body if runs is None else runs)] + [_outside(mk, [(s, e) for _, s, e in defs]) for _, mk, defs in cut]
    called = set()
    while True:
        seen = "\n".join(runs)
        new = {n for _, _, defs in cut for n, _, _ in defs
               if n not in called and re.search(r"(?<![\w.:-])" + re.escape(n) + r"(?![\w.:-])", seen)}
        if not new:
            break
        called |= new
        runs += [mk[s:e] for _, mk, defs in cut for n, s, e in defs if n in new]
    return "\n".join(([body] if body else [])
                     + [_outside(text, [(s, e) for n, s, e in defs if n not in called]) for text, _, defs in cut])


def _as_run(body, m, command):
    """A script's `body` as the command `m` (scripts_run's match) runs it: a sourced one (`source x.sh`, `. x.sh`) as a
    library - its top-level code, and only the functions `command` calls (_called) - else whole."""
    return _called("", [body], runs=command) if body and m.group(4) else body


# a word given to tmux, to its own last quote: WORD ends a "..." at an escaped quote within it
TMUX_WORD = "(?:(?s:" + QUOTED.pattern + r")|\$\([^()]*\)|`[^`]*`|[^\s\"'\\;&|()<>`])+"


# the shell's words on from tmux's own: a newline inside quotes is the text's, where TMUX_KILL, read on the mask, stops.
# It stops in its turn at a bracket outside quotes, so _tmux_given takes the further end of the two
GIVEN = re.compile(r"(?:[ \t]|\\\n|&>|[<>][&|]?|" + TMUX_WORD + ")*")


def _tmux_calls(text):
    """The words of each of tmux's own commands in `text`, its lines joined: a word that ends in `;` (escaped or quoted
    for the shell) ends one, unless a backslash reaches tmux before it."""
    calls = [[]]
    for w in re.finditer(TMUX_WORD, text.replace("\\\n", "  ")):
        said = _word(w.group())
        ends = said.endswith(";") and not said.endswith("\\;")
        if said != ";":
            calls[-1].append(said[:-1] if ends else said)
        if ends:
            calls.append([])
    return [c for c in calls if c]


def _tmux_given(command, m):
    """TMUX_KILL's match `m`: the words of each of tmux's own commands there, a `$'...'` as the shell gives it."""
    given = command[m.start(3):max(m.end(3), GIVEN.match(command, m.start(3)).end())]
    spots = _ansi_spots(given)
    return _tmux_calls(ANSI_C.sub(lambda a: _ansi(a) if a.start() in spots else a.group(), given))


@_twice
def tmux_refusal(command, cwd, read=_read, own_env=False, depth=0, own_wez=False):
    """None to let `command` run, or the reason to refuse it: it would stop the live tmux server or the roles' session,
    or close WezTerm's live panes (the comment above). `own_env`, `own_wez`: the command runs in an environment already
    set to a tmux server, a WezTerm socket, of its own."""
    masked = mask(command)
    for m in _found(WEZ_KILL, command, masked):
        if not (own_wez or _own_wez_env(command[m.start(1):m.end(1)], command, masked, m.start())):
            return ("refused by the role guard [wezterm-live]: `wezterm cli kill-pane` here would reach WezTerm's LIVE panes - every "
                    "role's, and with no --pane-id this one's own. A test server is reached only with "
                    "`WEZTERM_UNIX_SOCKET=<its own socket>` set for the command; the live panes are the reviewer's to "
                    "close")
    for m in _found(TMUX_KILL, command, masked):
        prefix, opts = command[m.start(1):m.end(1)], command[m.start(2):m.end(2)]
        kills = [(verb, " ".join(call[1:])) for call in _tmux_given(command, m)
                 for verb in [call[0].startswith("kill") and _kill_verb(call[0])] if verb]
        if not kills:
            continue
        sock = re.search(r"-([LS])\s*(\S+)", opts)
        if sock and sock.group(1) == "S":           # its socket named: a private one, unless that is the live server's
            if not _live_tmux(os.path.join(_dir_before(command, masked, m.start(), cwd),
                                           _expand(_word(sock.group(2)), command[:m.start()]))):
                continue
        elif own_env or _own_tmux_env(prefix, command, masked, m.start(), cwd):
            continue
        for verb, rest in kills:
            if verb == "kill-server" or sock:       # by -L or -S another project's roles' session may bear that name
                break
            target = re.search(r"-t\s*(\S+)", rest)
            session = (target.group(1) if target else "").lstrip("=").split(":")[0]
            if not re.fullmatch(r"[A-Za-z][\w.-]*", session) or session == ROLES_SESSION:
                break
            if verb == "kill-session" and re.search(r"(?<!\S)-C?a", rest):       # -a ends every session but that one
                break
        else:
            continue                        # other sessions on the live server, each named outright: not the roles'
        return (f"refused by the role guard [tmux-live]: `tmux {verb}` here would reach the LIVE tmux server - the one every "
                f"role's session runs in. "
                "A test server is reached only as `env -u TMUX TMUX_TMPDIR=<its own folder> tmux ...`, the folder made "
                "first (tmux goes to the live server when it is not there), or `tmux -S <its own socket> ...`, "
                "never by `-L <name>` alone, which is in the live servers' folder; "
                + (f"the live server and the {ROLES_SESSION} session are" if ROLES_SESSION else "the live server is")
                + " the reviewer's to stop")
    for m in _found(PKILL, command, masked):
        if re.search(r"(?<![\w-])tmux(?![\w-])", command[m.start(1):m.end(1)]):
            return ("refused by the role guard [tmux-kill]: pkill / killall of tmux would stop the LIVE tmux server with every "
                    "role's session in it - stop a test server by its own socket (`tmux -S <socket> kill-server`)")
        if re.search(r"(?i)(?<![\w-])wezterm", command[m.start(1):m.end(1)]):
            return ("refused by the role guard [wezterm-kill]: pkill / killall / taskkill of wezterm would stop WezTerm with every "
                    "role's LIVE pane in it - it matches by name, which no socket narrows: stop a test server by its "
                    "pid (`kill <pid>`)")
    if depth == 0:                          # one level into a script the command runs, with that command's environment
        for m, path, a in scripts_run(command, masked):
            here = _dir_before(command, masked, a, cwd)
            body = _as_run(_script(here, path, read), m, command)
            if body:
                prefix = command[m.start(1):m.end(1)]
                why = tmux_refusal(body, here, read,
                                   own_env or _own_tmux_env(prefix, command, masked, m.start(), cwd), 1,
                                   own_wez or _own_wez_env(prefix, command, masked, m.start()))
                if why:
                    return f"{why} (in the script {path})"
    for m in shell_c(command, masked):
        why = tmux_refusal(shell_arg(m), _dir_before(command, masked, m.start(), cwd), read, own_env, depth, own_wez)
        if why:
            return why
    return None


# ANOTHER ROLE'S SESSION IS ITS OWN, IN THE BACKGROUND TOO (the reviewer, Board #181 A: "The guard refuses all of it: stop,
# rm, attach and background.py on another role's session"; notes/PLAN-181.md). Refused for every role, the operator too:
# claude's verbs that end a background session, start it again or open it to typing; a stopped session given words by
# `--resume`; background.py's steps, which background.py refuses by itself as well, since a script hides its text. A
# TARGET THAT CANNOT BE READ IS REFUSED ON EVERY DAY ALIKE (mishmeret-verifier's #2406): asked only while a role had such
# a session, one command would pass or not by what an old row of the list happened to say.
# NOR IS A SESSION STARTED UNDER ANOTHER ROLE'S NAME (the reviewer, Board #185 A): the guard and git's hooks take a
# session's role from it. claude's --agent, pi's --role, and background.py's start, which agents.sh runs for the watch
# and the reviewer: there the role is a variable, so a script's is let through.
# NOR BY A LINE GIVEN TO A PANE (Board #219 A, notes/PLAN-PANE-STARTS.md): what tmux types there, or starts one with, is
# read as a command of its own, for these starts alone. The project's operator starts its own roles that way.
CLAUDE = re.compile("(?=" + BOUNDARY + "(" + PREFIX + r")(?:\S*/)?(claude|pi)(?![^\s;&|()<>])" + ARGS + ")", re.M,
                    needs="claude pi")
SESSION_VERBS = ("stop", "kill", "rm", "attach", "respawn")
BACKGROUND_STEPS = ("stop", "type", "screen", "view", "resume", "start")
RESUMES = re.compile(r"-p*(?:(c)|r(\S*))|--(?:(continue)|resume(?:=(.*))?)", re.S)
LIST_TIME = 5       # seconds for the list of sessions: the hook itself has 15, and a refusal is said inside it


def _resumed(words):
    """The session `claude WORDS` goes on with, by id or name; "" for the folder's last one (-c); None for none."""
    for i, w in enumerate(words):
        m = RESUMES.fullmatch(w)
        if w == "--":
            break
        if m:
            given = m.group(2) or m.group(4) or next((x for x in words[i + 1:i + 2] if not x.startswith("-")), None)
            return "" if m.group(1) or m.group(3) else given
    return None


def _started_as(words, flag):
    """Each name that `claude WORDS` or `pi WORDS` gives its session, or its role, with `flag`."""
    words = words[:words.index("--")] if "--" in words else words
    return [w[len(flag) + 1:] for w in words if w.startswith(flag + "=")] + [
        b for a, b in zip(words, words[1:]) if a == flag]


def _role_named(name, names):
    """The role of `names` that a session called `name` is of: its own name, or a second session's (ROLE-2); or None."""
    import role_sessions
    return next((r for r in names if name == role_sessions.address(r, name)), None)


def _whose(target, resumed, names, homes=()):
    """The roles whose sessions `target` can reach: a background session's id or session id by its start, or a part of
    its name, as Claude Code reads one (None: all of them); for one `resumed`, by its transcript too, since a session
    that ended in a pane is in no list. `homes`: the folders of other projects' roles' homes (#2471)."""
    import role_sessions
    import role_usage
    out = set()
    for r in role_sessions._claude_rows("--all", timeout=LIST_TIME):
        name = str(r.get("name") or "")
        if r.get("kind") == "background" and (target is None or target.casefold() in name.casefold() or any(
                str(r.get(k) or "").startswith(target) for k in ("id", "sessionId"))):
            out.add(_role_named(name, names))
    if resumed:
        out.add(_role_named(target, names))
        # the id is in any project's; in a role's home, that role's and also the one's that the file names
        found = role_usage.claude_files(glob.escape(target) + ".jsonl", any_tree=True, plain=False)
        out.update(_role_named(r or "", names) for p in found
                   for r in (role_usage.home_role(p), role_sessions.named(p)[0]))
        out.update(_role_named(r or "", names) for h in homes
                   for p in glob.glob(os.path.join(glob.escape(h), "*", "projects", "*", glob.escape(target) + ".jsonl"))
                   for r in (os.path.relpath(p, h).split(os.sep)[0], role_sessions.named(p)[0]))
    return out - {None}


PANE_TYPES = re.compile(r"send(?:-k\w*)?")
PANE_STARTS = re.compile(r"new|new[wp]|new-[psw][\w-]*|sp[\w-]*|respawn[\w-]*|popup|display-po\w*|run|run-\w*")
KEY = re.compile(r"(?:\^|(?:[CMS]-)+)\S|(?:KP)?Enter|Escape|BSpace|B?Tab|Up|Down|Left|Right|Home|End|[DI]C|[NP]Page"
                 r"|F\d+", re.I)


def _pane_lines(command, flat):
    """What tmux's own commands in `command` give to a pane: for each target the text typed there, in order, a key such
    as Enter as a line's end; and each word that a new pane is given, with the line from the word claude or pi on."""
    typed, lines = {}, []
    for m in _found(TMUX_KILL, command, flat):
        for verb, *words in _tmux_given(command, m):
            words = [_expand(w, command[:m.start()]) for w in words]
            if PANE_STARTS.fullmatch(verb):
                lines += words
                lines += [" ".join(words[i:]) for i, w in enumerate(words) if os.path.basename(w) in ("claude", "pi")]
            if not PANE_TYPES.fullmatch(verb):
                continue
            pane, literal = "", False
            while words and re.match(r"-[A-Za-z]", words[0]):
                flag = words.pop(0)
                literal |= "l" in flag and flag[1] not in "tcN"
                if flag[-1] in "tcN" and words and (len(flag) == 2 or flag[1] not in "tcN"):
                    value = words.pop(0)
                    pane = value if flag[-1] == "t" else pane
                elif flag[1] == "t":
                    pane = flag[2:]
            typed[pane] = typed.get(pane, "") + "".join(
                w if literal else " " if w.lower() == "space" else "\n" if KEY.fullmatch(w) else w
                for w in words[words[:1] == ["--"]:])
    return lines + list(typed.values())


@_twice
def session_refusal(command, cwd, role=None, read=_read, depth=0):
    """None, or the reason to refuse `role` the command: it stops, or types into, another role's background session, or
    starts one under another role's name (the comment above). `depth`: 1 in a script, and 2 more in a line given to a
    pane, which is judged for its starts alone."""
    masked, acts = mask(command), []            # (what it runs, its target or None for all, a resume, claude's own)
    starts = ("claude --agent", "claude --name", "pi --role", "background.py start")
    for m in _found(CLAUDE, command, masked):
        a = _after_name(command, m)
        words = [_expand(w, command[:a]) for w in _no_redirects(command, masked, a, m.end(3))]
        if re.search(r"(?<![\w-])xargs(?![\w-])", command[m.start(1):m.end(1)]):
            words.append("$")                   # xargs gives it its last words, which nothing here can read
        if m.group(2) == "pi":
            acts += [("pi --role", name, False, True) for name in _started_as(words, "--role")]
            continue
        acts += [("claude --agent", name, False, True) for name in _started_as(words, "--agent")]
        # a display name alone gives no authority, but the watch finds a role by it: judged when it can be read
        acts += [("claude --name", name, False, True) for flag in ("--name", "-n") for name in _started_as(words, flag)
                 if name and not UNREAD.search(name) and name != "$"]
        if words[:2] in (["daemon", "stop"], ["daemon", "uninstall"]) and not {"-h", "--help"} & set(words):
            acts.append((f"claude daemon {words[1]}", None, False, True))       # it ends every background session
        if words[:1] and words[0] in SESSION_VERBS:
            if {"-h", "--help"} & set(words):
                continue
            first = next((w for w in words[1:] if not w.startswith("-")), None)
            if first is not None or "--all" in words:
                acts.append((f"claude {words[0]}", None if "--all" in words else first, False, True))
        elif _resumed(words) is not None:
            acts.append(("claude --resume", _resumed(words), True, True))
    # with no role written, xargs gives it one
    acts += [(f"background.py {verb}", (rest or [""])[0], False, False)
             for _, verb, rest in _calls(command, masked, "background.py") if verb in BACKGROUND_STEPS]
    if depth > 1:                               # a script's variable passes there, as agents.sh has it
        acts = [(what, name, False, True) for what, name, _, _ in acts if what in starts and not (
            (role == OPERATOR or depth % 2) and re.search(r"[$`{*?\[]", name)
            or role == OPERATOR and _role_named(name, ROLE_NAMES))]
    others, unread = _other_projects() if acts else ({}, False)
    names, homes = ROLE_NAMES | set(others), {o["homes"] for _, o in others.values() if o.get("homes")}
    for what, target, resumed, claudes in acts:
        if target is not None and (not target or re.search(r"[$`{*?\[]", target)):
            if not claudes and depth:           # background.py asks for itself, whatever its text said
                continue
            if what in starts:
                return (f"refused by the role guard [session-unread]: the role `{what}` gives its session cannot be "
                        "read here, and it can be another role's - name it outright")
            return (f"refused by the role guard [session-unread]: which session `{what}` reaches cannot be read here, and it "
                    "can be another role's - name it outright, by its id (`claude agents --json --all` lists them)")
        import role_sessions
        try:
            if unread:
                raise role_sessions.Unreadable("a project in the config's `projects` could not be read, nor its roles")
            whose = (_whose(target, resumed, names, homes) if claudes and what not in starts else
                     {_role_named(target, names)} - {None})
        except role_sessions.Unreadable as e:
            return (f"refused by the role guard [session-unread]: whose session `{what}` reaches is not known ({e}) - run it "
                    "again when the sessions can be read")
        whose = sorted(whose - {role})
        if whose and what in starts:
            return (f"refused by the role guard [others-name]: `{what}` here gives a session the name of {whose[0]}, by "
                    "which it is taken for that role - a role is started by the watch, `agents.sh` or the reviewer; what "
                    f"you need of it goes on the Board (`board.py send --to {whose[0]}`), and a test's session takes a "
                    "name that is no role's")
        if whose:
            return (f"refused by the role guard [others-session]: `{what}` here can reach the background session of "
                    f"{', '.join(whose)} - a role's session is stopped and typed into by the watch, its own finish or the "
                    f"reviewer, in a terminal of their own; what you need of it goes on the Board (`board.py send --to "
                    f"{whose[0]}`). A session that you started yourself is reached by its whole id")
    if not depth % 2:
        for m, path, a in scripts_run(command, masked):
            here = _dir_before(command, masked, a, cwd)
            body = _as_run(_script(here, path, read), m, command)
            why = body and session_refusal(body, here, role, read, depth + 1)
            if why:
                return f"{why} (in the script {path})"
    for m in shell_c(command, masked):
        why = session_refusal(shell_arg(m), _dir_before(command, masked, m.start(), cwd), role, read, depth)
        if why:
            return why
    for line in _pane_lines(command, masked):
        why = session_refusal(line, cwd, role, read, depth + 2)
        if why:
            return f"{why} (in a line given to a pane)"
    return None

# THE FILE TOOLS TOO (the reviewer, 2026-10-09: "A" - girsa-verifier's finding: this hook ran on Bash only, so a role's
# Edit, Write and NotebookEdit changed the main tree's files unguarded; at 14:13 its Edit reached the main clone's copy of
# its own brief, which it reverted within a minute). The same trees are guarded - this repository's main clone and the
# named corpus roots, never a linked worktree or a copy - and only the operator writes there; a file that does not exist
# yet is judged by the nearest folder that does.
FILE_TOOLS = {"Edit": "file_path", "Write": "file_path", "NotebookEdit": "notebook_path"}


# A CHECK'S OWN EXIT STATUS DECIDES THE STEP AFTER IT (the reviewer, 2026-10-13: "this issue keeps biting us"). START_HERE
# has said "A check's own exit status decides a commit, never a pipe's" since 2026-10-06, and it was broken by the
# operator (e57d558, 2026-10-05: `echo "exit $?"`; 621d4699, 2026-10-12: `check_lane.py --doc-only | tail -1` committed
# over a FAIL) and by another role on 2026-10-13 (a FAIL piped through tail went on to `git merge`; git refused only
# because main had moved). Refused for every role, the operator too: a command in which a check (CHECKS) is followed
# by a commit, merge, push or tag (GATED_STEPS) that its failure cannot stop - the check piped into another command
# without `set -o pipefail` (the pipe's status is the last command's), followed by `;` or a newline without `set -e`
# before it, `check && echo ...;` (a failure in an && list does not stop even under set -e), or `check || true`. Read in
# the command and one level into a script it runs. Its status counts when the command uses it: `if ! check; then`,
# `check || { ...; exit 1; }`, `check && git commit`, or `set -e` before a check alone on its line.
CHECKS = tuple(GUARD.get("checks", ()))
GATED_STEPS = {"commit", "merge", "push", "tag", "update-ref", "cherry-pick", "am"}
STEP_SPLIT = re.compile(r"(\|\||&&|\|&?|;|(?<![<>&])&(?![>&])|\n)")
LEAD_WORDS = {*KEYWORDS, "(", "time", "command", "exec"}
# a case's head and an arm's pattern before a statement's program (item 5 of notes/PLAN-KNOWN-GAPS-SEVEN.md: `case x in
# a) pytest | tail;; esac` had passed both check rules); a pattern's `|` alternatives are split as a pipe, so `b)` too
CASE_LEAD = re.compile(r"^\s*(?:case\s.*?\sin\s+)?" + CASE_PATTERN)
# a wrapper (PREFIX's list) before the program, with its options: `nohup pytest | tail` is pytest's (message #67's sweep)
WRAP_HEAD = re.compile(r"(?:\S*/)?(?:g?timeout|chrt|flock|script|" + "|".join(WRAP_NAMES) + r")")
WRAP_WHOLE = re.compile(WRAP)
# a runner at a statement's head, read by RUNNER itself - one definition of its extent for every rule (mishmeret-
# architect's #938 condition 1: the check rules had read check.py by a clause of their own, and `pytest; python3
# .claude/check.py -- git push origin main` passed the check-status rule)
RUN_AT = re.compile(RUNNER + r"(?=\s|$)")


def _words(stmt):
    """The statement's words with what stands before its program taken off: a case arm's pattern, keywords,
    assignments, env and its options, a wrapper and its options (`timeout N`, `nohup`); and the keywords so taken, as a
    set."""
    stmt = CASE_LEAD.sub("", stmt, count=1)
    # a group's `{`, never a parameter's `${` (`timeout ${T:-600} pytest`: V55 LOW 1)
    words, lead = re.sub(r"(?<!\$)\{", " { ", stmt.replace("(", " ( ")).split(), set()
    while words:
        w = words[0]
        if w in LEAD_WORDS or w == "env":
            lead.add(w)
            words = words[1:]
        elif "env" in lead and w in ("-u", "--unset"):
            words = words[2:]
        elif ASSIGNS.match(w) or ("env" in lead and w.startswith("-")) \
                or (w == "-p" and lead & {"time", "command"}):     # `time -p pytest | tail` (V55 LOW 2); never -v
            words = words[1:]
        elif WRAP_HEAD.fullmatch(w):
            # the shortest wrapper whose next word is no option and no number: with no program to anchor it (PREFIX
            # has git), an option's word argument (`sudo -u NAME`) is read as the program - a known limit
            k = next((k for k in range(1, len(words)) if WRAP_WHOLE.fullmatch(" ".join(words[:k]))
                      and not re.match(r"[-\d]", words[k])), None)
            if k is None:
                break
            words = words[k:]
        elif (r := RUN_AT.match(" ".join(words))):     # a runner (RUNNERS), its extent RUNNER's: through its `--`
            words = words[len(r.group(0).split()):]
        elif os.path.basename(w) == "uv" and (runs := _uv_run(words[1:])[1]):
            # of two readings, the one whose program the check rules know
            words = next((x for x in runs if (p := os.path.basename(x[0])) in RUN_NAMES or p in CHECKS
                          or PYTHON.fullmatch(p)), runs[0])
        else:
            break
    return words, lead


def _check_in(stmt):
    """The check a statement runs (one of CHECKS), or None."""
    words, _ = _words(stmt)
    if not words:
        return None
    # the wrapper runs its command as it is (notes/PLAN-CHECK-WRAPPER.md): `check.py [LOG] [-n N] -- <check>` is that
    # check - _words steps over it as over any runner (notes/PLAN-CHECK-WRAPPER-HOLE.md)
    prog = os.path.basename(words[0])
    if prog in CHECKS:
        return prog
    # a python by a variable (`$PY -m pytest`, `"$PY" ...`) is read as a python (girsa-verifier's LOW on 8ac9341b)
    # (quoted, `"$PY"` reaches here masked as `"   "`: its two quote marks are words of their own)
    if re.match(r"python(\d[\d.]*)?$", prog) or words[0][:1] in "\"'" or words[0].startswith("$"):
        rest = [w for w in words[1:] if w not in ("-I", "-u", "-B", "-q", '"', "'")]
        if rest[:2] == ["-m", "pytest"]:
            return "pytest"
        if rest and os.path.basename(rest[0]) in CHECKS:
            return os.path.basename(rest[0])
    return None


def _gated_step_in(stmt):
    """`git <verb>` when the statement is one of GATED_STEPS, else None."""
    words, _ = _words(stmt)
    if not words or os.path.basename(words[0]) != "git":
        return None
    i = 1
    while i < len(words) and words[i] in ("-C", "-c"):
        i += 2
    return f"git {words[i]}" if i < len(words) and words[i] in GATED_STEPS else None


def _pipelines(command, masked):
    """Each reading's (pipes, raws, starts), the opaque words folded and as written (`_levels`): the command's
    pipelines - each its statements (as masked) joined by `|`, with the operator after its last one - each pipeline's
    first statement as written, and where in `command` it starts."""
    # `X=(1 2) pytest | tail`, `env 'A%=1' pytest | tail`
    return [_split_pipes(command, _env_given(*x)) for x in dict.fromkeys((_opaque(command, masked), (command, masked)))]


def _split_pipes(command, masked):
    stmts, at = [], 0                       # (the statement as masked, the operator after it, its own text, its start)
    for m in STEP_SPLIT.finditer(masked):
        stmts.append((masked[at:m.start()].strip(), m.group(1), command[at:m.start()], at))
        at = m.end()
    stmts.append((masked[at:].strip(), "\n", command[at:], at))
    stmts = [x for x in stmts if x[0] or x[1] in ("|", "|&")]
    pipes, raws, starts, cur = [], [], [], []
    for s, op, raw, start in stmts:
        if not cur:
            raws.append(raw)
            starts.append(start)
        cur.append(s)
        if op not in ("|", "|&"):
            pipes.append((cur, op.strip() or ";"))
            cur = []
    if cur:
        pipes.append((cur, ";"))
    return pipes, raws, starts


@_twice
def check_status_refusal(command, cwd, read=_read, depth=0):
    """None to let `command` run, or the reason to refuse it: a check in it whose failure cannot stop a commit, merge,
    push or tag after it (the comment above)."""
    masked = mask(command)
    if depth == 0:
        for m, path, a in scripts_run(command, masked):
            here = _dir_before(command, masked, a, cwd)
            body = _as_run(_script(here, path, read), m, command)
            if body:
                why = check_status_refusal(body, here, read, depth + 1)
                if why:
                    return f"{why} (in the script {path})"
    for m in shell_c(command, masked):
        why = check_status_refusal(shell_arg(m), _dir_before(command, masked, m.start(), cwd), read, depth)
        if why:
            return why
    return next(filter(None, (_status_unused(command, *x) for x in _pipelines(command, masked))), None)


def _status_unused(command, pipes, raws, starts):
    """check_status_refusal's reason in one reading of the command's pipelines, or None."""
    errexit = pipefail = False
    for i, (pipe, op) in enumerate(pipes):
        first_words, lead = _words(pipe[0])
        if first_words[:1] == ["set"]:
            flags = " ".join(first_words[1:])
            if re.search(r"(?:^|\s)\+[a-z]*e|\+o\s+errexit", flags):
                errexit = False
            elif re.search(r"(?:^|\s)-[a-z]*e|-o\s+errexit", flags):
                errexit = True
            pipefail = pipefail or "pipefail" in flags
        found = [(n, c) for n, c in enumerate(_check_in(s) for s in pipe) if c]
        if not found:
            continue
        n, check = found[0]
        later = next((st for p, _ in pipes[i + 1:] for st in (_gated_step_in(x) for x in p) if st), None)
        if not later:
            continue
        # its status read at once in the next statement - `rc=$?`, `[ "${PIPESTATUS[0]}" = 0 ] || ...` - is used
        # (`$?` only where the check is not hidden in a pipe: after `check | tail` it is tail's)
        hidden = n < len(pipe) - 1 and not pipefail
        nxt_raw = raws[i + 1] if i + 1 < len(raws) else ""
        if op in (";", "\n", "&") and ("PIPESTATUS" in nxt_raw or ("$?" in nxt_raw and not hidden)):
            continue
        if hidden:
            how = f"it is piped into `{(_words(pipe[-1])[0] or ['?'])[0]}`, so the pipe's status is that command's"
        else:
            how = None
            if lead & {"if", "!", "while", "until"}:
                continue
            if op == "||":
                nxt = pipes[i + 1][0][0] if i + 1 < len(pipes) else ""
                nw, nlead = _words(nxt)
                if not nlead & {"{", "("} and nw[:1] and nw[0] in ("true", ":", "echo", "printf"):
                    how = f"`|| {nw[0]}` lets its failure through"
                else:
                    continue
            elif op == "&&":
                chain, j = [], i
                while j < len(pipes) and pipes[j][1] == "&&":
                    chain.extend(pipes[j + 1][0] if j + 1 < len(pipes) else [])
                    j += 1
                if any(_gated_step_in(x) for x in chain):
                    continue
                how = "a failure in an `&&` list does not stop the command, even under `set -e`"
            elif errexit:
                continue
            else:
                how = "it is followed by `;` or a new line with no `set -e` before it"
        return (f"refused by the role guard [check-status]: `{check}` cannot stop `{later}` later in this command - "
                f"{how}. A check's own exit status decides the step after it: run the check alone first, as "
                f"{taught(raws[i] if n == 0 else check, command[:starts[i]] if n == 0 else '', check)}, and the step "
                "after it only on its rc=0; or put `set -e` "
                "first and the check alone on its line, or `if ! <check>; then ...; exit 1; fi`")
    return None


# A CHECK PIPED INTO ANOTHER COMMAND READS AS A PASS (Board #66 A, 2026-10-20; the reviewer: "i keep seeing agents
# messing up by picking up tail's exit status. how do we fix that properly for all?"). check_status_refusal stops such a
# pipe only before a commit, merge, push or tag; a session that READ the status went on to report a failure as a pass
# (the operator, that morning: `bash commit_step12.sh | tail -6` showed exit 0 over a red gate). Refused for every role:
# a check (CHECKS) or a shell script (`bash x.sh`, `./x.sh`) anywhere but last in a pipeline, unless `set -o pipefail`
# came first or the next statement reads `${PIPESTATUS[...]}`. Read in the command, `bash -c`, and one level into a
# script it runs. Any other pipe (`git log | head`) is untouched.
def _script_in(stmt):
    """The shell script a statement runs (`bash x.sh`, `sh -e x.sh`, `./x.sh`), or None."""
    words, _ = _words(stmt)
    if not words:
        return None
    if os.path.basename(words[0]) in ("bash", "sh", "zsh"):
        return next((w for w in words[1:] if w.endswith(".sh")), None)
    return words[0] if words[0].endswith(".sh") else None


@_twice
def piped_check_refusal(command, cwd, read=_read, depth=0):
    """None to let `command` run, or the reason to refuse it: a check or a script whose status a pipe hides."""
    masked = mask(command, runs=False)          # a pipe inside "$(...)" is its own, not the check's
    if depth == 0:
        for m, path, a in scripts_run(command, masked):
            here = _dir_before(command, masked, a, cwd)
            body = _as_run(_script(here, path, read), m, command)
            if body:
                why = piped_check_refusal(body, here, read, depth + 1)
                if why:
                    return f"{why} (in the script {path})"
    runs = lambda text: next((c for pipes, _, _ in _pipelines(text, mask(text, runs=False)) for p, _ in pipes
                              for c in map(_check_in, p) if c), None)
    for m in shell_c(command, masked):
        why = piped_check_refusal(shell_arg(m), _dir_before(command, masked, m.start(), cwd), read, depth)
        if why:
            return why
        # `bash -c "<check>" | tail`: the argument runs the check, and the pipe hides the shell's status
        after = masked[m.end():].lstrip()
        if after.startswith("|") and not after.startswith("||") and runs(shell_arg(m)):
            return _piped_why(f"bash -c running {runs(shell_arg(m))}", (after[1:].lstrip("&").split() or ["?"])[0],
                              shell_arg(m), command[:m.start()])
    return next(filter(None, (_status_piped(command, *x) for x in _pipelines(command, masked))), None)


def _status_piped(command, pipes, raws, starts):
    """piped_check_refusal's reason in one reading of the command's pipelines, or None."""
    pipefail = False
    for i, (pipe, op) in enumerate(pipes):
        first_words, _ = _words(pipe[0])
        if first_words[:1] == ["set"] and "pipefail" in " ".join(first_words[1:]):
            pipefail = not re.search(r"\+o\s+pipefail", " ".join(first_words[1:]))
        if pipefail or len(pipe) < 2:
            continue
        hidden = next((c for c in (_check_in(s) or _script_in(s) for s in pipe[:-1]) if c), None)
        if not hidden and pipe[0].lstrip().startswith(("}", ")")):
            # a group piped whole (`{ pytest x; } | tail`): the checks inside it, back to where it opened
            j = i
            while j > 0 and not (_words(pipes[j][0][0])[1] & {"{", "("}):
                j -= 1
            hidden = next((c for p, _ in pipes[j:i] for c in map(_check_in, p) if c), None)
        if not hidden or (i + 1 < len(raws) and "PIPESTATUS" in raws[i + 1]):
            continue
        first = _check_in(pipe[0]) or _script_in(pipe[0])
        return _piped_why(hidden, (_words(pipe[-1])[0] or ["?"])[0], raws[i] if first else None,
                          command[:starts[i]] if first else "")
    return None


# THE REFUSAL TEACHES THE FIX (notes/PLAN-CHECK-WRAPPER.md, part 2; the first project's request, message #25): the
# piped-check and check-status refusals print the refused command up to the check, as written, then the check as the
# wrapper's line, so it is copied, not typed - with no LOG (the wrapper makes a new one, mishmeret-architect's
# condition 1). What comes before the check is kept (mishmeret-verifier's MEDIUM 1: a `cd` dropped ran the check in
# another folder, which passed; a variable dropped left `$P` empty). The shell expands the line's variables and
# substitutions before the wrapper runs; it runs no shell itself, so a check with a redirect, a pipe or a list of its
# own goes through `bash -c`. The wrapper named is the project's shim where it has one - in .mishmeret/, else .claude/,
# the config's own order (#1204) - else the check.py beside this guard, in every pin that runs it, needing no config
# (mishmeret-verifier's LOW 1). The piped-check refusal teaches a rule tied to how a result is used, not to what kind of
# command it is (the reviewer, message #46, 2026-12-06: a session judged `<a script> --help 2>&1 | head -20` not a
# check, and was refused; Board #25: a result acted on goes through a file, a read whose status is not acted on may
# pipe); the guard still refuses checks alone.
def wrapped(check, before=""):
    """The command `before` (as written), then the check `check` (a statement as written) as the wrapper's line."""
    text = re.sub(r"\s*2>&1\s*$", "", check.strip())
    while r := RUN_AT.match(text):      # ONE RUNNER (mishmeret-architect's #970 condition 5): a check behind check.py
        text = text[r.end():].lstrip()  # is taught as itself, not check.py inside check.py
    if re.search(r"[<>|;&]", text):
        text = "bash -c " + shlex.quote(text)
    elif re.match(r"[A-Za-z_]\w*=", text):
        text = "env " + text
    before = before.rstrip() + " " if before.strip() else ""
    shims = [os.path.join(HOOK_REPO, home, "check.py") for home in (".mishmeret", ".claude")]
    own = os.path.join(os.path.dirname(os.path.abspath(__file__)), "check.py")
    shim = next(filter(os.path.isfile, shims), own)
    return f"{before}python3 {_home_as_tilde(shim)} -n 5 -- {text}"


def _parses(line):
    """Whether bash reads `line` whole (`bash -n`, about 6 ms, run only when refusing); True where bash cannot run."""
    try:
        return subprocess.run(["bash", "-n", "-c", line], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                              stderr=subprocess.DEVNULL, timeout=5).returncode == 0
    except (OSError, subprocess.SubprocessError):
        return True


def taught(check, before="", name=None):
    """The wrapper's line a refusal teaches, in backquotes: with what stands before the check where that parses, else
    the check alone - or its name `name` - put where the check stands (mishmeret-verifier's LOW 1 on the build: a check
    inside a `for`, an `if` or a `( )` left the line before its `done`, `fi` or `)`, 214 of 5,202 on the record)."""
    line = wrapped(check, before)
    if not before.strip() or _parses(line):
        return f"`{line}`"
    alone = wrapped(re.sub(r"^\s*(?:(?:do|then|else|elif|if|while|until|!)\s+|[({]\s*)+", "", check))  # the list's word
    if name and not _parses(alone):
        alone = wrapped(name)
    return f"`{alone}`, put where the check stands in the command (with what comes before it, the line does not parse)"


def _piped_why(hidden, last, check=None, before=""):
    return (f"refused by the role guard [piped-check]: `{hidden}` is piped into `{last}`, so the exit status you see is "
            f"`{last}`'s and a failure reads as a pass. When you act on a command's result, write its output to a "
            "file, read its own status, then read the file (with tail, head or grep, as much as you need); a read "
            "whose status you don't act on may pipe. The wrapper does all "
            f"three: run it as {taught(check or hidden, before, hidden)} - its last lines, its own rc and the file")


# A TIME TYPED AHEAD OF THE CLOCK (the reviewer, 2026-10-13, Q&A #8 "go 1 and 2": "we're wasting time on this class of
# mistake. i don't part [particularly] care about time accuracy to the second, just the order of events"). Every slip
# on record was a time later than the clock - an estimate of when the work would end - or a minute left as "x". Only a
# time written after TODAY's date is judged, and every time of a range after it ("2026-10-13 14:43-15:01"); a planned
# time is written without the date. A time with an offset ("...T12:26:16+00:00") is compared as that instant.
_CLOCK = r"(\d{1,2}):(\d{2}|\d?[xX]{1,2})(?::\d{2}(?:\.\d+)?(Z|[+-]\d{2}:?\d{2})?)?"   # an offset only after seconds
_RANGE = re.compile(r"\s*(?:-|to|until)\s*" + _CLOCK)
_X_MINUTE = re.compile(r"(?<![\w:])\d{1,2}:(?:\d[xX]|[xX]{2})(?!\w)")


def future_time_refusal(text, now=None):
    """None, or the reason to refuse `text`: it holds today's date followed by a time later than `now` (a minute's
    grace), or by a minute with an x in it."""
    from datetime import datetime, timedelta
    now = now or datetime.now().astimezone()
    # A MINUTE LEFT AS X, WITH OR WITHOUT A DATE (Board #51 A, 2026-10-18: an architect's Board corner wrote one with
    # no date, the dated check let it through, and the correction cost turns) - "19:1x", "14:xx"; never a slice's "1:x"
    if (x := _X_MINUTE.search(text or "")):
        return (f"refused by the role guard [time-x]: {x.group(0)!r} leaves a minute as x - read `date` or the record, "
                "and write the minute it says, or no time at all")
    stamp = re.compile(re.escape(now.strftime("%Y-%m-%d")) + r"(?:,\s*|\s+|T)" + _CLOCK)
    for m in stamp.finditer(text or ""):
        times, at = [m.groups()], m.end()
        while (r := _RANGE.match(text, at)):
            times.append(r.groups())
            at = r.end()
        for hh, mm, tz in times:
            written = text[m.start():at].strip()
            if not mm.isdigit():
                return (f"refused by the role guard [time-x]: {written!r} leaves a minute as x - read `date` or the record, "
                        "and write the minute it says, or no time at all")
            try:
                t = now.replace(hour=int(hh), minute=int(mm), second=0, microsecond=0)
            except ValueError:
                continue
            if tz:
                off = 0 if tz == "Z" else (1 if tz[0] == "+" else -1) * (int(tz[1:3]) * 60 + int(tz[-2:]))
                t = t.replace(tzinfo=None) - timedelta(minutes=off) + now.utcoffset()
                t = t.replace(tzinfo=now.tzinfo)
            if t > now + timedelta(minutes=1):
                return (f"refused by the role guard [time-ahead]: {written!r} is later than the clock ({now:%H:%M}) - a time is "
                        "read from the hooks' \"Now:\" line, `date` or a record, never typed ahead; tell events in order and by their record "
                        "(a commit, a ruling, a Board item), and write a plan's time without the date")
    return None


# what the time check reads: the text a file tool writes into a document, a Board post, a commit message, and a
# command that writes a document (girsa-verifier's LOW on 19170cc1: `cat >>`, `sed -i` and a script's .write() were
# not read - the way most notebook and review text is written)
TIME_CHECKED_FILES = (".md", ".txt")
TIME_CHECKED_COMMAND = re.compile(r"board\.py|git\s+(?:-C\s+\S+\s+)?(?:commit|tag)\b")
NAMES_A_DOCUMENT = re.compile(r"\.(?:md|txt)\b")
WRITES = re.compile(r">|\btee\b|\bsed\s+(?:-\w+\s+)*-i|\.write\(|write_text\(")
# -F only as a message file's flag, after git commit or tag or land.py commit (#86): `git grep -F PATTERN` or text
# quoting one is no message; a backslash-newline continues the command (V78 NOTE 1). Each of board.py's message
# files (#96: --text-file and --summary-file had been missed), and a prefix argparse takes for one (`--text-f`)
_TEXT_FILE_ARG = re.compile(r"--(?:answer|body|text|summary)-(?:f(?:i(?:le?)?)?)?[=\s]+(\"[^\"]+\"|'[^']+'|\S+)"
                            r"|(?:git\s+(?:-C\s+\S+\s+)?(?:commit|tag)|land\.py\s+commit)\b(?:[^;&|\n]|\\\n)*?\s-F\s+"
                            r"(\"[^\"]+\"|'[^']+'|[^\s-]\S*)")


def checked_texts(tool, tool_input, cwd, read=_read):
    """Each text one tool call writes that the time check and the id check read, in order, each read only when
    reached - ONE GATHERER for both (mishmeret-architect's condition 1 on notes/PLAN-ID-AHEAD.md, #1242)."""
    if tool in ("Edit", "Write"):
        path = tool_input.get("file_path") or ""
        if not path.endswith(TIME_CHECKED_FILES):
            return
        # ONLY THE LINES THE CALL ADDS (Board #51 A): a notebook rewritten whole, or an edit around an old line, carries
        # lines written before a check judged them (an x minute in the history) - not this call's to answer for
        new = tool_input.get("new_string") if tool == "Edit" else tool_input.get("content")
        old = tool_input.get("old_string") if tool == "Edit" else read(path)
        kept = set((old or "").splitlines())
        yield "\n".join(line for line in (new or "").splitlines() if line not in kept)
    elif tool == "Bash":
        command = tool_input.get("command") or ""
        if not (TIME_CHECKED_COMMAND.search(command)
                or (NAMES_A_DOCUMENT.search(command) and WRITES.search(command))):
            return
        yield command
        for m in _TEXT_FILE_ARG.finditer(command):
            name = _expand((m.group(1) or m.group(2)).strip("\"'"), command)
            yield read(name if os.path.isabs(name) else os.path.join(cwd, name)) or ""


def time_refusal(tool, tool_input, cwd, read=_read, now=None, state=None, others=None):
    """The time check and the id check for one tool call (every role, the operator too); `state` and `others` as
    id_ahead_refusal's, each Board read once per call."""
    state = state or _once(board_state)
    for text in checked_texts(tool, tool_input, cwd, read):
        why = future_time_refusal(text, now) or id_ahead_refusal(text, state, others)
        if why:
            return why
    return None


# THE ID CHECK (rule reach 1a: notes/PLAN-ID-AHEAD.md; mishmeret-architect's notes/design/rule-reach-2026-12-16.md and
# id-ahead-2026-12-17.md): a `#N` written ahead of its Board's record - guessed, or written before the send that
# issues it - is refused; a reader would follow it to another message, or none. Its Board is this project's, or
# another's when that project's name stands just before it, ID_NAME_TO_NUMBER apart (`Girsa #N`, `Girsa's Board
# (#N`; mishmeret-verifier's LOW 2 on 08b63e6, mishmeret-architect's #1267) - a path's part or a role's name is no
# project's: a role named may be the message's receiver or its sender, #1242 Q1. ID_NAME_BEFORE bounds the text read
# before each number. An item after one of ID_ITEM_WORD's words. Ahead by 1 to ID_WINDOW, on a Board past ID_FLOOR
# messages: further ahead, or on a smaller Board, a number is as likely a count, an issue or a color.
ID = re.compile(r"(?<![\w&#])#(\d{1,6})(?![\w;])")
ID_ITEM_WORD = re.compile(r"(?:Board|item|decision|question)\s*$")
ID_NAME_BEFORE = 60
ID_NAME_TO_NUMBER = r"(?:'s|:)?\s+(?:(?:Board|item|message|decision|question)\s+)?\(?$"
ID_WINDOW = 20
ID_FLOOR = 200


def board_state(name=None):
    """(its last message, its last item, its messages) of this project's Board, or of `name`'s in the config's
    `projects`; (0, 0, 0) for a Board that is none or cannot be read."""
    try:
        import board        # its import reads the config's Board part, which a project may lack (#2788)
        if name:
            events = board.read_events(config.other_project(name)["board_dir"])
        elif BOARD:
            events = board.read_events()
        else:
            return 0, 0, 0
        messages, items = board.messages(events), board.items(events)
    except (config.ConfigError, KeyError, OSError, ValueError):
        return 0, 0, 0
    return max(messages, default=0), max(items, default=0), len(messages)


def _once(state):
    """`state`, each name's answer kept for the call."""
    kept = {}
    return lambda name: kept[name] if name in kept else kept.setdefault(name, state(name))


def id_ahead_refusal(text, state=None, others=None):
    """None, or the reason to refuse `text`: it holds a `#N` ahead of its Board's record. `state(name)` gives a Board's
    (last message, last item, messages), its default the live Boards (the build's replay passes each Board's state at
    a write's moment: mishmeret-verifier's LOW 1 on the plan); `others` the projects' names, the config's by default."""
    found = list(ID.finditer(text or ""))
    if not found:
        return None
    state = state or _once(board_state)
    others = list(_CFG.get("projects") or {}) if others is None else others
    for m in found:
        n, before = int(m.group(1)), text[max(0, m.start() - ID_NAME_BEFORE):m.start()]
        # ANOTHER PROJECT'S NUMBER HAS ITS NAME JUST BEFORE IT (`Girsa #N`, `Girsa's Board #N`; mishmeret-verifier's
        # LOW 2 on 08b63e6: a name anywhere in the characters before - "move to Mishmeret at step 4 (Board #114 A)" -
        # read 46 of the first project's own items as Mishmeret's). A path's part or a role's name is none (#1242 Q1)
        name = next((o for o in others if re.search(r"(?i)(?<![\w./-])" + re.escape(o) + ID_NAME_TO_NUMBER, before)),
                    None)
        last_message, last_item, count = state(name)
        if count <= ID_FLOOR:
            continue
        item = bool(ID_ITEM_WORD.search(before))
        if 1 <= n - (last_item if item else max(last_message, last_item)) <= ID_WINDOW:
            where = f"{name}'s Board" if name else "this project's Board"
            last = f"item #{last_item}" if item else f"message #{last_message}"
            return (f"refused by the role guard [id-ahead]: #{n} is ahead of {where} (its last {last}) - a number is "
                    "copied from what board.py printed, never written before it is issued: send first, then write it; "
                    "a search for a number goes in a call of its own. Read as: a message `#N`; an item when Board, "
                    "item, decision or question stands before it; another project's `<its name> #N` with its name "
                    "just before it")
    return None


def edit_refusal(role, path, main_tree=is_main_tree):
    """None to let a file tool write `path` as `role`, or the reason to refuse it."""
    if not path:
        return None
    here = os.path.dirname(os.path.abspath(os.path.expanduser(path)))
    while here and not os.path.isdir(here):
        parent = os.path.dirname(here)
        if parent == here:
            return None
        here = parent
    repo = foreign_tree(here)                   # every role, the operator too
    if repo:
        return foreign_refusal(repo)
    if role == OPERATOR:
        return None
    if main_tree(here):
        no_role = (" (this session was started without a role: a one-off session works in a worktree)"
                   if role == NO_ROLE else "")
        return ("refused by the role guard [main-tree-edit]: this file is in the main tree or a root the project lists, which only the "
                f"operator ({OPERATOR}) changes - edit your worktree's copy and land with `git merge --ff-only`, or "
                f"{ask(OPERATOR, 'a HANDOFF')}" + no_role)
    return None


def role_of(event, argv):
    """The role the guard judges: ROLE on the command line (a probe), else the session's agent_type, else NO_ROLE -
    which is refused what every role but the operator is refused (the reviewer, 2026-10-04). A SUBAGENT IS NO ROLE (M07
    item 2, notes/PLAN-SUBAGENT-ROLE.md; girsa-architect's answer): inside one, `agent_type` is the subagent's own type
    and an `agent_id` is present, so a subagent of the operator's type had the operator's rights. It is judged as a
    name no role has: refused a push, a commit and land.py. Measured (Claude Code 2.1.322): a role's own session
    carries no `agent_id`."""
    if len(argv) > 1:
        return argv[1]
    if event.get("agent_id"):
        return f"a subagent of type {event.get('agent_type') or 'unknown'}"
    return event.get("agent_type") or NO_ROLE


# THE GUARD KEEPS ITS OWN DEADLINE (notes/PLAN-GUARD-TIMEOUT.md; Board #104 A, fail closed): past the hook's
# `"timeout": 15` Claude Code runs the call unjudged, so the guard judges in a child process and refuses a call it
# has not judged in DEADLINE seconds - a child, since a signal does not stop a long regex match.
DEADLINE = 12


def _judged_within(deadline, judge):
    """`judge()`'s exit status, run in a forked child; None when it has not answered in `deadline` seconds (the
    child killed). Without fork (Windows) it runs here, with no deadline."""
    if not hasattr(os, "fork"):
        return judge()
    sys.stdout.flush()
    sys.stderr.flush()
    pid = os.fork()
    if pid == 0:
        code = 2
        try:
            try:                    # its own group, killed as one: no git it started outlives it
                os.setpgid(0, 0)
            except OSError:         # refused under load (measured, #1633): the parent's own call makes the group
                pass
            code = judge()
        finally:
            sys.stdout.flush()
            sys.stderr.flush()
            os._exit(code if isinstance(code, int) else 0)
    try:
        os.setpgid(pid, pid)        # set from both sides: whichever runs first, the group is there
    except OSError:
        pass
    import threading
    done = []
    waiter = threading.Thread(target=lambda: done.append(os.waitpid(pid, 0)[1]), daemon=True)
    waiter.start()
    waiter.join(deadline)
    if done:
        return os.waitstatus_to_exitcode(done[0])
    try:
        os.killpg(pid, 9)
    except (ProcessLookupError, PermissionError):  # the group gone, or not yet made: the child alone
        os.kill(pid, 9)
    waiter.join()
    return None


def main(argv):
    if argv[1:2] == ["--tools"]:
        return tools_report()
    try:
        event = json.load(sys.stdin)
    except (ValueError, RecursionError) as e:
        return refuse(f"refused by the role guard [guard-fault]: the call could not be read ({type(e).__name__}) - "
                      f"nothing was checked, so nothing runs; tell {OPERATOR}, which owns the hooks", {}, NO_ROLE)
    # THE GUARD FAILS CLOSED ON ITS OWN FAULT (girsa-architect's Mishmeret audit, item 118, 1): an exception inside a
    # rule left Python with exit 1, which Claude Code reads as a non-blocking error, so the command ran - a push whose
    # tool_input was a string went through. Now the fault is printed and the command refused.
    try:
        role = role_of(event, argv)
    except Exception:
        role = NO_ROLE

    def judge():
        try:
            return check(event, argv)
        except BaseException as e:      # SystemExit, KeyboardInterrupt too: a bare exit 2 refuses unsaid (#1633)
            return refuse(f"refused by the role guard [guard-fault]: the guard itself failed "
                          f"({type(e).__name__}: {e}) - nothing was checked, so nothing runs; tell {OPERATOR}, "
                          "which owns the hooks", event, role)
    code = _judged_within(DEADLINE, judge)
    if code is None:
        return refuse(f"refused by the role guard [too-long]: the guard could not judge this call in {DEADLINE} s, and "
                      "past the hook's limit it would run unjudged - write a big file with the Write tool, or "
                      "split the command", event, role)
    if code not in (0, 2):                      # the child killed (a signal: negative) - any other exit lets it run
        import signal
        how = f"by {signal.Signals(-code).name}" if code < 0 and -code in signal.valid_signals() else f"with {code}"
        return refuse(f"refused by the role guard [guard-fault]: the guard's judging stopped {how} - nothing was "
                      f"checked, so nothing runs; tell {OPERATOR}, which owns the hooks", event, role)
    return code


# EVERY TOOL THROUGH THE GUARD (notes/PLAN-EVERY-TOOL.md; the reviewer's Q1-Q3, 2026-11-27; girsa-architect's Q-A and
# Q-B): the hook's matcher is `*`, so a call of any tool comes here. Monitor runs its command in a shell, as Bash does;
# a tool `guard.tools` names is its owners' alone (`["*"]` every role of the config; a subagent is no role, so never
# one); and a tool none of these place, nor one that only reads, asks, talks or keeps the session's own tasks (PASSES:
# the record's, the first project's agent files', and Claude Code's own plan and notice tools), is refused until it is
# placed - an MCP tool too, since an account's connectors reach every session - so a tool Claude Code adds is not let
# through unjudged (pi's extension blocks every tool it does not know).
SHELL_TOOLS = ("Bash", "Monitor")
PASSES = frozenset({"Read", "Glob", "Grep", "WebFetch", "WebSearch", "SendMessage", "ListAgents", "ToolSearch", "Skill",
                    "AskUserQuestion", "TaskStop", "Agent", "SubagentHandback", "SendFeedback", "CronCreate", "CronList",
                    "CronDelete", "Artifact", "ArtifactComments", "ReportFindings", "EnterPlanMode", "ExitPlanMode",
                    "PushNotification"})
TOOLS = GUARD.get("tools", {})      # {tool name glob: [role, ...] or ["*"]}; absent (config.OPTIONAL): none
ROLE_NAMES = frozenset(r["name"] for r in _CFG["roles"])


def placed(tool):
    """True when the guard judges `tool`, passes it, or `guard.tools` names it."""
    return (tool in SHELL_TOOLS or tool in FILE_TOOLS or tool in PASSES
            or any(fnmatch.fnmatchcase(tool, p) for p in TOOLS))


def tool_refusal(tool, role):
    """None, or the reason to refuse `role` the tool: another's by `guard.tools`, or one the guard does not know."""
    named = [o for p, o in TOOLS.items() if fnmatch.fnmatchcase(tool, p)]
    if any(role not in (ROLE_NAMES if o == ["*"] else o) for o in named):
        if all(o == ["*"] for o in named):
            return (f"refused by the role guard [tool-owner]: `{tool}` is for the project's roles (the config's `guard.tools`), "
                    f"and this session is {role} - a role's own session runs it")
        owners = sorted({r for o in named if o != ["*"] for r in o})
        return (f"refused by the role guard [tool-owner]: `{tool}` is {' and '.join(owners)}'s alone (the config's `guard.tools`) - "
                f"{ask(owners[0])}")
    if placed(tool):
        return None
    return (f"refused by the role guard [tool-unknown]: `{tool}` is a tool it does not know - each tool is judged, or placed as one "
            f"that only reads, asks or talks, before it runs; {ask(OPERATOR)} to place it (in Mishmeret's "
            "role_guard.PASSES, or the project's `guard.tools`)")


# ONE TEXT AND ONE DOORBELL (#124; the reviewer: "go. and the guard enforces it. mid-turn sendmess only when the
# message is marked URGENT:"; notes/PLAN-WATCH-FAULTS.md item 12; mishmeret-architect's conditions 1-11 in
# notes/design/watch-faults-2026-12-08.md). Where this project's watch rings (board.ringing()), a role's message is a
# Board message, the ring its doorbell; a SendMessage cuts into the receiver's turn, so it passes only as the pointer
# `URGENT: message #N` to an open Board message of this role's to that receiver, its own text marked "URGENT:" - the
# way around the refusal is the rule itself. Read `message`, never Claude Code's shortened `content`. Where nothing
# rings, it passes: the copy by hand is then the doorbell.
# KEEP-ALIVES ARE RETIRED (Mishmeret's Board #38 A; notes/PLAN-IDLE-LIMIT.md, mishmeret-architect's condition 7): a
# role's message beginning KEEPALIVE (role_usage.PING) is refused first, as [keepalive], for every role, ringing or
# not, to any address - an idle role is finished at its limit and started again by its work.
# ANOTHER PROJECT'S ROLE, by its exact name in `projects` (notes/PLAN-CROSS-SEND.md; the audit's Should fix 1, as
# amended by the architect's 5c19dda - the scaffold that passed every copy came down): ONE DOORBELL PER RECEIVER.
# Where THAT project's watch rings (its rings.txt, config.other_project's "rings", by ringing()'s rule), the same
# rule as here, its URGENT #N read on ITS Board; where it does not, the copy passes - the doorbell by hand. While a
# project in `projects` cannot be read, its watch is not known to ring and its roles' names are unknown: an address
# that is none of this project's roles passes (the architect's #690; a refused copy would wait forever). Every other
# address (uds:, a session id, bridge:, a prefix, an unknown name) is this project's.
URGENT = re.compile(r"URGENT: message #(\d+)\b")


def _other_projects():
    """({another project's role: (its project, config.other_project's dict)}, True when one could not be read)."""
    out, unread = {}, False
    for name in _CFG.get("projects") or {}:
        try:
            other = config.other_project(name)
            out.update({r: (name, other) for r in other["roles"]})
        except (config.ConfigError, KeyError):
            unread = True
    return out, unread


def message_refusal(role, tool_input):
    """None, or why a role's SendMessage is refused: a keep-alive (Board #38 A); not urgent where the watch rings (#124)."""
    if role not in ROLE_NAMES:
        return None
    to, text = str(tool_input.get("to") or ""), tool_input.get("message")
    text = text if isinstance(text, str) else ""
    import role_usage
    if role_usage.is_ping(text):
        return ("refused by the role guard [keepalive]: keep-alives are retired - an idle role is finished at its "
                "limit and started again by its work; send nothing to keep it up")
    if not BOARD:
        return None
    import board
    name = re.sub(r" \[[^\]]*\]$", "", to)    # "name [ref]": ListAgents' form when two sessions share a name (V103 LOW 1)
    others, unread = _other_projects()
    project, other = others.get(name, (None, None))
    if project:                                # another project's role: that project's watch decides (PLAN-CROSS-SEND)
        if not (other["rings"] and board.ringing(path=other["rings"])):
            return None
        where, sender = f"{project}'s Board", f"{_CFG['project']}/{role}"
        events = board.read_events(other["board_dir"])
        send = f"`python3 <this project's board.py> send --role {role} --to {project}/{name} --text-file F`"
    else:
        if unread and name not in ROLE_NAMES:  # another project unreadable: its roles unknown, its watch too (#690)
            return None
        if not board.ringing():
            return None
        # the Board's stand-in by its place, never MISHMERET_AS: a hook inherits the session's (agents.sh) or its own
        # (#160); the project's own layout - .mishmeret/board.py beside .mishmeret/config.json, else .claude/board/
        # (V106 LOW 1)
        stand_in = next((p for p in (".mishmeret/board.py", ".claude/board/board.py")
                         if os.path.exists(os.path.join(config.root(), p))), ".claude/board/board.py")
        where, sender, events = "the Board", role, None
        send = f"`python3 {stand_in} send --role {role} --to <role> --text-file F`"
    whose = f"{project}'s" if project else "this project's"
    head = (f"refused by the role guard [urgent-only]: the watch rings {whose} roles, so a message goes on {where} alone - {send}, and the watch rings it into the receiver's session "
            "when it is idle (#124). " +
            ("No SendMessage goes into a fence or out of one: an \"URGENT:\" message too waits for the turn's end. "
             if role in board.fenced_claude() or name in (other["fenced"] if project else board.fenced_claude()) else
             "A SendMessage cuts into its turn, for what cannot wait: send the Board message with "
             "its text beginning \"URGENT:\", then SendMessage the receiver, by its role's name, \"URGENT: message #N\". "))
    m = URGENT.match(text)
    if not m:
        return head + "This one does not begin \"URGENT: message #N\"."
    n = int(m.group(1))
    msg = board.messages(events).get(n)
    failed = ("there is no message #{n} on " + where if msg is None
              else "message #{n} is not this role's" if msg.get("role") != sender
              # to its session: a second session's (its `for`; notes/PLAN-SECOND-SESSIONS.md), else its role's
              else "message #{n} went to {to_n}, not {to}" if (msg.get("for") or msg.get("to")) != name
              else "message #{n} is already marked done" if msg.get("done")
              else "message #{n}'s own text does not begin \"URGENT:\"" if not msg.get("text", "").lstrip().startswith("URGENT:")
              else None)
    return head + failed.format(n=n, to=to, to_n=(msg.get("for") or msg.get("to")) if msg else "") + "." if failed \
        else None


# EACH REFUSAL KEPT, COUNTED PER ROLE (notes/PLAN-CHECK-WRAPPER.md, part 3; mishmeret-architect's conditions 3-4,
# notes/design/check-wrapper-2026-12-03.md): every refusal's text names its rule as a tag at one place, `refused by
# the role guard [<tag>]:`, written at its site and never renamed; where the config has the Board part, each refusal is
# a row of the Board's record - the time, the role (None for a session with none), the tag (`untagged` for a text
# without one) and the session's id, never a word of the command (a secret can be its second word). A fault writing
# the row never changes the refusal: it is said on stderr. A project with no Board keeps no record: none would read it.
TAG = re.compile(r"^refused by the role guard \[([a-z-]+)\]:")


def refuse(why, event, role):
    """Print the refusal `why`, keep its row on the Board where there is one, and return the hook's refusing status."""
    print(why, file=sys.stderr)
    if BOARD:
        try:
            import board
            board.refusal_event(role if role in ROLE_NAMES else None, (TAG.match(why) or [None, "untagged"])[1],
                                event.get("session_id"))
        except Exception as e:
            print(f"(the refusal above was not kept on the Board: {type(e).__name__}: {e})", file=sys.stderr)
    return 2


# A FILE IS WRITTEN WITH THE WRITE OR EDIT TOOL, NOT A HEREDOC (notes/PLAN-GUARD-TIMEOUT.md; the reviewer's word;
# mishmeret-architect's conditions 4-7): a heredoc's or a here-string's own text copied into a file by cat or tee -
# `cat > F <<W`, `cat <<W >> F`, `tee [-a] F <<W`, `cat <<< ... > F`. Read on the statement holding the marker,
# by the guard's own readers (_segments, HEREDOC, write_targets), never its body; the session's own words alone,
# never a script it runs. Not read: a program's own output (`python3 - <<W > F`: Write cannot stand in),
# echo or printf into a file (README's Limits).
HEREDOC_WRITERS = ("cat", "tee")
PREFIX_AT = re.compile(PREFIX)


@_twice
def heredoc_write_refusal(command, cwd):
    """None, or the reason to refuse `command`: cat or tee copies a heredoc's or here-string's text into a file."""
    if "<<" not in command:
        return None
    masked = mask(command)
    for start, at, end, _, _, jn in _segments(command, masked):
        if not (HEREDOC.search(masked, start, end) or "<<<" in masked[start:end]):
            continue
        rest = jn[PREFIX_AT.match(jn).end():].split()     # past PREFIX: the program
        prog = os.path.basename(rest[0]) if rest else ""
        if prog not in HEREDOC_WRITERS:
            continue
        here = _dir_before(command, masked, start, cwd)
        for _, _, path in write_targets(command[start:end], here):     # a cat or tee statement's: content alone
            if not path.startswith("/dev/"):
                tool = ("change it with the Edit tool" if os.path.exists(path)
                        else "write it with the Write tool")
                return (f"refused by the role guard [heredoc-write]: `{prog}` copies a heredoc into {path} - "
                        f"{tool} (a big heredoc can also outrun the guard's time limit)")
    return None


def check(event, argv):
    _found.cache_clear()        # kept for one judgment (the operator's #2212)
    _in.cache_clear()
    _git_dirs.cache_clear()
    _refs_there.cache_clear()
    _listed.cache_clear()
    tool, role = event.get("tool_name") or "", role_of(event, argv)
    if tool not in PASSES - {"Read", "Grep", "Glob", "Artifact"}:       # the calls that can reach a file
        try:
            why = sensitive_tool_refusal(tool, event.get("tool_input") or {}, event.get("cwd") or os.getcwd())
        except config.ConfigError as e:
            return refuse(f"refused by the role guard [sensitive-unread]: {e} - its list of secrets is not known, so no "
                          "command and no tool that can carry a file runs until it reads again; a message still goes: "
                          "tell the reviewer, whose terminal mends it", event, role)
        if why:                                 # every session, whatever its role (notes/PLAN-GUARD-KEYS.md, Q1)
            return refuse(why, event, role)
    why = tool_refusal(tool, role)
    if why:
        return refuse(why, event, role)
    tool = "Bash" if tool in SHELL_TOOLS else tool
    if tool == "Bash":
        why = heredoc_write_refusal((event.get("tool_input") or {}).get("command") or "",
                                    event.get("cwd") or os.getcwd())
        if why:
            return refuse(why, event, role)
    why = time_refusal(tool, event.get("tool_input") or {}, event.get("cwd") or os.getcwd())
    if why:
        return refuse(why, event, role)
    if tool in FILE_TOOLS:
        path = (event.get("tool_input") or {}).get(FILE_TOOLS[tool]) or ""
        pin = pin_of(path) if path else None
        why = (path and content_refusal(tool, os.path.expanduser(path))) or (pin_refusal(pin) if pin
                                                                          else edit_refusal(role, path))
        return refuse(why, event, role) if why else 0
    if tool == "SendMessage":
        why = message_refusal(role, event.get("tool_input") or {})
        return refuse(why, event, role) if why else 0
    if tool != "Bash":
        return 0
    command = (event.get("tool_input") or {}).get("command") or ""
    cwd = event.get("cwd") or os.getcwd()
    why = (refusal(role, command, cwd) or tmux_refusal(command, cwd) or session_refusal(command, cwd, role)
           or copy_refusal(command, cwd)
           or inplace_refusal(command, cwd) or handover_refusal(command, cwd) or pin_command_refusal(command, cwd, role)
           or check_status_refusal(command, cwd)
           or piped_check_refusal(command, cwd) or sensitive_refusal(command, cwd, role)
           or script_refusal(command, cwd, role))
    return refuse(why, event, role) if why else 0


def granted(text):
    """The tools an agent file's frontmatter grants (`tools: A, B` or a `- A` list), or None: no `tools:` line grants
    every tool, which cannot be listed."""
    head = text.split("\n---", 1)[0] if text.startswith("---") else ""
    m = re.search(r"^tools:[ \t]*(.*)\n?((?:[ \t]*-[ \t]*\S.*\n?)*)", head, re.M)
    if not m:
        return None
    return [t.strip().strip("'\"") for t in m.group(1).split(",") + re.findall(r"-[ \t]*(\S.*)", m.group(2))
            if t.strip()]


def tools_report(root=None):
    """`role_guard.py --tools` (LOW 1 of girsa-verifier's review): each tool a role's agent file grants that the guard
    refuses as unknown, as `role: tool`; exit 1 when any. A grant of a whole MCP server (`mcp__<server>`) is placed
    when a `guard.tools` glob covers every tool of it. Run at a pin bump, before the roles meet the refusal."""
    root, missing = root or HOOK_REPO, []
    for role in sorted(ROLE_NAMES):
        path = os.path.join(root, ".claude", "agents", role + ".md")
        if not os.path.isfile(path):
            continue                            # a pi role, or one started with no agent file
        for t in granted(open(path, encoding="utf-8").read()) or ():
            if not placed(t + "__*" if t.startswith("mcp__") and "__" not in t[5:] else t):
                missing.append(f"{role}: {t}")
    print("\n".join(missing) or "every tool an agent file grants is placed")
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
