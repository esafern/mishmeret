#!/bin/bash
# Mishmeret's own roles' sessions: mishmeret/agents.sh, run from the commit .claude/mishmeret.json pins
# (.claude/mishmeret_shim.py), with the same arguments - `bash agents.sh`, `bash agents.sh ROLE`, and the watch's
# `agents.sh --watch` (notes/PLAN-RELATIONSHIPS.md step 3).
exec python3 "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/.claude/mishmeret_shim.py" --sh agents.sh agents.sh "$@"
