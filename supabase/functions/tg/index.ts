// DACHA MAFIA · Telegram edge function
// POST {action:"auth", initData}   -> verifies Telegram mini app data, returns a Supabase session
// POST {action:"notify", game_id}  -> host only: bot tells every player their card has arrived
// POST {action:"poll", question, options, test} / {action:"poll_close", poll_id} -> @tivishka only
// POST ?hook=1 (Telegram webhook)  -> answers /start with a "Дача" button, takes poll answers (callback_query pv:<poll>:<i>)
import { createClient } from "npm:@supabase/supabase-js@2.117.0";
import { W_EVENT, W_INVITE, W_MAFIA } from "./widgets.ts";

const BOT = Deno.env.get("TELEGRAM_BOT_TOKEN")!;
const PEPPER = Deno.env.get("TG_AUTH_PEPPER")!;
const HOOK_SECRET = Deno.env.get("TG_HOOK_SECRET")!;
const SB_URL = Deno.env.get("SUPABASE_URL")!;
const SERVICE = Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!;
const APP = "https://dacha-mafia.vercel.app/";
const MAX_AGE = 60 * 60 * 24; // initData older than a day is rejected

const cors = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Headers": "authorization, x-client-info, apikey, content-type",
  "Access-Control-Allow-Methods": "POST, OPTIONS",
};
const json = (body: unknown, status = 200) =>
  new Response(JSON.stringify(body), { status, headers: { ...cors, "Content-Type": "application/json" } });

const enc = new TextEncoder();
const hmac = async (key: Uint8Array | string, msg: string) => {
  const k = await crypto.subtle.importKey("raw", typeof key === "string" ? enc.encode(key) : key, { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  return new Uint8Array(await crypto.subtle.sign("HMAC", k, enc.encode(msg)));
};
const hex = (b: Uint8Array) => [...b].map((x) => x.toString(16).padStart(2, "0")).join("");

// service-role client for data; never signs in, so it keeps the service role
const admin = createClient(SB_URL, SERVICE, { auth: { persistSession: false, autoRefreshToken: false } });
const tgApi = (method: string, body: unknown) =>
  fetch(`https://api.telegram.org/bot${BOT}/${method}`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) }).then((r) => r.json());

// ---------- widgets (Bot API 10.4): an interactive card right inside a private message ----------
// The HTML is a fixed template (widgets/*.html), everything that changes lives in chat_data (JSON, up to 1024 bytes).
// A tap comes back as a widget_query update; the answer is the new state. Widgets work in private chats only,
// so the group keeps getting plain posts. If Telegram refuses a widget, the old message is sent instead.
const utf8len = (t: string) => enc.encode(t).length;
const cut = (t: unknown, n: number) => { const a = Array.from(String(t ?? "")); return a.length > n ? a.slice(0, n - 1).join("").trimEnd() + "…" : a.join(""); };
const wState = (st: Record<string, unknown>) => { let j = JSON.stringify(st); if (utf8len(j) > 1000) j = JSON.stringify({ ...st, w: [], m: cut(st.m || "", 60) }); return j; };
const sendWidget = (chat: number, html: string, state: Record<string, unknown>, caption: string, markup?: unknown) =>
  tgApi("sendWidget", { chat_id: chat, html, chat_data: wState(state), allow_queries: true, caption: cut(caption, 1024) || undefined, reply_markup: markup });
// the widget did not go through for a reason that is not "this person blocked the bot" -> fall back to a plain message
// 18.11: виджеты в анонсах выключены (у людей перестали работать) — пост с кнопкой «✋ Я буду»
const WIDGETS_ON = false;
const widgetRefused = (r: any) => !r?.ok && r?.error_code !== 403 && r?.error_code !== 429;
const W_KIND: Record<string, string> = { mafia: "m", volley: "v", foot: "f", bunker: "b", pool: "l" };
const W_GAME: Record<string, string> = { m: "mafia", v: "volley", f: "foot", b: "bunker", l: "pool" };
const W_TITLE: Record<string, string> = { mafia: "Мафия", volley: "Волейбол", foot: "Футбол", bunker: "Бункерные", pool: "Бильярд" };
const hhmm = (t: unknown) => String(t || "").slice(0, 5);
const baht = (n: unknown) => (+(n as number) > 0 ? `${n} ฿` : "бесплатно");

// what the card of a date shows to everybody: title, day, time, place, price — or why it is closed
async function eventBase(g: string, e: string, day0 = "") {
  const today = new Intl.DateTimeFormat("en-CA", { timeZone: "Asia/Bangkok" }).format(new Date());
  if (g === "community") {
    const { data: ev } = await admin.from("cevents").select("*").eq("id", e).maybeSingle();
    if (!ev) return null;
    const day = day0 && day0 >= today ? day0 : nextDay(ev);
    let place = ev.place || "";
    if (ev.place_id) { const { data: pl } = await admin.from("places").select("name").eq("id", ev.place_id).maybeSingle(); place = pl?.name || place; }
    return { g, id: e, day, st: { q: `c:${e}:${day}`, k: "c", t: cut(ev.title, 48), d: ruDay(day), h: hhmm(ev.start_time), p: cut(place, 44), c: baht(ev.price), np: 1,
      ...(ev.status !== "approved" || (ev.skip || []).includes(day) ? { x: "Этот ивент не состоится" } : day < today ? { x: "Этот ивент уже прошёл" } : {}) } };
  }
  const { data: ev } = g === "mafia"
    ? await admin.from("events").select("id,day,gather_time,start_time,price,status,place_id").eq("id", e).maybeSingle()
    : await admin.from("sport_events").select("id,day,start_time,price,status,place,place_id,sport").eq("id", e).maybeSingle();
  if (!ev || (g !== "mafia" && ev.sport !== g)) return null;
  let place = ev.place || "";
  if (ev.place_id) { const { data: pl } = await admin.from("places").select("name").eq("id", ev.place_id).maybeSingle(); place = pl?.name || place; }
  const gather = g === "mafia" && ev.gather_time && hhmm(ev.gather_time) !== hhmm(ev.start_time) ? `сбор ${hhmm(ev.gather_time)}` : "";
  const off = g === "mafia" ? ev.status !== "open" : ev.status === "removed" || ev.status === "cancelled";
  return { g, id: e, day: ev.day as string, st: { q: `e:${W_KIND[g]}:${e}`, k: W_KIND[g], t: W_TITLE[g], d: ruDay(ev.day), h: hhmm(ev.start_time), p: cut([place, gather].filter(Boolean).join(" · "), 44), c: baht(ev.price),
    ...(off ? { x: "Эта игра отменена" } : ev.day < today ? { x: "Эта игра уже прошла" } : {}) } };
}
// who goes: in the order they signed up
async function eventGoing(b: { g: string; id: string; day: string }) {
  const q = b.g === "community"
    ? admin.from("csignups").select("user_id,created_at,profiles(nick)").eq("event_id", b.id).eq("day", b.day)
    : admin.from(b.g === "mafia" ? "signups" : "sport_signups").select("user_id,plus,created_at,profiles(nick)").eq("event_id", b.id).eq("role", "player");
  const { data } = await q.order("created_at");
  return (data || []) as any[];
}
// the state of the card for one person
function eventState(b: { st: Record<string, unknown> }, going: any[], uid: string | null, msg = "") {
  const mine = uid ? going.find((r) => r.user_id === uid) : null;
  const first = [...(mine ? [mine] : []), ...going.filter((r) => r !== mine)].slice(0, 4).map((r) => cut(r.profiles?.nick || "Дачник", 14));
  return { ...b.st, n: going.reduce((a, r) => a + 1 + (+r.plus || 0), 0), w: first, me: mine ? 1 : 0, pl: +mine?.plus || 0, ...(msg ? { m: msg } : {}) };
}

// a tap inside a widget
async function widgetQuery(q: any) {
  const answer = (data?: unknown) => tgApi("answerWidgetQuery", { widget_query_id: q.id, ...(data === undefined ? {} : { data: typeof data === "string" ? data : wState(data as Record<string, unknown>) }) });
  const save = (st: Record<string, unknown>) => (q.chat?.id && q.message_id ? tgApi("editMessageWidgetData", { chat_id: q.chat.id, message_id: q.message_id, chat_data: wState(st) }) : null);
  const d = String(q.data || "").split(":"), kind = d[0];
  const { data: prof } = await admin.from("profiles").select("id,nick").eq("tg_id", q.from?.id).maybeSingle();

  if (kind === "e" || kind === "c") {   // a date: e:<m|v|f|b>:<event>:<op>  or  c:<cevent>:<day>:<op>;  op = j (I go), u (I can't), 0..3 (friends with me), r (refresh)
    const g = kind === "c" ? "community" : W_GAME[d[1]], id = kind === "c" ? d[1] : d[2], op = d[3] || "r";
    const base = g && /^[0-9a-f-]{36}$/i.test(id || "") ? await eventBase(g, id, kind === "c" ? d[2] : "") : null;
    if (!base) return answer();
    let msg = "";
    if (!prof) msg = "Сначала открой приложение кнопкой «Дача» — и жми ещё раз";
    else if (base.st.x) msg = "";
    else if (kind === "c") {
      if (op === "j") { const { error } = await admin.from("csignups").upsert({ event_id: id, day: base.day, user_id: prof.id }, { onConflict: "event_id,day,user_id", ignoreDuplicates: true }); if (error) msg = /blocked/.test(error.message) ? "Долг 1000 ฿ и больше — сначала пополни баланс в приложении" : "Не получилось записать, попробуй в приложении"; }
      else if (op === "u") await admin.from("csignups").delete().eq("event_id", id).eq("day", base.day).eq("user_id", prof.id);
    } else {
      const table = g === "mafia" ? "signups" : "sport_signups";
      if (op === "j") {
        const { data: ex } = await admin.from(table).select("user_id").eq("event_id", id).eq("user_id", prof.id).maybeSingle();
        if (!ex) { const { error } = await admin.from(table).insert({ event_id: id, user_id: prof.id, role: "player" }); if (error) msg = /blocked/.test(error.message) ? "Долг 1000 ฿ и больше — сначала пополни баланс в приложении" : "Не получилось записать, попробуй в приложении"; }
      } else if (op === "u") await admin.from(table).delete().eq("event_id", id).eq("user_id", prof.id).eq("role", "player");
      else if (/^[0-3]$/.test(op)) await admin.from(table).update({ plus: +op }).eq("event_id", id).eq("user_id", prof.id).eq("role", "player");
    }
    const st = eventState(base, await eventGoing(base), prof?.id || null, msg);
    await answer(st);
    if (op !== "r" || base.st.x) await save(st);
    return;
  }

  if (kind === "k") {   // the mafia card: k:<game> -> the role goes only into the answer, never into the message itself
    if (d[1] === "demo") return answer({ r: "Комиссар", t: "city", i: "kom", c: "COM", d: "Это пример. В настоящей игре здесь будет твоя роль — её видишь только ты." });
    if (!prof) return answer({ m: "Сначала открой приложение кнопкой «Дача»" });
    const { data: seat } = await admin.from("seats").select("id,seat,role_id,role_name,role_code,team,role_desc,seen_at,games!inner(status,mafia_sees_family)").eq("game_id", d[1] || "").eq("user_id", prof.id).maybeSingle();
    if (!seat) return answer({ m: "Этой карты уже нет" });
    if ((seat as any).games?.status !== "live") return answer({ m: "Игра уже закончилась" });
    let fam = "";
    if (seat.team === "mafia" && (seat as any).games?.mafia_sees_family) {
      const { data: f } = await admin.from("seats").select("seat").eq("game_id", d[1]).eq("team", "mafia").neq("id", seat.id).order("seat");
      if (f?.length) fam = ` Твоя семья: ${f.length > 1 ? "места" : "место"} ${f.map((x: any) => x.seat).join(", ")}.`;
    }
    if (!seat.seen_at) await admin.from("seats").update({ seen_at: new Date().toISOString() }).eq("id", seat.id);
    return answer({ r: cut(seat.role_name, 30), t: seat.team, i: seat.role_id, c: cut(seat.role_code || "", 4), d: cut(seat.role_desc || "", 170) + fam });
  }

  if (kind === "i") {   // an invitation: i:<invite>:<ok|no>
    if (d[1] === "demo") return answer({ q: "i:demo", f: "Дача", w: "попробовать новые карточки", st: d[2] === "ok" ? "accepted" : "declined" });
    const { data: inv } = await admin.from("world_invites").select("*").eq("id", d[1] || "").maybeSingle();
    if (!prof || !inv || inv.to_id !== prof.id) return answer();
    const status = d[2] === "ok" ? "accepted" : "declined";
    const { data: upd } = await admin.from("world_invites").update({ status, answered_at: new Date().toISOString() }).eq("id", inv.id).select("*").maybeSingle();
    const { data: from } = await admin.from("profiles").select("nick,tg_username").eq("id", inv.from_id).maybeSingle();
    const st = { q: `i:${inv.id}`, f: cut(from?.nick || "Дачник", 24), u: from?.tg_username || "", w: cut(inv.what, 60), st: status };
    await answer(st);
    await save(st);
    if (upd) await inviteNotifyFrom(upd);
    return;
  }
  return answer();
}

