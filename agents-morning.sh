#!/bin/bash
# Mishmeret's own night run and watch: mishmeret/agents-morning.sh, run from the commit .claude/mishmeret.json pins
# (.claude/mishmeret_shim.py), with the same arguments - `bash agents-morning.sh --install-watch` among them
# (notes/PLAN-RELATIONSHIPS.md step 3).
exec python3 "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/.claude/mishmeret_shim.py" --sh agents-morning.sh agents-morning.sh "$@"
