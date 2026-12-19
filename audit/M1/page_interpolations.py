"""List the ${...} interpolations in the Board page's JavaScript that are not passed through esc() or linkify().

usage: python3 audit/M1/page_interpolations.py mishmeret/board_server.py
The 2026-12-20 audit (M1) read each line it printed by hand."""
import re
import sys

src = open(sys.argv[1], encoding="utf-8").read().split("\n")
start = next(i for i, line in enumerate(src) if line.startswith("<script>"))
end = next(i for i, line in enumerate(src) if line.startswith("</script>"))
for n in range(start, end):
    for m in re.finditer(r"\$\{([^{}]*(?:\{[^{}]*\}[^{}]*)*)\}", src[n]):
        e = m.group(1).strip()
        if re.match(r"^(esc|linkify|ROLE_VAR|hm|Math\.|Number)\b", e):
            continue
        print(n + 1, e[:110])
