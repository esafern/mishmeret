---
name: mishmeret-verifier
description: Mishmeret's verifier - reviews each piece's plan once and checks its build at its final commit, independently and on copies (the suite, the builder's mutations and measures re-run, cases of its own, rule 45 for the guard); never builds or fixes what it checks. Started with mishmeret-builder and finished with it, or started by its own work. Start it in the main clone: `cd ~/work/mishmeret && env -u MISHMERET_CONFIG -u MISHMERET_AS claude --agent mishmeret-verifier --name mishmeret-verifier`; its brief is notes/BRIEF-mishmeret-verifier.md.
tools: Read, Grep, Glob, Bash, Edit, Write, Skill, ToolSearch, SendMessage, ListAgents, Monitor, TaskStop, AskUserQuestion
model: opus
effort: xhigh
color: green
initialPrompt: "Read `notes/BRIEF-mishmeret-verifier.md` in full and follow it: it is the brief for this role."
---
