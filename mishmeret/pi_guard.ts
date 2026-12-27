// Mishmeret's role guard for a role run by pi (notes/PLAN-PI-ROLE.md), and the rest of what Claude Code gives a role:
// its hooks, its presence, and a way for the scripts to reach it (notes/PLAN-PI-FIRST-CLASS.md, piece 1). pi runs no
// Claude Code hook, has no --agent and sets no CLAUDE_CODE_AGENT: its 2026-11-22 session in the first project's main
// clone ran unguarded, and landed by setting that variable in its own commands. Loaded by agents.sh with
// `pi --no-extensions -e <this file>` (the line is pi_start.py's), never from a project's .pi/extensions/ (which loads
// only once the project is trusted).
//
// - THE ROLE is `--role`, fixed at start; agents.sh sets `--name` to the same (girsa-architect's Q1: a rename must
//   not change what the guard judges). None given: judged as no role.
// - EVERY CALL GOES TO THE PROJECT'S OWN HOOK, as Claude Code runs it: `python3 <project>/.claude/hooks/role_guard.py`
//   with CLAUDE_PROJECT_DIR the folder pi started in (girsa-verifier's LOW 2 - one path to the guard, the commit the
//   checkout pins). bash as Bash; write as Write with its content; an edit as one Edit per edit, with its old and
//   new text (its LOW 1 - the time rule reads them). Exit 0 runs the call; anything else - a refusal, a fault, a
//   timeout, no hook - blocks it with the guard's words. This call is fixed: no option, no setting turns it off
//   (mishmeret-architect's condition 5).
// - `read` goes to the guard as Read with its path, as Claude Code's hook sees Read (the guard keys' sensitive paths:
//   notes/PLAN-GUARD-KEYS.md, mishmeret-architect's condition 11), `~` read as the home folder in every path; any other
//   tool is blocked, its name in the reason (girsa-architect's Q3: a later pi's tool, or another extension's that
//   writes) - pi's own MCP tools among them.
// - bash is pi's own, with CLAUDE_CODE_AGENT (the role) put in each call's environment after the inherited one
//   (Q2), every argument of execute passed through - pi's ctx among them (girsa-verifier's NOTE 1: with four,
//   the call lost PI_SESSION_ID and the session's cwd).
// - THE OTHER HOOKS ARE THE PROJECT'S OWN, from its .claude/settings.json, each command run as written there with
//   `sh -c`, for the events Mishmeret's hooks use and at pi's moment for each (conditions 2, 7; mishmeret-verifier's
//   MEDIUM 1, 6): PostToolUse after `tool_result`, UserPromptSubmit at `input`, SessionStart at `session_start` (its
//   source pi's reason, `new` as Claude Code's `clear`; its runner "pi <version>") and at `session_compact` (source
//   `compact`, what it says steered in before the next model call: the brief handed back), SessionEnd at `session_shutdown`
//   and Stop at `agent_settled` - never at `turn_end` or `agent_end`, which come before more work - each with the last
//   message `agent_end` carried. Each runs with the role's two variables and CLAUDE_PROJECT_DIR over pi's own
//   environment (its MISHMERET_WOKEN, its pane's TMUX_PANE). A hook's additionalContext (the Board's budget notice, the time
//   line) is added to the tool result the model reads, and a prompt's is handed in at `before_agent_start`. The extension judges nothing a hook says: the closing sentence is
//   role_usage.closing's alone (condition 3).
// - ITS PRESENCE (`--presence DIR`, agents.sh's state folder; condition 1): DIR/<role>.json - pid, session id and file,
//   busy from `agent_start`, idle from `agent_settled` and since when, the last message's last line, the context's
//   size - written whole (a temporary file renamed), removed at `session_shutdown`. role_sessions.running() reads it.
// - THE SCRIPTS' VERBS (condition 4): DIR/<role>.request, which agents-lib.sh's pi forms write - {id, session,
//   kind: "command" | "close", text}. Looked at every 500 ms; answered once in DIR/<role>.answer.<id> {id, answer} -
//   its own file, so a second request answered first never replaces it (mishmeret-verifier's LOW 1 on f9ce22e): "sent"
//   when idle with nothing in the editor (a command sent as typed, a prompt template expanded; a close by
//   ctx.shutdown()), else "busy" or "words", or "stale" for another session's. Never held: the scripts decide when.
import { spawnSync } from "node:child_process";
import { existsSync, mkdirSync, readFileSync, realpathSync, renameSync, unlinkSync, writeFileSync } from "node:fs";
import { homedir } from "node:os";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { createBashTool } from "@earendil-works/pi-coding-agent";

