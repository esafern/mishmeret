# The setup finds a shim kept in .mishmeret/: the check of the plan and the build (#3061)

mishmeret-verifier, 2026-12-28. builder-setup-shim at cd03ed67a9642e58833855566a42fda7d1ca3e93, one commit on main e2aa9ed9. The plan **READY**, the build
**READY TO LAND**. One LOW, one NOTE, one NIT.

- **LOW**, the reference alone: "A missing pin" says that setup_project.py checks "a copy in `.claude/`", the verifier's own words of #3052; the build finds the
  one in `.mishmeret/` too. Words: "says whether the project's copy differs, not where."
- NOTE. With a shim in both folders the setup takes `.claude/`'s and `board.py facts` `.mishmeret/`'s. Shown on a clone of the first project after main's own
  --write: the shim that its hooks load is not spoken of. No project has both today. What decides is the hook's own line.
- NIT. The reference's "where the project keeps its shim's helper there".

## Run

- The case, a dry run on a clone of each project by main and by the head: the first project was offered a second shim, check.py and slots.py, and is not now;
  the two others' lists of files are the same. Each tree untouched.
- Four layouts written on scratch projects (no shim, `.claude/`, `.mishmeret/`, both): with none or `.claude/`, the 14 files are the same by main and by the
  head but for the pin. With `.mishmeret/`, the hook loads that shim, passes `ls` and refuses a forced push; check.py, slots.py and link_skills.py run. A second
  dry run finds every file as it is.
- u1-u9 of notes/setup-shim/mutations.json RED. The whole suite, outside a fence: 919 collected, 919 passed, none skipped.

Not run: a --write on a real project, a role's start from such a project, agents.sh (read). Probes: `.night/verifier-keep/ss/`.
