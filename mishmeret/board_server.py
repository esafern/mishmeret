#!/usr/bin/env python3
"""The Board's page: each role's corner (its state, what it works on, what just finished, what is next) and, below,
every role's open questions and decisions, answered with one click; mock-ups in a window of their own.

The reviewer, 2026-10-09: "we need a special screen where each agent can supply answers to my questions and present
decisions to me" (board.py says how the roles post and wait). Served on 127.0.0.1 only; it takes an answer only as JSON
from its own page (Origin and Host checked), as the review server takes rulings. Started by the operator, detached:

    python3 board_server.py --detach [--port PORT]      # its output to <board_dir>/server.log
Needs only Python's standard library."""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import board  # noqa: E402
import config  # noqa: E402
import expiring  # noqa: E402
import finish_hook  # noqa: E402  (the finishes' history: its writer, and its reader here)
import role_usage  # noqa: E402

PAGE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Girsa Board</title>
<link rel="icon" type="image/png" href="/favicon.png">
<style>
/* THE LOOK: "A - Quiet" (the reviewer's Board #28, 2026-10-13, after "this tmux panels look fine, nice clear font and muted
   colors. the girsa panel looks amateurish and non-prof."; girsa-ui-steward's sheet). One face at few sizes, neutral greys
   and 1px hairlines; colour only in small marks - a role's thin top edge and its name, a state's dot, a plan step's dot.
   No filled pills, no thick stripes, no sentence in colour. */
:root{--bg:#f5f5f4;--card:#fff;--ink:#24272b;--muted:#6b7075;--line:#e0e0dd;--accent:#0b57d0;--ok:#4f8048;
 --operator:#9a7f2e;--builder:#3d8590;--verifier:#4f8048;--ui-steward:#a75a80;--architect:#4a6fa0;
 --st-done:#4f8048;--st-next:#8a8f94;--st-working:#4f8048;--st-background:#4f8048;--st-idle:#8a8f94;--st-waiting-agent:#b07a2a;--st-waiting-reviewer:#b5493f;--st-not-running:#a0a4a8;--st-landed:#4a6f9a;
 --st-ended:var(--st-waiting-reviewer)}
@media (prefers-color-scheme:dark){:root{--bg:#161719;--card:#1d1e21;--ink:#d6d8db;--muted:#868b92;--line:#2b2d31;
 --accent:#6ab0ff;--ok:#8fb487;--operator:#bfa66e;--builder:#73aab2;--verifier:#8fb487;--ui-steward:#c793ab;--architect:#86a2c9;
 --st-done:#8fb487;--st-next:#868b92;--st-working:#8fb487;--st-background:#8fb487;--st-idle:#7b8087;--st-waiting-agent:#cda265;
 --st-waiting-reviewer:#d9857b;--st-not-running:#575c62;--st-landed:#8fb0d6}}
*{box-sizing:border-box}
html,body{height:100%;margin:0}
body{background:var(--bg);color:var(--ink);font:13px/1.5 -apple-system,"Segoe UI",system-ui,sans-serif;display:flex;
 flex-direction:column;overflow:hidden;-webkit-font-smoothing:antialiased;font-feature-settings:"tnum"}
header{display:flex;align-items:baseline;gap:14px;padding:10px 14px 8px;margin:0 0 10px;border-bottom:1px solid var(--line);flex:none}
h1{font-size:14px;font-weight:600;margin:0;white-space:nowrap}
#held{margin-left:auto;font-size:12px;font-weight:500;color:var(--st-waiting-agent);border:1px solid var(--st-waiting-agent);
 border-radius:4px;padding:1px 8px}#held:empty{display:none}
#quiet{font-size:12px;font-weight:600;color:var(--st-waiting-agent);border:1px solid var(--st-waiting-agent);border-radius:4px;
 padding:1px 8px}#quiet:empty{display:none}
#usage{font-size:12px;color:var(--muted)}#usage:empty{display:none}#usage.warn{color:var(--st-waiting-agent);font-weight:600}.key{display:flex;gap:10px;flex-wrap:wrap;color:var(--muted);font-size:11.5px}
.key span::before{content:"";display:inline-block;width:7px;height:7px;border-radius:50%;margin-right:4px;background:var(--c)}
.corner.background .badge::before,.key span.bg::before{background:transparent;box-shadow:inset 0 0 0 1.5px var(--sc,var(--c))}
/* THE CORNERS, laid out as the role panes in agents.sh's tmux window: steward and architect on top, operator and
   verifier in the middle, the builder along the bottom */
#roles{flex:none;display:grid;gap:10px;padding:0 14px;grid-template-columns:1fr 1fr;
 grid-template-rows:repeat(3,minmax(calc((54vh - 20px) / 3),auto));
 grid-template-areas:"ui-steward architect" "operator verifier" "builder builder"}
.corner{grid-area:var(--area);min-height:0;contain:size;overflow:hidden;background:var(--card);border:1px solid var(--line);
 box-shadow:inset 0 2px 0 var(--role);border-radius:4px;padding:9px 12px;display:flex;flex-direction:column;gap:6px}
/* a corner not running is faded, but not its Start (girsa-ui-steward, notes/PLAN-RELATIONSHIPS.md step 2); the Start
   as tall as the .stall beside it, so a head with one keeps its 20px and the rows below stay inside the corner at
   1229x673 (its measure on 3007d79: the card's .change made the head 28px and cut the last row and the reason) */
.corner.not-running>.rows,.corner.not-running .chead>:not(.change){opacity:.6}
.chead .change{margin:0;padding:0 8px;font-size:11.5px}
/* A ROLE WITH NO CORNER: its open messages on a line under the corners, its name muted (no colour in the config),
   lined up with the corners' names - not in the header, full at 1229 wide (the UI steward's measure) */
#cornerless{flex:none;padding:6px 26px 0}#cornerless:empty{display:none}
#cornerless>div{display:flex;align-items:center;gap:10px;min-width:0}#cornerless .rname{color:var(--muted)}
.stall{flex:0 1 auto;min-width:0;max-width:45%;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;font-size:11.5px;font-weight:600;
 color:var(--st-waiting-agent);border:1px solid var(--st-waiting-agent);border-radius:4px;padding:0 6px}
/* THE MESSAGES' PILL AS A BUTTON (its list in the questions' place): the span's look to the pixel - a button drops the
   page's tabular figures - a thin ring for the keyboard's focus; a long path in a message broken anywhere (girsa-ui-steward) */
button.stall{font-family:inherit;line-height:inherit;font-feature-settings:inherit;background:none;cursor:pointer}
button.msglink{font:inherit;color:inherit;background:none;border:0;padding:0;cursor:pointer}button.msglink:hover{text-decoration:underline}
button.stall:focus-visible{outline:1px solid currentColor;outline-offset:2px}
.msg .ans{overflow-wrap:anywhere}
/* A PATH THAT OPENS ITS FILE, and what the click did, at the window's foot: never over the options (girsa-ui-steward) */
.path{text-decoration:underline dotted var(--muted);text-underline-offset:2px;cursor:pointer}
.path:hover,.path:focus-visible{text-decoration:underline solid}.path:focus-visible{outline:1px solid currentColor;outline-offset:2px}
.opt:disabled .path{text-decoration:none;cursor:inherit}   /* a closed question's option takes no click */
#opened,#unpressed{position:fixed;z-index:1;width:max-content;max-width:90%;overflow-wrap:anywhere;
 font-size:11.5px;background:var(--bg);border:1px solid var(--line);padding:0 4px;pointer-events:none}
#opened{bottom:16px;left:50%;transform:translateX(-50%);color:var(--muted)}
#unpressed{color:var(--ink)}      /* beside the pointer: a click that did nothing is said where the eye is */
#opened:empty,#unpressed:empty{display:none}
/* COPY ON SELECT'S SIGN: a muted word beside the pointer for a moment, over the page's ground - no toast, no colour
   (girsa-ui-steward) */
#copied{position:fixed;z-index:1;font-size:11.5px;color:var(--muted);background:var(--bg);padding:0 4px;pointer-events:none}
.landed-sum{white-space:pre-wrap;overflow:auto;min-height:0;font-size:12.5px}
.landing .sum{white-space:pre-wrap;margin:4px 0 0}
/* A SESSION ENDED WITHOUT ITS FINISH SENTENCE, in the Finished sessions list (girsa-ui-steward): the state's dot and
   words in its head, its last words after a muted label - notes/PLAN-RELATIONSHIPS.md step 1 */
