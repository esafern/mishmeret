// prototype: presence file, agent_settled idle, the request seam (a command or a close), taken only while idle and the editor empty
import { appendFileSync, writeFileSync, readFileSync, existsSync, unlinkSync, renameSync } from "node:fs";
import { join } from "node:path";
const DIR = process.env.PROBE_DIR!;
const log = (o: any) => appendFileSync(join(DIR, "events.log"), JSON.stringify({ t: Date.now(), ...o }) + "\n");
export default function (pi: any) {
  let timer: any = null, last = "", state = "idle", sid = "";
  const pres = join(DIR, "state", "presence.json"), req = join(DIR, "state", "request.json");
  const write = (ctx: any, extra: any = {}) => {
    const tmp = pres + ".tmp";
    writeFileSync(tmp, JSON.stringify({ pid: process.pid, sessionId: sid, file: ctx.sessionManager.getSessionFile(),
      status: state, last: last.trim().split("\n").pop() || "", context: ctx.getContextUsage()?.tokens ?? null,
      updated: Date.now(), ...extra }));
    renameSync(tmp, pres);
  };
  pi.registerCommand("mishmeret-new", { description: "a new session (Mishmeret's clear)", handler: async (_a: any, ctx: any) => {
    log({ ev: "mishmeret-new-handler" }); await ctx.waitForIdle(); const r = await ctx.newSession(); log({ ev: "newSession-returned", r: JSON.stringify(r) }); } });
  pi.on("session_start", (e: any, ctx: any) => {
    sid = ctx.sessionManager.getSessionId();
    log({ ev: "session_start", reason: e.reason, sid, file: ctx.sessionManager.getSessionFile() });
    write(ctx);
    timer = setInterval(() => {
      try {
        if (!existsSync(req)) return;
        const r = JSON.parse(readFileSync(req, "utf-8"));
        const idle = ctx.isIdle(), text = ctx.ui.getEditorText();
        log({ ev: "request-seen", r, idle, editor: text });
        if (r.session !== sid) { log({ ev: "request-stale" }); unlinkSync(req); return; }
        if (!idle || text !== "") return;
        unlinkSync(req);
        if (r.kind === "close") { log({ ev: "shutdown-called" }); ctx.shutdown(); }
        else { log({ ev: "send", text: r.text }); pi.sendUserMessage(r.text, { expandPromptTemplates: true }); }
      } catch (err: any) { log({ ev: "timer-error", err: String(err?.message ?? err) }); }
    }, 500);
  });
  pi.on("agent_start", (_e: any, ctx: any) => { state = "busy"; log({ ev: "agent_start" }); write(ctx); });
  pi.on("turn_end", () => log({ ev: "turn_end" }));
  pi.on("agent_end", (e: any) => {
    const a = [...(e.messages || [])].reverse().find((m: any) => m.role === "assistant");
    last = (a?.content || []).filter((c: any) => c.type === "text").map((c: any) => c.text).join("");
    log({ ev: "agent_end", last });
  });
  pi.on("agent_settled", (e: any, ctx: any) => { state = "idle"; log({ ev: "agent_settled", aborted: e.aborted, idle: ctx.isIdle() }); write(ctx, { idleSince: Date.now() }); });
  pi.on("session_shutdown", (e: any) => { clearInterval(timer); log({ ev: "session_shutdown", reason: e.reason }); try { unlinkSync(pres); } catch {} });
}