type TgUser = { id: number; first_name?: string; last_name?: string; username?: string; photo_url?: string };

async function verifyInitData(initData: string): Promise<TgUser | null> {
  const p = new URLSearchParams(initData);
  const hash = p.get("hash");
  if (!hash) return null;
  p.delete("hash");
  const check = [...p.entries()].sort(([a], [b]) => (a < b ? -1 : a > b ? 1 : 0)).map(([k, v]) => `${k}=${v}`).join("\n");
  const secret = await hmac("WebAppData", BOT);
  if (hex(await hmac(secret, check)) !== hash) return null;
  const age = Date.now() / 1000 - Number(p.get("auth_date") || 0);
  if (!(age < MAX_AGE)) return null;
  try { return JSON.parse(p.get("user") || "null"); } catch { return null; }
}

// copies the Telegram avatar into our public bucket so the app can cache it for a long time;
// the ?v= part changes only when the photo itself changes
async function mirrorPhoto(userId: string, photoUrl: string | undefined, current: string | null) {
  if (!photoUrl) {
    if (current) await admin.from("profiles").update({ tg_photo: null }).eq("id", userId);
    return;
  }
  const res = await fetch(photoUrl);
  if (!res.ok) return;
  const bytes = new Uint8Array(await res.arrayBuffer());
  const v = hex(new Uint8Array(await crypto.subtle.digest("SHA-1", bytes))).slice(0, 12);
  const url = `${SB_URL}/storage/v1/object/public/avatars/${userId}.jpg?v=${v}`;
  if (current === url) return;
  const up = await admin.storage.from("avatars").upload(`${userId}.jpg`, bytes, { contentType: res.headers.get("content-type") || "image/jpeg", cacheControl: "31536000", upsert: true });
  if (!up.error) await admin.from("profiles").update({ tg_photo: url }).eq("id", userId);
}
const later = (p: Promise<unknown>) => {
  const rt = (globalThis as any).EdgeRuntime;
  rt?.waitUntil ? rt.waitUntil(p.catch(() => {})) : p.catch(() => {});
};

async function auth(initData: string) {
  const u = await verifyInitData(initData || "");
  if (!u?.id) return json({ error: "Telegram не подтвердил вход. Открой приложение заново из бота." }, 401);
  const email = `tg${u.id}@tg.dacha-mafia.app`;
  const password = hex(await hmac(PEPPER, String(u.id)));
  const tgName = [u.first_name, u.last_name].filter(Boolean).join(" ");
  const tg = { tg_username: u.username || null, tg_name: tgName || null };
  const signer = createClient(SB_URL, SERVICE, { auth: { persistSession: false, autoRefreshToken: false } });
  let res = await signer.auth.signInWithPassword({ email, password });
  if (res.error) {
    const created = await admin.auth.admin.createUser({
      email, password, email_confirm: true,
      user_metadata: { nick: (u.first_name || u.username || "Дачник").slice(0, 24), tg_id: String(u.id), tg_username: tg.tg_username || "", tg_name: tg.tg_name || "" },
    });
    if (created.error) return json({ error: created.error.message }, 500);
    res = await signer.auth.signInWithPassword({ email, password });
    if (res.error) return json({ error: res.error.message }, 500);
  } else {
    await admin.from("profiles").update(tg).eq("id", res.data.user.id);
  }
  const userId = res.data.user.id;
  const { data: prof } = await admin.from("profiles").select("tg_photo").eq("id", userId).maybeSingle();
  later(mirrorPhoto(userId, u.photo_url, prof?.tg_photo ?? null));
  later(syncBirthday(userId, u.id));
  const s = res.data.session!;
  return json({ access_token: s.access_token, refresh_token: s.refresh_token });
}

async function notify(req: Request, gameId: string) {
  const jwt = (req.headers.get("Authorization") || "").replace(/^Bearer\s+/i, "");
  const { data: { user } } = await admin.auth.getUser(jwt);
  if (!user) return json({ error: "Нужно войти" }, 401);
  const { data: g } = await admin.from("games").select("id,host_id,status,notified_at").eq("id", gameId).maybeSingle();
  if (!g || g.host_id !== user.id || g.status !== "live") return json({ error: "Это не твоя игра" }, 403);
  if (g.notified_at) return json({ sent: 0 });
  await admin.from("games").update({ notified_at: new Date().toISOString() }).eq("id", g.id);
  const [{ data: host }, { data: seats }] = await Promise.all([
    admin.from("profiles").select("nick").eq("id", user.id).maybeSingle(),
    admin.from("seats").select("seat,user_id,profiles(tg_id)").eq("game_id", g.id).not("user_id", "is", null),
  ]);
  let sent = 0;
  await Promise.all((seats || []).map(async (s: any) => {
    const chat = s.profiles?.tg_id;
    if (!chat || s.user_id === user.id) return;
    const r = await tgApi("sendMessage", {
      chat_id: chat,
      text: `🃏 Тебе пришла карта. Место ${s.seat}, ведущий: ${host?.nick || "ведущий"}.\nОткрой, когда никто не смотрит.`,
      reply_markup: { inline_keyboard: [[{ text: "Открыть карту", web_app: { url: APP + "?v=card" } }]] },
    });
    if (r.ok) sent++;
  }));
  return json({ sent });
}