.landing .nofin::before{content:"";display:inline-block;width:7px;height:7px;border-radius:50%;margin-right:4px;background:var(--st-ended)}
.landing .lw{color:var(--muted)}
.tele.refused{flex:none}.tele{display:flex;gap:10px;flex:1 1 0;min-width:0;font-size:11.5px;color:var(--muted)}.tele span{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.tele .inpane{color:var(--st-waiting-reviewer);font-weight:600;flex:none;max-width:60%}
.tokens{border-collapse:collapse;font-size:12.5px}.tokens th,.tokens td{padding:3px 10px;text-align:right;border-bottom:1px solid var(--line)}
.tokens th:first-child,.tokens td:first-child,.tokens td:last-child{text-align:left}
.tokens.visits td:last-child{text-align:right}
.chead{display:flex;flex-wrap:wrap;align-items:center;gap:10px;min-width:0}
/* A SECOND SESSION'S LINE (girsa-ui-steward's B, #1462): the head's look, one line, a hairline under the lines */
.subs{flex:none;display:flex;flex-direction:column;gap:3px;border-bottom:1px solid var(--line);padding-bottom:5px}
.chead.sub{font-size:12.5px}.chead.sub .rname{font-weight:500}
#cornerless>.subs{align-items:stretch;gap:3px;border:0;padding:3px 0 0}
.rname{flex:none;white-space:nowrap;font-weight:600;color:var(--role)}.age{margin-left:auto;color:var(--muted);font-size:11.5px;white-space:nowrap}
/* AN OLD CORNER READS AS OLD (message #70; notes/PLAN-TIME-AND-CORNERS.md, item 6): over OLD_CORNER_H hours, its age
   in the stall's amber */
.age.old{color:var(--st-waiting-agent);font-weight:600}
.badge{flex:none;color:var(--sc);font-size:12px;font-weight:500;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:60%}
.badge::before{content:"";display:inline-block;width:7px;height:7px;border-radius:50%;background:var(--sc);margin-right:6px;
 vertical-align:1px}
.rows{display:grid;grid-template-columns:auto 1fr;grid-auto-rows:max-content;column-gap:10px;row-gap:5px;min-height:0;margin:0}
.corner.wide .rows{grid-template-columns:auto 1fr auto 1fr auto 1fr}.corner.wide .rows dd{padding-right:28px}
.rows dt{color:var(--muted);font-size:10.5px;text-transform:uppercase;letter-spacing:.06em;padding-top:2px;white-space:nowrap}
.rows dd{margin:0;display:-webkit-box;-webkit-box-orient:vertical;-webkit-line-clamp:var(--clamp,2);overflow:hidden;min-width:0}
.rows dd.none{color:var(--muted);font-style:italic}
@media (max-height:800px){.corner:not(.wide) .rows dd{--clamp:1}}   /* a smaller window: one line each, the rest on hover */
/* A line box is never squeezed (max-content rows): a corner whose two-line entries do not fit is set to one line each by
   fitCorners() instead - the reviewer, 2026-10-12: "on the architect corner of the board, second lines are cut off"
   (girsa-ui-steward's measure: 1229x940, each dd 36px where its two lines need 39) */
/* THE QUESTIONS, below */
#q{flex:1;min-height:0;display:flex;flex-direction:column;padding:10px 14px 8px}
.qhead{display:flex;gap:12px;align-items:baseline;flex:none}
.qhead h2{font-size:13px;font-weight:600;margin:0}.qhead button{font:inherit;font-size:12px;background:none;border:none;
 color:var(--accent);cursor:pointer;padding:0}
#qlist{flex:1;min-height:0;overflow:auto;margin-top:6px}
.card,.plan,.qa{background:var(--card);border:1px solid var(--line);box-shadow:inset 0 2px 0 var(--role,var(--line));
 border-radius:4px;padding:10px 12px;margin:0 0 8px}
.head{display:flex;gap:10px;align-items:baseline;flex-wrap:wrap;font-size:11.5px;color:var(--muted)}
.role{font-weight:600;color:var(--role)}.title{font-size:14px;font-weight:600;margin:3px 0}
.body{white-space:pre-wrap;margin:0 0 6px}
a,a:visited{color:var(--accent);text-decoration:none}a:hover{text-decoration:underline}
.links a{display:inline-block;margin:0 12px 4px 0;word-break:break-all}
.change{font:inherit;font-size:12px;margin:4px 0 0 8px;padding:2px 10px;border-radius:4px;border:1px solid var(--line);
 background:var(--card);color:var(--accent);cursor:pointer;font-weight:400}
.mock{font:inherit;font-size:12px;margin:0 0 6px;padding:3px 10px;border-radius:4px;border:1px solid var(--line);
 background:transparent;color:var(--accent);cursor:pointer}
.change:hover,.mock:hover{border-color:var(--accent)}
.opts{display:flex;flex-direction:column;gap:5px;margin:6px 0}
.opt{display:flex;gap:10px;align-items:flex-start;text-align:left;font:inherit;color:inherit;background:transparent;
 border:1px solid var(--line);border-radius:4px;padding:6px 10px;cursor:pointer}
.opt:hover{border-color:var(--accent)}.opt b{min-width:1.6em}.opt .rec{color:var(--ok);font-weight:500;margin-left:6px}
.opt .detail{display:block;color:var(--muted);font-size:12px}
.free{display:flex;gap:8px;margin-top:6px}.free textarea{flex:1;min-height:34px;font:inherit;padding:5px 8px;
 border:1px solid var(--line);border-radius:4px;background:var(--bg);color:var(--ink)}
.free button{font:inherit;font-weight:600;padding:5px 14px;border-radius:4px;border:1px solid var(--accent);
 background:var(--accent);color:var(--card);cursor:pointer}
.done{opacity:.8}.answered{margin-top:4px;color:var(--ok);font-weight:500}.empty{color:var(--muted)}
/* A DEFERRED QUESTION (the reviewer: "i need a way to defer questions on the board"): "Later" is a secondary action beside
   Send - the quiet .change look, as tall as Send, no filled second button (Board #28, "A - Quiet"); the deferred line is a
   fact, not an answer - muted, not the answered green; "Bring back" sits on its line. (girsa-ui-steward's rules) */
.free button.change{margin:0;padding:5px 12px;background:var(--card);color:var(--accent);border-color:var(--line);font-weight:400}
.free button.change:hover{border-color:var(--accent)}
.answered:has(> button[data-undefer]){color:var(--muted);font-weight:400}
.answered .change{margin:0 0 0 6px}
/* THE PLAN: a multi-day effort's steps, in the questions' place while none waits - done greyed with a green dot, now in
   bold with an amber dot, coming in ink with an empty ring (no sentence in colour: Board #28) */
.plan .ptitle{font-size:14px;font-weight:600}.plan .pnote{color:var(--muted);font-size:11.5px;margin:0 0 4px}
.plan ol{margin:4px 0 0;padding:0;list-style:none;columns:300px;column-gap:28px}
.plan li{break-inside:avoid;padding:2px 0 2px 15px;text-indent:-15px;color:var(--ink)}
.plan li.d1{padding-left:31px}
.plan li::before{content:"";display:inline-block;width:7px;height:7px;border-radius:50%;margin-right:8px;vertical-align:1px}
.plan li.s-done{color:var(--muted)}.plan li.s-done::before{background:var(--st-done)}
.plan li.s-now{font-weight:600}.plan li.s-now::before{background:var(--st-waiting-agent)}
.plan li.s-next::before{box-shadow:inset 0 0 0 1.2px var(--muted)}
.plan .pkey{display:flex;gap:12px;font-size:11.5px;margin:0 0 2px;color:var(--muted)}
/* YOUR QUESTIONS: the reviewer's own questions asked in a role's pane, and the answers, kept (2026-10-13) */
.qa:target{outline:1px solid var(--accent)}
.qa .lbl{font-size:10.5px;text-transform:uppercase;letter-spacing:.06em;color:var(--muted);margin:8px 0 2px}
.qa .ask{white-space:pre-wrap;font-weight:600;margin:0}.qa .ans{white-space:pre-wrap;margin:0}
.qa .more{border-top:1px dashed var(--line);margin-top:8px;padding-top:2px}
</style></head><body>
<header><h1>Girsa Board</h1><div class="key" id="key"></div><div id="usage"></div><div id="quiet"></div><div id="held"></div></header>
<section id="roles"></section>
<section id="cornerless"></section>
<section id="q"><div class="qhead"><h2 id="qtitle">Questions for you</h2><button id="toggle"></button><button id="deftoggle"></button><button id="qatoggle"></button><button id="tokentoggle">Tokens by role</button><button id="visittoggle">Visitors</button><button id="landtoggle"></button></div>
<div id="qlist"></div></section>
<div id="copied" hidden></div>
<div id="opened" role="status"></div>
<div id="unpressed" role="status"></div>
<script>
"use strict";
const ROLES = ["ui-steward", "architect", "operator", "verifier", "builder"];
const STATES = [["working", "Working"], ["background", "Working in the background"], ["idle", "Idle"], ["waiting-agent", "Waiting for another role"],
                ["waiting-reviewer", "Waiting for you"], ["ended", "Ended without finishing"], ["landed", "Finished"], ["not-running", "Not running"]];
const ROLE_VAR = r => "var(--" + r.replace(/^girsa-/, "") + ")";
const esc = s => String(s == null ? "" : s).replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
// A FILE NAMED IN A ROLE'S WORDS OPENS IN THE TEXT EDITOR (Board #10 A; notes/PLAN-BOARD-OPEN.md): a path with a folder and
// an extension, from `~/`, from `/`, or in its role's tree - so for a role of this config alone (data.history names each).
// The link's text is what opens: a `:line` stays outside it. Read after esc: `&gt;` ends a placeholder, <pin>/x.py. A span,
// not an <a>, which a drag moves whole: a path is there to be selected and copied too (COPY ON SELECT)
const linkify = (s, role) => esc(s).replace(/(https?:\/\/[^\s<]+)|(?<![\w.@+\/~:$*)}-]|&gt;)(?:~|[\w.@+-]*)\/(?:[\w.@+-]+\/)*[\w.@+-]*[\w@+-]\.[A-Za-z]\w*(?![\w@+\/-]|\.\w)/g, (m, url) =>
  url ? `<a href="${url}" target="_blank" rel="noopener">${url}</a>`
    : /^[~\/]/.test(m) || role in (data.history || {}) ? `<span class="path" role="link" tabindex="0" data-open="${m}" data-role="${esc(role)}">${m}</span>` : m);
const when = ts => { try { return new Date(ts).toLocaleString(); } catch (e) { return ts; } };
// A FINISH'S WHOLE CLOSING MESSAGE (message #74; notes/PLAN-TIME-AND-CORNERS.md, item 11): the server's /history route,
// a page of its own; drawn only for a session whose section exists (data.history, #117: 23 of 24 answered 404), and
// every one into one named window, reloaded by the next click (no noopener: a named window is reused)
const hist = (role, sid) => sid && ((data.history || {})[role] || []).includes(sid) ? ` <a class="hist" href="/history/${encodeURIComponent(role)}/${encodeURIComponent(sid)}" target="board-history">whole message</a>` : "";
const OLD_CORNER_H = 2;   // the plan's case measures a corner's age against two hours
const ago = ts => { if (!ts) return "no report yet"; const m = Math.round((Date.now() - new Date(ts)) / 60000);
  return m < 1 ? "reported just now" : m < 60 ? `reported ${m} min ago` : m < 1440 ? `reported ${Math.floor(m / 60)} h ${m % 60} min ago` : "reported " + when(ts); };
let last = "", showDone = false, showQA = false, showDeferred = false, showTokens = false, showLandings = false, showVisitors = false, showMsgs = false, visitors = null, tokens = null, tokenDay = "", data = {items: [], roles: {}, qa: []};
const changing = new Set();   // answered items the reviewer is changing (their options open again)
const drafts = {};            // what stands typed and not sent in each item's box, by its number
document.getElementById("key").innerHTML = STATES.map(([k, w]) => `<span${k === "background" ? ' class="bg"' : ""} style="--c:var(--st-${k})">${w}</span>`).join("");
// WHAT THE SESSION ITSELF REPORTS (Q&A #56 ideas 1, 2 and 5): a prompt waiting for you in its pane, its context and
// prompt cache as its status line last saw them (compacted, no context until its next turn: what it was at its last
// turn), and the file it edited in the last 15 minutes - in the corner's head, so a corner keeps its height (the rows
// below are clamped to fit it)
function tele(s) {
  const hm = t => new Date(t * 1000).toLocaleTimeString([], {hour: "2-digit", minute: "2-digit"});
  const c = s.cache || {}, parts = [];
  if (s.context) parts.push(`context ${Math.round(s.context / 1000)}k`);
  else if (s.last_turn) parts.push(`compacted: context not known until its next turn (it was ${Math.round(s.last_turn.context / 1000)}k at ${hm(s.last_turn.at)})`);
  if (c.hit_ratio != null) parts.push(`cache ${c.warm && c.expires_at * 1000 > Date.now() ? "warm until " + hm(c.expires_at) : "cold"}, ${Math.round(c.hit_ratio * 100)}% read from it, ${c.misses || 0} miss${c.misses === 1 ? "" : "es"}${c.last_miss_cause && c.last_miss_cause.causes ? " (last: " + c.last_miss_cause.causes.join(", ") + ")" : ""}`);
  const e = s.editing;
  if (e && Date.now() - e.ts * 1000 < 15 * 60000) parts.push(`editing ${e.path.split("/").slice(-2).join("/")} at ${hm(e.ts)}`);
  const ask = s.prompt ? `<span class="inpane" title="${esc(s.prompt.message)}">Waiting for you in its pane since ${hm(s.prompt.ts)}: ${esc(s.prompt.message)}</span>` : "";
  return ask || parts.length ? `<div class="tele">${ask}<span title="${esc(parts.join(" · "))}">${esc(parts.join(" · "))}</span></div>` : "";
}
// THE MESSAGES TO A ROLE NOT YET ACTED ON (Board #150 B), their texts on hover - in its corner, or, for a role with no
// corner, on a line of its own under the corners, its name first (message #14). A click lists them in the questions'
// place (the reviewer, 2026-11-05: "agent boards show open mess [messages] w/o [without] drill-down")
const openPill = (ms, key = ms.length && ms[0].to) => ms.length ? `<button class="stall" data-msgs="${esc(key)}"
  aria-pressed="${showMsgs === key}" title="${esc(ms.map(m => `message #${m.msg} from ${m.role}, ${when(m.ts)}: ${
  m.text}`).join("\n\n"))}">${ms.length} open message${ms.length > 1 ? "s" : ""}</button>` : "";
const msgCard = m => `<div class="qa msg" style="--role:${ROLE_VAR(m.role)}"><div class="head"><span class="role">${esc(m.role)}</span><span>message #${m.msg}</span><span>${esc(when(m.ts))}</span></div>
  <div class="ans" dir="auto">${linkify(m.text, m.role)}</div></div>`;
// THE ROLE GUARD'S REFUSALS OF A ROLE (notes/PLAN-CHECK-WRAPPER.md, part 3; girsa-ui-steward's look, Girsa's #4662):
// today's count, muted where .tele sits, the week's and its most frequent rule on hover - plain words, the tag after;
// nothing at 0, no colour (a refusal needs no hand: the guard did its job)
const REFUSED_WORDS = {"piped-check": "a check's exit status read through a pipe",
  "check-status": "a check that could not stop the commit after it", "main-tree": "a write in the main tree",
  "push": "a push that is the operator's", "time-ahead": "a time later than the clock"};
// A RULE MISSED AND CAUGHT (notes/PLAN-MISS-ROWS.md design 3; girsa-ui-steward's #1259): one item with the refusals,
// their look - "3 refused, 1 missed today" - its hover the 7 days', the catchers and the rule missed most
const CATCHER = b => b === "self" ? "the role itself" : b === "reviewer" ? "the reviewer" : b;
const refusedWords = f => `Refused by the role guard: ${f[0]} today, ${f[1]} in the last 7 days; most often ${
  REFUSED_WORDS[f[2]] ? REFUSED_WORDS[f[2]] + " (" + f[2] + ")" : f[2]}`;
