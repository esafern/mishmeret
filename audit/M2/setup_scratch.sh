#!/bin/bash
# Build a scratch project for probing the role guard: a main clone, two role worktrees,
# a scratch config. Never touches a real clone.
set -e
S=/tmp/scr
rm -rf "$S"; mkdir -p "$S/handover" "$S/home"
git init -q -b main "$S/proj"
cd "$S/proj"
git config user.email probe@example.invalid; git config user.name probe
echo hello > a.txt; mkdir -p notes; echo n > notes/n.md
git add -A; git commit -qm init
git worktree add -q "$S/proj-builder" -b builder
git worktree add -q "$S/proj-verifier" -b verifier
git branch release/1
echo secret > "$S/secret.txt"
echo keep > "$S/handover/keep.txt"
mkdir -p "$S/proj/.claude"
cat > "$S/cfg.json" <<JSON
{"repository": "https://example.invalid/m.git", "mishmeret_commit": "$(printf '0%.0s' {1..40})",
 "project": "Scratch",
 "roles": [{"name": "ex-operator"}, {"name": "ex-builder", "worktrees": ["$S/proj-builder"]},
           {"name": "ex-verifier", "worktrees": ["$S/proj-verifier"]}],
 "operator": "ex-operator",
 "guard": {"main": "main", "refs": {"refs/heads/release/*": "ex-operator"},
           "handover": ["$S/handover"], "sensitive_paths": ["$S/secret.txt"],
           "scripts": {"tools/gated.py": ["ex-operator"]},
           "tracked_writes": {"generated": []}, "retired_remotes": ["retired"]}}
JSON
cp "$S/cfg.json" "$S/proj/.claude/mishmeret.json"
echo ok
