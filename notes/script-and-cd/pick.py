"""The extract's commands the prototype could judge differently: a `.sh`, a cd/pushd/popd, a source or `.`, builtin.
    python3 pick.py IN.jsonl OUT.jsonl"""
import re
import sys

ANY = re.compile(r"\.sh\b|(?<![\w-])(?:cd|pushd|popd|source|builtin)(?![\w-])|(?:^|[;&|(]\s*|\n\s*|\s)\.\s")
n = k = 0
with open(sys.argv[2], "w") as out:
    for line in open(sys.argv[1]):
        n += 1
        if ANY.search(line):
            k += 1
            out.write(line)
print(sys.argv[1].rsplit("/", 1)[-1], "commands", n, "picked", k)
