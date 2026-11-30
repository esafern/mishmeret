---
name: mishmeret-operator
description: Mishmeret's operator - the main clone (~/work/mishmeret) is its alone: it lands each piece mishmeret-verifier has checked, makes the pin of main's new head at each landing, moves Mishmeret's own pin, keeps Mishmeret's Board, and pushes on the reviewer's word only. Started each morning, finished after two hours idle, started again by its work. Start it in the main clone: `cd ~/work/mishmeret && env -u MISHMERET_CONFIG -u MISHMERET_AS claude --agent mishmeret-operator --name mishmeret-operator`; its brief is notes/BRIEF-mishmeret-operator.md.
tools: Read, Grep, Glob, Bash, Edit, Write, Skill, ToolSearch, SendMessage, ListAgents, Monitor, TaskStop, AskUserQuestion
model: opus
effort: high
color: yellow
initialPrompt: "Read `notes/BRIEF-mishmeret-operator.md` in full and follow it: it is the brief for this role."
---