const missedWords = m => `Missed: ${m[0]} today, ${m[1]} in the last 7 days; caught by ${
  Object.entries(m[2]).map(([b, n]) => `${CATCHER(b)} ${n}`).join(", ")}; most often ${
  m[3] === "none" ? "no rule named" : m[3]}`;     // `none`, the rule key, not a catcher (girsa-ui-steward, #1399)
const refused = (f, m) => (f && f[0]) || (m && m[0]) ? `<div class="tele refused"><span title="${esc(
  [f && refusedWords(f), m && missedWords(m)].filter(Boolean).join("\n"))}">${
  [f && f[0] && `${f[0]} refused`, m && m[0] && `${m[0]} missed`].filter(Boolean).join(", ")} today</span></div>` : "";
// A SECOND SESSION'S LINE (notes/PLAN-SESSION-REQUESTS.md design 3; girsa-ui-steward's B, #1462): one each inside its
// role's corner, under the head - the head's look: its name in the role's colour, the state's dot and badge, its open
// messages, its Working on in the .tele grey, its age; Just finished, Next and its finish's summary on hover
const subLine = s => `<div class="chead sub" style="--sc:var(--st-${esc(s.shown || "idle")})" title="${esc([
    s.done && "Just finished: " + s.done, s.next && "Next: " + s.next, s.summary && "Finished: " + s.summary]
    .filter(Boolean).join("\n"))}"><span class="rname">${esc(s.name)}</span><span class="badge" title="${
    esc(s.shown_words)}">${esc(s.shown_words || "")}</span>${s.stall ? `<span class="stall" title="${esc(s.stall)}">${
    esc(s.stall)}</span>` : ""}${openPill(s.unacted || [], s.name)}<div class="tele"><span title="${esc(s.now)}">${
    esc(s.now || "")}</span></div><span class="age${
    s.ts && Date.now() - new Date(s.ts) > OLD_CORNER_H * 3600000 ? " old" : ""}">${esc(ago(s.ts))}</span></div>`;
const subLines = ss => ss && ss.length ? `<div class="subs">${ss.map(subLine).join("")}</div>` : "";
const cornerOf = k => data.roles[k] || Object.values(data.roles).flatMap(r => r.subs || []).find(s => s.name === k);
function drawNoCorner() {
  document.getElementById("cornerless").innerHTML = Object.entries(data.no_corner || {})
    .map(([role, ms]) => `<div><span class="rname">${esc(role)}</span>${openPill(ms)}${
      refused((data.roles[role] || {}).refused, (data.roles[role] || {}).missed)}</div>${
      subLines((data.roles[role] || {}).subs)}`).join("")
    + (refused(data.refused_no_role) && `<div><span class="rname">a session with no role</span>${refused(data.refused_no_role)}</div>`);
}
// A FINISHED ROLE NOT STARTED AGAIN (notes/PLAN-RELATIONSHIPS.md step 1; girsa-ui-steward's look): why, muted where
// .tele sits - with the amber .stall outline when it needs a hand
const notStarted = e => e && e.kind === "not-started"
  ? (e.hand ? `<span class="stall" title="Not restarted: ${esc(e.sentence)}">Not restarted: ${esc(e.words)}</span>`
            : `<div class="tele"><span title="Not restarted: ${esc(e.sentence)}">Not restarted: ${esc(e.words)}</span></div>`) : "";