// announcement from @tivishka: plain text, optional photo OR video URL, optional "sign up" button; test = only to the sender
// who may announce (and edit announcements) for a game: @tivishka for any game, a host for the game he hosts
async function annAllowed(user: any, game: string) {
  const { data: me } = await admin.from("profiles").select("tg_username").eq("id", user.id).maybeSingle();
  const uname = (me?.tg_username || "").toLowerCase();
  if (uname === "tivishka") return true;
  if (game === "mafia" && uname) { const { data: h } = await admin.from("host_allowlist").select("tg_username").eq("tg_username", uname).maybeSingle(); if (h) return true; }
  if (game !== "mafia") { const { data: h } = await admin.from("sport_hosts").select("user_id").eq("user_id", user.id).eq("sport", game).maybeSingle(); if (h) return true; }
  return false;
}
// the buttons under an announcement: «✋ Я буду» with how many go (no date — the app)
async function annMarkup(game: string, eventId: string | null) {
  if (!eventId) return undefined;
  if (game === "community") {
    const { data: ev } = await admin.from("cevents").select("*").eq("id", eventId).maybeSingle();
    if (!ev) return { inline_keyboard: [] };
    return { inline_keyboard: [[{ text: "✋ Я буду", callback_data: `cj:${ev.id}:${nextDay(ev)}` }], [{ text: "Открыть в приложении", web_app: { url: APP + "?v=cevent&e=" + ev.id } }]] };
  }
  const table = game === "mafia" ? "signups" : "sport_signups";
  const { data: rows } = await admin.from(table).select("plus").eq("event_id", eventId).eq("role", "player");
  const n = (rows || []).reduce((a: number, r: any) => a + 1 + (r.plus || 0), 0);
  return { inline_keyboard: [[{ text: n ? `✋ Я буду · ${n}` : "✋ Я буду", callback_data: `j:${game}:${eventId}` }]] };
}
// the sent announcements of a game (last 30 days)
async function announceList(req: Request, body: any) {
  const jwt = (req.headers.get("Authorization") || "").replace(/^Bearer\s+/i, "");
  const { data: { user } } = await admin.auth.getUser(jwt);
  if (!user) return json({ error: "Нужно войти" }, 401);
  const game = ["mafia", "volley", "foot", "bunker", "pool", "fm", "community", "news", "all"].includes(body.game) ? body.game : "mafia";
  const allowedGames = [];
  for (const g of ["mafia", "volley", "foot", "bunker", "pool", "fm", "community", "news"]) if ((game === "all" || g === game) && await annAllowed(user, g)) allowedGames.push(g);
  if (!allowedGames.length) return json({ list: [] });
  const since = new Date(Date.now() - 30 * 86400_000).toISOString();
  const { data } = await admin.from("announces").select("id,text,event_id,has_media,created_at,edited_at,announce_msgs(count),game").in("game", allowedGames).gte("created_at", since).order("created_at", { ascending: false }).limit(game === "all" ? 40 : 10);
  const dayOf = new Map<string, string>();
  for (const [g, table] of [["mafia", "events"], ["sport", "sport_events"], ["community", "cevents"]]) {
    const ids = (data || []).filter((a: any) => a.event_id && (g === "sport" ? !["mafia", "community", "fm"].includes(a.game) : a.game === g)).map((a: any) => a.event_id);
    if (!ids.length) continue;
    const { data: evs } = await admin.from(table).select("*").in("id", ids);
    (evs || []).forEach((e: any) => dayOf.set(e.id, g === "community" ? nextDay(e) : e.day));
  }
  return json({ list: (data || []).map((a: any) => ({ id: a.id, game: a.game, event_id: a.event_id, text: a.text, media: a.has_media, created_at: a.created_at, edited_at: a.edited_at, day: dayOf.get(a.event_id) || null, n: a.announce_msgs?.[0]?.count || 0 })) });
}
// убрать анонс у всех: сообщение удаляется (Telegram даёт удалить за 48 часов), старше — текст «Анонс снят» без кнопок
async function announceDelete(req: Request, body: any) {
  const jwt = (req.headers.get("Authorization") || "").replace(/^Bearer\s+/i, "");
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
// a new text for a sent announcement: every message it went to is edited
async function announceEdit(req: Request, body: any) {
  const jwt = (req.headers.get("Authorization") || "").replace(/^Bearer\s+/i, "");
  const { data: { user } } = await admin.auth.getUser(jwt);
  if (!user) return json({ error: "Нужно войти" }, 401);
  const { data: an } = await admin.from("announces").select("*").eq("id", String(body.id || "")).maybeSingle();
  if (!an) return json({ error: "Анонс не найден" }, 404);
  if (!(await annAllowed(user, an.game))) return json({ error: "Анонсы по этой игре правит её ведущий" }, 403);
  const text = String(body.text || "").trim().slice(0, 4000);
  if (!text) return json({ error: "Текст не может быть пустым" }, 400);
  const { data: msgs } = await admin.from("announce_msgs").select("chat_id,message_id,caption").eq("announce_id", an.id);
  if ((msgs || []).some((m: any) => m.caption) && text.length > 1024) return json({ error: "У анонса с картинкой текст до 1024 знаков" }, 400);
  const markup = await annMarkup(an.game, an.event_id);
  let edited = 0;
  const failed: Record<string, number> = {};
  for (const m of msgs || []) {
    const call = () => m.caption
      ? tgApi("editMessageCaption", { chat_id: m.chat_id, message_id: m.message_id, caption: text, ...(markup ? { reply_markup: markup } : {}) })
      : tgApi("editMessageText", { chat_id: m.chat_id, message_id: m.message_id, text, link_preview_options: { is_disabled: false }, ...(markup ? { reply_markup: markup } : {}) });
    let r: any = await call();
    if (!r.ok && r.error_code === 429) { await new Promise((res) => setTimeout(res, (r.parameters?.retry_after || 2) * 1000)); r = await call(); }
    if (r.ok || /not modified/.test(r.description || "")) edited++;
    else { const why = r.description || "error"; failed[why] = (failed[why] || 0) + 1; }
    await new Promise((res) => setTimeout(res, 40));
  }
  await admin.from("announces").update({ text, edited_at: new Date().toISOString() }).eq("id", an.id);
  return json({ edited, total: (msgs || []).length, failed });
}

async function broadcast(req: Request, body: any) {
  const jwt = (req.headers.get("Authorization") || "").replace(/^Bearer\s+/i, "");
  const { data: { user } } = await admin.auth.getUser(jwt);
  if (!user) return json({ error: "Нужно войти" }, 401);
  const { data: me } = await admin.from("profiles").select("tg_id,tg_username").eq("id", user.id).maybeSingle();
  // announcements: @tivishka for any game, a host only for the game he hosts
  const game = ["mafia", "volley", "foot", "bunker", "pool", "fm", "news"].includes(body.game) ? body.game : "mafia";   // news — просто анонс, без игры и даты, только владелец
  const uname = (me?.tg_username || "").toLowerCase();
  let allowed = uname === "tivishka";
  if (!allowed && game === "mafia" && uname) { const { data: h } = await admin.from("host_allowlist").select("tg_username").eq("tg_username", uname).maybeSingle(); allowed = !!h; }
  if (!allowed && game !== "mafia") { const { data: h } = await admin.from("sport_hosts").select("user_id").eq("user_id", user.id).eq("sport", game).maybeSingle(); allowed = !!h; }
  if (!allowed) return json({ error: "Анонсы по этой игре делает её ведущий" }, 403);
  const text = String(body.text || "").trim().slice(0, 4000);
  const ours = (u: unknown) => typeof u === "string" && (u.startsWith(SB_URL + "/storage/v1/object/public/announce/") || (game === "fm" && u.startsWith(APP + "fm/album1/"))) ? u : null;
  const video = ours(body.video_url);
  const photo = video ? null : ours(body.photo_url);
  if (!text && !photo && !video) return json({ error: "Пустой анонс" }, 400);
  const btn = ({ mafia: ["Записаться на мафию", "?v=events"], volley: ["Записаться на волейбол", "?v=volley"], foot: ["Записаться на футбол", "?v=foot"], bunker: ["Записаться на Бункерные", "?v=bunker"], pool: ["Записаться на бильярд", "?v=pool"], fm: ["🎧 Слушать альбом", "?v=fm"] } as Record<string, string[]>)[game] || ["Открыть DACHA", ""];
  // a date to sign up for straight from the post: "✋ Я буду" writes the sign-up into the app
  let eventId: string | null = null;
  if (typeof body.event_id === "string" && /^[0-9a-f-]{36}$/i.test(body.event_id)) {
    const { data: ev } = game === "mafia"
      ? await admin.from("events").select("id").eq("id", body.event_id).eq("status", "open").maybeSingle()
      : await admin.from("sport_events").select("id").eq("id", body.event_id).eq("sport", game).neq("status", "removed").maybeSingle();
    eventId = ev?.id || null;
  }
  const joinBtn = eventId ? [{ text: "✋ Я буду", callback_data: `j:${game}:${eventId}` }] : null;
  // 18.11 (владелец): без виджетов — под постом только «✋ Я буду» (нет даты — кнопка приложения)
  const markup = joinBtn ? { inline_keyboard: [joinBtn] } : game === "news" ? undefined : { inline_keyboard: [[{ text: btn[0], web_app: { url: APP + btn[1] } }]] };
  const groupMarkup = joinBtn ? { inline_keyboard: [joinBtn] } : body.button ? { inline_keyboard: [...(joinBtn ? [joinBtn] : []), [game === "fm" ? { text: "🎧 Слушать альбом", url: "https://t.me/dacha_play_game?startapp=fm" } : { text: "Открыть DACHA", url: "https://t.me/dacha_play_game" }]] } : undefined;
  let chats: number[];
  const uidOf = new Map<number, string>([[me!.tg_id, user.id]]);
  if (body.test) chats = [me!.tg_id];
  else {
    const { data } = await admin.from("profiles").select("id,tg_id").not("tg_id", "is", null).or(`notify_all.eq.true,notify_kinds.cs.{${game}}`);
    const { data: bl } = await admin.rpc("blocked_ids"); const blocked = new Set((bl || []).map((x: any) => typeof x === "string" ? x : x.blocked_ids));
    chats = (data || []).filter((r: any) => !blocked.has(r.id)).map((r: any) => r.tg_id).filter((id: number) => !(id >= 990000000 && id <= 990000099));
    (data || []).forEach((r: any) => uidOf.set(r.tg_id, r.id));
  }
  // the date as a card: day, place, price, who goes — and "Я буду" right inside the message
  const wBase0 = WIDGETS_ON && eventId && body.widget && game !== "fm" ? await eventBase(game, eventId) : null;
  let wBase: any = wBase0 && !(wBase0.st as any).x ? wBase0 : null;   // no card for a date that is closed or gone
  // "отправить себе" before the date exists: the same card from what is typed in the form, without the sign-up
  const pv = body.preview;
  if (WIDGETS_ON && !wBase && body.test && body.widget && game !== "fm" && pv && /^\d{4}-\d\d-\d\d$/.test(String(pv.day || "")))
    wBase = { g: game, id: "", day: pv.day, st: { q: "e:p:0", k: W_KIND[game], t: W_TITLE[game], d: ruDay(pv.day), h: hhmm(pv.start), c: baht(parseInt(pv.price, 10) || 0),
      p: cut([String(pv.place || ""), game === "mafia" && pv.gather && hhmm(pv.gather) !== hhmm(pv.start) ? `сбор ${hhmm(pv.gather)}` : ""].filter(Boolean).join(" · "), 44), x: "Так карточка придёт дачникам. Запись откроется после рассылки." } };
  const wGoing = wBase?.id ? await eventGoing(wBase) : [];
  const wMarkup = { inline_keyboard: [[{ text: "Открыть в приложении", web_app: { url: APP + btn[1] } }]] };
  const wShort = wBase ? `${wBase.st.t} · ${wBase.st.d}${wBase.st.h ? ", " + wBase.st.h : ""}` : "";
  let sent = 0;
  const failed: Record<string, number> = {};
  let fileId: string | null = null;
  const sentMsgs: { chat_id: number; message_id: number; caption: boolean }[] = [];   // to edit the announcement later
  for (const chat of chats) {
    let r: any;
    // Telegram скачивает файл по ссылке один раз, дальше шлём по file_id
    const media = video
      ? (cap: Record<string, unknown>) => tgApi("sendVideo", { chat_id: chat, video: fileId || video, supports_streaming: true, ...cap })
      : photo ? (cap: Record<string, unknown>) => tgApi("sendPhoto", { chat_id: chat, photo: fileId || photo, ...cap }) : null;
    const keep = (res: any) => {
      if (fileId || !res?.ok) return;
      fileId = video ? res.result?.video?.file_id || res.result?.document?.file_id || null : res.result?.photo?.at(-1)?.file_id || null;
    };
    // with a card: the words (and the photo or video) stay an ordinary message that any Telegram version shows, the card of the date follows it
    const mk = wBase ? (body.button ? wMarkup : undefined) : markup;
    if (media && text.length <= 1024) {
      r = await media({ caption: text || undefined, reply_markup: mk });
      keep(r);
    } else {
      if (media) keep(await media({}));
      r = text ? await tgApi("sendMessage", { chat_id: chat, text, reply_markup: mk, link_preview_options: { is_disabled: false } }) : { ok: true };
    }
    if (wBase && r.ok) {
      let wr: any = await sendWidget(chat, game === "mafia" ? W_MAFIA : W_EVENT, eventState(wBase, wGoing, uidOf.get(chat) || null), wShort);
      if (widgetRefused(wr) && joinBtn) wr = await tgApi("sendMessage", { chat_id: chat, text: wShort, reply_markup: { inline_keyboard: [joinBtn] } });
      if (!text && !media) r = wr;
    }
    if (r.ok) { sent++; if (r.result?.message_id && !body.test) sentMsgs.push({ chat_id: chat, message_id: r.result.message_id, caption: !!media && text.length <= 1024 }); }
    else {
      const why = r.description || "error"; failed[why] = (failed[why] || 0) + 1;
      if (r.error_code === 429) await new Promise((res) => setTimeout(res, (r.parameters?.retry_after || 2) * 1000));
    }
    await new Promise((res) => setTimeout(res, 45));
  }
  // @tivishka's announcements also go to the DACHA group
  let group: string | null = null;
  if (uname === "tivishka" && !body.test) {
    const { data: bc } = await admin.from("bot_chats").select("chat_id").in("status", ["administrator", "member"]).neq("type", "private").order("added_at", { ascending: false }).limit(1).maybeSingle();
    const target = bc?.chat_id || GROUP_CHAT;
    const info: any = await tgApi("getChat", { chat_id: target });
    if (!info.ok) group = "бот не добавлен в группу";
    else {
      const thread = info.result?.is_forum && target === GROUP_CHAT ? { message_thread_id: GROUP_THREAD } : {};
      const gm = video ? (cap: Record<string, unknown>) => tgApi("sendVideo", { chat_id: target, video: fileId || video, supports_streaming: true, ...thread, ...cap })
        : photo ? (cap: Record<string, unknown>) => tgApi("sendPhoto", { chat_id: target, photo: fileId || photo, ...thread, ...cap }) : null;
      let r: any;
      if (gm && text.length <= 1024) r = await gm({ caption: text || undefined, reply_markup: groupMarkup });
      else { if (gm) await gm({}); r = await tgApi("sendMessage", { chat_id: target, text, reply_markup: groupMarkup, ...thread }); }
      group = r.ok ? "ok" : r.description || "ошибка";
      if (r.ok && r.result?.message_id) sentMsgs.push({ chat_id: target, message_id: r.result.message_id, caption: !!gm && text.length <= 1024 });
    }
  }
  if (!body.test && (text || game === "news") && sentMsgs.length) {
    const { data: an } = await admin.from("announces").insert({ game, event_id: eventId, text, has_media: !!(photo || video), created_by: user.id }).select("id").single();
    for (let i = 0; an && i < sentMsgs.length; i += 500) await admin.from("announce_msgs").insert(sentMsgs.slice(i, i + 500).map((m) => ({ ...m, announce_id: an.id })));
  }
  return json({ sent, total: chats.length, failed, group });
}

const GROUP_CHAT = -1002172269288, GROUP_THREAD = 2;
// "✋ Я буду" under an announcement: sign the person up for that date right away
async function joinFromButton(cq: any) {
  const answer = (text: string, alert = false) => tgApi("answerCallbackQuery", { callback_query_id: cq.id, text, show_alert: alert });
  const [, g, e] = String(cq.data || "").split(":");
  if (!["mafia", "volley", "foot", "bunker", "pool"].includes(g) || !e) return answer("Не понял кнопку");
  const { data: prof } = await admin.from("profiles").select("id,nick").eq("tg_id", cq.from?.id).maybeSingle();
  if (!prof) return answer("Сначала открой бота @dacha_play_game и нажми «Дача», потом жми «Я буду» ещё раз", true);
  const table = g === "mafia" ? "signups" : "sport_signups";
  const { data: ev } = g === "mafia"
    ? await admin.from("events").select("id,day,status").eq("id", e).maybeSingle()
    : await admin.from("sport_events").select("id,day,status").eq("id", e).maybeSingle();
  const today = new Intl.DateTimeFormat("en-CA", { timeZone: "Asia/Bangkok" }).format(new Date());
  if (!ev || (g === "mafia" ? ev.status !== "open" : ev.status === "removed")) return answer("Эта игра уже недоступна", true);
  if (ev.day < today) return answer("Эта игра уже прошла", true);
  const { data: ex } = await admin.from(table).select("user_id").eq("event_id", e).eq("user_id", prof.id).maybeSingle();
  if (ex) await answer("Ты уже записан ✓");
  else {
    const { error } = await admin.from(table).insert({ event_id: e, user_id: prof.id, role: "player" });
    if (error) return answer(/blocked/.test(error.message) ? "Долг 1000 ฿ и больше — сначала пополни баланс в приложении" : "Не получилось записать, попробуй в приложении", true);
    await answer(`Записал тебя, ${prof.nick} ✓ Оплатить можно в приложении`);
  }
  // in private: "coming with someone?" — +1/+2/+3 shows next to the name in the list
  if (cq.from?.id) {
    const GN: Record<string, string> = { mafia: "мафию", volley: "волейбол", foot: "футбол", bunker: "Бункерные", pool: "бильярд" };
    await tgApi("sendMessage", { chat_id: cq.from.id, text: `Ты записан на ${GN[g]} ✓
Придёшь не один? Отметь, сколько человек будет с тобой — это увидят в списке.`,
      reply_markup: { inline_keyboard: [[1, 2, 3].map((n) => ({ text: `+${n}`, callback_data: `p:${g}:${e}:${n}` })), [{ text: "Иду один", callback_data: `p:${g}:${e}:0` }]] } });
  }
  const { data: rowsP } = await admin.from(table).select("plus").eq("event_id", e).eq("role", "player");
  const count = (rowsP || []).reduce((a: number, r: any) => a + 1 + (r.plus || 0), 0);
  const kb = cq.message?.reply_markup?.inline_keyboard;
  if (kb && cq.message) {
    const next = kb.map((row: any[]) => row.map((b: any) => (b.callback_data === cq.data ? { ...b, text: `✋ Я буду · ${count ?? ""}`.trim() } : b)));
    await tgApi("editMessageReplyMarkup", { chat_id: cq.message.chat.id, message_id: cq.message.message_id, reply_markup: { inline_keyboard: next } });
  }
}

// "+1": the player tells how many friends come with him
async function plusFromButton(cq: any) {
  const answer = (text: string, alert = false) => tgApi("answerCallbackQuery", { callback_query_id: cq.id, text, show_alert: alert });
  const [, g, e, nS] = String(cq.data || "").split(":"), n = Number(nS);
  if (!["mafia", "volley", "foot", "bunker", "pool"].includes(g) || !e || !(n >= 0 && n <= 3)) return answer("Не понял кнопку");
  const { data: prof } = await admin.from("profiles").select("id").eq("tg_id", cq.from?.id).maybeSingle();
  if (!prof) return answer("Сначала открой приложение кнопкой «Дача»", true);
  const table = g === "mafia" ? "signups" : "sport_signups";
  const { data: upd } = await admin.from(table).update({ plus: n }).eq("event_id", e).eq("user_id", prof.id).eq("role", "player").select("user_id");
  if (!upd?.length) return answer("Ты уже не записан на эту игру", true);
  await answer(n ? `Отметил: ты и ещё ${n}` : "Отметил: идёшь один");
  if (cq.message) await tgApi("editMessageReplyMarkup", { chat_id: cq.message.chat.id, message_id: cq.message.message_id,
    reply_markup: { inline_keyboard: [[0, 1, 2, 3].map((k) => ({ text: (k === n ? "✔️ " : "") + (k ? `+${k}` : "один"), callback_data: `p:${g}:${e}:${k}` }))] } });
}

// ---------- polls: «кто за мафию?» with answer buttons right in the bot ----------
const escHtml = (s: string) => s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
const tally = async (pollId: string, n: number) => {
  const { data } = await admin.from("poll_votes").select("option").eq("poll_id", pollId);
  const c = Array(n).fill(0);
  (data || []).forEach((v: any) => { if (v.option >= 0 && v.option < n) c[v.option]++; });
  return c;
};
const pollText = (p: any, counts: number[], mine: number | null) => {
  const total = counts.reduce((a, b) => a + b, 0);
  const lines = p.options.map((o: string, i: number) => `${mine === i ? "▸ " : ""}${escHtml(o)} — <b>${counts[i]}</b>`);
  const tail = p.closed_at ? "Опрос закрыт. Спасибо всем, кто ответил!"
    : mine === null ? "Нажми кнопку ниже, чтобы ответить." : `Твой ответ: ${escHtml(p.options[mine])}. Передумал — нажми другую кнопку.`;
  return `📊 <b>Опрос · DACHA MAFIA</b>\n\n<b>${escHtml(p.question)}</b>\n\n${lines.join("\n")}\n\nОтветили: ${total}\n${tail}`;
};
const pollKeys = (p: any, mine: number | null) => p.closed_at ? { inline_keyboard: [] }
  : { inline_keyboard: p.options.map((o: string, i: number) => [{ text: (mine === i ? "✔️ " : "") + o, callback_data: `pv:${p.id}:${i}` }]) };

// a player says "I paid for PREMIUM": tell @tivishka in the bot, with a button to the payments screen
// Баланс Дачи: дачник пополнил кассу (наличными / QR) — @tivishka подтверждает в приложении
async function fundNotify(req: Request, _body: any) {
  const jwt = (req.headers.get("Authorization") || "").replace(/^Bearer\s+/i, "");
  const { data: { user } } = await admin.auth.getUser(jwt);
  if (!user) return json({ error: "Нужно войти" }, 401);
  const { data: tx } = await admin.from("fund_tx").select("amount,method,note").eq("user_id", user.id).eq("status", "pending").order("created_at", { ascending: false }).limit(1).maybeSingle();
  if (!tx) return json({ ok: false });
  const { data: who } = await admin.from("profiles").select("nick,tg_username").eq("id", user.id).maybeSingle();
  const { data: own } = await admin.from("profiles").select("tg_id").ilike("tg_username", "tivishka").maybeSingle();
  if (!own?.tg_id) return json({ ok: false });
  await tgApi("sendMessage", { chat_id: own.tg_id, text: `🏡 Баланс Дачи
${who?.nick || "Дачник"}${who?.tg_username ? " (@" + who.tg_username + ")" : ""} пополняет кассу на ${tx.amount} ฿ · ${tx.method === "qr" ? "перевод по QR" : "наличными тебе"}.${tx.note ? "\nКомментарий: " + tx.note : ""}
Проверь, что деньги пришли, и подтверди в приложении.`,
    reply_markup: { inline_keyboard: [[{ text: "Открыть кассу Дачи", web_app: { url: APP + "?v=fund" } }]] } });
  return json({ ok: true });
}

async function premiumNotify(req: Request, body: any) {
  const jwt = (req.headers.get("Authorization") || "").replace(/^Bearer\s+/i, "");
  const { data: { user } } = await admin.auth.getUser(jwt);
  if (!user) return json({ error: "Нужно войти" }, 401);
  const kind = body?.kind === "withdraw" ? "withdraw" : "premium";
  const { data: tx } = await admin.from("wallet_tx").select("amount,currency,method,note").eq("user_id", user.id).eq("purpose", kind).eq("status", "pending").order("created_at", { ascending: false }).limit(1).maybeSingle();
  if (!tx) return json({ ok: false });
  const { data: who } = await admin.from("profiles").select("nick,tg_username").eq("id", user.id).maybeSingle();
  const { data: own } = await admin.from("profiles").select("tg_id").ilike("tg_username", "tivishka").maybeSingle();
  if (!own?.tg_id) return json({ ok: false });
  const cur = ({ THB: "฿", RUB: "₽", USD: "$" } as Record<string, string>)[tx.currency] || "฿";
  const how = tx.method === "qr" ? "перевод по QR" : tx.method === "cash" ? "наличными тебе" : "перевод";
  if (kind === "withdraw") {
    await tgApi("sendMessage", { chat_id: own.tg_id, text: `💸 Вывод денег
${who?.nick || "Дачник"}${who?.tg_username ? " (@" + who.tg_username + ")" : ""} просит вывести ${-tx.amount} ฿.
Куда: ${tx.note || "—"}
Выплати и отметь в приложении «Запросы».`,
      reply_markup: { inline_keyboard: [[{ text: "Открыть запросы", web_app: { url: APP + "?v=requests" } }]] } });
    return json({ ok: true });
  }
  await tgApi("sendMessage", {
    chat_id: own.tg_id,
    text: `◆ PREMIUM
${who?.nick || "Дачник"}${who?.tg_username ? " (@" + who.tg_username + ")" : ""} оплатил ${tx.amount} ${cur} · ${how}.
Проверь оплату и подтверди в приложении: PREMIUM включится на месяц, +200 ฿ и 50 🍅.`,
    reply_markup: { inline_keyboard: [[{ text: "Открыть оплаты", web_app: { url: APP + "?v=requests" } }]] },
  });
  return json({ ok: true });
}

// money came in: tell the person in the bot (once per wallet row, only fresh confirmed incoming rows)
// DACHA WORLD: "Дениска зовёт тебя на пляж"
async function worldInvite(req: Request, body: any) {
  const jwt = (req.headers.get("Authorization") || "").replace(/^Bearer\s+/i, "");
  const { data: { user } } = await admin.auth.getUser(jwt);
  if (!user || typeof body.to !== "string") return json({ error: "Нужно войти" }, 401);
  const what = String(body.what || "").slice(0, 60).trim();
  if (!what || body.to === user.id) return json({ error: "Некого звать" }, 400);
  const [{ data: me }, { data: mem }] = await Promise.all([
    admin.from("profiles").select("nick, tg_username").eq("id", user.id).maybeSingle(),
    admin.from("world_members").select("user_id").eq("user_id", user.id).maybeSingle(),
  ]);
  void mem;   // 06.11: DACHA WORLD is open for everybody
  const { data: to } = await admin.from("profiles").select("tg_id").eq("id", body.to).maybeSingle();
  if (!to?.tg_id) return json({ error: "У человека не подключён бот" }, 400);
  let gameUrl = "", short10 = false;
  if (typeof body.game === "string") {
    const { data: g } = await admin.from("world_games").select("id, a, b, kind, players, opts").eq("id", body.game).maybeSingle();
    if (!g || g.a !== user.id || (g.b !== body.to && !(g.players || []).includes(body.to))) return json({ error: "Нет такой партии" }, 400);
    gameUrl = APP + "?v=game&g=" + g.id;
    short10 = !(g.kind === "poker" && g.opts?.plan);   // «собрать заранее» живёт до своего времени
  }
  let invId = "";
  if (typeof body.invite === "string") {
    const { data: inv } = await admin.from("world_invites").select("id, from_id, to_id").eq("id", body.invite).maybeSingle();
    if (!inv || inv.from_id !== user.id || inv.to_id !== body.to) return json({ error: "Нет такого приглашения" }, 400);
    invId = inv.id;
  }
  const { data: pr } = await admin.from("world_presence").select("lat, lng, visible").eq("user_id", user.id).maybeSingle();
  const where = pr?.visible && pr.lat != null ? `\n📍 Где он сейчас: https://maps.google.com/?q=${pr.lat.toFixed(5)},${pr.lng.toFixed(5)}` : "";
  const wKb = { inline_keyboard: [
    [{ text: gameUrl ? "Принять и играть" : invId ? "Договориться в приложении" : "Открыть DACHA", web_app: { url: gameUrl || (invId ? APP + "?v=invite&i=" + invId : APP) } }],
    ...(me?.tg_username ? [[{ text: "Написать в Telegram", url: "https://t.me/" + me.tg_username }]] : [])] };
  let r: any = !WIDGETS_ON ? null : await sendWidget(to.tg_id, W_INVITE, { ...(invId ? { q: `i:${invId}` } : {}), f: cut(me?.nick || "Дачник", 24), u: me?.tg_username || "", w: cut(what, 60), ...(gameUrl ? { g: 1 } : {}) },
    `${me?.nick || "Дачник"} зовёт тебя ${what}${gameUrl ? "" : where}`, wKb);
  if (!WIDGETS_ON || widgetRefused(r)) r = await tgApi("sendMessage", { chat_id: to.tg_id, text: `🌍 DACHA WORLD\n${me?.nick || "Дачник"}${me?.tg_username ? " (@" + me.tg_username + ")" : ""} зовёт тебя ${what}${gameUrl ? " ♟" : "!"}${gameUrl ? "" : where}${short10 ? "\n\nПриглашение действует 10 минут" : ""}`,
    reply_markup: { inline_keyboard: [
      ...(invId ? [[{ text: "✅ Иду", callback_data: `wi:ok:${invId}` }, { text: "❌ Не могу", callback_data: `wi:no:${invId}` }]] : []),
      [{ text: gameUrl ? "Принять и играть" : invId ? "💬 Договориться в приложении" : "Открыть DACHA", web_app: { url: gameUrl || (invId ? APP + "?v=invite&i=" + invId : APP) } }],
      ...(me?.tg_username ? [[{ text: "Написать в Telegram", url: "https://t.me/" + me.tg_username }]] : [])] } });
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
  return json({ ok: true, due: (due || []).length, gone });
}

// ---------- chat: a message not read in the app within a few seconds goes to Telegram too ----------
const esc2 = (t: string) => String(t).replace(/[&<>]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;" }[c] as string));
async function dmDeliver(m: any) {
  const [{ data: from }, { data: to }] = await Promise.all([
    admin.from("profiles").select("nick, tg_username").eq("id", m.from_id).maybeSingle(),
    admin.from("profiles").select("tg_id").eq("id", m.to_id).maybeSingle(),
  ]);
  if (!to?.tg_id || !m.game_id) return;
  const { data: g } = await admin.from("world_games").select("kind, players").eq("id", m.game_id).maybeSingle();
  const GN: Record<string, string> = { nardy: "нарды", chess: "шахматы", checkers: "шашки", durak: "дурак", poker: "ривер" };
  const many = (g?.players || []).length > 2;
  const r: any = await tgApi("sendMessage", { chat_id: to.tg_id, parse_mode: "HTML",
    text: `💬 <b>${esc2(from?.nick || "Дачник")}</b> · ${GN[g?.kind] || "игра"}${many ? ` · чат стола (${g.players.length})` : ""}:\n${esc2(m.body)}\n\n<i>Ответь на это сообщение (свайп влево) — ответ ${many ? "увидят все за столом" : "придёт в игру"}</i>`,
    reply_markup: { inline_keyboard: [[{ text: "Открыть игру", web_app: { url: APP + "?v=game&g=" + m.game_id } }]] } });
  if (r?.ok) await admin.from("dm_messages").update({ tg_msg_id: r.result.message_id }).eq("id", m.id);
}
async function dmNotify(req: Request, body: any) {
  const jwt = (req.headers.get("Authorization") || "").replace(/^Bearer\s+/i, "");
  const { data: { user } } = await admin.auth.getUser(jwt);
  if (!user || typeof body.id !== "string") return json({ error: "Нужно войти" }, 401);
  const { data: m } = await admin.from("dm_messages").select("*").eq("id", body.id).maybeSingle();
  if (!m || m.from_id !== user.id || m.tg_msg_id || Date.now() - new Date(m.created_at).getTime() > 60000) return json({ ok: true, sent: 0 });
  await new Promise((r) => setTimeout(r, 5000));   // the other one may be in the chat right now
  const { data: again } = await admin.from("dm_messages").select("read_at, tg_msg_id").eq("id", m.id).maybeSingle();
  if (!again || again.read_at || again.tg_msg_id) return json({ ok: true, sent: 0 });
  await dmDeliver(m);
  return json({ ok: true, sent: 1 });
}
// a table chat message: wait 5 s, then duplicate to those who have not read it; at a busy table not more than once in 2 minutes per person
async function chatDeliverGrp(grp: string) {
  await new Promise((r) => setTimeout(r, 5000));
  const { data: rows } = await admin.from("dm_messages").select("*").eq("grp", grp).is("read_at", null).is("tg_msg_id", null);
  for (const m of rows || []) {
    if ((rows || []).length > 1) {
      const since = new Date(Date.now() - 120000).toISOString();
      const { data: recent } = await admin.from("dm_messages").select("id").eq("game_id", m.game_id).eq("to_id", m.to_id).not("tg_msg_id", "is", null).gt("created_at", since).limit(1);
      if (recent?.length) continue;
    }
    await dmDeliver(m);
  }
}
async function chatNotify(req: Request, body: any) {
  const jwt = (req.headers.get("Authorization") || "").replace(/^Bearer\s+/i, "");
  const { data: { user } } = await admin.auth.getUser(jwt);
  if (!user || typeof body.grp !== "string") return json({ error: "Нужно войти" }, 401);
  const { data: one } = await admin.from("dm_messages").select("from_id, created_at").eq("grp", body.grp).limit(1).maybeSingle();
  if (!one || one.from_id !== user.id || Date.now() - new Date(one.created_at).getTime() > 60000) return json({ ok: true, sent: 0 });
  await chatDeliverGrp(body.grp);
  return json({ ok: true });
}
// a Telegram reply to a duplicated message → back into the chat
async function dmFromTelegram(msg: any): Promise<boolean> {
  const rid = msg.reply_to_message?.message_id; if (!rid || !msg.text) return false;
  const { data: me } = await admin.from("profiles").select("id").eq("tg_id", msg.from?.id).maybeSingle(); if (!me) return false;
  const { data: orig } = await admin.from("dm_messages").select("from_id, to_id, game_id").eq("tg_msg_id", rid).eq("to_id", me.id).maybeSingle(); if (!orig?.game_id) return false;
  const { data: gm } = await admin.from("world_games").select("a, b, players, lobby").eq("id", orig.game_id).maybeSingle();
  const seats: string[] = ((gm?.players?.length ? gm.players : [gm?.a, gm?.b]) as string[]).filter((x) => x && x !== me.id && (gm?.lobby || {})[x] !== "declined");
  await tgApi("setMessageReaction", { chat_id: msg.chat.id, message_id: msg.message_id, reaction: [{ type: "emoji", emoji: "👍" }] }).catch(() => {});
  if (seats.length > 1) {
    // a table for a company: the reply goes to everybody at the table
    const grp = crypto.randomUUID();
    await admin.from("dm_messages").insert(seats.map((to) => ({ from_id: me.id, to_id: to, body: String(msg.text).slice(0, 500), via_tg: true, game_id: orig.game_id, grp })));
    await chatDeliverGrp(grp);
    return true;
  }
  const { data: nm } = await admin.from("dm_messages").insert({ from_id: me.id, to_id: orig.from_id, body: String(msg.text).slice(0, 1000), via_tg: true, game_id: orig.game_id }).select("*").maybeSingle();
  if (nm) {
    await new Promise((r) => setTimeout(r, 5000));
    const { data: a } = await admin.from("dm_messages").select("read_at").eq("id", nm.id).maybeSingle();
    if (a && !a.read_at) await dmDeliver(nm);
  }
  return true;
}

// an invitation got an answer: tell the one who invited
const INV_TXT: Record<string, string> = { accepted: "✅ придёт", declined: "❌ не сможет", talk: "💬 ответил" };
async function inviteNotifyFrom(inv: any) {
  const [{ data: to }, { data: from }] = await Promise.all([
    admin.from("profiles").select("nick, tg_username").eq("id", inv.to_id).maybeSingle(),
    admin.from("profiles").select("tg_id").eq("id", inv.from_id).maybeSingle(),
  ]);
  if (!from?.tg_id) return;
  await admin.from("world_invites").update({ notified_at: new Date().toISOString() }).eq("id", inv.id);
  await tgApi("sendMessage", { chat_id: from.tg_id, text: `🌍 ${to?.nick || "Дачник"} ${INV_TXT[inv.status] || ""} — ${inv.what}${inv.reply ? `\n💬 «${inv.reply}»` : ""}`,
    reply_markup: { inline_keyboard: [[{ text: "Открыть DACHA", web_app: { url: APP + "?v=invite&i=" + inv.id } }], ...(to?.tg_username ? [[{ text: "Написать в Telegram", url: "https://t.me/" + to.tg_username }]] : [])] } });
}
// somebody accepted my game invitation (sat at the table / «приду» / took the duel): the bot tells the one who invited, once
const GAME_NAMES: Record<string, string> = { nardy: "Нарды", chess: "Шахматы", checkers: "Шашки", durak: "Дурак", poker: "Ривер", sea: "Морской бой", sea2: "Морской бой 2 на 2", magnat: "Дачный магнат" };
async function gameAnswered(req: Request, body: any) {
  const jwt = (req.headers.get("Authorization") || "").replace(/^Bearer\s+/i, "");
  const { data: { user } } = await admin.auth.getUser(jwt);
  if (!user || typeof body.game !== "string") return json({ error: "Нужно войти" }, 401);
  const { data: g } = await admin.from("world_games").select("id,kind,a,b,players,lobby,status,opts").eq("id", body.game).maybeSingle();
  if (!g || g.a === user.id || !GAME_NAMES[g.kind]) return json({ ok: false });
  const lb = g.lobby || {}, multi = Object.keys(lb).length > 0;
  const accepted = multi ? lb[user.id] === "in" : g.b === user.id && g.status === "active";
  if (!accepted) return json({ ok: false });
  const { error: dup } = await admin.from("game_answer_notes").insert({ game_id: g.id, user_id: user.id });
  if (dup) return json({ ok: true, sent: 0 });   // already told
  const [{ data: me }, { data: host }] = await Promise.all([
    admin.from("profiles").select("nick").eq("id", user.id).maybeSingle(),
    admin.from("profiles").select("tg_id").eq("id", g.a).maybeSingle(),
  ]);
  if (!host?.tg_id) return json({ ok: true, sent: 0 });
  const nick = cut(me?.nick || "Дачник", 32);
  const ps = ((g.players?.length ? g.players : [g.a, g.b]) as string[]).filter((u) => u && lb[u] !== "declined");
  const ins = multi ? ps.filter((u) => lb[u] === "in").length : 2;
  const at = g.kind === "poker" && g.opts?.plan && g.opts?.at
    ? new Date(g.opts.at).toLocaleString("ru-RU", { timeZone: "Asia/Bangkok", day: "numeric", month: "long", hour: "2-digit", minute: "2-digit" }) : "";
  const text = g.kind === "poker" && g.opts?.plan
    ? `✅ ${nick} придёт на твой стол «Ривер»${at ? ` (${at})` : ""}
Собирается ${ins} из ${ps.length}.`
    : `✅ ${nick} в игре! Принято твоё приглашение: ${GAME_NAMES[g.kind]}${multi ? `
За столом ${ins} из ${ps.length}.` : ""}`;
  const r: any = await tgApi("sendMessage", { chat_id: host.tg_id, text, reply_markup: { inline_keyboard: [[{ text: "Открыть игру", web_app: { url: APP + "?v=game&g=" + g.id } }]] } });
  return json({ ok: true, sent: r.ok ? 1 : 0 });
}
async function inviteAnswered(req: Request, body: any) {
  const jwt = (req.headers.get("Authorization") || "").replace(/^Bearer\s+/i, "");
  const { data: { user } } = await admin.auth.getUser(jwt);
  if (!user || typeof body.invite !== "string") return json({ error: "Нужно войти" }, 401);
  const { data: inv } = await admin.from("world_invites").select("*").eq("id", body.invite).maybeSingle();
  if (!inv || inv.to_id !== user.id || !inv.answered_at) return json({ ok: false });
  if (Date.now() - new Date(inv.answered_at).getTime() > 2 * 60 * 1000) return json({ ok: false });
  if (inv.notified_at && new Date(inv.notified_at) >= new Date(inv.answered_at)) return json({ ok: true, sent: 0 });
  await inviteNotifyFrom(inv);
  return json({ ok: true, sent: 1 });
}
async function inviteCallback(cq: any) {
  const answer = (text: string, alert = false) => tgApi("answerCallbackQuery", { callback_query_id: cq.id, text, show_alert: alert });
  const [, how, id] = String(cq.data || "").split(":");
  const { data: prof } = await admin.from("profiles").select("id").eq("tg_id", cq.from?.id).maybeSingle();
  const { data: inv } = await admin.from("world_invites").select("*").eq("id", id).maybeSingle();
  if (!prof || !inv || inv.to_id !== prof.id) return answer("Это приглашение не тебе", true);
  const status = how === "ok" ? "accepted" : "declined";
  const { data: upd } = await admin.from("world_invites").update({ status, answered_at: new Date().toISOString() }).eq("id", id).select("*").maybeSingle();
  await answer(status === "accepted" ? "Отлично, он узнает ✅" : "Ок, передам ❌");
  if (cq.message) await tgApi("editMessageReplyMarkup", { chat_id: cq.message.chat.id, message_id: cq.message.message_id,
    reply_markup: { inline_keyboard: [[{ text: status === "accepted" ? "✅ Ты идёшь" : "❌ Ты отказался", callback_data: "noop" }], [{ text: "💬 Договориться в приложении", web_app: { url: APP + "?v=invite&i=" + id } }]] } });
  if (upd) await inviteNotifyFrom(upd);
}

// a tomato that didn't land on a screen (app closed): the bot tells the target
async function tomatoNotify(req: Request, body: any) {
  const jwt = (req.headers.get("Authorization") || "").replace(/^Bearer\s+/i, "");
  const { data: { user } } = await admin.auth.getUser(jwt);
  if (!user || typeof body.to !== "string") return json({ error: "Нужно войти" }, 401);
  const { data: t } = await admin.from("tomato_throws").select("id, to_id, created_at").eq("from_id", user.id).eq("to_id", body.to)
    .is("notified_at", null).gte("created_at", new Date(Date.now() - 2 * 60 * 1000).toISOString()).order("created_at", { ascending: false }).limit(1).maybeSingle();
  if (!t) return json({ ok: true, sent: 0 });
  await new Promise((r) => setTimeout(r, 8000));   // give the open app time to catch it
  const { data: again } = await admin.from("tomato_throws").select("seen_at, notified_at").eq("id", t.id).maybeSingle();
  if (!again || again.seen_at || again.notified_at) return json({ ok: true, sent: 0 });
  await admin.from("tomato_throws").update({ notified_at: new Date().toISOString() }).eq("id", t.id);
  const [{ data: to }, { data: from }] = await Promise.all([
    admin.from("profiles").select("tg_id").eq("id", t.to_id).maybeSingle(),
    admin.from("profiles").select("nick").eq("id", user.id).maybeSingle(),
  ]);
  if (!to?.tg_id) return json({ ok: true, sent: 0 });
  await tgApi("sendMessage", { chat_id: to.tg_id, text: `🍅 В тебя прилетел помидор от ${from?.nick || "дачника"}!
Открой DACHA — экран уже испачкан, придётся оттирать 😄`,
    reply_markup: { inline_keyboard: [[{ text: "Открыть DACHA", web_app: { url: APP } }]] } });
  return json({ ok: true, sent: 1 });
}

// 16.12 a message on somebody's phone inside DACHA: no text in the bot, and one reminder until they open the chat
async function phoneNotify(req: Request, body: any) {
  const jwt = (req.headers.get("Authorization") || "").replace(/^Bearer\s+/i, "");
  const { data: { user } } = await admin.auth.getUser(jwt);
  if (!user || typeof body.id !== "string") return json({ error: "Нужно войти" }, 401);
  const { data: m } = await admin.from("dm_messages").select("id, from_id, to_id, game_id, created_at").eq("id", body.id).maybeSingle();
  if (!m || m.from_id !== user.id || m.game_id || Date.now() - new Date(m.created_at).getTime() > 60000) return json({ ok: true, sent: 0 });
  await new Promise((r) => setTimeout(r, 8000));   // the app may be open right now
  const { data: rows } = await admin.from("dm_messages").select("id, tg_msg_id").eq("from_id", m.from_id).eq("to_id", m.to_id).is("game_id", null).is("read_at", null)
    .gte("created_at", "2026-12-15T17:00:00Z").order("created_at");
  if (!rows?.some((x: any) => x.id === m.id) || rows.some((x: any) => x.tg_msg_id)) return json({ ok: true, sent: 0 });
  // claim it: of several quick messages only one reminds
  const { data: mine } = await admin.from("dm_messages").update({ tg_msg_id: -1 }).eq("id", rows[0].id).is("tg_msg_id", null).select("id");
  if (!mine?.length) return json({ ok: true, sent: 0 });
  const [{ data: to }, { data: from }] = await Promise.all([
    admin.from("profiles").select("tg_id").eq("id", m.to_id).maybeSingle(),
    admin.from("profiles").select("nick").eq("id", m.from_id).maybeSingle(),
  ]);
  if (!to?.tg_id) return json({ ok: true, sent: 0 });
  await tgApi("sendMessage", { chat_id: to.tg_id, text: `Тебе сообщение на телефон в DACHA. Пишет ${from?.nick || "дачник"}`,
    reply_markup: { inline_keyboard: [[{ text: "Прочитать", web_app: { url: APP + "?v=phone&u=" + m.from_id } }]] } });
  return json({ ok: true, sent: 1 });
}
// 21.12 Ёлка желаний: подарок под ёлкой → получателю одно сообщение в 12 часов; 31.12 утром (pg_cron) — «подарки открылись»
const treeOn = async () => { const { data } = await admin.from("app_flags").select("on_").eq("key", "tree").maybeSingle(); return data?.on_ === true; };
const TREE_OPEN = Date.parse("2027-01-01T00:00:00+07:00"), TREE_CLOSE = Date.parse("2027-01-02T00:00:00+07:00");
async function treeGiftNotify(req: Request, body: any) {
  const jwt = (req.headers.get("Authorization") || "").replace(/^Bearer\s+/i, "");
  const { data: { user } } = await admin.auth.getUser(jwt);
  if (!user || typeof body.id !== "string") return json({ error: "Нужно войти" }, 401);
  if (!(await treeOn())) return json({ ok: true, sent: 0 });
  const { data: g } = await admin.from("tree_gifts").select("id, from_id, to_id, updated_at").eq("id", body.id).maybeSingle();
  if (!g || g.from_id !== user.id || Date.now() - new Date(g.updated_at).getTime() > 60000) return json({ ok: true, sent: 0 });
  const { data: recent } = await admin.from("tree_gifts").select("id").eq("to_id", g.to_id).gte("notified_at", new Date(Date.now() - 12 * 3600 * 1000).toISOString()).limit(1);
  if (recent?.length) return json({ ok: true, sent: 0 });
  const { data: mine } = await admin.from("tree_gifts").update({ notified_at: new Date().toISOString() }).eq("id", g.id).is("notified_at", null).select("id");
  if (!mine?.length) return json({ ok: true, sent: 0 });
  const { data: to } = await admin.from("profiles").select("tg_id").eq("id", g.to_id).maybeSingle();
  if (!to?.tg_id) return json({ ok: true, sent: 0 });
  const open = Date.now() >= TREE_OPEN;
  await tgApi("sendMessage", { chat_id: to.tg_id, text: open ? "Тебе подарок под Ёлкой желаний в DACHA. Открой и прочитай пожелание" : "Тебе положили подарок под Ёлку желаний в DACHA. Пожелание откроется в новогоднюю ночь",
    reply_markup: { inline_keyboard: [[{ text: open ? "Открыть подарок" : "Посмотреть ёлку", web_app: { url: APP + "?v=tree" } }]] } });
  return json({ ok: true, sent: 1 });
}
async function treeOpenNotify(body: any) {
  const { data: k } = await admin.from("app_secrets").select("value").eq("name", "cron_key").maybeSingle();
  if (!k?.value || body.key !== k.value) return json({ error: "no" }, 403);
  if (!(await treeOn()) || Date.now() < TREE_OPEN || Date.now() >= TREE_CLOSE) return json({ ok: true, sent: 0 });
  const rows: any[] = [];
  for (let i = 0; ; i += 1000) { const { data } = await admin.from("tree_gifts").select("to_id").is("opened_at", null).order("id").range(i, i + 999); rows.push(...(data || [])); if ((data || []).length < 1000) break; }
  const n = new Map<string, number>(); rows.forEach((x: any) => n.set(x.to_id, (n.get(x.to_id) || 0) + 1));
  if (!n.size) return json({ ok: true, sent: 0 });
  const { data: ps } = await admin.from("profiles").select("id, tg_id").in("id", [...n.keys()]);
  let sent = 0;
  for (const p of (ps || []) as any[]) {
    if (!p.tg_id) continue;
    const c = n.get(p.id) || 0, w = c % 10 === 1 && c % 100 !== 11 ? "подарок" : [2, 3, 4].includes(c % 10) && ![12, 13, 14].includes(c % 100) ? "подарка" : "подарков";
    const r: any = await tgApi("sendMessage", { chat_id: p.tg_id, text: `С Новым годом! Подарки под Ёлкой желаний открылись. Тебе ${c} ${w} с пожеланиями на 2027 год`,
      reply_markup: { inline_keyboard: [[{ text: "Открыть подарки", web_app: { url: APP + "?v=tree" } }]] } });
    if (r?.ok) sent++;
    await new Promise((res) => setTimeout(res, 60));
  }
  return json({ ok: true, sent });
}

// a snowball, a high five, a toast: one message per pair in 6 hours, only when the app was closed
async function pokeNotify(req: Request, body: any) {
  const jwt = (req.headers.get("Authorization") || "").replace(/^Bearer\s+/i, "");
  const { data: { user } } = await admin.auth.getUser(jwt);
  if (!user || typeof body.id !== "string") return json({ error: "Нужно войти" }, 401);
  const { data: p } = await admin.from("pokes").select("*").eq("id", body.id).maybeSingle();
  if (!p || p.from_id !== user.id || p.notified_at || Date.now() - new Date(p.created_at).getTime() > 60000) return json({ ok: true, sent: 0 });
  await new Promise((r) => setTimeout(r, 8000));
  const { data: recent } = await admin.from("pokes").select("id").eq("from_id", p.from_id).eq("to_id", p.to_id).gte("notified_at", new Date(Date.now() - 6 * 3600 * 1000).toISOString()).limit(1);
  if (recent?.length) return json({ ok: true, sent: 0 });
  const { data: mine } = await admin.from("pokes").update({ notified_at: new Date().toISOString() }).eq("id", p.id).is("seen_at", null).is("notified_at", null).select("id");
  if (!mine?.length) return json({ ok: true, sent: 0 });
  const [{ data: to }, { data: from }] = await Promise.all([
    admin.from("profiles").select("tg_id").eq("id", p.to_id).maybeSingle(),
    admin.from("profiles").select("nick").eq("id", p.from_id).maybeSingle(),
  ]);
  if (!to?.tg_id) return json({ ok: true, sent: 0 });
  const n = from?.nick || "Дачник";
  const text = p.kind === "snow" ? `В тебя летит снежок. Кидает ${n}` : p.kind === "five" ? `${n} ждёт от тебя «дай пять»` : `${n} поднимает кокос за тебя`;
  await tgApi("sendMessage", { chat_id: to.tg_id, text, reply_markup: { inline_keyboard: [[{ text: "Ответить в DACHA", web_app: { url: APP } }]] } });
  return json({ ok: true, sent: 1 });
}

// one throw at many people (called from the database with the cron key): the pokes are already there, each gets one message
async function pokeBlast(body: any) {
  const { data: k } = await admin.from("app_secrets").select("value").eq("name", "cron_key").maybeSingle();
  if (!k?.value || body.key !== k.value) return json({ error: "no" }, 403);
  const ids = (Array.isArray(body.ids) ? body.ids : []).filter((x: unknown) => typeof x === "string").slice(0, 100), text = String(body.text || "").trim().slice(0, 500);
  if (!ids.length || !text) return json({ error: "empty" }, 400);
  let sent = 0; const failed: any[] = [];
  for (const id of ids) {
    const { data: mine } = await admin.from("pokes").update({ notified_at: new Date().toISOString() }).eq("id", id).is("notified_at", null).select("to_id");
    if (!mine?.length) continue;
    const { data: to } = await admin.from("profiles").select("nick, tg_id").eq("id", mine[0].to_id).maybeSingle();
    const r: any = to?.tg_id ? await tgApi("sendMessage", { chat_id: to.tg_id, text, reply_markup: { inline_keyboard: [[{ text: "Кинуть в ответ", web_app: { url: APP } }]] } }) : null;
    if (r?.ok) sent++; else failed.push({ nick: to?.nick, why: r?.description || "no telegram" });
    await new Promise((res) => setTimeout(res, 60));
  }
  return json({ ok: true, sent, failed });
}

// Dacha Coins: a gift of coins or of PREMIUM bought with coins → the receiver gets a message in the bot
async function coinNotify(req: Request, body: any) {
  const jwt = (req.headers.get("Authorization") || "").replace(/^Bearer\s+/i, "");
  const { data: { user } } = await admin.auth.getUser(jwt);
  if (!user) return json({ error: "Нужно войти" }, 401);
  const since = new Date(Date.now() - 2 * 60 * 1000).toISOString();
  let q = admin.from("coin_tx").select("id, user_id, peer_id, amount, kind, item, note").is("notified_at", null).gte("created_at", since);
  if (typeof body.tx === "string") q = q.eq("id", body.tx).eq("kind", "gift_in").eq("peer_id", user.id);
  else if (typeof body.premium_to === "string") q = q.eq("user_id", user.id).eq("kind", "buy").eq("item", "premium").eq("peer_id", body.premium_to);
  else if (typeof body.adjust_to === "string") q = q.eq("user_id", body.adjust_to).eq("kind", "adjust").gt("amount", 0);
  else return json({ ok: true, sent: 0 });
  const { data: t } = await q.order("created_at", { ascending: false }).limit(1).maybeSingle();
  if (!t) return json({ ok: true, sent: 0 });
  await admin.from("coin_tx").update({ notified_at: new Date().toISOString() }).eq("id", t.id);
  const toId = t.kind === "buy" ? t.peer_id : t.user_id;
  const [{ data: to }, { data: from }] = await Promise.all([
    admin.from("profiles").select("tg_id").eq("id", toId).maybeSingle(),
    admin.from("profiles").select("nick").eq("id", user.id).maybeSingle(),
  ]);
  if (!to?.tg_id) return json({ ok: true, sent: 0 });
  const who = escHtml(from?.nick || "дачник");
  const n = Number(t.amount).toLocaleString("ru-RU");
  const w = (k: number) => { const a = Math.abs(k) % 100, b = a % 10; return a > 10 && a < 20 ? "монет" : b === 1 ? "монета" : b >= 2 && b <= 4 ? "монеты" : "монет"; };
  const note = t.note ? `\n«${escHtml(String(t.note))}»` : "";
  // подарили вещь: сумма ноль, что именно — в item
  const it = String(t.item || ""), what = it.startsWith("veh_w_") ? "вещь для Dacha World" : it.startsWith("veh_") ? "транспорт для Dacha World" : it.startsWith("frame_") ? "рамку для портрета" : it.startsWith("title_") ? "титул" : it.startsWith("cover_") ? "обложку для странички" : "чехол для телефона";
  const thing = t.kind === "gift_in" && !t.amount;
  const text = thing
    ? `<b>Тебе подарок</b>\n${who} дарит тебе ${what}${note}\n\nПодарок уже у тебя в приложении.`
    : t.kind === "gift_in"
    ? `<b>+${n} Dacha Coins</b>\n${who} передаёт тебе ${n} ${w(t.amount)}${note}\n\nМонеты уже на твоём счету.`
    : t.kind === "adjust"
    ? `<b>+${n} Dacha Coins</b>\nНачисление от DACHA${note}\n\nМонеты уже на твоём счету.`
    : `<b>Тебе подарили DACHA PREMIUM</b>\n${who} дарит тебе месяц PREMIUM и 50 помидоров.`;
  await tgApi("sendMessage", { chat_id: to.tg_id, text, parse_mode: "HTML", reply_markup: { inline_keyboard: [[{ text: t.kind === "buy" || thing ? "Открыть DACHA" : "Мои Dacha Coins", web_app: { url: thing ? APP : APP + (APP.includes("?") ? "&" : "?") + "v=coins" } }]] } });
  return json({ ok: true, sent: 1 });
}

async function walletNotify(req: Request, body: any) {
  const jwt = (req.headers.get("Authorization") || "").replace(/^Bearer\s+/i, "");
  const { data: { user } } = await admin.auth.getUser(jwt);
  if (!user) return json({ error: "Нужно войти" }, 401);
  const ids = (Array.isArray(body.tx) ? body.tx : [body.tx]).filter((x: unknown) => typeof x === "string").slice(0, 5);
  let sent = 0;
  for (const id of ids) {
    const { data: t } = await admin.from("wallet_tx").select("id,user_id,amount,method,purpose,currency,status,peer_id,note,decided_at,notified_at").eq("id", id).maybeSingle();
    if (!t || t.status !== "confirmed" || t.notified_at) continue;
    if (t.amount <= 0 && t.purpose !== "withdraw") continue;
    if (!t.decided_at || Date.now() - new Date(t.decided_at).getTime() > 15 * 60 * 1000) continue;
    const { data: to } = await admin.from("profiles").select("tg_id").eq("id", t.user_id).maybeSingle();
    if (!to?.tg_id) continue;
    let text = "";
    if (t.purpose === "withdraw") {
      text = `💸 Вывод ${-t.amount} ฿ выполнен. Деньги отправлены: ${t.note || "как ты просил"}.`;
    } else if (t.purpose === "premium") {
      text = "◆ DACHA PREMIUM включён на месяц!\nБез рекламы, своя иконка, +200 ฿ на счёт и 50 🍅.";
    } else if (t.method === "transfer") {
      const { data: from } = await admin.from("profiles").select("nick,tg_username").eq("id", t.peer_id).maybeSingle();
      const msg = String(t.note || "").trim();
      text = `💸 ${from?.nick || "Дачник"}${from?.tg_username ? " (@" + from.tg_username + ")" : ""} перевёл тебе ${t.amount} ฿ на счёт DACHA.`
        + (msg && !msg.startsWith("Перевод от ") ? `

💬 «${msg}»` : "");
    } else if (t.method === "adjust") {
      text = `💸 На твой счёт DACHA пришло ${t.amount} ฿${t.note ? " · " + t.note : ""}.`;
    } else if (t.purpose === "gamepay") {
      text = `✅ Ведущий отметил: игра оплачена (${t.amount} ฿).`;
    } else {
      text = `✅ Оплата подтверждена: +${t.amount} ฿ на твой счёт DACHA.`;
    }
    await admin.from("wallet_tx").update({ notified_at: new Date().toISOString() }).eq("id", t.id);
    await tgApi("sendMessage", { chat_id: to.tg_id, text, reply_markup: { inline_keyboard: [[{ text: "Открыть баланс", web_app: { url: APP + "?v=pay" } }]] } });
    sent++;
  }
  return json({ ok: true, sent });
}

// birthday from the Telegram profile (if the person shows it); a date set by hand is kept
async function syncBirthday(userId: string, tgId: number) {
  const r: any = await tgApi("getChat", { chat_id: tgId });
  const b = r?.result?.birthdate;
  if (!b?.day || !b?.month) return;
  await admin.from("profiles").update({ birth_day: b.day, birth_month: b.month, birth_year: b.year ?? null, birth_src: "tg" }).eq("id", userId).or("birth_src.is.null,birth_src.eq.tg");
}

// ---------- community events: submitted → @tivishka approves → subscribers get it with "✋ Я буду" ----------
const DOWS = ["вс", "пн", "вт", "ср", "чт", "пт", "сб"], MONS = ["января", "февраля", "марта", "апреля", "мая", "июня", "июля", "августа", "сентября", "октября", "ноября", "декабря"];
const ruDay = (iso: string) => { const [y, m, d] = iso.split("-").map(Number); const w = new Date(Date.UTC(y, m - 1, d)).getUTCDay(); return `${DOWS[w]}, ${d} ${MONS[m - 1]}`; };
const bkkToday = () => new Intl.DateTimeFormat("en-CA", { timeZone: "Asia/Bangkok" }).format(new Date());
const nextDay = (ev: any) => { if (!ev.weekly) return ev.day; let d = ev.day; const t = bkkToday(), off = ev.skip || []; while (d < t || off.includes(d)) { const [y, m, dd] = d.split("-").map(Number); d = new Date(Date.UTC(y, m - 1, dd + 7)).toISOString().slice(0, 10); } return d; };
async function ceventText(ev: any) {
  const links = Array.isArray(ev.links) ? ev.links : [];
  return (ev.kind === "trip" ? "🧭 Поездка\n" : "") + (await ceventTextBase(ev)) + (links.length ? "\n\n" + links.map((l: any) => `🔗 ${l.label ? l.label + ": " : ""}${l.url}`).join("\n") : "");
}
async function ceventTextBase(ev: any) {
  const { data: org } = await admin.from("profiles").select("nick,tg_username").eq("id", ev.created_by).maybeSingle();
  let place = ev.place || "";
  if (ev.place_id) { const { data: pl } = await admin.from("places").select("name").eq("id", ev.place_id).maybeSingle(); place = pl?.name || place; }
  return `${ev.emoji || "✨"} ${ev.title}\n${ruDay(nextDay(ev))} · ${String(ev.start_time).slice(0, 5)}${ev.weekly ? " · каждую неделю" : ""}\n${place ? "📍 " + place + "\n" : ""}${ev.price ? "Цена: " + ev.price + " ฿" : "Бесплатно"}\nОрганизатор: ${org?.nick || "дачник"}${org?.tg_username ? " (@" + org.tg_username + ")" : ""}${ev.description ? "\n\n" + ev.description : ""}`;
}
// ивент отменили: тем, кто был записан, одно сообщение. Список собрала база (so_cancel), второй раз он не уходит
async function eventOff(req: Request, body: any) {
  const jwt = (req.headers.get("Authorization") || "").replace(/^Bearer\s+/i, "");
  const { data: { user } } = await admin.auth.getUser(jwt);
  if (!user || typeof body.id !== "string") return json({ error: "Нужно войти" }, 401);
  const { data: o } = await admin.from("so_off").update({ told_at: new Date().toISOString() }).eq("id", body.id).eq("by_", user.id).is("told_at", null).gte("created_at", new Date(Date.now() - 10 * 60 * 1000).toISOString()).select("*").maybeSingle();
  if (!o) return json({ ok: true, sent: 0 });
  const L = (Array.isArray(o.users) ? o.users : []).slice(0, 300) as { u: string; d: string }[];
  const { data: ps } = await admin.from("profiles").select("id,tg_id").in("id", L.map((x) => x.u));
  let sent = 0;
  for (const p of (ps || []) as any[]) {
    if (!p.tg_id || (p.tg_id >= 990000000 && p.tg_id <= 990000099)) continue;
    const d = L.find((x) => x.u === p.id)?.d; if (!d) continue;
    const r: any = await tgApi("sendMessage", { chat_id: p.tg_id, text: `Не состоится: ${o.title}\n${ruDay(d)}, ${hhmm(o.time_)}${o.whole ? "\n\nСледующих дат тоже не будет." : ""}\n\nЗапись снята. Посмотри, что ещё будет на даче.`,
      reply_markup: { inline_keyboard: [[{ text: "Все ивенты", web_app: { url: APP + "?v=plans" } }]] } });
    if (r?.ok) sent++;
    await new Promise((res) => setTimeout(res, 45));
  }
  return json({ ok: true, sent });
}
async function ownerTg() { const { data } = await admin.from("profiles").select("tg_id").ilike("tg_username", "tivishka").maybeSingle(); return data?.tg_id || null; }
async function ceventSubmitted(req: Request, body: any) {
  const jwt = (req.headers.get("Authorization") || "").replace(/^Bearer\s+/i, "");
  const { data: { user } } = await admin.auth.getUser(jwt);
  if (!user) return json({ error: "Нужно войти" }, 401);
  const { data: ev } = await admin.from("cevents").select("*").eq("id", body.id).eq("created_by", user.id).eq("status", "pending").maybeSingle();
  if (!ev) return json({ ok: false });
  const own = await ownerTg(); if (!own) return json({ ok: false });
  await tgApi("sendMessage", { chat_id: own, text: "🆕 Новый ивент на проверку\n\n" + await ceventText(ev),
    reply_markup: { inline_keyboard: [[{ text: "✅ Одобрить", callback_data: `ce:ok:${ev.id}` }, { text: "❌ Отклонить", callback_data: `ce:no:${ev.id}` }]] } });
  return json({ ok: true });
}
async function decideCevent(id: string, ok: boolean, silent = false) {
  const { data: ev } = await admin.from("cevents").select("*").eq("id", id).maybeSingle();
  if (!ev || ev.status !== "pending") return { ok: false, why: ev ? "уже решено" : "нет такого" };
  await admin.from("cevents").update({ status: ok ? "approved" : "rejected", decided_at: new Date().toISOString() }).eq("id", id);
  const { data: org } = await admin.from("profiles").select("tg_id").eq("id", ev.created_by).maybeSingle();
  const own = await ownerTg();
  if (org?.tg_id && org.tg_id !== own) await tgApi("sendMessage", { chat_id: org.tg_id, text: ok ? `✅ Твой ивент «${ev.title}» одобрен и разослан дачникам. Кто записался — видно в приложении.` : `❌ Ивент «${ev.title}» не прошёл проверку. Поправь и создай заново.`,
    reply_markup: { inline_keyboard: [[{ text: "Открыть DACHA", web_app: { url: APP + "?v=cevent&e=" + id } }]] } });
  let sent = 0;
  const sentMsgs: { chat_id: number; message_id: number; caption: boolean }[] = [];
  if (ok && !silent) {
    const text = "✨ Новый ивент на даче\n\n" + await ceventText(ev);
    const day = nextDay(ev);
    const { data: people } = await admin.from("profiles").select("id,tg_id").not("tg_id", "is", null).or("notify_all.eq.true,notify_kinds.cs.{community}");
    const { data: bl } = await admin.rpc("blocked_ids"); const blocked = new Set((bl || []).map((x: any) => typeof x === "string" ? x : x.blocked_ids));
    const wBase = WIDGETS_ON ? await eventBase("community", id, day) : null, wGoing = wBase ? await eventGoing(wBase) : [];
    for (const r of people || []) {
      if (blocked.has(r.id)) continue;
      if (r.tg_id >= 990000000 && r.tg_id <= 990000099) continue;
      // the words stay an ordinary message, the card with "Я буду" follows; no card -> the old button under the text
      const res: any = await tgApi("sendMessage", { chat_id: r.tg_id, text, reply_markup: { inline_keyboard: [...(wBase ? [] : [[{ text: "✋ Я буду", callback_data: `cj:${id}:${day}` }]]), [{ text: "Открыть в приложении", web_app: { url: APP + "?v=cevent&e=" + id } }]] } });
      if (wBase && res.ok) {
        const wr: any = await sendWidget(r.tg_id, W_EVENT, eventState(wBase, wGoing, r.id), `${wBase.st.t} · ${wBase.st.d}`);
        if (widgetRefused(wr)) await tgApi("sendMessage", { chat_id: r.tg_id, text: `${wBase.st.t} · ${wBase.st.d}`, reply_markup: { inline_keyboard: [[{ text: "✋ Я буду", callback_data: `cj:${id}:${day}` }]] } });
      }
      if (res.ok) { sent++; if (res.result?.message_id) sentMsgs.push({ chat_id: r.tg_id, message_id: res.result.message_id, caption: false }); }
      await new Promise((r2) => setTimeout(r2, 45));
    }
    await admin.from("cevents").update({ announced_at: new Date().toISOString() }).eq("id", id);
    if (sentMsgs.length) {
      const { data: an } = await admin.from("announces").insert({ game: "community", event_id: id, text, has_media: false, created_by: ev.created_by }).select("id").single();
      for (let i = 0; an && i < sentMsgs.length; i += 500) await admin.from("announce_msgs").insert(sentMsgs.slice(i, i + 500).map((m) => ({ ...m, announce_id: an.id })));
    }
  }
  return { ok: true, sent };
}
async function ceventDecide(req: Request, body: any) {
  const me = await adminOf(req);
  if (!me) return json({ error: "Одобряет только @tivishka" }, 403);
  return json(await decideCevent(String(body.id || ""), !!body.ok, !!body.silent));
}
async function ceventCallback(cq: any) {
  const answer = (text: string, alert = false) => tgApi("answerCallbackQuery", { callback_query_id: cq.id, text, show_alert: alert });
  const [, how, id] = String(cq.data).split(":");
  const own = await ownerTg();
  if (!own || cq.from?.id !== own) return answer("Одобряет только @tivishka", true);
  const r: any = await decideCevent(id, how === "ok");
  if (!r.ok) return answer(r.why || "Не получилось", true);
  await answer(how === "ok" ? `Одобрено, разослано ${r.sent}` : "Отклонено");
  if (cq.message) await tgApi("editMessageReplyMarkup", { chat_id: cq.message.chat.id, message_id: cq.message.message_id, reply_markup: { inline_keyboard: [[{ text: how === "ok" ? `✅ Одобрено · разослано ${r.sent}` : "❌ Отклонено", callback_data: "noop" }]] } });
}
async function ceventJoin(cq: any) {
  const answer = (text: string, alert = false) => tgApi("answerCallbackQuery", { callback_query_id: cq.id, text, show_alert: alert });
  const [, id, day0] = String(cq.data).split(":");
  const { data: prof } = await admin.from("profiles").select("id,nick").eq("tg_id", cq.from?.id).maybeSingle();
  if (!prof) return answer("Сначала открой бота @dacha_play_game и нажми «Дача», потом жми «Я буду» ещё раз", true);
  const { data: ev } = await admin.from("cevents").select("*").eq("id", id).maybeSingle();
  if (!ev || ev.status !== "approved") return answer("Этот ивент уже недоступен", true);
  const day = day0 >= bkkToday() ? day0 : nextDay(ev);
  if ((ev.skip || []).includes(day)) return answer("В этот день ивента не будет", true);
  const { data: ex } = await admin.from("csignups").select("user_id").eq("event_id", id).eq("day", day).eq("user_id", prof.id).maybeSingle();
  if (ex) await answer("Ты уже записан ✓");
  else { const { error } = await admin.from("csignups").insert({ event_id: id, day, user_id: prof.id }); if (error) return answer(/blocked/.test(error.message) ? "Долг 1000 ฿ и больше — сначала пополни баланс в приложении" : "Не получилось, попробуй в приложении", true); await answer(`Записал тебя, ${prof.nick} ✓`); }
  const { count } = await admin.from("csignups").select("user_id", { count: "exact", head: true }).eq("event_id", id).eq("day", day);
  const kb = cq.message?.reply_markup?.inline_keyboard;
  if (kb && cq.message) await tgApi("editMessageReplyMarkup", { chat_id: cq.message.chat.id, message_id: cq.message.message_id, reply_markup: { inline_keyboard: kb.map((row: any[]) => row.map((b: any) => (b.callback_data === cq.data ? { ...b, text: `✋ Я буду · ${count ?? ""}`.trim() } : b))) } });
}

async function adminOf(req: Request) {
  const jwt = (req.headers.get("Authorization") || "").replace(/^Bearer\s+/i, "");
  const { data: { user } } = await admin.auth.getUser(jwt);
  if (!user) return null;
  const { data: me } = await admin.from("profiles").select("id,tg_id,tg_username").eq("id", user.id).maybeSingle();
  return (me?.tg_username || "").toLowerCase() === "tivishka" ? me : null;
}

async function pollCreate(req: Request, body: any) {
  const me = await adminOf(req);
  if (!me) return json({ error: "Опросы делает только @tivishka" }, 403);
  const question = String(body.question || "").trim().slice(0, 300);
  const options = (Array.isArray(body.options) ? body.options : []).map((o: unknown) => String(o || "").trim().slice(0, 40)).filter(Boolean).slice(0, 6);
  if (!question || options.length < 2) return json({ error: "Нужен вопрос и хотя бы два ответа" }, 400);
  let chats: number[];
  if (body.test) chats = [me.tg_id];
  else {
    const { data } = await admin.from("profiles").select("tg_id").not("tg_id", "is", null);
    chats = (data || []).map((r: any) => r.tg_id).filter((id: number) => !(id >= 990000000 && id <= 990000099));
  }
  const { data: p, error } = await admin.from("polls").insert({ question, options, created_by: me.id, test: !!body.test, total: chats.length }).select().single();
  if (error) return json({ error: error.message }, 500);
  const zero = Array(options.length).fill(0);
  let sent = 0;
  const failed: Record<string, number> = {};
  for (const chat of chats) {
    const r = await tgApi("sendMessage", { chat_id: chat, text: pollText(p, zero, null), parse_mode: "HTML", reply_markup: pollKeys(p, null) });
    if (r.ok) { sent++; await admin.from("poll_msgs").upsert({ poll_id: p.id, chat_id: chat, message_id: r.result.message_id }); }
    else {
      const why = r.description || "error"; failed[why] = (failed[why] || 0) + 1;
      if (r.error_code === 429) await new Promise((res) => setTimeout(res, (r.parameters?.retry_after || 2) * 1000));
    }
    await new Promise((res) => setTimeout(res, 45));
  }
  await admin.from("polls").update({ sent }).eq("id", p.id);
  return json({ id: p.id, sent, total: chats.length, failed });
}

// closing freezes the poll and turns every bot message into the final result
async function pollClose(req: Request, body: any) {
  if (!(await adminOf(req))) return json({ error: "Опросы закрывает только @tivishka" }, 403);
  const { data: p } = await admin.from("polls").update({ closed_at: new Date().toISOString() }).eq("id", body.poll_id).is("closed_at", null).select().maybeSingle();
  if (!p) return json({ error: "Опрос уже закрыт" }, 400);
  const counts = await tally(p.id, p.options.length);
  const [{ data: msgs }, { data: votes }] = await Promise.all([
    admin.from("poll_msgs").select("chat_id,message_id").eq("poll_id", p.id),
    admin.from("poll_votes").select("option,profiles(tg_id)").eq("poll_id", p.id),
  ]);
  const mineBy = new Map((votes || []).map((v: any) => [Number(v.profiles?.tg_id), v.option]));
  for (const m of msgs || []) {
    await tgApi("editMessageText", { chat_id: m.chat_id, message_id: m.message_id, text: pollText(p, counts, mineBy.get(Number(m.chat_id)) ?? null), parse_mode: "HTML", reply_markup: pollKeys(p, null) });
    await new Promise((res) => setTimeout(res, 45));
  }
  return json({ ok: true, counts });
}

async function pollVote(cq: any) {
  const [, pollId, idx] = String(cq.data).split(":");
  const i = Number(idx);
  const answer = (text: string) => tgApi("answerCallbackQuery", { callback_query_id: cq.id, text });
  const { data: p } = await admin.from("polls").select("*").eq("id", pollId).maybeSingle();
  if (!p) return answer("Опрос не найден");
  if (p.closed_at) return answer("Опрос уже закрыт");
  if (!(i >= 0 && i < p.options.length)) return answer("Нет такого ответа");
  const { data: prof } = await admin.from("profiles").select("id").eq("tg_id", cq.from.id).maybeSingle();
  if (!prof) return answer("Сначала нажми «Дача» в боте, чтобы попасть в список дачников");
  await admin.from("poll_votes").upsert({ poll_id: p.id, user_id: prof.id, option: i, voted_at: new Date().toISOString() });
  const counts = await tally(p.id, p.options.length);
  if (cq.message) {
    await tgApi("editMessageText", { chat_id: cq.message.chat.id, message_id: cq.message.message_id, text: pollText(p, counts, i), parse_mode: "HTML", reply_markup: pollKeys(p, i) });
  }
  return answer(`Записал: ${p.options[i]}`);
}

async function hook(req: Request) {
  if (req.headers.get("X-Telegram-Bot-Api-Secret-Token") !== HOOK_SECRET) return new Response("forbidden", { status: 401 });
  const upd = await req.json().catch(() => ({}));
  if (upd.widget_query) { try { await widgetQuery(upd.widget_query); } catch (x) { console.error("widget_query", x); try { await tgApi("answerWidgetQuery", { widget_query_id: upd.widget_query.id }); } catch { /* nothing to do */ } } return new Response("ok"); }
  if (upd.shared_widget_query) { await tgApi("answerWidgetQuery", { widget_query_id: upd.shared_widget_query.id }); return new Response("ok"); }
  if (upd.callback_query?.data?.startsWith("pv:")) { await pollVote(upd.callback_query); return new Response("ok"); }
  if (upd.my_chat_member) {
    const m = upd.my_chat_member, ch = m.chat || {}, st = m.new_chat_member?.status;
    if (ch.type !== "private") {
      await admin.from("bot_chats").upsert({ chat_id: ch.id, title: ch.title || "", type: ch.type, is_forum: !!ch.is_forum, status: st, added_at: new Date().toISOString() });
      const { data: own } = await admin.from("profiles").select("tg_id").ilike("tg_username", "tivishka").maybeSingle();
      if (own?.tg_id) await tgApi("sendMessage", { chat_id: own.tg_id, text: ["administrator", "member"].includes(st)
        ? `✅ Меня добавили в «${ch.title || ch.id}» (${st === "administrator" ? "админ" : "участник"}). Твои анонсы теперь будут дублироваться туда.${st === "member" && ch.type === "channel" ? " Для канала нужен статус администратора." : ""}`
        : `ℹ️ Меня убрали из «${ch.title || ch.id}».` });
    }
    return new Response("ok");
  }
  if (upd.callback_query?.data?.startsWith("ce:")) { await ceventCallback(upd.callback_query); return new Response("ok"); }
  if (upd.callback_query?.data?.startsWith("cj:")) { await ceventJoin(upd.callback_query); return new Response("ok"); }
  if (upd.callback_query?.data === "noop") { await tgApi("answerCallbackQuery", { callback_query_id: upd.callback_query.id }); return new Response("ok"); }
  if (upd.callback_query?.data?.startsWith("j:")) { await joinFromButton(upd.callback_query); return new Response("ok"); }
  if (upd.callback_query?.data?.startsWith("p:")) { await plusFromButton(upd.callback_query); return new Response("ok"); }
  if (upd.callback_query?.data?.startsWith("wi:")) { await inviteCallback(upd.callback_query); return new Response("ok"); }
  // live location shared with the bot keeps the map fresh even when the app is closed
  const loc = (upd.edited_message || upd.message);
  if (loc?.chat?.type === "private" && loc.location) {
    const { data: who } = await admin.from("profiles").select("id").eq("tg_id", loc.from?.id).maybeSingle();
    if (who) {
      const { data: had } = await admin.from("world_presence").select("status, emoji").eq("user_id", who.id).maybeSingle();
      await admin.from("world_presence").upsert({ user_id: who.id, lat: loc.location.latitude, lng: loc.location.longitude, visible: true, status: had?.status ?? null, emoji: had?.emoji ?? null, updated_at: new Date().toISOString() });
      if (upd.message) {
        const t = new Date().toLocaleTimeString("ru-RU", { hour: "2-digit", minute: "2-digit", timeZone: "Asia/Bangkok" });
        await tgApi("sendMessage", { chat_id: loc.chat.id, reply_markup: { remove_keyboard: true },
          text: loc.location.live_period ? `✅ Трансляция включена — ты на карте DACHA, точка двигается сама.` : `✅ Готово! Ты на карте DACHA (обновлено в ${t}).` });
        await tgApi("sendMessage", { chat_id: loc.chat.id, text: "Открыть карту:", reply_markup: { inline_keyboard: [[{ text: "🗺 Карта дачников", web_app: { url: APP + "?v=map" } }]] } });
      }
    } else if (upd.message) await tgApi("sendMessage", { chat_id: loc.chat.id, text: "Сначала открой DACHA кнопкой «Дача», потом пришли геопозицию ещё раз." });
    return new Response("ok");
  }
  const msg = upd.message;
  if (msg?.chat?.type === "private" && msg.reply_to_message && await dmFromTelegram(msg)) return new Response("ok");
  if (msg?.chat?.type === "private") {
    await tgApi("sendMessage", {
      chat_id: msg.chat.id,
      text: "DACHA — дом вдали от дома\n\nНовое: Dacha Coins — монеты дачи. Они копятся сами за игры, ивенты, новые уровни и места в рейтинге. Трать их на PREMIUM, помидоры, рамки и титулы или дари друзьям.\n\nНажми «Дача» и попадёшь в расписание ближайших ивентов, рейтинги и профили друзей. Когда ведущий мафии раздаст роли, карта придёт сюда.",
      reply_markup: { inline_keyboard: [[{ text: "Дача", web_app: { url: APP } }], [{ text: "Мои Dacha Coins", web_app: { url: APP + "?v=coins" } }]] },
    });
  }
  return new Response("ok");
}

Deno.serve(async (req) => {
  if (req.method === "OPTIONS") return new Response("ok", { headers: cors });
  if (req.method !== "POST") return json({ error: "POST only" }, 405);
  if (new URL(req.url).searchParams.has("hook")) return hook(req);
  const body = await req.json().catch(() => ({}));
  if (body.action === "auth") return auth(body.initData);
  if (body.action === "notify") return notify(req, body.game_id);
  if (body.action === "broadcast") return broadcast(req, body);
  if (body.action === "announce_list") return announceList(req, body);
  if (body.action === "announce_edit") return announceEdit(req, body);
  if (body.action === "announce_delete") return announceDelete(req, body);
  if (body.action === "premium_notify") return premiumNotify(req, body);
  if (body.action === "fund_notify") return fundNotify(req, body);
  if (body.action === "cevent_submitted") return ceventSubmitted(req, body);
  if (body.action === "cevent_decide") return ceventDecide(req, body);
  if (body.action === "event_off") return eventOff(req, body);
  if (body.action === "wallet_notify") return walletNotify(req, body);
  if (body.action === "tomato_notify") return tomatoNotify(req, body);
  if (body.action === "coin_notify") return coinNotify(req, body);
  if (body.action === "phone_notify") return phoneNotify(req, body);
  if (body.action === "poke_notify") return pokeNotify(req, body);
  if (body.action === "poke_blast") return pokeBlast(body);
  if (body.action === "tree_gift_notify") return treeGiftNotify(req, body);
  if (body.action === "tree_open_notify") return treeOpenNotify(body);
  if (body.action === "world_invite") return worldInvite(req, body);
  if (body.action === "invite_cleanup") return inviteCleanup(body);
  if (body.action === "invite_answered") return inviteAnswered(req, body);
  if (body.action === "game_answered") return gameAnswered(req, body);
  if (body.action === "dm_notify") return dmNotify(req, body);
  if (body.action === "chat_notify") return chatNotify(req, body);
  if (body.action === "live_hint") {
    const jwt = (req.headers.get("Authorization") || "").replace(/^Bearer\s+/i, "");
    const { data: { user } } = await admin.auth.getUser(jwt);
    if (!user) return json({ error: "Нужно войти" }, 401);
    const { data: p } = await admin.from("profiles").select("tg_id").eq("id", user.id).maybeSingle();
    if (p?.tg_id) await tgApi("sendMessage", { chat_id: p.tg_id, text: `📍 Ты на карте DACHA!

Чтобы точка обновлялась сама, даже когда приложение закрыто:
📎 → Геопозиция → «Транслировать геопозицию» → «Пока не выключу».

Или нажми кнопку ниже — отправит твоё место один раз.`,
      reply_markup: { keyboard: [[{ text: "📍 Отправить мою геопозицию", request_location: true }]], resize_keyboard: true, one_time_keyboard: true } });
    return json({ ok: true });
  }
  if (body.action === "poll") return pollCreate(req, body);
  if (body.action === "poll_close") return pollClose(req, body);
  return json({ error: "unknown action" }, 400);
});
