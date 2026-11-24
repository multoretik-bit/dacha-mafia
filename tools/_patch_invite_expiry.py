# 24.11: приглашение в игру живёт 10 минут (supabase/invite_expiry.sql).
# Бот: приглашение обычным сообщением (виджеты выключены), запоминает его, по расписанию удаляет сгоревшие.
# Приложение: сгоревшие приглашения не показываются, принять нельзя, в лобби «не ответил» — можно позвать другого.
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

patch("supabase/functions/tg/index.ts", [
    ('''    const { data: g } = await admin.from("world_games").select("id, a, b, kind, players").eq("id", body.game).maybeSingle();''',
     '''    const { data: g } = await admin.from("world_games").select("id, a, b, kind, players, opts").eq("id", body.game).maybeSingle();'''),
    ('''    gameUrl = APP + "?v=game&g=" + g.id;
  }''', '''    gameUrl = APP + "?v=game&g=" + g.id;
    short10 = !(g.kind === "poker" && g.opts?.plan);   // «собрать заранее» живёт до своего времени
  }'''),
    ('''  let gameUrl = "";
  if (typeof body.game === "string") {''', '''  let gameUrl = "", short10 = false;
  if (typeof body.game === "string") {'''),
    ('''  let r: any = await sendWidget(to.tg_id, W_INVITE,''', '''  let r: any = !WIDGETS_ON ? null : await sendWidget(to.tg_id, W_INVITE,'''),
    ('''  if (widgetRefused(r)) r = await tgApi("sendMessage", { chat_id: to.tg_id, text: `🌍 DACHA WORLD\\n${me?.nick || "Дачник"}${me?.tg_username ? " (@" + me.tg_username + ")" : ""} зовёт тебя ${what}${gameUrl ? " ♟" : "!"}${gameUrl ? "" : where}`,''',
     '''  if (!WIDGETS_ON || widgetRefused(r)) r = await tgApi("sendMessage", { chat_id: to.tg_id, text: `🌍 DACHA WORLD\\n${me?.nick || "Дачник"}${me?.tg_username ? " (@" + me.tg_username + ")" : ""} зовёт тебя ${what}${gameUrl ? " ♟" : "!"}${gameUrl ? "" : where}${short10 ? "\\n\\nПриглашение действует 10 минут" : ""}`,'''),
    ('''      ...(me?.tg_username ? [[{ text: "Написать в Telegram", url: "https://t.me/" + me.tg_username }]] : [])] } });
  return json({ ok: !!r?.ok, error: r?.ok ? undefined : "Telegram не доставил" });''',
     '''      ...(me?.tg_username ? [[{ text: "Написать в Telegram", url: "https://t.me/" + me.tg_username }]] : [])] } });
  // запоминаем сообщение: сгорит приглашение — бот его уберёт (invite_cleanup)
  if (gameUrl && r?.ok && r.result?.message_id) await admin.from("game_invite_msgs").insert({ game_id: body.game, user_id: body.to, chat_id: to.tg_id, message_id: r.result.message_id }).then(() => {}, () => {});
  return json({ ok: !!r?.ok, error: r?.ok ? undefined : "Telegram не доставил" });
}

// ---------- раз в минуту (pg_cron → pg_net): сгоревшие приглашения в игры — убрать сообщения бота ----------
async function inviteCleanup(body: any) {
  const { data: k } = await admin.from("app_secrets").select("value").eq("name", "cron_key").maybeSingle();
  if (!k?.value || body.key !== k.value) return json({ error: "no" }, 403);
  await admin.rpc("invites_sweep");
  const { data: due } = await admin.rpc("invite_msgs_due");
  let gone = 0;
  for (const m of (due || []) as any[]) {
    if (m.drop_it) {
      const d: any = await tgApi("deleteMessage", { chat_id: m.chat_id, message_id: m.message_id });
      if (d?.ok) gone++;
      else await tgApi("editMessageReplyMarkup", { chat_id: m.chat_id, message_id: m.message_id, reply_markup: { inline_keyboard: [] } });
    }
    await admin.from("game_invite_msgs").delete().eq("game_id", m.game_id).eq("user_id", m.user_id).eq("message_id", m.message_id);
  }
  return json({ ok: true, due: (due || []).length, gone });'''),
    ('''  if (body.action === "world_invite") return worldInvite(req, body);''', '''  if (body.action === "world_invite") return worldInvite(req, body);
  if (body.action === "invite_cleanup") return inviteCleanup(body);'''),
])

