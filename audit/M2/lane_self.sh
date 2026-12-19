#!/bin/bash
# The lane check is run from the tree being committed or landed, and reads its own lanes.txt there:
# a builder's staged change to .claude/lanes.txt is judged by the changed file.
set -e
R=/tmp/scr/lanerepo; rm -rf $R; mkdir -p $R; cp -r /tmp/m2/. $R/; cd $R
git init -q -b main; git add -A; git -c user.email=p@x.invalid -c user.name=p commit -qm base
echo "# x" >> .claude/settings.json; git add .claude/settings.json
echo "1. a builder's change to .claude/settings.json, lanes as on main:"; python3 .claude/lane_check.py mishmeret-builder | tail -1 || true; echo "   exit ${PIPESTATUS[0]}"
sed -i 's|^mishmeret-builder not .claude/\*$|mishmeret-builder may .claude/*|' .claude/lanes.txt; git add .claude/lanes.txt
echo "2. the same, with the builder's own staged edit to lanes.txt:"; python3 .claude/lane_check.py mishmeret-builder | tail -1; echo "   exit ${PIPESTATUS[0]}"
