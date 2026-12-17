"""#103's prototype: the architect's conditions 1-3 (notes/design/script-behind-wrapper-2026-12-17.md) applied to a
scratch copy of mishmeret/role_guard.py. Usage: python3 patch.py COPY/role_guard.py"""
import sys

path = sys.argv[1]
src = open(path, encoding="utf-8").read()


def sub(old, new, count=1):
    global src
    assert src.count(old) == count, (old[:80], src.count(old))
    src = src.replace(old, new)


# 1. ONE PATTERN FOR THE SCRIPT A COMMAND RUNS: prefix (1), shell (2), its flags (3), source or . (4), the word (5) -
# the word read from the original text as the shell gives it (2), `.sh` tested on that
sub('SCRIPT = re.compile(BOUNDARY + PREFIX + r"(?:(?:bash|sh|zsh)\\s+(?:-\\w+\\s+)*)?'
    '(?![A-Za-z_]\\w*=)(\\S+\\.sh)(?![\\w.])", re.M)',
    'SCRIPT = re.compile(BOUNDARY + "(" + PREFIX + r")(?:(?:(bash|sh|zsh)((?:\\s+-\\w+)*)|(source|\\.))\\s+)?'
    '(?![A-Za-z_]\\w*=)(" + WORD + ")", re.M)\n\n\n'
    'def scripts_run(command, masked):\n'
    '    """(the match, the script\'s path as the shell gives it, its start) for each `.sh` the command runs."""\n'
    '    for m in SCRIPT.finditer(masked):\n'
    '        if re.search(r"-\\w*n", m.group(3) or ""):    # `bash -n x.sh` reads it for its syntax, runs nothing\n'
    '            continue\n'
    '        a, b = m.span(5)\n'
    '        word = _word(command[a:b])\n'
    '        if word.endswith(".sh"):\n'
    '            yield m, _expand(word, command[:a]), a\n')
old_site = ('        for m in SCRIPT.finditer(masked):\n'
            '            a, b = m.span(1)\n'
            '            path = _expand(_unquote(command[a:b]), command[:a])\n')
sub(old_site, '        for m, path, a in scripts_run(command, masked):\n', 3)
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
# 3. CD, KEYWORD_CD AND SOURCE READ PREFIX: a cd behind a non-empty prefix may run (env, nohup: in a child), so it is
# read as a keyword's cd is, at both places
sub('CD = re.compile(BASE_BOUNDARY + CD_TO, re.M)\n',
    'CD = re.compile(BASE_BOUNDARY + CD_TO, re.M)\n'
    'PREFIXED_CD = re.compile(BASE_BOUNDARY + PREFIX[:-1] + "+" + CD_TO, re.M)\n')
sub('                 + [(c, True) for c in KEYWORD_CD.finditer(masked[:at])] * keyword_cds, key=',
    '                 + [(c, True) for c in KEYWORD_CD.finditer(masked[:at])] * keyword_cds\n'
    '                 + [(c, True) for c in PREFIXED_CD.finditer(masked[:at])], key=')
sub('KEYWORD + "*)" + CD_TO,', 'KEYWORD + "*)" + PREFIX + CD_TO,')
# `builtin` runs a builtin in the shell itself, as `command` does (the architect's A: `builtin cd`, `builtin .`)
sub('WRAP_NAMES = ("env", "time", "command", ', 'WRAP_NAMES = ("env", "time", "command", "builtin", ')
sub('SOURCE = re.compile(BOUNDARY + r"(?:source|\\.)\\s+", re.M)',
    'SOURCE = re.compile(BOUNDARY + PREFIX + r"(?:source|\\.)\\s+", re.M)')
open(path, "w", encoding="utf-8").write(src)
print("patched")