patch("index.html", [
    # an invitation is live 10 minutes (a table gathered in advance — until its time)
    ('''  const gInv = (g) => !!me && (g.status === "invite" || (g.status === "active" && g.kind === "poker")) && (g.lobby && Object.keys(g.lobby).length ? g.lobby[me.id] === "invited" : g.status === "invite" && g.b === me.id);''',
     '''  const INV_MS = 10 * 60 * 1000;
  const invFresh = (g, u) => (g.kind === "poker" && g.opts?.plan) || Date.now() - new Date((g.lobby_at && g.lobby_at[u]) || g.created_at).getTime() < INV_MS;
  const gInv = (g) => !!me && (g.status === "invite" || (g.status === "active" && g.kind === "poker")) && (g.lobby && Object.keys(g.lobby).length ? g.lobby[me.id] === "invited" : g.status === "invite" && g.b === me.id) && invFresh(g, me.id);'''),
    # the lobby: «не ответил», the host can call somebody else instead
    ('''    const box = $("gameBox"), r = G.row, lb = r.lobby || {}, host = r.a === me.id, mine = lb[me.id], ps = gPlayers(r);''',
     '''    const box = $("gameBox"), r = G.row, lb = { ...(r.lobby || {}) }, host = r.a === me.id, ps = gPlayers(r);
    ps.forEach((u) => { if (lb[u] === "invited" && !invFresh(r, u)) lb[u] = "expired"; });   // сервер отметит в течение минуты — показываем сразу
    const mine = lb[me.id];'''),
    ('''    const tag = { in: ["за столом", "✓"], invited: ["ждём ответа…", "⏳"], declined: ["не сможет", "✕"] };''',
     '''    const tag = { in: ["за столом", "✓"], invited: ["ждём ответа…", "⏳"], declined: ["не сможет", "✕"], expired: ["не ответил за 10 минут", "✕"] };'''),
    (''': mine === "invited" ? `${esc(personOf(r.a).nick)} зовёт тебя за стол.` : "Ты за столом. Начнём, когда все ответят или хозяин нажмёт «начать»."}</p>''',
     ''': mine === "invited" ? `${esc(personOf(r.a).nick)} зовёт тебя за стол. Ответь в течение 10 минут.` : mine === "expired" ? "Приглашение сгорело: прошло больше 10 минут. Попроси позвать ещё раз." : "Ты за столом. Начнём, когда все ответят или хозяин нажмёт «начать»."}</p>'''),
    ('''const gNoShow = (r) => { const lb = r.lobby || {}; return Object.keys(lb).length ? gPlayers(r).filter((u) => u !== r.a && u !== me.id && (lb[u] === "invited" || lb[u] === "declined")) : []; };''',
     '''const gNoShow = (r) => { const lb = r.lobby || {}; return Object.keys(lb).length ? gPlayers(r).filter((u) => u !== r.a && u !== me.id && (lb[u] === "invited" || lb[u] === "declined" || lb[u] === "expired")) : []; };'''),
    # accept: a burnt invitation says so
    ('''      const { error } = await sb.rpc("game_answer", { g: G.row.id, ok: b.hasAttribute("data-gaccept") });
      if (error) return toast("Не получилось: " + humanErr(error)); haptic("card");''',
     '''      const { error } = await sb.rpc("game_answer", { g: G.row.id, ok: b.hasAttribute("data-gaccept") });
      if (error) { if (/expired/.test(error.message)) { toast("Приглашение сгорело: прошло больше 10 минут. Попроси позвать ещё раз"); return refreshGame(); } return toast("Не получилось: " + humanErr(error)); } haptic("card");'''),
    # a challenge nobody answered
    ('''    else if (row?.status === "declined") line = "Партия отменена";''', '''    else if (row?.status === "declined") line = row.result === "expired" ? "Приглашение сгорело — никто не ответил за 10 минут" : "Партия отменена";'''),
    ('''    else if (phase === "off") line = "Партия отменена";
    else if (done) line = L ? (won''', '''    else if (phase === "off") line = r.result === "expired" ? "Приглашение сгорело — никто не ответил за 10 минут" : "Партия отменена";
    else if (done) line = L ? (won'''),
    ('''    if (phase === "invite") line = r.b === me.id ? `<b>${esc(personOf(r.a).nick)}</b> вызывает тебя на морской бой` : `Ждём, пока ${esc(oppP.nick)} примет вызов`;''',
     '''    if (phase === "invite") line = r.b === me.id ? (invFresh(r, me.id) ? `<b>${esc(personOf(r.a).nick)}</b> вызывает тебя на морской бой` : "Приглашение сгорело — прошло больше 10 минут") : `Ждём, пока ${esc(oppP.nick)} примет вызов`;'''),
])
