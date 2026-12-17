"""#103's prototype, third: patch2.py (the verifier's #1288) and mishmeret-architect's #1294 conditions 1-4
(notes/design/script-and-cd-2026-12-17.md), on a scratch copy of mishmeret/role_guard.py.
Usage: python3 patch3.py COPY/role_guard.py"""
import sys

path = sys.argv[1]
src = open(path, encoding="utf-8").read()


def sub(old, new, count=1):
    global src
    assert src.count(old) == count, (old[:80], src.count(old))
    src = src.replace(old, new)


# 1. ONE PATTERN FOR THE SCRIPT A COMMAND RUNS, read at BOUNDARY and at each statement's start (#1288 MEDIUM 1)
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
# A SOURCED SCRIPT IS CUT AS A LIBRARY (#1294 condition 1: _called takes what runs as an argument of its own)
sub('            body = _script(here, path, read)\n',
    '            body = _script(here, path, read)\n'
    '            if body and m.group(4):     # sourced: its functions run only when called (_called)\n'
    '                body = _called("", [body], runs=command)\n', 4)
sub('def _called(body, libs):\n', 'def _called(body, libs, runs=None):\n')
sub('    runs = [mask(body)] + [_outside(mk, [(s, e) for _, s, e in defs]) for _, mk, defs in cut]\n',
    '    first = body if runs is None else runs        # what runs: the script, or the command that sources the libs\n'
    '    runs = [mask(first)] + [_outside(mk, [(s, e) for _, s, e in defs]) for _, mk, defs in cut]\n')
sub('    return "\\n".join([body] + [_outside(text, [(s, e) for n, s, e in defs if n not in called]) '
    'for text, _, defs in cut])\n',
    '    return "\\n".join(([body] if body else []) + '
    '[_outside(text, [(s, e) for n, s, e in defs if n not in called])\n'
    '                                                for text, _, defs in cut])\n')
sub('        for m in TMUX_SCRIPT.finditer(masked):\n'
    '            if re.search(r"-\\w*n", m.group(2) or ""):  # `bash -n x.sh` reads it for its syntax, runs nothing\n'
    '                continue\n'
    '            a, b = m.span(3)\n'
    '            path = _expand(_unquote(command[a:b]), command[:a])\n',
    '        for m, path, a in scripts_run(command, masked):\n')
# 4. A CD BEHIND A PREFIX IS READ BY BASH'S RULE (#1294 condition 4; /bin/bash 3.2.57): `time` (with -p) first and
# bare, then assignments and redirections, then command (with -p) or builtin, redirections among them - a plain cd,
# which moves the shell; behind any other prefix (env, nohup, `\time`, `X=1 time`) it runs in a child: no cd
sub('CD = re.compile(BASE_BOUNDARY + CD_TO, re.M)\n',
    '# (`[ \\t]`, not `\\s`: a newline ends the statement, and the cd on the next line is a plain one)\n'
    'MOVE_PREFIX = (r"(?:time(?:[ \\t]+-p)?[ \\t]+)?(?:(?:[A-Za-z_]\\w*=(?:" + WORD + r")?|" + REDIR + r")[ \\t]+)*"\n'
    '               r"(?:(?:command(?:[ \\t]+-p)?|builtin)[ \\t]+(?:" + REDIR + r"[ \\t]+)*)*")\n'
    'CD = re.compile(BASE_BOUNDARY + MOVE_PREFIX + CD_TO, re.M)\n')
sub('    cds = sorted([(c, False) for c in CD.finditer(masked[:at])]\n',
    '    cds = sorted([(c, False) for c in CD.finditer(masked[:at]) if _bare_time(text, masked, c)]\n')
sub('def _places_before(text, masked, at, base, keyword_cds=True):\n',
    'def _bare_time(text, masked, c):\n'
    '    """False when the cd\'s prefix begins with a `time` the mask gave back from a quoted or escaped word '
    '(`\\\\time`,\n'
    '    `"time"`): that is /usr/bin/time, a child, and the cd moves nothing."""\n'
    '    t = re.match(r"(?:[;&|(`]|\\$\\()?\\s*(time)(?=\\s)", masked[c.start():c.start(1)])\n'
    '    return not t or text[c.start() + t.start(1):c.start() + t.end(1)] == "time" and \\\n'
    '        text[c.start() + t.start(1) - 1:c.start() + t.start(1)] not in ("\\\\", "\\"", "\'")\n\n\n'
    'def _places_before(text, masked, at, base, keyword_cds=True):\n')
sub('KEYWORD + "*)" + CD_TO,', 'KEYWORD + "*)" + MOVE_PREFIX + CD_TO,')
# 3. `builtin` a wrapper; THE MASK GIVES BACK every head and wrapper the patterns read (#1294 condition 3)
sub('WRAP_NAMES = ("env", "time", "command", ', 'WRAP_NAMES = ("env", "time", "command", "builtin", ')
sub('         "watch", "timeout", "gtimeout", "chrt", "flock", "script")\n',
    '         "watch", "timeout", "gtimeout", "chrt", "flock", "script", "builtin", "source", ".")\n')
sub('SOURCE = re.compile(BOUNDARY + r"(?:source|\\.)\\s+", re.M)',
    'SOURCE = re.compile(BOUNDARY + PREFIX + r"(?:source|\\.)\\s+", re.M)')
# 2. STDIN_SHELL AND PIPED_TO_SHELL READ PREFIX (#1294 condition 2)
sub('STDIN_SHELL = re.compile(r"^\\s*(?:[A-Za-z_]\\w*=(?:" + WORD + r")?\\s+|env(?:\\s+-" + WORD + r")*\\s+|exec\\s+'
    '|command\\s+)*"\n',
    'STDIN_SHELL = re.compile(r"^\\s*" + PREFIX + r""\n')
sub('PIPED_TO_SHELL = re.compile(r"\\|\\s*" + SHELL', 'PIPED_TO_SHELL = re.compile(r"\\|\\s*" + PREFIX + SHELL')
# #1288 MEDIUM 2: A PREFIX ENDS AT A NEWLINE - the lines before it are statements of their own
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
