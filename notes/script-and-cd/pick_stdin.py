"""The extract's commands pick.py leaves out that STDIN_SHELL or PIPED_TO_SHELL reading PREFIX could judge
differently (the architect's #1294 condition 2): a heredoc, or a pipe into a shell.
    python3 pick_stdin.py IN.jsonl OUT.jsonl"""
import re
import sys

PICKED = re.compile(r"\.sh\b|(?<![\w-])(?:cd|pushd|popd|source|builtin)(?![\w-])|(?:^|[;&|(]\s*|\n\s*|\s)\.\s")
STDIN = re.compile(r"<<|\|\s*\S*(?:bash|sh|zsh|dash|ksh)\b")
n = k = 0
with open(sys.argv[2], "w") as out:
    for line in open(sys.argv[1]):
        n += 1
        if STDIN.search(line) and not PICKED.search(line):
            k += 1
            out.write(line)
print(sys.argv[1].rsplit("/", 1)[-1], "commands", n, "picked", k)
