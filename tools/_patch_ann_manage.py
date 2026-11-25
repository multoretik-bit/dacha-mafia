# 25.11: анонсы легко убрать (у всех в Telegram и в группе), один список всех анонсов,
# свой ивент владельца — сразу в календаре и анонсом всем (кнопка «создать и разослать»).
import io
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent

def patch(rel, pairs):
    p = ROOT / rel
    s = io.open(p, encoding="utf-8").read()
    for a, b in pairs:
        assert s.count(a) == 1, (rel, s.count(a), a[:100])
        s = s.replace(a, b)
    io.open(p, "w", encoding="utf-8", newline="").write(s)
    print("ok", rel)

GAMES_TS = '["mafia", "volley", "foot", "bunker", "fm"].includes(body.game) ? body.game : "mafia";\n  if (!(await annAllowed(user, game))) return json({ list: [] });'

patch("supabase/functions/tg/index.ts", [
    # buttons under an event announcement (edit keeps them)
    ('''async function annMarkup(game: string, eventId: string | null) {
  if (!eventId) return undefined;''', '''async function annMarkup(game: string, eventId: string | null) {
  if (!eventId) return undefined;
  if (game === "community") {
    const { data: ev } = await admin.from("cevents").select("*").eq("id", eventId).maybeSingle();
    if (!ev) return { inline_keyboard: [] };
    return { inline_keyboard: [[{ text: "✋ Я буду", callback_data: `cj:${ev.id}:${nextDay(ev)}` }], [{ text: "Открыть в приложении", web_app: { url: APP + "?v=cevent&e=" + ev.id } }]] };
  }'''),
    # the list: one game, or every game the person may announce ("all")
    (GAMES_TS, '''["mafia", "volley", "foot", "bunker", "fm", "community", "all"].includes(body.game) ? body.game : "mafia";
  const allowedGames = [];
  for (const g of ["mafia", "volley", "foot", "bunker", "fm", "community"]) if ((game === "all" || g === game) && await annAllowed(user, g)) allowedGames.push(g);
  if (!allowedGames.length) return json({ list: [] });'''),
    ('''announce_msgs(count)").eq("game", game).gte("created_at", since).order("created_at", { ascending: false }).limit(10);
  const ids = (data || []).map((a: any) => a.event_id).filter(Boolean);
  const { data: evs } = ids.length ? await admin.from(game === "mafia" ? "events" : "sport_events").select("id,day").in("id", ids) : { data: [] };
  const dayOf = new Map((evs || []).map((e: any) => [e.id, e.day]));
  return json({ list: (data || []).map((a: any) => ({ id: a.id, text: a.text,''',
     '''announce_msgs(count),game").in("game", allowedGames).gte("created_at", since).order("created_at", { ascending: false }).limit(game === "all" ? 40 : 10);
  const dayOf = new Map<string, string>();
  for (const [g, table] of [["mafia", "events"], ["sport", "sport_events"], ["community", "cevents"]]) {
    const ids = (data || []).filter((a: any) => a.event_id && (g === "sport" ? !["mafia", "community", "fm"].includes(a.game) : a.game === g)).map((a: any) => a.event_id);
    if (!ids.length) continue;
    const { data: evs } = await admin.from(table).select("*").in("id", ids);
    (evs || []).forEach((e: any) => dayOf.set(e.id, g === "community" ? nextDay(e) : e.day));
  }
  return json({ list: (data || []).map((a: any) => ({ id: a.id, game: a.game, event_id: a.event_id, text: a.text,'''),
    # remove an announcement from everybody (and, if asked, the game date with it)
    ('''// a new text for a sent announcement: every message it went to is edited''', '''// убрать анонс у всех: сообщение удаляется (Telegram даёт удалить за 48 часов), старше — текст «Анонс снят» без кнопок
async function announceDelete(req: Request, body: any) {
  const jwt = (req.headers.get("Authorization") || "").replace(/^Bearer\\s+/i, "");
  const { data: { user } } = await admin.auth.getUser(jwt);
  if (!user) return json({ error: "Нужно войти" }, 401);
  const { data: an } = await admin.from("announces").select("*").eq("id", String(body.id || "")).maybeSingle();
  if (!an) return json({ error: "Анонс не найден" }, 404);
  if (!(await annAllowed(user, an.game))) return json({ error: "Анонсы по этой игре убирает её ведущий" }, 403);
  const { data: msgs } = await admin.from("announce_msgs").select("chat_id,message_id,caption").eq("announce_id", an.id);
  let removed = 0, struck = 0;
  for (const m of msgs || []) {
    let r: any = await tgApi("deleteMessage", { chat_id: m.chat_id, message_id: m.message_id });
    if (!r.ok && r.error_code === 429) { await new Promise((res) => setTimeout(res, (r.parameters?.retry_after || 2) * 1000)); r = await tgApi("deleteMessage", { chat_id: m.chat_id, message_id: m.message_id }); }
    if (r.ok) removed++;
    else {
      const t = "❌ Анонс снят";
      const e: any = m.caption ? await tgApi("editMessageCaption", { chat_id: m.chat_id, message_id: m.message_id, caption: t, reply_markup: { inline_keyboard: [] } })
        : await tgApi("editMessageText", { chat_id: m.chat_id, message_id: m.message_id, text: t, reply_markup: { inline_keyboard: [] } });
      if (e.ok) struck++;
    }
    await new Promise((res) => setTimeout(res, 40));
  }
  let dateGone = false;
  if (body.drop_date && an.event_id) {
    if (an.game === "mafia") { const { error } = await admin.from("events").update({ status: "removed" }).eq("id", an.event_id); dateGone = !error; }
    else if (an.game === "community") { const { error } = await admin.from("cevents").update({ status: "removed" }).eq("id", an.event_id); dateGone = !error; }
    else if (an.game !== "fm") { const { error } = await admin.from("sport_events").update({ status: "removed" }).eq("id", an.event_id); dateGone = !error; }
  }
  await admin.from("announces").delete().eq("id", an.id);
  return json({ ok: true, removed, struck, total: (msgs || []).length, dateGone });
}
// a new text for a sent announcement: every message it went to is edited'''),
    ('''  if (body.action === "announce_edit") return announceEdit(req, body);''', '''  if (body.action === "announce_edit") return announceEdit(req, body);
  if (body.action === "announce_delete") return announceDelete(req, body);'''),
    # an approved event: its messages are remembered as an announcement (edit / remove later); the owner's own — optionally without sending
    ('''async function decideCevent(id: string, ok: boolean) {''', '''async function decideCevent(id: string, ok: boolean, silent = false) {'''),
    ('''  const { data: org } = await admin.from("profiles").select("tg_id").eq("id", ev.created_by).maybeSingle();
  if (org?.tg_id) await tgApi("sendMessage", { chat_id: org.tg_id, text: ok ?''', '''  const { data: org } = await admin.from("profiles").select("tg_id").eq("id", ev.created_by).maybeSingle();
  const own = await ownerTg();
  if (org?.tg_id && org.tg_id !== own) await tgApi("sendMessage", { chat_id: org.tg_id, text: ok ?'''),
    ('''  let sent = 0;
  if (ok) {
    const text = "✨ Новый ивент на даче\\n\\n" + await ceventText(ev);''', '''  let sent = 0;
  const sentMsgs: { chat_id: number; message_id: number; caption: boolean }[] = [];
  if (ok && !silent) {
    const text = "✨ Новый ивент на даче\\n\\n" + await ceventText(ev);'''),
    ('''      if (res.ok) sent++;
      await new Promise((r2) => setTimeout(r2, 45));
    }
    await admin.from("cevents").update({ announced_at: new Date().toISOString() }).eq("id", id);''', '''      if (res.ok) { sent++; if (res.result?.message_id) sentMsgs.push({ chat_id: r.tg_id, message_id: res.result.message_id, caption: false }); }
      await new Promise((r2) => setTimeout(r2, 45));
    }
    await admin.from("cevents").update({ announced_at: new Date().toISOString() }).eq("id", id);
    if (sentMsgs.length) {
      const { data: an } = await admin.from("announces").insert({ game: "community", event_id: id, text, has_media: false, created_by: ev.created_by }).select("id").single();
      for (let i = 0; an && i < sentMsgs.length; i += 500) await admin.from("announce_msgs").insert(sentMsgs.slice(i, i + 500).map((m) => ({ ...m, announce_id: an.id })));
    }'''),
    ('''  return json(await decideCevent(String(body.id || ""), !!body.ok));''', '''  return json(await decideCevent(String(body.id || ""), !!body.ok, !!body.silent));'''),
])
