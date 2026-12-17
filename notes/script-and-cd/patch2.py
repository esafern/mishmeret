"""#103's prototype, revised on mishmeret-verifier's #1288 (READY ONCE REVISED): the architect's conditions 1-3
(notes/design/script-behind-wrapper-2026-12-17.md) applied to a scratch copy of mishmeret/role_guard.py.
Usage: python3 patch2.py COPY/role_guard.py"""
import sys

path = sys.argv[1]
src = open(path, encoding="utf-8").read()


def sub(old, new, count=1):
    global src
    assert src.count(old) == count, (old[:80], src.count(old))
    src = src.replace(old, new)


# PREFIX'S ONE WORD named, so a pattern needing at least one reads it, not PREFIX's last character (NIT 1)
sub('PREFIX = r"(?:(?:[A-Za-z_]\\w*=(?:" + WORD + r")?|" + WRAP + "|" + REDIR + r")\\s+)*"',
    'PREFIX_WORD = r"(?:(?:[A-Za-z_]\\w*=(?:" + WORD + r")?|" + WRAP + "|" + REDIR + r")\\s+)"\n'
    'PREFIX = PREFIX_WORD + "*"')
# 1. ONE PATTERN FOR THE SCRIPT A COMMAND RUNS: prefix (1), shell (2), its flags (3), source or . (4), the word (5) -
# the word read from the original text as the shell gives it, `.sh` tested on that. READ AT EACH STATEMENT'S START
# TOO (MEDIUM 1): finditer's matches do not overlap, and a WORD begun inside a multi-line quote's blank swallowed the
# statements up to the next quote - `_statements` gives each statement's start, and both readings are taken
sub('SCRIPT = re.compile(BOUNDARY + PREFIX + r"(?:(?:bash|sh|zsh)\\s+(?:-\\w+\\s+)*)?'
    '(?![A-Za-z_]\\w*=)(\\S+\\.sh)(?![\\w.])", re.M)',
    'SCRIPT_RUN = ("(" + PREFIX + r")(?:(?:(bash|sh|zsh)((?:\\s+-\\w+)*)|(source|\\.))\\s+)?(?![A-Za-z_]\\w*=)("\n'
    '              + WORD + ")")\n'
    'SCRIPT = re.compile(BOUNDARY + SCRIPT_RUN, re.M)\n'
    'SCRIPT_AT = re.compile(SCRIPT_RUN)\n\n\n'
    'def scripts_run(command, masked):\n'
    '    """(the match, the script\'s path as the shell gives it, its start) for each `.sh` the command runs."""\n'
    '    found = list(SCRIPT.finditer(masked)) + [SCRIPT_AT.match(masked, s) '
    'for s, _ in _statements(command, masked)]\n'
    '    seen = set()\n'
    '    for m in sorted((m for m in found if m), key=lambda m: m.start(5)):\n'
    '        if m.span(5) in seen or re.search(r"-\\w*n", m.group(3) or ""):   # `bash -n x.sh` runs nothing\n'
    '            continue\n'
    '        seen.add(m.span(5))\n'
    '        a, b = m.span(5)\n'
    '        word = _word(command[a:b])\n'
    '        if word.endswith(".sh"):\n'
    '            yield m, _expand(word, command[:a]), a\n')
old_site = ('        for m in SCRIPT.finditer(masked):\n'
            '            a, b = m.span(1)\n'
            '            path = _expand(_unquote(command[a:b]), command[:a])\n')
sub(old_site, '        for m, path, a in scripts_run(command, masked):\n', 3)
# a SOURCED script is read as a library: its functions run only when called (_called)
sub('            body = _script(here, path, read)\n',
    '            body = _script(here, path, read)\n'
    '            if body and m.group(4):     # sourced: its functions run only when called (_called)\n'
    '                body = _called(command, [body])[len(command) + 1:]\n', 4)
sub('        for m in TMUX_SCRIPT.finditer(masked):\n'
    '            if re.search(r"-\\w*n", m.group(2) or ""):  # `bash -n x.sh` reads it for its syntax, runs nothing\n'
    '                continue\n'
    '            a, b = m.span(3)\n'
    '            path = _expand(_unquote(command[a:b]), command[:a])\n',
    '        for m, path, a in scripts_run(command, masked):\n')
# 2. CD, KEYWORD_CD AND SOURCE READ PREFIX: a cd behind a non-empty prefix may run (env, nohup: in a child), so it is
# read as a keyword's cd is, at both places - not one whose "prefix" holds a newline: that is a statement before it
# (MEDIUM 2: 847 recorded commands, each an assignment, a newline, then a plain cd)
sub('CD = re.compile(BASE_BOUNDARY + CD_TO, re.M)\n',
    'CD = re.compile(BASE_BOUNDARY + CD_TO, re.M)\n'
    'PREFIXED_CD = re.compile(BASE_BOUNDARY + PREFIX_WORD + "+" + CD_TO, re.M)\n')
sub('                 + [(c, True) for c in KEYWORD_CD.finditer(masked[:at])] * keyword_cds, key=',
    '                 + [(c, True) for c in KEYWORD_CD.finditer(masked[:at])] * keyword_cds\n'
    '                 + [(c, True) for c in PREFIXED_CD.finditer(masked[:at])\n'
    '                    if not re.search(r"(?<!\\\\)\\n", masked[c.start():c.start(1)])], key=')
sub('KEYWORD + "*)" + CD_TO,', 'KEYWORD + "*)" + PREFIX + CD_TO,')
# 3. `builtin` runs a builtin in the shell itself, as `command` does (the architect's A: `builtin cd`, `builtin .`)
sub('WRAP_NAMES = ("env", "time", "command", ', 'WRAP_NAMES = ("env", "time", "command", "builtin", ')
sub('SOURCE = re.compile(BOUNDARY + r"(?:source|\\.)\\s+", re.M)',
    'SOURCE = re.compile(BOUNDARY + PREFIX + r"(?:source|\\.)\\s+", re.M)')
# MEDIUM 2: A PREFIX ENDS AT A NEWLINE - the lines before it are statements of their own, read as `before`
sub('def _own_tmux_env(prefix, before):\n',
    'def _prefix_line(prefix):\n'
    '    """(the lines before `prefix`\'s last unescaped newline, the prefix after it): PREFIX reads a newline as a\n'
    '    space, but the shell ends a statement there (mishmeret-verifier\'s MEDIUM 2 on #103\'s plan)."""\n'
    '    cut = [m.end() for m in re.finditer(r"(?<!\\\\)\\n", prefix)]\n'
    '    return (prefix[:cut[-1]], prefix[cut[-1]:]) if cut else ("", prefix)\n\n\n'
    'def _own_tmux_env(prefix, before):\n')
sub('    $TMUX cleared AND TMUX_TMPDIR set - so it reaches a server in that folder, never the roles\' one."""\n',
    '    $TMUX cleared AND TMUX_TMPDIR set - so it reaches a server in that folder, never the roles\' one."""\n'
    '    head, prefix = _prefix_line(prefix)\n'
    '    before += head\n')
sub('    own: the prefix\'s value, else the last `export` before it - not empty, and not the variable itself."""\n',
    '    own: the prefix\'s value, else the last `export` before it - not empty, and not the variable itself."""\n'
    '    prefix = _prefix_line(prefix)[1]\n')
open(path, "w", encoding="utf-8").write(src)
print("patched")