const PROJECT = process.cwd();
const HOOK = join(PROJECT, ".claude", "hooks", "role_guard.py");
const EVENTS = ["PostToolUse", "UserPromptSubmit", "SessionStart", "SessionEnd", "Stop"];
const NAMES: Record<string, string> = { bash: "Bash", write: "Write", edit: "Edit", read: "Read" };
const TICK = 500;

function judged(event: object): string | null {
  const r = spawnSync("python3", [HOOK], { input: JSON.stringify(event), encoding: "utf-8", timeout: 20000,
                                           env: { ...process.env, CLAUDE_PROJECT_DIR: PROJECT } });
  if (r.status === 0) return null;
  return (r.stderr || "").trim() ||
    `refused by the role guard's pi extension: the guard gave no answer (exit ${r.status}${r.error ? ", " + r.error.message : ""}) - nothing runs`;
}

function events(name: string, input: any, cwd: string): object[] | null {
  if (name === "bash") return [{ tool_name: "Bash", tool_input: { command: input.command } }];
  const given = String(input.path ?? "");
  const file_path = resolve(cwd, given === "~" || given.startsWith("~/") ? homedir() + given.slice(1)
    : given.startsWith("file://") ? fileURLToPath(given) : given);   // as pi's own normalizePath; one it cannot read blocks
  if (name === "read") return [{ tool_name: "Read", tool_input: { file_path } }];
  if (name === "write") return [{ tool_name: "Write", tool_input: { file_path, content: input.content ?? "" } }];
  if (name === "edit") {
    const edits = Array.isArray(input.edits) ? input.edits : [{ oldText: input.oldText, newText: input.newText }];
    return (edits.length ? edits : [{}]).map((e: any) => (
      { tool_name: "Edit", tool_input: { file_path, old_string: e.oldText ?? "", new_string: e.newText ?? "" } }));
  }
  return null;
}

function version(): string {   // pi's own, from the package its launcher runs (condition 12: on each start row)
  try {
    let d = dirname(realpathSync(process.argv[1]));
    for (let i = 0; i < 6; i++, d = dirname(d)) {
      const f = join(d, "package.json");
      if (existsSync(f)) {
        const p = JSON.parse(readFileSync(f, "utf-8"));
        if (p.name === "@earendil-works/pi-coding-agent") return p.version;
      }
    }
  } catch {}
  return "unknown";
}

type Hook = { command: string; timeout?: number; matcher?: string };
function hooksOf(): Record<string, Hook[]> {   // the project's hooks for EVENTS, the guard's PreToolUse not among them
  const out: Record<string, Hook[]> = {};
  let s: any = {};
  try { s = JSON.parse(readFileSync(join(PROJECT, ".claude", "settings.json"), "utf-8")); } catch {}
  for (const ev of EVENTS) {
    out[ev] = [];
    for (const entry of s?.hooks?.[ev] ?? []) {
      for (const h of entry?.hooks ?? []) {
        if (h?.type === "command" && typeof h.command === "string") {
          out[ev].push({ command: h.command, timeout: h.timeout, matcher: entry.matcher });
        }
      }
    }
  }
  return out;
}

function matches(matcher: string | undefined, tool: string): boolean {
  if (!matcher || matcher === "*") return true;
  try { return new RegExp(`^(?:${matcher})$`).test(tool); } catch { return false; }
}

function lastText(messages: any[]): string {
  const a = [...(messages || [])].reverse().find((m: any) => m?.role === "assistant");
  const c = a?.content;
  return typeof c === "string" ? c : (Array.isArray(c) ? c.filter((b: any) => b?.type === "text").map((b: any) => b.text).join("") : "");
}

function writeWhole(path: string, data: object) {
  const tmp = `${path}.${process.pid}.tmp`;
  writeFileSync(tmp, JSON.stringify(data));
  renameSync(tmp, path);
}

