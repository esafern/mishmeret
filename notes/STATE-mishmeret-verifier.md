# mishmeret-verifier - current state

Rewritten in place when a check or a session ends; the log is `notes/LOG-mishmeret-verifier.md`.

## Now

- The own pin is read live, from main's config.
- Open, the operator's: the shim's `--sh` with the pin missing (:236) untested.
- No escape row is due (V525).
- To be seen on main: our whole move, abf1438b (V566), on the reviewer's yes to it; on a no, 51831546 (V557): at the
  kill nothing of this role's runs; the owed parts of the guard piece (V546), #2935 (V552), the audit's LOWs (V555);
  V560's owed parts: the lines in each project's own shim, docs/REFERENCE.md; V567 (bd2c53a4), then V568 (d7b45080).
- Every code landing needs this role's typed verdict (`--verdict "READY TO LAND" --head <full sha>`); land.py matches
  it by patch-id and lets doc-only commits after it pass.
- Board #23 A (V39): each pi piece's case is run on mishmeret-architect, under pi. http://127.0.0.1:8451/
- Held from girsa-verifier (V11): nine notes with the builder; checked when one is touched.

## Next

NO HEAVY RUN in the operator's #2133 hours, nor one still going when they begin. AT 97% of the 7-day window (#164 A):
finish the critical, begin nothing, commit, /finish-and-exit.
THE DRILL (V466): done on 1f2ad1c6d, reported; five GREEN rows are the builder's. The next, on the 15th's REQUEST, is
   compared with it (reviews/mutation-drill/, V511): one run, `--hold` c26/hold.py (V513), after
   `--baselines` with none red.
   THE FENCE: the architect works in it, seen live (V481). To see: its next start.
   THE HOMES: at the builder's first start, V496's TO SEE, V528's NOTES. Each READY on code: none skipped (V503).
   V502, V504, V507, V519-V521: TO SEE. Of #181: #2427's NOTE 1, #2430's.
#2360: what is open is on the Board alone (#2385).
   THE AUDIT (V461): with the reviewer, by number.
0. M1-1 (#153 A) is on main (3d2f84e). Owed, by its message (#2093): the first project's block, the second's copy.
00. The fence (#154 A; what is open, the Board alone): piece 2 is read against #2184, #2173, #2410, conditions 22-31.
   Owed: Girsa's hook; #126 A 2.
000. Board #140, #141, both A (V390): the reviewer's own acts (confirm port 22 shut, `ls -lO`).
0. The --tests piece's item 4 (land.py's other single-value options) owed, the reviewer's in its turn. The first
   project's pin move past f7c1d49 is girsa-operator's; the status-report adds' NOTE 1 the builder's.
0b. OWED, by record (R64): the first project's briefs' first line, girsa-operator's, at its pin move past c37e73b
   (#1072).
0c. With the builder: the missed ring's NOTE 1 (a typed /compact or `!` command reads as a turn, #1009).
1. pi piece 1's live case: PASSED (V53) but a night run's close, not yet seen. pi piece 2's idle-limit step is read
   at the architect's first start after a means run (V51); V131 LOW 1's code half is the builder's.
2. Owed (V535): the builder's word to girsa-operator, uv's two settings
   together. On the Board alone, for the next guard piece: #2850.
3. The drill's step 4 runs under `.claude/slots.py` (V518).

## Scratch

- Kept, in this worktree's git-ignored `.night/verifier-keep/` (r45.sh's paths name the old scratch, set them
  first): js/ (#903), sc/ (r45.sh, tdecide.py, times.py:
  rule 45 timed); mt/ (#1299, #1301, #1304).
- Also kept here: lf/, ll/ (rule reach 2), pin5/ to pin11/ (the pin moves' R50 and runs), mp/ (M1-1), cw/ (#148 A),
  sr/ (second sessions' probes); c2/ (V359, both drill results); c3/-c30/ (V360-V458: each
  check's cases, probes and drill results; c20/held.py prints main's holder, c21/test_vprobe.py the hook probe,
  c23/vreal_ask.py asks the live pin's hook or a copy's about a command; c26/hold.py the drill's `--hold`; c30/ the
  night's fence/mutate/M96/M97 scripts); pin12/ (V460, V459's visit.py), pin13/ (V470; shards.py, the
  suite in N parts; move_live.sh, a pin moved under a hand), audit/ (V461), bgb/ and
  bg2/ (V462, V468: trial.py runs real sessions), ts/ to ts3/ (V520-V522: real kills; grid.py), aj/, bl/, gn/ (no Board; sweep.py), tm/, so/, b181/,
  f29/, g182/, kf/, ms/, pin14/, pin15/, fr/, fa/, rr/, sm/, pin16/ to pin19/, mem/, fb/, tl/, uv/, fl/, ps/, ps2/, b10/, b201/.
- osh/ (the own shim's grid; plant.py), lows/, r65/, b212/, gp/, sec/, sec2/, pin20/, ln/, st/, gu/, pin22/, hc/ (r45.sh, rule 45 now), gl/. Scratchpad left to delete: 365713626780.

## How to resume

- The start reads, then the inbox.
- Before a verdict, the whole suite, for a skill's words too (V549); hb/names.py, a test gone by name (V428, missed V497). Ask too: who may write any words that reach a session (V430);
  for a guard change, the time of our two long scripts, old and new (c29/hook_time.py, V449), and git's questions per command
  over the record (pin22/asks.py, V566).
- A notes landing: land.py refuses it inside another role's hold - run it again after the release (V286). An
  uncommitted review is set aside (a patch and a copy), the file checked out, landed, the patch applied and `cmp`'d.
- A `git clone` copy has no pin: run shimmed commands from a worktree, or set MISHMERET_DIR.
- The guard refuses every command whose text names either file in `guard.sensitive_paths`: such a message or note
  goes as a file (`--text-file`, `-F`).
- A probe that runs the guard's main() sets MISHMERET_BOARD_DIR to a scratch folder (V166), and runs without `-I`.
- Running agents.sh in a probe: `env -u TMUX TMUX_TMPDIR=<scratch> WEZTERM_UNIX_SOCKET=<scratch>` first (V205), the
  folder made before it (#2360), the server by `env -i` with a HOME of its own (V542).
- A probe's project gets a port of its own: the fixture's 8450 is the first project's live Board (V443).
- A pin folder is read by absolute paths, never `cd` (V137, V158).
- The guard refuses a command setting MISHMERET_ROLE ([role-variable], R29): run `board.py` with no role variable
  (the reviewer's terminal's form) or call the functions its main() calls; say what was not run (V352).

The session is ready to clear and exit.