// THE MESSAGE THE WAIT IS ON (notes/PLAN-CORNER-WORD.md; girsa-ui-steward's look, Girsa #7033 and #7067): a line of
// its own under a waiting corner's head, .tele's look, plain grey - the named message's state as a fact, no verdict
// (the architect's #777: done is X's mark that it took it up, not that the work is finished). Its text on hover; an
// open one's number opens X's open messages, as the counter does
const SHORT = r => r.replace(/^girsa-/, "");
const waitsOn = r => {
  if (r.shown !== "waiting-agent") return "";
  const m = r.waits_on;
  if (!m) return `<div class="tele"><span>No message named</span></div>`;
  const num = m.done ? `#${m.msg}` : `<button class="msglink" data-msgs="${esc(m.to)}">#${m.msg}</button>`;
  return `<div class="tele waits-on"><span title="${esc(m.text || "")}">On ${num}: ${esc(SHORT(m.from))} to ${esc(SHORT(m.to))}, ${m.done ? "done at " + esc(when(m.done)) : "open"}</span></div>`;
};
function corner(short) {
  const r = data.roles["girsa-" + short] || {}, wide = short === "builder";
  const row = (label, text) => `<dt>${label}</dt><dd dir="auto" class="${text ? "" : "none"}" title="${esc(text)}">${text ? esc(text) : "not reported"}</dd>`;
  return `<div class="corner ${esc(r.shown || "")}${wide ? " wide" : ""}" style="--area:${short};--role:${ROLE_VAR(short)};--sc:var(--st-${esc(r.shown || "idle")})">
    <div class="chead"><span class="rname">girsa-${short}</span><span class="badge" title="${esc(r.shown_words)}">${esc(r.shown_words || "")}</span>${r.also_words ? `<span class="badge" style="--sc:var(--st-waiting-agent)" title="${esc(r.also_words)}">${esc(r.also_words)}</span>` : ""}
      ${r.stall ? `<span class="stall" title="${esc(r.stall)}">${esc(r.stall)}</span>` : ""}${
      openPill(r.unacted || [])}${notStarted(r.ended) || tele(r.session || {})}${refused(r.refused, r.missed)}${
      r.startable
        ? `<button class="change" data-start="${esc(r.name)}">Start</button>` : ""}<span class="age${r.ts
        && Date.now() - new Date(r.ts) > OLD_CORNER_H * 3600000 && r.shown !== "not-running" ? " old" : ""}">${
      esc(ago(r.ts))}${r.behind ? " - before its current work" : ""}</span></div>${subLines(r.subs)}${waitsOn(r)}
    ${r.landing ? `<div class="landed-sum" dir="auto" title="${esc(r.landing.summary)}">${esc(r.landing.summary)}${hist(r.name, r.landing.session)}</div>`
      : r.shown === "ended" ? `<dl class="rows">${row("Last words", (r.ended || {}).last)}${row("Working on", r.now)}${row("Next", r.next)}</dl>`
      : `<dl class="rows">${row("Working on", r.now)}${row("Just finished", r.done)}${row("Next", r.next)}</dl>`}</div>`;
}
function card(it, open) {
  const opts = (it.options || []).map(o => `<button class="opt" data-id="${it.id}" data-key="${esc(o.key)}"${open ? "" : " disabled"}>
     <b>${esc(o.key)}</b><span><span dir="auto">${esc(o.label)}</span>${it.recommend === o.key ? '<span class="rec">(recommended)</span>' : ""}
     ${o.detail ? `<span class="detail" dir="auto">${linkify(o.detail, it.role)}</span>` : ""}</span></button>`).join("");
  const a = it.answer, w = it.withdrawn;
  const picked = a && (it.options || []).find(o => o.key === a.answer);
  const result = w ? `<div class="answered">Withdrawn by the role: ${esc(w.why)}</div>`
    : a ? `<div class="answered">Your answer: ${esc(a.answer)}${picked ? " - " + esc(picked.label) : ""}${a.note ? " (" + esc(a.note) + ")" : ""}
       <span class="head">${esc(when(a.ts))}</span>${(it.earlier || []).length ? `<div class="detail">Changed from ${
         it.earlier.map(x => esc(x.answer)).join(", then ")}. The role read your earlier answer when it came: say the change in its pane too.</div>` : ""}
       <button class="change" data-change="${it.id}">Change answer</button></div>` : "";
  const links = (it.links || []).filter(l => /^https?:\/\//i.test(l));
  const pages = it.mockup_pages || 0;
  return `<div class="card${open ? "" : " done"}" id="item-${it.id}" style="--role:${ROLE_VAR(it.role)}">
    <div class="head"><span class="role">${esc(it.role)}</span><span>#${it.id}</span><span>${esc(it.kind)}</span><span>${esc(when(it.ts))}</span></div>
    <div class="title" dir="auto">${esc(it.title)}</div>
    ${it.body ? `<div class="body" dir="auto">${linkify(it.body, it.role)}</div>` : ""}
    ${links.length ? `<div class="links">${links.map(l => `<a href="${esc(l)}" target="_blank" rel="noopener">${esc(l)}</a>`).join("")}</div>` : ""}
    ${pages ? `<button class="mock" data-mock="${it.id}">Mock-ups: ${pages} page${pages > 1 ? "s" : ""}, in their own window</button>` : ""}
    ${opts ? `<div class="opts">${opts}</div>` : ""}
    ${open && a ? `<div class="answered">Changing your answer - it is now ${esc(a.answer)}. <button class="change" data-unchange="${it.id}">Keep it</button></div>` : ""}
    ${open && it.deferred ? `<div class="answered">Deferred ${esc(when(it.deferred.ts))} - answer it here, or <button class="change" data-undefer="${it.id}">Bring back</button></div>` : ""}
    ${open ? `<div class="free"><textarea data-note="${it.id}" dir="auto" placeholder="${(it.options || []).length ? "A note with your choice, or your own answer" : "Your answer"}">\n${esc(drafts[it.id] || "")}</textarea>
      <button data-send="${it.id}">Send</button>${a || it.deferred ? "" : `<button class="change" data-defer="${it.id}" title="Put this question off: it moves to Deferred, and its role is told to go on with other work">Later</button>`}</div>` : result}</div>`;
}
function planCard(p) {
  const rows = p.steps.map(s => `<li class="s-${esc(s.state)} d${s.depth ? 1 : 0}" dir="auto">${esc(s.label)}</li>`).join("");
  return `<div class="plan" style="--role:${ROLE_VAR(p.role)}"><div class="ptitle" dir="auto">${esc(p.effort)}</div>
    <div class="pnote">${esc(p.role)}, ${esc(when(p.ts))}${p.note ? " - " + linkify(p.note, p.role) : ""}</div>
    <div class="pkey"><span style="color:var(--st-done)">done</span><b>in progress</b><span style="color:var(--st-next)">coming</span></div>
    <ol>${rows}</ol></div>`;
}
function qaCard(q) {
  const linksOf = ls => (ls || []).filter(l => /^https?:\/\//i.test(l));
  const part = (x, first) => `${x.question ? `<div class="lbl">${first ? "You asked" : "You asked next"}${first ? "" : ", " + esc(when(x.ts))}</div><div class="ask" dir="auto">${esc(x.question)}</div>` : ""}
    <div class="lbl">${esc(x.role)} answered${first || x.question ? "" : " further, " + esc(when(x.ts))}</div><div class="ans" dir="auto">${linkify(x.answer, x.role)}</div>
    ${linksOf(x.links).length ? `<div class="links">${linksOf(x.links).map(l => `<a href="${esc(l)}" target="_blank" rel="noopener">${esc(l)}</a>`).join("")}</div>` : ""}`;
  return `<div class="qa" id="qa-${q.qa}" style="--role:${ROLE_VAR(q.role)}">
    <div class="head"><span class="role">${esc(q.role)}</span><span>Q&amp;A #${q.qa}</span><span>${esc(when(q.ts))}</span></div>
    ${part(q, true)}${(q.more || []).map(m => `<div class="more" style="--role:${ROLE_VAR(m.role)}">${part(m, false)}</div>`).join("")}</div>`;
}
// Two lines each where they fit, else one line each (the rest on hover), corner by corner, in its row's share of 54vh
// (.corner's contain:size: its content never sizes the row). A corner still cut at one line - a head that wrapped -
// grows, and its row with it, rather than hide its last row (girsa-ui-steward, Mishmeret #1399: NEXT is the row read)
function fitCorners() {
  document.querySelectorAll("#roles .corner").forEach(c => {
    c.style.removeProperty("--clamp");
    c.style.removeProperty("min-height");
    if (!c.matches(".wide") && c.scrollHeight > c.clientHeight + 1) c.style.setProperty("--clamp", 1);
    if (c.scrollHeight > c.clientHeight + 1)     // scrollHeight leaves out the padding under the last row: added back
      c.style.minHeight =
        `${c.scrollHeight + c.offsetHeight - c.clientHeight + parseFloat(getComputedStyle(c).paddingBottom)}px`;
  });
}
addEventListener("resize", fitCorners);
// THE PLAN'S BUDGET (Q&A #56 A): each window's use as the roles' status lines last read it, in the waiting colour at
// BUDGET_WARN, when every role is told once to keep its work landable
function drawUsage() {
  const u = data.usage, el = document.getElementById("usage");
  const t = (s, o) => new Date(s * 1000).toLocaleString([], o);
  const ws = u ? [["five_hour", "5-hour", {hour: "2-digit", minute: "2-digit"}], ["seven_day", "7-day", {weekday: "short", hour: "2-digit", minute: "2-digit"}]]
    .filter(([k]) => u[k]).map(([k, label, o]) => `${label} ${Math.round(u[k].used_percentage)}% (resets ${t(u[k].resets_at, o)})`) : [];
  el.textContent = ws.length ? `Plan used: ${ws.join(" · ")} - as of ${t(u.seen_at, {hour: "2-digit", minute: "2-digit"})}` : "";
  el.className = u && ["five_hour", "seven_day"].some(k => u[k] && u[k].used_percentage >= data.budget_warn) ? "warn" : "";
}
function drawHeld() {
  const h = data.held;
  document.getElementById("held").textContent = h ? `Main held by ${h.role} since ${new Date(h.ts).toLocaleTimeString([], {hour: "2-digit", minute: "2-digit"})} - ${h.why}` : "";
}
// NOTHING IS MOVING (the reviewer, 2026-10-28: "why are we stuck? not waiting for me" - every role idle 10:56-14:34
// while the builder's next piece waited on conditions met hours before): no role working and nothing on the reviewer
// for QUIET_MIN minutes, with each role's Next - one of them may be waiting on what has already happened
function drawQuiet() {
  const q = data.quiet, el = document.getElementById("quiet");
  const next = q ? Object.entries(q.next).filter(([, n]) => n).map(([r, n]) => `${r.replace(/^girsa-/, "")}: ${n}`) : [];
  const stuck = q ? Object.entries(q.stuck || {}).map(([r, w]) => `${r.replace(/^girsa-/, "")} waits for ${(w || "?").replace(/^girsa-/, "")}`) : [];
  el.textContent = q ? `Nothing is moving since ${new Date(q.since * 1000).toLocaleTimeString([], {hour: "2-digit", minute: "2-digit"})} (${q.minutes} min): no role working, ` +
    (stuck.length ? stuck.join(", ") : "nothing waiting for you") : "";
  el.title = next.join("\n");
}
// A BUTTON THAT CAME TO THE POINTER IS NOT PRESSED (Board #232 A; notes/PLAN-DOUBLE-CLICK.md): an answer's redraw put the
// next question under a pointer that had not moved, and the second half of a double click answered it. So once a redraw
// changes what lies under the pointer, no button of the list is pressed until the pointer has moved over the list,
// however late the click comes: a hand that shifts a little may be on the button beside (mishmeret-verifier's #3110)
const MOVED_PX = 12;                  // more than a hand shifts between two clicks
let at = null, came = null;           // where the pointer is; where on the list it was when a redraw changed that
const nameOf = b => b ? JSON.stringify(b.dataset) : "";
const under = () => at ? nameOf((document.elementFromPoint(...at) || document.body).closest("#qlist button")) : "";
const onList = () => [at[0], at[1] + document.getElementById("qlist").scrollTop];     // a scroll moves it too
const still = () => came && Math.hypot(onList()[0] - came[0], onList()[1] - came[1]) <= MOVED_PX;
function redrawn(how) {
  const was = under(), held = still(); how();
  if (under() !== was || held) came = onList();      // held: a list grown shorter scrolls by itself, which is no move
}
const pointed = e => { at = [e.clientX, e.clientY]; if (came && !still()) { came = null; say("", 0, unpressed()); } };
const early = e => still() && e.detail && e.target.closest("#qlist button");    // a key's click has no detail
document.addEventListener("mousemove", pointed);
document.addEventListener("mousedown", e => { pointed(e); if (early(e)) e.preventDefault(); });   // a draft keeps the focus
function draw() { redrawn(drawPage); }
function drawPage() {
  drawHeld(); drawUsage(); drawQuiet(); drawNoCorner();
  document.getElementById("roles").innerHTML = ROLES.map(corner).join(""); fitCorners();
  const items = data.items;
  // DEFERRED (the reviewer, 2026-10-13: "i need a way to defer questions on the board"): put off, in a list of its own
  const open = items.filter(it => !it.answer && !it.withdrawn && !it.deferred).sort((a, b) => a.id - b.id);
  const deferred = items.filter(it => !it.answer && !it.withdrawn && it.deferred).sort((a, b) => a.id - b.id);
  const done = items.filter(it => it.answer || it.withdrawn).sort((a, b) => b.id - a.id);
  // THE PLAN TAKES THE QUESTIONS' PLACE WHILE NONE WAITS, and gives it back when one comes
  const plan = !showDone && !showDeferred && !open.length && (data.plans || []).length;
  // YOUR QUESTIONS, newest first, in the questions' place while chosen
  const qa = (data.qa || []).slice().sort((a, b) => b.qa - a.qa);
  document.getElementById("tokentoggle").hidden = showTokens;
  document.getElementById("visittoggle").hidden = showVisitors;
  const lands = (data.landings || []).slice().reverse(), lt = document.getElementById("landtoggle");
  lt.hidden = showLandings || !lands.length; lt.textContent = `Finished sessions (${lands.length})`;
  // ONE ROLE'S OPEN MESSAGES, oldest first, from its pill; a message marked done leaves the list at the next refresh
  if (showMsgs) {
    const ms = (cornerOf(showMsgs) || {}).unacted || [];
    document.getElementById("qtitle").textContent = `Open messages to ${showMsgs} (${ms.length})`;
    document.getElementById("toggle").textContent = "Back";
    document.getElementById("deftoggle").hidden = true; document.getElementById("qatoggle").hidden = false;
    document.getElementById("qlist").innerHTML = ms.length ? ms.map(msgCard).join("") : `<p class="empty">No message to ${esc(showMsgs)} is open.</p>`;
    return;
  }
  // FINISHED SESSIONS ("Landings" until 2026-11-10: a session finishes, a change lands), newest first: every session's summary, kept after its corner moves on (the reviewer, 2026-10-25)
  if (showLandings) {
    document.getElementById("qtitle").textContent = `Finished sessions (${lands.length})`;
    document.getElementById("toggle").textContent = "Back";
    document.getElementById("deftoggle").hidden = true; document.getElementById("qatoggle").hidden = false;
    document.getElementById("qlist").innerHTML = lands.map(l => `<div class="qa landing" style="--role:${ROLE_VAR(l.role)}">
      <div class="head"><span class="role">${esc(l.role)}</span>${l.gone ? `<span>last seen ${esc(when(l.ts))}</span><span class="nofin">gone, no end recorded</span>` : l.unfinished ? `<span>ended ${esc(when(l.ts))}</span><span class="nofin">no finish sentence</span>` : `<span>finished ${esc(when(l.ts))}</span>`}${l.length ? `<span>ran ${esc(l.length)}</span>` : ""}${l.nth_words ? `<span>${esc(l.nth_words)}</span>` : ""}${l.session ? `<span>session ${esc(l.session.slice(0, 8))}</span>` : ""}${hist(l.role, l.session)}</div>
      <div class="sum" dir="auto">${l.unfinished && l.summary ? `<span class="lw">Last words: </span>` : ""}${linkify(l.summary, l.role)}</div></div>`).join("");
    return;
  }
  if (showVisitors) {
    document.getElementById("qtitle").textContent = "Visitors";
    document.getElementById("toggle").textContent = "Back";
    document.getElementById("deftoggle").hidden = true; document.getElementById("qatoggle").hidden = false;
    document.getElementById("qlist").innerHTML = visitorsTable();
    return;
  }
  if (showTokens) {
    document.getElementById("qtitle").textContent = "Tokens by role";
    document.getElementById("toggle").textContent = "Back";
    document.getElementById("deftoggle").hidden = true; document.getElementById("qatoggle").hidden = false;
    document.getElementById("qlist").innerHTML = tokenTable();
    return;
  }
  document.getElementById("qtitle").textContent = showQA ? `Your questions and the answers (${qa.length})`
    : showDone ? `Answered and withdrawn (${done.length})`
    : showDeferred ? `Deferred (${deferred.length})`
    : plan ? "No question waits for you - the plan" : "Questions for you" + (open.length ? ` (${open.length})` : "");
  document.getElementById("toggle").textContent = showDone || showQA || showDeferred ? "Back" : `Show answered and withdrawn (${done.length})`;
  const dt = document.getElementById("deftoggle");
  dt.hidden = showDone || showQA || showDeferred || !deferred.length; dt.textContent = `Deferred (${deferred.length})`;
  const qt = document.getElementById("qatoggle");
  qt.hidden = showQA; qt.textContent = `Your questions (${qa.length})`;
  document.getElementById("qlist").innerHTML = showQA
    ? (qa.length ? qa.map(qaCard).join("") : '<p class="empty">None yet: a question you ask in a role\'s pane is copied here with its answer.</p>')
    : showDone ? done.map(it => card(it, changing.has(it.id))).join("")
    : showDeferred ? (deferred.length ? deferred.map(it => card(it, true)).join("") : '<p class="empty">Nothing is deferred.</p>')
    : open.length ? open.map(it => card(it, true)).join("")
    : plan ? data.plans.map(planCard).join("") : '<p class="empty">Nothing is waiting for you.</p>';
  document.title = (open.length ? "(" + open.length + ") " : "") + "Girsa Board";
}
// TOKENS BY ROLE (Q&A #56 ideas 3-4): one day's calls, tokens and compactions per role from the transcripts, weighted
// at relative list prices (input 1, cache write 2 one-hour or 1.25 five-minute, cache read 0.1, output 5), subagents by model
async function loadTokens() {
  const r = await fetch("/api/usage" + (tokenDay ? "?day=" + tokenDay : "")); tokens = r.ok ? await r.json() : {};
  const w = await fetch("/api/usage-week"); week = w.ok ? await w.json() : null; draw();
}
let week = null;
const errWords = e => !e ? "" : Object.entries(e).filter(([, n]) => n).map(([k, n]) => n + " " + k).join(", ") || "none";
// THE WEEK (Q&A #56 idea 3): each role's weighted tokens on each of the last seven days, subagents included
function weekTable() {
  if (!week) return "";
  const roles = [...new Set(week.flatMap(([, d]) => Object.keys(d)))].sort();
  const m = x => x ? (x / 1e6).toFixed(1) + "M" : "-";
  return `<h3>The last seven days, weighted</h3><table class="tokens"><tr><th>Role</th>${week.map(([d]) => `<th>${esc(d.slice(5))}</th>`).join("")}</tr>` +
    roles.map(r => `<tr><td>${esc(r)}</td>${week.map(([, d]) => `<td>${m(d[r])}</td>`).join("")}</tr>`).join("") + "</table>";
}
function tokenTable() {
  const n = x => Number(x || 0).toLocaleString();
  const rows = Object.entries(tokens || {}).sort((a, b) => b[1].main.weighted - a[1].main.weighted).map(([role, r]) =>
    `<tr><td>${esc(role)}</td><td>${r.sessions}</td><td>${n(r.main.calls)}</td><td><b>${n(r.main.weighted)}</b></td><td>${n(r.main.inp)}</td><td>${n(r.main.cw + (r.main.cw5 || 0))}</td><td>${n(r.main.cr)}</td><td>${n(r.main.out)}</td><td>${r.compactions}</td><td>${errWords(r.errors)}</td><td>${
      Object.entries(r.sub).map(([m, t]) => esc(m.replace(/^claude-/, "")) + ": " + n(t.weighted)).join(", ")}</td></tr>`).join("");
  return `<p><label>Day <input type="date" id="tokenday" value="${esc(tokenDay)}"></label> - weighted: input 1, cache write 2 (one-hour) or 1.25 (five-minute), cache read 0.1, output 5 (relative list prices on one model)</p>
    <table class="tokens"><tr><th>Role</th><th>Sessions</th><th>Calls</th><th>Weighted</th><th>Input</th><th>Cache write</th><th>Cache read</th><th>Output</th><th>Compactions</th><th>Errors</th><th>Subagents, weighted by model</th></tr>${rows || '<tr><td colspan="11">No calls that day.</td></tr>'}</table>
    <p>Errors: api - the API answered with an error; hook - a hook failed; refused - the role guard refused a call; tool - any other failed tool call.</p>
    ${weekTable()}`;
}
// VISITORS (the reviewer, 2026-10-28: "show the visitor stats on the board. updated twice a day for now"; Board #96):
// the host's traffic report per site and day, newest first, as traffic.json last brought it; a report more than 13 hours
// old says so, since one is due every 12
async function loadVisitors() {
  const r = await fetch("/api/visitors"); visitors = r.ok ? await r.json() : {error: "The Board could not read the report."}; draw();
}
function visitorsTable() {
  const v = visitors || {};
  if (v.missing) return '<p class="empty">No report yet: traffic.json in the Board\'s folder is written twice a day from the host\'s access logs.</p>';
  if (v.error) return `<p class="empty">${esc(v.error)}</p>`;
  const hours = v.made ? (Date.now() - new Date(v.made)) / 3600000 : null;
  // A NUMBER THE REPORT DOES NOT HAVE IS "?", NEVER 0 (A WRONG VALUE IS WORSE THAN A "?"; girsa-demo-operator on bea05539: its cron run has no
  // --own, since the home address changes, so every day's "ours" is null and our visits are among the visits)
  const n = x => x == null ? "?" : Number(x).toLocaleString(), m = x => x == null ? "?" : Number(x).toFixed(1);
  const apart = (v.sites || []).every(s => (s.days || []).every(d => d.ours != null));
  const head = `<p>Made on the host ${esc(when(v.made))}, from its logs through ${esc(when(v.logs_through))}${hours != null && hours > 13 ? ` - <b>${Math.floor(hours)} hours old: the last update did not come</b>` : ""}.
    Visits by people - bots, scanners and our checks left out; a visit ends after 30 minutes without a request; ${apart ? `"ours" are our own machines' visits, counted apart` : `our own visits are not told apart in this report ("?" under Ours): they are among the visits`}; days in UTC.</p>`;
  return head + (v.sites || []).map(s => {
    const demo = s.kind === "demo", days = (s.days || []).slice().sort((a, b) => b.day < a.day ? -1 : 1);
    const rows = days.map(d => `<tr><td>${esc(d.day)}</td><td><b>${n(d.visits)}</b></td><td>${n(d.ours)}</td><td>${n(d.phones)}</td><td>${n(d.minutes_total == null ? null : Math.round(d.minutes_total))}</td><td>${m(d.minutes_median)}</td><td>${m(d.minutes_longest)}</td>${
      demo ? `<td>${n(d.saved)} (${n(d.saves)})</td><td>${n(d.checked)}</td>` : `<td>${n(d.films)}</td>`}</tr>`).join("");
    return `<h3>${esc(s.site)}</h3><table class="tokens visits"><tr><th>Day</th><th>Visits</th><th>Ours</th><th>On a phone</th><th>Minutes</th><th>Median</th><th>Longest</th>${
      demo ? "<th>Saved a ruling (saves)</th><th>Checked their answers</th>" : "<th>Played a film</th>"}</tr>${rows || `<tr><td colspan="${demo ? 9 : 8}">No visits.</td></tr>`}</table>`;
  }).join("");
}
document.addEventListener("change", e => { if (e.target.id === "tokenday") { tokenDay = e.target.value; loadTokens(); } });
async function refresh(force) {
  const typing = document.activeElement && document.activeElement.tagName === "TEXTAREA" && document.activeElement.value;
  const r = await fetch("/api/board?have=" + last);      // 204: the answer held is still the Board's
  if (r.status === 204) { if (!force) return; }
  else { last = r.headers.get("X-Board-Hash") || ""; data = await r.json(); }
  if (typing) return redrawn(() => { document.getElementById("roles").innerHTML = ROLES.map(corner).join(""); fitCorners(); drawHeld(); drawUsage(); drawNoCorner(); });   // keep a draft answer
  draw();
}
async function setDeferred(id, on) {
  const r = await fetch("/api/defer", {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify({id, defer: on})});
  if (!r.ok) { document.getElementById("qtitle").textContent = "Not changed: " + await r.text(); return; }
  refresh(true);
}
async function startRole(role) {   // its corner's Start: agents.sh ROLE on the server (step 2)
  const r = await fetch("/api/start", {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify({role})});
  if (!r.ok) { document.getElementById("qtitle").textContent = "Not started: " + await r.text(); return; }
  refresh(true);
}
function say(words, ms, said = document.getElementById("opened")) {
  said.textContent = words;
  clearTimeout(said.timer); said.timer = setTimeout(() => { said.textContent = ""; }, ms);
}
const unpressed = () => document.getElementById("unpressed");
function sayUnpressed(e) {   // beside the pointer, until it has moved or 4 s (Board #237 A; girsa-ui-steward's look)
  const s = unpressed(); say("Not pressed: the page changed under the pointer. Move the pointer, then click.", 4000, s);
  s.style.left = Math.min(e.clientX + 12, innerWidth - s.offsetWidth - 4) + "px";
  s.style.top = Math.max(e.clientY - s.offsetHeight - 6, 0) + "px";
}
async function openFile(el) {
  const body = {path: el.dataset.open, role: el.dataset.role};
  say("", 0); say("", 0, unpressed());      // a press held off just before is over too (#3131)
  const r = await fetch("/api/open", {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(body)})
    .catch(() => ({text: () => "the Board's server does not answer"}));
  say((r.ok ? "Opened " : "Not opened: ") + await r.text(), r.ok ? 4000 : 8000);
}
// A TYPED ANSWER NOT YET SENT outlives every redraw (Board #244 A; notes/PLAN-DRAFTS.md): each redraw makes the boxes anew
document.addEventListener("input", e => { if (e.target.dataset.note) drafts[e.target.dataset.note] = e.target.value; });
async function send(id, answer) {
  const note = (document.querySelector(`textarea[data-note="${id}"]`) || {}).value || "";
  const body = answer === null ? {id, answer: note} : {id, answer, note};
  if (changing.has(id)) body.change = true;
  if (!String(body.answer).trim()) return;
  const r = await fetch("/api/answer", {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(body)});
  if (!r.ok) { document.getElementById("qtitle").textContent = "Not sent: " + await r.text(); return; }
  if (document.activeElement) document.activeElement.blur();
  changing.delete(id); delete drafts[id];
  refresh(true);
}
document.addEventListener("keydown", e => { if (e.key === "Enter" && e.target.matches("[data-open]")) openFile(e.target); });
document.addEventListener("click", e => {
  // before the option it may stand in; a press that selected text opens nothing, one that found some selected does
  const f = e.target.closest("[data-open]");
  if (f) { if (getSelection().isCollapsed || selAt().every((x, i) => x === pressedAt[i])) openFile(f); return; }
  if (early(e)) return sayUnpressed(e);
  const m = e.target.closest("button[data-mock]");
  if (m) { window.open("/mockups/" + m.dataset.mock, "girsa-mockups", "popup,width=1400,height=850"); return; }
  if (e.target.id === "toggle") { if (showMsgs || showQA || showDeferred || showTokens || showLandings || showVisitors) showMsgs = showQA = showDeferred = showTokens = showLandings = showVisitors = false; else showDone = !showDone; draw(); return; }
  const mp = e.target.closest("button[data-msgs]");
  if (mp) {   // a toggle (aria-pressed); the redraw replaces the pill, so the new one takes the focus back
    showMsgs = showMsgs === mp.dataset.msgs ? false : mp.dataset.msgs;
    showDone = showQA = showDeferred = showTokens = showLandings = showVisitors = false; draw();
    const again = [...document.querySelectorAll("button[data-msgs]")].find(b => b.dataset.msgs === mp.dataset.msgs);
    if (again) again.focus();
    return;
  }
  if (e.target.id === "landtoggle") { showLandings = true; showMsgs = showDone = showQA = showDeferred = showTokens = showVisitors = false; draw(); return; }
  if (e.target.id === "tokentoggle") { showTokens = true; showMsgs = showDone = showQA = showDeferred = showLandings = showVisitors = false; return loadTokens(); }
  if (e.target.id === "visittoggle") { showVisitors = true; showMsgs = showDone = showQA = showDeferred = showTokens = showLandings = false; return loadVisitors(); }
  if (e.target.id === "qatoggle") { showQA = true; showMsgs = showDone = showDeferred = showTokens = showLandings = showVisitors = false; draw(); return; }
  if (e.target.id === "deftoggle") { showDeferred = true; showMsgs = showDone = showQA = false; draw(); return; }
  const sr = e.target.closest("button[data-start]"); if (sr) return startRole(sr.dataset.start);
  const df = e.target.closest("button[data-defer], button[data-undefer]");
  if (df) return setDeferred(+(df.dataset.defer || df.dataset.undefer), !!df.dataset.defer);
  const ch = e.target.closest("button[data-change]"); if (ch) { changing.add(+ch.dataset.change); draw(); return; }
  const un = e.target.closest("button[data-unchange]"); if (un) { changing.delete(+un.dataset.unchange); delete drafts[un.dataset.unchange]; draw(); return; }
  // an address in an option's words opens, and is no answer
  const opt = e.target.closest(".opt[data-id]"); if (opt && !opt.disabled && !e.target.closest("a")) return send(+opt.dataset.id, opt.dataset.key);
  const s = e.target.closest("button[data-send]"); if (s) return send(+s.dataset.send, null);
});
// A LINK TO ONE Q&A OR ITEM (http://127.0.0.1:8450/#qa-N or #item-N, the link a role gives in its pane) opens the list
// that holds it, at it: Your questions, or the item's own - waiting, deferred, or answered and withdrawn
function goToQA() {
  const to = location.hash.match(/^#(qa|item)-(\d+)$/), it = to && data.items.find(x => x.id === +to[2]);
  if (!to || to[1] === "item" && !it) return;
  showQA = to[1] === "qa"; showDone = !showQA && !!(it.answer || it.withdrawn);
  showDeferred = !showQA && !showDone && !!it.deferred;
  showMsgs = showTokens = showLandings = showVisitors = false; draw();
  const el = document.getElementById(location.hash.slice(1)); if (el) el.scrollIntoView({block: "start"});
}
addEventListener("hashchange", goToQA);
// COPY ON SELECT (the reviewer, 2026-11-05: "girsa board should auto-copy highlighted text inthe c-b [clipboard]"): text
// selected with the mouse is copied as the button comes up, and a word beside the pointer says so for a moment. Not in an
// answer's box (its target, or its focus where a browser targets what is under the pointer): selecting a draft to replace
// it would overwrite what was brought to paste. Only a selection this press made: a click inside one still highlighted -
// on an option, a link, the word itself - would copy it again over what came since (girsa-verifier's LOW 1 on the plan;
// the browser collapses it only after mouseup's listeners). Read as it stands at each end of the press - selectionchange
// comes later than a quick double-click's mouseup. The left button only: a right click selects a word on a Mac.
// shortcut: a drag re-selecting exactly the old selection copies nothing (and says nothing) - a double-click does
const selAt = () => { const s = getSelection(); return [s.anchorNode, s.anchorOffset, s.focusNode, s.focusOffset]; };
let pressedAt = [];
document.addEventListener("mousedown", e => {
  pressedAt = selAt();
  // Chromium starts no selection in inline text that takes the focus: a path takes none while the button is down
  const f = e.target.closest("[data-open]");
  if (f) { f.removeAttribute("tabindex"); addEventListener("mouseup", () => { f.tabIndex = 0; }, {once: true}); }
});
document.addEventListener("mouseup", e => {
  const text = getSelection().toString();
  if (e.button || selAt().every((x, i) => x === pressedAt[i]) || !text.trim() || e.target.closest("textarea, input") || /^(TEXTAREA|INPUT)$/.test(document.activeElement.tagName)) return;
  const sign = words => { const c = document.getElementById("copied"); c.textContent = words; c.hidden = false;
    c.style.left = Math.min(e.clientX + 12, innerWidth - c.offsetWidth - 4) + "px"; c.style.top = Math.max(e.clientY - 20, 0) + "px";
    clearTimeout(c.timer); c.timer = setTimeout(() => { c.hidden = true; }, 1200); };
  // navigator.clipboard is there: the page is served to 127.0.0.1 and localhost alone (ALLOWED_HOSTS), secure contexts
  navigator.clipboard.writeText(text).then(() => sign("Copied"), () => sign("Not copied"));
});
refresh(true).then(goToQA); setInterval(() => refresh(false), 5000);
</script></body></html>"""

MOCKUPS = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Girsa Board - mock-ups</title>
<link rel="icon" type="image/png" href="/favicon.png">
<style>
/* The mock-ups' window in the Board's look (Board #28, "A - Quiet") */
:root{--bg:#f5f5f4;--card:#fff;--ink:#24272b;--muted:#6b7075;--line:#e0e0dd;--accent:#0b57d0}
@media (prefers-color-scheme:dark){:root{--bg:#161719;--card:#1d1e21;--ink:#d6d8db;--muted:#868b92;--line:#2b2d31;--accent:#6ab0ff}}
a,a:visited{color:var(--accent);text-decoration:none}a:hover{text-decoration:underline}
*{box-sizing:border-box}html,body{height:100%;margin:0}
body{background:var(--bg);color:var(--ink);font:13px/1.5 -apple-system,"Segoe UI",system-ui,sans-serif;display:flex;
 flex-direction:column;overflow:hidden;-webkit-font-smoothing:antialiased}
header{flex:none;display:flex;gap:14px;align-items:baseline;padding:8px 12px}
header b{font-size:14px;font-weight:600}.muted{color:var(--muted)}
header button{font:inherit;padding:2px 10px;border-radius:4px;border:1px solid var(--line);background:var(--card);color:var(--ink);
 cursor:pointer}
main{flex:1;min-height:0;display:grid;grid-template-columns:1fr 1fr;gap:8px;padding:0 8px 8px}
figure{margin:0;min-height:0;display:flex;flex-direction:column;background:var(--card);border:1px solid var(--line);border-radius:4px;
 padding:6px}
figcaption{flex:none;font-weight:600;margin:0 0 4px}
figure div{flex:1;min-height:0;display:flex;align-items:center;justify-content:center}
figure img{max-width:100%;max-height:100%;object-fit:contain}
</style></head><body>
<header><b id="title"></b><span id="where" class="muted"></span>
 <button id="prev">Previous page</button><button id="next">Next page</button>
 <span class="muted">Keys: left and right arrows</span></header>
<main id="pane"></main>
<script>
"use strict";
const esc = s => String(s == null ? "" : s).replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const id = +location.pathname.split("/").pop();
let pages = [], at = 0;
function show() {
  at = Math.max(0, Math.min(at, pages.length - 1));
  document.getElementById("where").textContent = pages.length ? `page ${at + 1} of ${pages.length}` : "no mock-ups";
  document.getElementById("pane").innerHTML = (pages[at] || []).map(p => `<figure><figcaption dir="auto">${p.key ? esc(p.key) + ": " : ""}${esc(p.label)}</figcaption>
    <div><img src="/img/${id}/${p.n}" alt="${esc(p.label)}"></div></figure>`).join("");
  history.replaceState(null, "", "#page-" + (at + 1));
}
async function load() {
  const r = await fetch("/api/mockups/" + id); if (!r.ok) { document.getElementById("title").textContent = "No such item"; return; }
  const d = await r.json(); pages = d.pages;
  document.getElementById("title").textContent = `#${id} ${d.title}`;
  document.title = `#${id} mock-ups - Girsa Board`;
  at = Math.max(0, (parseInt((location.hash.match(/page-(\d+)/) || [])[1], 10) || 1) - 1); show();
}
document.addEventListener("keydown", e => {
  if (e.key === "ArrowRight") { at++; show(); e.preventDefault(); }
  if (e.key === "ArrowLeft") { at--; show(); e.preventDefault(); }
});
document.getElementById("prev").onclick = () => { at--; show(); };
document.getElementById("next").onclick = () => { at++; show(); };
load();
</script></body></html>"""


def _rendered(cfg, icon):
    """THE PAGES WITH THE PROJECT'S NAMES (mishmeret/config.py): its name, its roles' prefix, page colours and order -
    each put where the template names the project it was written for, every spot counted, so a template edit that
    moves one fails here at start rather than drawing a page half one project's. The corners are laid out two to a
    row in `page_order`, a last odd one across the row. THE ICON'S ADDRESS CHANGES WITH ITS BYTES
    (notes/PLAN-FAVICON-ADDRESS.md; Board #11, Girsa's request): a browser keeps a tab's icon by its address, past
    no-store, so a Board whose icon changed showed the old one."""
    linked = f'href="/favicon.png?v={hashlib.sha1(icon).hexdigest()[:12]}"'
    corners = [r for r in cfg["roles"] if r["corner"]]
    prefixes = {r["name"][:-len(r["short"])] for r in cfg["roles"] if r["name"].endswith(r["short"])}
    if len(prefixes) != 1 or any(not r["name"].endswith(r["short"]) for r in cfg["roles"]):
        raise config.ConfigError("every role's name must be one prefix and its short name, for the page")
    prefix, order = prefixes.pop(), cfg["page_order"]
    rows = [order[i:i + 2] if i + 1 < len(order) else [order[i]] * 2 for i in range(0, len(order), 2)]
    wide = order[-1] if len(order) % 2 else ""
    page, mock = PAGE, MOCKUPS
    for old, new, n, which in (
            ("Girsa Board", config.nickname(cfg) + " Board", 3, "page"),
            ("Girsa Board", config.nickname(cfg) + " Board", 2, "mock"),
            ('target="board-history"', f'target="{re.sub(r"[^A-Za-z0-9]+", "-", cfg["project"]).lower()}-history"', 1,
             "page"),
            ("--operator:#9a7f2e;--builder:#3d8590;--verifier:#4f8048;--ui-steward:#a75a80;--architect:#4a6fa0;",
             "".join(f"--{r['short']}:{r['page_light']};" for r in corners), 1, "page"),
            ("--operator:#bfa66e;--builder:#73aab2;--verifier:#8fb487;--ui-steward:#c793ab;--architect:#86a2c9;",
             "".join(f"--{r['short']}:{r['page_dark']};" for r in corners), 1, "page"),
            ('grid-template-areas:"ui-steward architect" "operator verifier" "builder builder"',
             "grid-template-areas:" + " ".join('"' + " ".join(r) + '"' for r in rows), 1, "page"),
            ('const ROLES = ["ui-steward", "architect", "operator", "verifier", "builder"];',
             "const ROLES = [" + ", ".join(json.dumps(s) for s in order) + "];", 1, "page"),
            ('short === "builder"', f'short === "{wide}"', 1, "page"),
            ("/^girsa-/", "/^" + prefix + "/", 5, "page"), ('"girsa-" + short', f'"{prefix}" + short', 1, "page"),
            ("girsa-${short}", prefix + "${short}", 1, "page"), ('"girsa-mockups"', f'"{prefix}mockups"', 1, "page"),
            ("http://127.0.0.1:8450/#qa-N", f"http://127.0.0.1:{cfg['board_port']}/#qa-N", 1, "page"),
            ('href="/favicon.png"', linked, 1, "page"), ('href="/favicon.png"', linked, 1, "mock")):
        text = page if which == "page" else mock
        if text.count(old) != n:
            raise RuntimeError(f"the Board's {which} template has {text.count(old)} of {old!r}, not {n}")
        if which == "page":
            page = page.replace(old, new)
        else:
            mock = mock.replace(old, new)
    return page, mock


_cfg = config.load()
# the tab's icon: the project's own when its config names one (notes/PLAN-FAVICON.md), else Mishmeret's mem. A named
# file that cannot be read stops the server at its start, as any config error does - never mem in its place
_icon = config.expand(_cfg["favicon"]) if "favicon" in _cfg else os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                                                              "favicon.png")
with open(_icon, "rb") as _fh:
    ICON = _fh.read()
PAGE, MOCKUPS = _rendered(_cfg, ICON)


class Live:
    """Each role's running state, from `claude agents --json`, and the time of the last prompt put to it (from the tail of
    its transcript) - read at most every few seconds, whatever the number of pages open. When the running sessions
    cannot be read, the last states read stand (none before the first read), said on stderr - never every role gone."""
    EVERY = 5

    def __init__(self):
        self.lock, self.at, self.value = threading.Lock(), 0.0, {}

    def get(self):
        import role_sessions
        with self.lock:
            if time.time() - self.at >= self.EVERY:
                try:
                    self.value = self._read()
                except role_sessions.Unreadable as e:
                    print(f"board_server: {e} - the last states read stand", file=sys.stderr)
                self.at = time.time()
            return self.value

    @staticmethod
    def _read():
        out = {}
        for row in board.live_agents():
            # a role's session, or a second session's - read as rings() reads one (the verifier's LOW 2, #1506)
            if row.get("name") in board.ROLES or board._second_session_role(row.get("name"), row.get("sessionId")):
                status = row.get("status")
                if status == "busy" and role_usage.turn_ended(row.get("sessionId"), row["name"]):
                    status = "background"   # busy only for a background task of its own: its turn has ended
                out[row["name"]] = {"status": status, "last_prompt": last_prompt(row.get("sessionId"), row["name"]),
                                    "session_id": row.get("sessionId"), "name": row["name"]}
        return out


def is_prompt(e):
    """True when a transcript's user record is work put to the session: a person's prompt or another role's message.
    Not a task's notification, a usage limit's continuation or a plugin's note (girsa-operator, 2026-11-10: a reported
    wait was dropped by a notification). `origin.kind` decides first - every peer message is also isMeta; with no kind,
    an isMeta record or a compaction summary is Claude Code's own (girsa-verifier's MEDIUM 1, PLAN-BACKGROUND-STATE)."""
    kind = (e.get("origin") or {}).get("kind")
    if kind:
        return kind in ("human", "peer")
    return not (e.get("isMeta") or e.get("isCompactSummary"))


@role_usage.or_else(None)
def last_prompt(session_id, role=None, tail=512 * 1024):
    """The time of the last work put to a session of `role` (`is_prompt` - not a tool's result), or None."""
    path = role_usage.transcript(session_id, role)
    if path:
        for e in role_usage.tail_records(path, tail):
            if e.get("type") != "user" or not is_prompt(e):
                continue
            c = (e.get("message") or {}).get("content")
            if isinstance(c, str) or (isinstance(c, list) and not any(b.get("type") == "tool_result" for b in c
                                                                      if isinstance(b, dict))):
                return e.get("timestamp")
    return None


LIVE = Live()
USAGE_LOCK = threading.Lock()


STALL_WORKING_MIN, STALL_WAITING_MIN, QUIET_MIN = 20, 60, 30


def _ends_at_the_reviewer(role, roles):
    """True when following waiting_for from a waiting-agent role reaches a role waiting for the reviewer; False at a
    role doing nothing, an unknown one, or a cycle."""
    seen = set()
    while roles.get(role, {}).get("shown") == "waiting-agent" and role not in seen:
        seen.add(role)
        role = roles[role].get("waiting_for")
    return role not in seen and roles.get(role, {}).get("shown") == "waiting-reviewer"


def quiet(roles, live, its, held, now=None):
    """NOTHING IS MOVING (the reviewer, 2026-10-28: "why are we stuck? not waiting for me"; "go"), or None: at least one
    role running, none working or waiting for the reviewer (in its window, on the Board, or by its report), no item
    waiting, main not held - and no running role's transcript written for QUIET_MIN minutes. As {"since", "minutes",
    "next"}: the last write, and each running role's Next, where a wait on what has already happened shows.
    A WAIT ON A ROLE THAT IS NOT WORKING (the reviewer, 2026-10-30: "the ver [verifier] says it is waiting on the build
    [builder] who is doing nothing"; 09:13-11:00 no quiet, because #108 waited for the reviewer): with no role working,
    a role waiting for another is stuck whatever waits for the reviewer elsewhere - "stuck", each such role and whom it
    waits for. A wait whose chain ends at a role waiting for the reviewer is not (girsa-verifier's LOW on ff051e8e:
    21 such chains on the Board since 10-11, e.g. 10-27 11:31, four roles on girsa-architect while it waited for the
    reviewer); a cycle is."""
    if held or not live or any(r["shown"] == "working" for r in roles.values()):
        return None
    stuck = {role: r.get("waiting_for") for role, r in roles.items()
             if r["shown"] == "waiting-agent" and not _ends_at_the_reviewer(role, roles)}
    # a role ended without its finish sentence is the reviewer's to see too (girsa-ui-steward, step 1's look)
    if not stuck and (any(board.is_waiting(it) for it in its.values())
                      or any(r["shown"] in ("waiting-reviewer", "ended") for r in roles.values())):
        return None
    paths = [role_usage.transcript(lv.get("session_id"), name) for name, lv in live.items()]
    moved = [os.path.getmtime(p) for p in paths if p]
    if not moved:
        return None
    since, now = max(moved), now or time.time()
    if now - since < QUIET_MIN * 60:
        return None
    return {"since": int(since), "minutes": int((now - since) // 60),
            "next": {role: roles.get(role, {}).get("next") for role in sorted(live)}, "stuck": stuck}


def stalled(st, lv, shown, also_words):
    """A role that may be stuck (Q&A #56 idea 1; the reviewer, 2026-10-25: "build 1 - 4"), as words, or None: working
    with nothing written to its transcript for STALL_WORKING_MIN minutes (a hung command, or the API stalled - or a long
    command it is waiting on), or reported waiting for another role for STALL_WAITING_MIN minutes.
    THE WAIT ONLY WHERE THE CORNER SHOWS IT (girsa-verifier, 2026-10-26, MEDIUM 1): `shown` and `also_words` are
    shown_state's and also_waiting's, so one freshness rule decides both - a waiting report the role has since moved on
    from, or a role not running or landed, is not flagged as waiting."""
    now = time.time()
    if lv and lv.get("status") == "busy" and lv.get("session_id"):
        path = role_usage.transcript(lv["session_id"], lv.get("name"))
        quiet = (now - os.path.getmtime(path)) / 60 if path else 0
        if quiet >= STALL_WORKING_MIN:
            return f"working, but nothing new for {int(quiet)} min - a long command, or stuck"
    if (shown == "waiting-agent" or also_words) and st.get("waiting_for"):
        since = board._when(st.get("state_ts"))
        waited = (now - since.timestamp()) / 60 if since else 0
        if waited >= STALL_WAITING_MIN:
            return f"waiting for {st['waiting_for']} for {int(waited // 60)} h {int(waited % 60)} min"
    return None


FACTS = {}   # session id: its start and its number that day - fixed once the session has landed
# ONE REQUEST FILLS IT, THE OTHERS WAIT AND READ IT (M07 item 5): a fresh server's first answers had each parsed every
# landed session's transcript - 5.6 s alone, 84 s for each of 12 asked at once on the first project's record
FACTS_LOCK = threading.Lock()


def _facts_path():
    return os.path.join(board.board_dir(), "session_facts.json")


def _kept_facts():
    """FACTS as an earlier server kept them; {} where no file is, or none that can be read: they are read from the
    transcripts again."""
    try:
        with open(_facts_path(), encoding="utf-8") as fh:
            return {sid: f for sid, f in json.load(fh).items() if f["started"] and f["nth_today"]}
    except (OSError, ValueError, TypeError, KeyError, AttributeError):
        return {}


def _keep_facts():
    """FACTS kept in the Board's folder (#2370; notes/PLAN-KEPT-FACTS.md): at each restart the server had read every
    finished session's transcript again, and those of its day, before its first answer. A session with none is left
    out: its transcript may be found later."""
    tmp = f"{_facts_path()}.{os.getpid()}.tmp"
    try:
        with open(tmp, "w", encoding="utf-8", newline="\n") as fh:
            json.dump({sid: f for sid, f in FACTS.items() if f}, fh)
        os.replace(tmp, _facts_path())
    except OSError:
        pass            # the page is answered all the same; the next server reads the transcripts


def with_facts(landing):
    """A landing with how long its session ran and which of its role's sessions that day it was (the reviewer,
    2026-10-25: "include session length alongside completion time - and number of sessions today")."""
    sid = landing.get("session")
    with FACTS_LOCK:
        if not FACTS:
            FACTS.update(_kept_facts())
        if sid and sid not in FACTS:
            FACTS[sid] = role_usage.session_facts(sid, landing.get("role"))
            if FACTS[sid]:
                _keep_facts()
    f = FACTS.get(sid) or {}
    out = dict(landing, **f)
    if f.get("started"):
        mins = max(0, int((board._when(landing["ts"]) - board._when(f["started"])).total_seconds() // 60))
        out["length"] = (f"{mins // 60} h {mins % 60} min" if mins >= 60 else f"{mins} min")
        n = f["nth_today"]
        out["nth_words"] = f"session {n} of the day"
    return out


def visitors():
    """The demo's and the home page's visits by people, as handover/web/traffic_report.py --json wrote them on the host
    and the fetch, twice a day, brought them to traffic.json in the Board's folder (the reviewer, 2026-10-28: "show the
    visitor stats on the board. updated twice a day for now"; Board #96); {"missing": True} before the first."""
    path = os.path.join(board.board_dir(), "traffic.json")
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except FileNotFoundError:
        return {"missing": True}
    except (OSError, ValueError) as e:
        return {"error": f"{path} could not be read: {e}"}


def unfinished(events, live):
    """Each session that ended without its finish sentence, and each gone with no end recorded (its session not live,
    a minute after its start), as a row of the Finished sessions list: marked, its last words in the summary's place
    (girsa-ui-steward's look and its (a) on 9b93924's shots: "so I know the role started worked and left" - the list is
    where the reviewer looks back)."""
    out = []
    for role in board.ROLES:
        rows = board.session_rows(role, events)
        ends = {e.get("session") for e in rows if e["event"] == "end"}
        for e in rows:
            if e["event"] == "end" and not e.get("said"):
                out.append({"role": role, "ts": e["ts"], "session": e.get("session"), "summary": e.get("last", ""),
                            "unfinished": True})
            elif e["event"] == "start" and e.get("session") not in ends \
                    and e.get("session") != (live.get(role) or {}).get("session_id"):
                seen = board.gone_since(e)
                if seen:
                    out.append({"role": role, "ts": seen, "session": e.get("session"), "summary": "",
                                "unfinished": True, "gone": True})
    return out


def history_page(role, text):
    """A finished session's whole closing message as its own page (#117, the reviewer: "a static name first then a
    dash and the role + session desc"): titled "<nickname> history - <role>, session of <its first section's time>", the
    text escaped in a <pre> (nothing in it is markup), in the Board's two themes."""
    import html
    when = re.match(finish_hook.HEADER, text)
    title = f"{config.nickname(config.load())} history - {role}" + (f", session of {when.group(1)}" if when else "")
    return (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{html.escape(title)}</title>'
            '<link rel="icon" type="image/png" href="/favicon.png"><style>'
            ":root{--bg:#f5f5f4;--ink:#24272b;--accent:#0b57d0}"
            "@media (prefers-color-scheme:dark){:root{--bg:#161719;--ink:#d6d8db;--accent:#6ab0ff}}"
            "a,a:visited{color:var(--accent);text-decoration:none}a:hover{text-decoration:underline}"
            "body{background:var(--bg);color:var(--ink);margin:16px;font:13px/1.5 -apple-system,system-ui,sans-serif}"
            "pre{white-space:pre-wrap;font:inherit}</style></head>"
            f"<body><pre>{html.escape(text)}</pre></body></html>")


def second_sessions(events, live, msgs):
    """{role: [its second sessions' lines]} (notes/PLAN-SESSION-REQUESTS.md design 3; girsa-ui-steward's B, #1462):
    each address (ROLE-N) running now or with a message for it not done - a finished one, its finish in the session
    running, only while one is open. Each its own corner's fields, shown as a role's are, with its stall."""
    every = board.corners(events)
    addresses = {a for a in every if a not in board.ROLES} | {a for a in live if a not in board.ROLES} | {
        m["for"] for m in msgs.values() if m.get("for") and not m["done"] and m["for"] not in board.ROLES}
    out = {}
    for a in sorted(addresses):
        role, lv = board.address_role(a), live.get(a)
        if not role:
            continue
        st = every.get(a) or board.corners([]).get(role)        # running, no corner set: a blank one
        unacted = board.unacted(role, events, address=a)
        landing = next((e for e in reversed(board.landings(events)) if e.get("address") == a), None)
        if not unacted and (not lv or (landing and landing.get("session") == lv.get("session_id"))):
            continue
        shown, words = board.shown_state(st, lv and lv["status"], [], lv and lv["last_prompt"])
        out.setdefault(role, []).append(dict(
            st, name=a, shown=shown, shown_words=words, unacted=unacted, summary=(landing or {}).get("summary", ""),
            stall=stalled(st, lv, shown, board.also_waiting(st, lv and lv["status"], lv and lv["last_prompt"]))))
    return out


def waits_on(m):
    return m and {"msg": m["msg"], "from": m["role"], "to": m["to"], "ts": m["ts"], "done": m["done"],
                  "text": m.get("text", "")}


def named_file(path, role):
    """The file that `path`, clicked in `role`'s words, names now, its links followed: a relative one in the first of
    the role's trees that holds it (the project's root for a role with none). A ValueError says why none is opened -
    a file in a pin among them, and one that is not text, by git's own test: the editor would show its bytes, and saves
    by itself."""
    if sys.platform != "darwin":
        raise ValueError("the Board opens a file on macOS alone")
    trees = ["/"] if path.startswith(("~/", "/")) else [
        t for r in config.load()["roles"] if r["name"] == role for t in r.get("worktrees") or [config.root()]]
    if not trees:
        raise ValueError(f"{role} has no tree in this project's config")
    places = [os.path.realpath(config.expand(path, config.expand(t))) for t in trees]
    for place in places:
        if os.path.isfile(place):
            # Board #212 A: every role runs from a pin, and nothing would notice a stray key there
            if f"{os.sep}.pins{os.sep}" in place:
                raise ValueError(f"{place} is in a pin, which nobody changes in place")
            with open(place, "rb") as fh:
                if b"\0" in fh.read(8000):
                    raise ValueError(f"{place} is not text")
            return place
    raise ValueError(places[0] + (" is a folder" if os.path.isdir(places[0]) else " is not there"))


def board_view():
    events = board.read_events()
    its = board.items(events)
    live = LIVE.get()
    panes = set(config.role_names(tmux=True))       # a role with a pane can be started from its corner
    refused = board.refusal_counts(events, board.datetime.now().astimezone())
    missed = board.miss_counts(events, board.datetime.now().astimezone())
    msgs = board.messages(events)
    subs = second_sessions(events, live, msgs)
    roles = {}
    for role, st in board.statuses(events).items():
        open_ids = sorted(i for i, it in its.items() if it["role"] == role and board.is_waiting(it))
        lv = live.get(role)
        shown, words = board.shown_state(st, lv and lv["status"], open_ids, lv and lv["last_prompt"])
        # FINISHED (the reviewer, 2026-10-25; the word 2026-11-10): the role's last finished session is shown until another session runs as it - over
        # "Not running" once the night run has closed it, and over Idle while the landed session is still open
        # HOW ITS LAST SESSION LEFT (notes/PLAN-RELATIONSHIPS.md, step 1; girsa-ui-steward's look): ended without its
        # finish sentence, or gone with no end recorded - shown over Not running and over an older Finished, until the
        # role's next start; finished and not started again - beside the Finished, with why
        end = None if lv else board.ended(role, events)
        landing = board.last_landing(role, events)
        if end and end["kind"] in ("left", "gone"):
            hm = end["ts"][11:16]
            shown, words = "ended", (f"Left {hm} without finishing" if end["kind"] == "left"
                                     else f"Gone since {hm}, no end recorded")
            landing = None
        if landing and shown in ("not-running", "idle") and (
                lv.get("session_id") == landing.get("session") if lv else not board.started_since(role, landing, events)):
            landing = with_facts(landing)
            shown, words = "landed", "Finished " + landing["ts"][11:16] + "".join(
                " \u00b7 " + x for x in (landing.get("length"), landing.get("nth_words")) if x)
        else:
            landing = None
        # ON CALL (step 2; girsa-ui-steward's words): an idle role's finish by its limit, from its start row
        at = board.finishes_at(role, live, events) if shown == "idle" else None
        if at:
            words = "Idle · finishes at " + at.astimezone().strftime("%H:%M")
        also_words = board.also_waiting(st, lv and lv["status"], lv and lv["last_prompt"])
        roles[role] = dict(st, name=role, shown=shown, shown_words=words, landing=landing, ended=end,
                           startable=lv is None and role in panes,
                           stall=stalled(st, lv, shown, also_words),
                           # a message for a second session is on its own line (design 3), not the role's pill
                           also_words=also_words, unacted=board.unacted(role, events, address=role),
                           subs=subs.get(role, []), refused=refused.get(role),
                           missed=missed.get(role),
                           # THE MESSAGE THE WAIT IS ON (notes/PLAN-CORNER-WORD.md): its state as a plain fact, or
                           # None where the wait names none - shown on a waiting corner alone
                           waits_on=(waits_on(msgs.get(st.get("waiting_on"))) if shown == "waiting-agent" else None),
                           behind=board.behind_its_work(st, lv and lv["status"], lv and lv["last_prompt"]),
                           session=board.session_record(lv["session_id"]) if lv and lv.get("session_id") else {})
    items = [dict(it, mockup_pages=len(board.mockup_pages(it))) for it in its.values()]
    held = board.held(events)
    # quiet reads a second session's corner as a role's (design 3): working is not quiet, its wait may be stuck
    every = dict(roles, **{s["name"]: s for ss in subs.values() for s in ss})
    return {"roles": roles, "items": items, "plans": board.plans(events), "held": held,
            "quiet": quiet(every, live, its, held),
            "qa": list(board.qas(events).values()),
            "landings": sorted([with_facts(l) for l in board.landings(events)] + unfinished(events, live),
                               key=lambda l: l["ts"]),
            # a role with no corner shows its open messages elsewhere on the page (message #14, the reviewer: "give
            # demo op a mailbox counter")
            "no_corner": {r: roles[r]["unacted"] for r in config.role_names(corner=False)
                          if roles[r]["unacted"] or roles[r]["refused"] or roles[r]["missed"] or roles[r]["subs"]},
            "refused_no_role": refused.get(None),
            # the sessions each role's history has a section for: "whole message" drawn for those alone (#117)
            "history": {r: finish_hook.sessions(r) for r in config.role_names()},
            "usage": board.usage(), "budget_warn": board.BUDGET_WARN}


ANSWER, ANSWER_LOCK = {}, threading.Lock()


def board_answer():
    """(body, hash) of `/api/board`: one build shared by every open tab (notes/PLAN-BOARD-READ.md, item 2), kept while
    the record's inode and size and Live's read time are the same - a row written (the page's own answer too) or a
    session started or gone idle builds anew (condition 4) - and for Live.EVERY seconds at most."""
    LIVE.get()                    # first, so a new read of the sessions is in the key
    try:
        st = os.stat(board._path())
        key = (st.st_ino, st.st_size, LIVE.at)
    except FileNotFoundError:
        key = (None, None, LIVE.at)
    with ANSWER_LOCK:
        if ANSWER.get("key") == key and time.monotonic() - ANSWER["at"] < Live.EVERY:
            return ANSWER["body"], ANSWER["tag"]
    body = json.dumps(board_view(), ensure_ascii=False).encode("utf-8")
    tag = hashlib.sha1(body).hexdigest()
    with ANSWER_LOCK:
        ANSWER.update(key=key, at=time.monotonic(), body=body, tag=tag)
    return body, tag


class Handler(BaseHTTPRequestHandler):
    ALLOWED_HOSTS = ("127.0.0.1", "localhost")

    def _host_ok(self):
        host = (self.headers.get("Host") or "").rsplit(":", 1)[0]
        return host in self.ALLOWED_HOSTS

    def _send(self, code, body, ctype="application/json; charset=utf-8", headers=()):
        data = body.encode("utf-8") if isinstance(body, str) else body
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Frame-Options", "DENY")     # a click in another site's page is not the reviewer's answer
        for name, value in headers:
            self.send_header(name, value)
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if not self._host_ok():
            return self._send(403, "host not allowed", "text/plain; charset=utf-8")
        if self.path in ("/", "/index.html") or self.path.startswith("/#"):
            return self._send(200, PAGE, "text/html; charset=utf-8")
        if self.path.split("?")[0] == "/favicon.png":   # the tab's icon, whatever its ?v= (the first project's #249 B)
            return self._send(200, ICON, "image/png")
        if self.path.startswith("/img/"):          # only an image an item names, and only an image
            try:
                _, _, item_id, n = self.path.split("/")
                path = board.items()[int(item_id)]["images"][int(n)]
            except (ValueError, KeyError, IndexError, TypeError):
                return self._send(404, "not found", "text/plain; charset=utf-8")
            ext = os.path.splitext(path)[1].lower()
            if ext not in board.IMAGE_TYPES or not os.path.isfile(path):
                return self._send(404, "not found", "text/plain; charset=utf-8")
            with open(path, "rb") as fh:
                return self._send(200, fh.read(), {".png": "image/png", ".gif": "image/gif", ".webp": "image/webp"}.get(ext, "image/jpeg"))
        if self.path == "/expiring.ics":            # what expires, read now: a feed Calendar subscribes to (PLAN-EXPIRING)
            return self._send(200, expiring.ics(), "text/calendar; charset=utf-8")
        if self.path.startswith("/history/"):       # a finished session's whole closing message (#74, item 11)
            parts = self.path.split("?")[0].split("/")
            text = finish_hook.section(parts[2], parts[3]) if len(parts) == 4 else None
            if text is None:
                return self._send(404, "no history for that session", "text/plain; charset=utf-8")
            return self._send(200, history_page(parts[2], text), "text/html; charset=utf-8")
        if self.path == "/api/items":
            return self._send(200, json.dumps(list(board.items().values()), ensure_ascii=False))
        if self.path == "/api/visitors":             # the host's traffic report, fetched twice a day (Board #96)
            return self._send(200, json.dumps(visitors(), ensure_ascii=False))
        if self.path == "/api/usage-week":           # the last seven days, weighted, per role (Q&A #56 idea 3)
            with USAGE_LOCK:
                return self._send(200, json.dumps(role_usage.role_week(), ensure_ascii=False))
        if self.path.split("?")[0] == "/api/usage":     # tokens per role for a day (Q&A #56 ideas 3-4)
            day = self.path.partition("day=")[2][:10] or None
            if day and not (len(day) == 10 and day[4] == day[7] == "-" and (day[:4] + day[5:7] + day[8:]).isdigit()):
                return self._send(400, "day is YYYY-MM-DD", "text/plain; charset=utf-8")
            with USAGE_LOCK:
                return self._send(200, json.dumps(role_usage.role_usage(day), ensure_ascii=False))
        if self.path.split("?")[0] == "/api/board":
            # THE SAME ANSWER IS NOT SENT AGAIN (M07; notes/PLAN-KNOWN-GAPS.md, item 13): 1.5 MB every 5 s in the first
            # project, parsed and compared whole by the page; it sends the hash of the answer it holds
            body, tag = board_answer()
            if self.path.partition("have=")[2] == tag:
                return self._send(204, b"")
            return self._send(200, body, headers=[("X-Board-Hash", tag)])
        if self.path.startswith(("/mockups/", "/api/mockups/")):
            try:
                it = board.items()[int(self.path.rstrip("/").split("/")[-1].split("#")[0])]
            except (ValueError, KeyError):
                return self._send(404, "not found", "text/plain; charset=utf-8")
            if self.path.startswith("/mockups/"):
                return self._send(200, MOCKUPS, "text/html; charset=utf-8")
            return self._send(200, json.dumps({"title": it["title"], "pages": board.mockup_pages(it)}, ensure_ascii=False))
        return self._send(404, "not found", "text/plain; charset=utf-8")

    def _body(self):
        """The request's JSON object; anything else a ValueError, which each route answers with its own code (a list
        dropped the connection, the audit's item 18)."""
        data = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)) or b"{}")
        if not isinstance(data, dict):
            raise ValueError("a JSON object is needed")
        return data

    def do_POST(self):
        origin = self.headers.get("Origin") or ""
        own = {f"http://{h}:{self.server.server_address[1]}" for h in self.ALLOWED_HOSTS}
        if not self._host_ok() or origin not in own \
                or not (self.headers.get("Content-Type") or "").startswith("application/json"):
            return self._send(403, "answers are taken only from the Board's own page", "text/plain; charset=utf-8")
        if self.path == "/api/defer":
            try:
                data = self._body()
                board.defer(int(data.get("id")), data.get("defer") is True)
            except (ValueError, TypeError) as e:
                return self._send(409, str(e), "text/plain; charset=utf-8")
            return self._send(200, json.dumps({"ok": True}))
        if self.path == "/api/start":
            # A ROLE'S START FROM ITS CORNER (notes/PLAN-RELATIONSHIPS.md step 2; the reviewer's Q4): `agents.sh ROLE`,
            # this tree's - in its pane, through the one start (never while a night run is going, never twice in ten
            # minutes); only a role with a pane that is not running. It returns once the line is typed, and ITS REFUSAL
            # IS ANSWERED to the page, where the reviewer clicked (girsa-verifier's LOW 1 on 3007d79: run detached, a
            # refused click had done nothing visible)
            try:
                role = str(self._body().get("role"))
            except (ValueError, TypeError) as e:
                return self._send(400, str(e), "text/plain; charset=utf-8")
            if role not in config.role_names(tmux=True) or LIVE.get().get(role):
                return self._send(409, f"{role} is not a role with a pane that is not running", "text/plain; charset=utf-8")
            try:
                run = subprocess.run(["bash", os.path.join(os.path.dirname(os.path.abspath(__file__)), "agents.sh"), role],
                                     stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=60)
            except subprocess.TimeoutExpired:
                return self._send(504, f"agents.sh {role} did not return in 60 s", "text/plain; charset=utf-8")
            if run.returncode != 0:
                why = (run.stderr.strip().splitlines() or [f"agents.sh {role} exited {run.returncode}"])[-1]
                return self._send(409, why, "text/plain; charset=utf-8")
            return self._send(202, json.dumps({"ok": True}))
        if self.path == "/api/open":
            try:
                data = self._body()
                path = named_file(str(data.get("path")), data.get("role"))
                # `-t`, NEVER PLAIN `open` (the design's condition 1): that runs a .command or an executable in Terminal
                run = subprocess.run(["open", "-t", "--", path], stdin=subprocess.DEVNULL, capture_output=True,
                                     text=True, timeout=60)
            except (ValueError, TypeError, OSError) as e:       # OSError: a file that cannot be read
                return self._send(409, str(e), "text/plain; charset=utf-8")
            except subprocess.TimeoutExpired:
                return self._send(504, "open did not return in 60 s", "text/plain; charset=utf-8")
            if run.returncode != 0:
                why = run.stderr.strip() or f"open exited {run.returncode}"
                return self._send(409, why, "text/plain; charset=utf-8")
            return self._send(200, path, "text/plain; charset=utf-8")
        if self.path != "/api/answer":
            return self._send(404, "not found", "text/plain; charset=utf-8")
        try:
            data = self._body()
            # A CHANGED ANSWER (the reviewer, 2026-10-11: "change #13 answer to B. no option to do that on the board"):
            # an answered item takes a new answer only when the page asks for a change; a withdrawn one never - the
            # rule is board.answer's, the relay's too
            board.answer(int(data.get("id")), data.get("answer", ""), data.get("note", ""),
                         change=data.get("change") is True)
        except board.Answered as e:         # the page's own way to change it, never the command's flag
            return self._send(409, f"{e}: Change answer gives it a new one", "text/plain; charset=utf-8")
        except board.NotOpen as e:
            return self._send(409, str(e), "text/plain; charset=utf-8")
        except (ValueError, TypeError) as e:
            return self._send(400, str(e), "text/plain; charset=utf-8")
        return self._send(200, json.dumps({"ok": True}))

    def log_message(self, fmt, *args):
        sys.stderr.write("board: " + (fmt % args) + "\n")


LOG_LIMIT = 5 * 1024 * 1024       # bytes: the first project's server.log held 5.5 MB on 2026-11-13


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--port", type=int, default=config.load()["board_port"])
    ap.add_argument("--detach", action="store_true", help="run in its own session, output to <board_dir>/server.log, and return")
    args = ap.parse_args(argv)
    log = os.path.join(board.board_dir(), "server.log")
    server = ThreadingHTTPServer(("127.0.0.1", args.port), Handler)      # bound before detaching: a busy port fails here
    board.prune_sessions()
    if os.path.isfile(log) and os.path.getsize(log) > LOG_LIMIT:         # one old log kept (PLAN-KNOWN-GAPS, item 12)
        os.replace(log, log + ".1")
    if args.detach:                          # as scratch/serve_detached.py starts the review servers
        if os.fork() > 0:
            print(f"the Board on http://127.0.0.1:{args.port}/ (log {log})")
            os._exit(0)
        os.setsid()
        if os.fork() > 0:
            os._exit(0)
        os.makedirs(os.path.dirname(log), exist_ok=True)
        fd_in, fd_out = os.open(os.devnull, os.O_RDONLY), os.open(log, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o644)
        for fd, target in ((fd_in, 0), (fd_out, 1), (fd_out, 2)):
            os.dup2(fd, target)
    server.serve_forever()


if __name__ == "__main__":
    main()