export default function (pi: any) {
  pi.registerFlag("role", { description: "the Mishmeret role this session runs as", type: "string", default: "" });
  pi.registerFlag("presence", { description: "the folder of this role's presence file (Mishmeret's state folder)",
                                type: "string", default: "" });
  const role = () => pi.getFlag("role") || "";
  const bash = createBashTool(PROJECT, {
    spawnHook: ({ command, cwd, env }: any) => ({ command, cwd,
                                                  env: { ...env, MISHMERET_ROLE: role(), CLAUDE_CODE_AGENT: role() } }),
  });
  pi.registerTool({ ...bash, execute: (...args: any[]) => (bash.execute as any)(...args) });
  pi.on("tool_call", async (event: any, ctx: any) => {
    try {
      const each = events(event.toolName, event.input || {}, ctx.cwd);
      if (each === null) {
        return { block: true, reason: `refused by the role guard's pi extension: \`${event.toolName}\` is a tool it ` +
                                      "does not know - only read, bash, edit and write run" };
      }
      const base = { cwd: ctx.cwd, hook_event_name: "PreToolUse", ...(role() ? { agent_type: role() } : {}) };
      for (const e of each) {
        const why = judged({ ...base, ...e });
        if (why) return { block: true, reason: why };
      }
    } catch (e: any) {
      return { block: true, reason: `refused by the role guard's pi extension: it failed (${e?.message ?? e}) - nothing runs` };
    }
  });

  // THE HOOKS, THE PRESENCE AND THE VERBS: one session's state, made again at each session_start (pi rebinds the
  // extension for a new session, and a ctx kept from the old one is stale)
  const hooks = hooksOf();
  const VERSION = version();
  let sid = "", file = "", last = "", status = "idle", idleSince = 0, started = 0, timer: any = null, ctxNow: any = null;
  const dir = () => pi.getFlag("presence") || "";
  const presence = () => join(dir(), `${role()}.json`);

  // each hook of `ev`: its additionalContext - and on PostToolUse a hook's exit 2, its stderr, which Claude Code shows the
  // model (a failing draft check reports so; mishmeret-architect's #170, notes/design/pi-package-2026-12-09.md)
  function run(ev: string, fields: object, tool = ""): string[] {
    const said: string[] = [];
    for (const h of hooks[ev] ?? []) {
      if (ev === "PostToolUse" && !matches(h.matcher, tool)) continue;
      const input = { hook_event_name: ev, session_id: sid, transcript_path: file, cwd: PROJECT,
                      ...(role() ? { agent_type: role() } : {}), ...fields };
      const r = spawnSync("sh", ["-c", h.command], {
        input: JSON.stringify(input), encoding: "utf-8", timeout: (h.timeout ?? 60) * 1000,
        env: { ...process.env, CLAUDE_PROJECT_DIR: PROJECT, MISHMERET_ROLE: role(), CLAUDE_CODE_AGENT: role() } });
      try {
        const out = JSON.parse(r.stdout || "{}");
        const more = out?.hookSpecificOutput?.additionalContext;
        if (typeof more === "string" && more) said.push(more);
      } catch {}
      if (ev === "PostToolUse" && r.status === 2 && (r.stderr ?? "").trim()) said.push(r.stderr.trim());
    }
    return said;
  }

  function present(ctx: any) {
    if (!dir() || !role()) return;
    try {
      const line = last.split("\n").filter((l) => l.trim()).pop() ?? "";
      mkdirSync(dir(), { recursive: true });   // the writer makes its folder: nothing else does before a role is seen
      writeWhole(presence(), { role: role(), pid: process.pid, sessionId: sid, file, status, idleSince, last: line,
                               context: ctx?.getContextUsage?.()?.tokens ?? null, started, updated: Date.now() });
    } catch {}
  }

  function take() {   // a script's request, answered once (never held)
    const ctx = ctxNow;
    if (!dir() || !role() || !ctx) return;
    const req = join(dir(), `${role()}.request`);
    if (!existsSync(req)) return;
    let r: any;
    try { r = JSON.parse(readFileSync(req, "utf-8")); } catch { return; }   // being written: the next tick reads it
    // its id names the answer's file: anything but a plain word is dropped, never answered (the writer reads "?")
    if (typeof r?.id !== "string" || !/^[\w.-]{1,64}$/.test(r.id)) { try { unlinkSync(req); } catch {} return; }
    const answer = (a: string) => {
      try { writeWhole(join(dir(), `${role()}.answer.${r.id}`), { id: r.id, answer: a }); unlinkSync(req); } catch {}
    };
    if (r.session !== sid) return answer("stale");
    if (!ctx.isIdle()) return answer("busy");
    if ((ctx.ui?.getEditorText?.() ?? "") !== "") return answer("words");
    answer("sent");
    if (r.kind === "close") ctx.shutdown();
    else if (r.kind === "command" && typeof r.text === "string") pi.sendUserMessage(r.text, { expandPromptTemplates: true });
  }

  pi.on("session_start", (event: any, ctx: any) => {
    ctxNow = ctx;
    sid = ctx.sessionManager.getSessionId() ?? "";
    file = ctx.sessionManager.getSessionFile() ?? "";
    status = "idle"; idleSince = Date.now(); started = Date.now(); last = "";
    present(ctx);
    run("SessionStart", { source: event.reason === "new" ? "clear" : event.reason, runner: `pi ${VERSION}` });
    if (dir() && role()) timer = setInterval(take, TICK);
  });
  // THE BRIEF HANDED BACK AT A COMPACTION (notes/PLAN-BRIEF-HOOK.md): pi compacts between two turns of a run, then
  // polls for steered messages before the next model call (its docs/compaction.md) - so what SessionStart says at
  // source `compact` is steered in then, the time line's own form (mishmeret-architect's condition 5); `triggerTurn`
  // left unset (condition 4): an idle session keeps it for its next turn, and no turn starts
  pi.on("session_compact", () => {
    const said = run("SessionStart", { source: "compact", runner: `pi ${VERSION}` });
    if (said.length) pi.sendMessage({ customType: "mishmeret-hook", content: said.join("\n"), display: false },
                                    { deliverAs: "steer" });
  });
  // A PROMPT'S HOOK TEXT REACHES THE MODEL (notes/PLAN-TIME-AND-CORNERS.md, item 2; mishmeret-verifier's V60 MEDIUM
  // 1): what UserPromptSubmit says (the time line, the budget notice) was dropped here. Kept at `input`, it is handed
  // in at `before_agent_start` - the run that prompt starts - as the extension's own message, which convertToLlm gives
  // the model as a user message (pi 1.8.0, core/messages.js), not shown in the pane.
  let promptSaid: string[] = [];
  pi.on("input", (event: any) => {
    promptSaid = run("UserPromptSubmit", { prompt: event.text ?? "" });
  });
  pi.on("before_agent_start", (event: any) => {
    const said = promptSaid;
    promptSaid = [];
    if (event?.messageType !== "user" || !said.length) return;
    return { message: { customType: "mishmeret-hook", content: said.join("\n"), display: false } };
  });
  pi.on("agent_start", (_event: any, ctx: any) => { status = "busy"; present(ctx); });
  pi.on("agent_end", (event: any) => { last = lastText(event.messages) || last; });
  pi.on("agent_settled", (event: any, ctx: any) => {
    status = "idle"; idleSince = Date.now();
    present(ctx);
    if (!event.aborted) run("Stop", { last_assistant_message: last, stop_hook_active: false });
  });
  pi.on("tool_result", (event: any, ctx: any) => {
    const e = (events(event.toolName, event.input || {}, ctx.cwd) ?? [])[0] as any;
    const tool = e?.tool_name ?? NAMES[event.toolName] ?? event.toolName;
    const said = run("PostToolUse", { tool_name: tool, tool_input: e?.tool_input ?? event.input ?? {} }, tool);
    if (said.length) return { content: [...(event.content ?? []), { type: "text", text: said.join("\n") }] };
  });
  pi.on("session_shutdown", (event: any) => {
    if (timer) clearInterval(timer);
    timer = null; ctxNow = null;
    try { if (dir() && role()) unlinkSync(presence()); } catch {}
    run("SessionEnd", { reason: event.reason, last_assistant_message: last });
  });
}
