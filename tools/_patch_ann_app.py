# 25.11: приложение — анонсы убираются в один тап, общий список «Анонсы», большая кнопка «создать и разослать»,
# свой ивент владельца сразу в календаре и анонсом всем.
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

patch("index.html", [
    # ---- CSS
    ('''.an-sent-row em { font-style: normal; font: 800 12px/1 var(--f-body); color: var(--u-blue, #0A3BFF); }''',
     '''.an-sent-row em { font-style: normal; font: 800 12px/1 var(--f-body); color: var(--u-blue, #0A3BFF); }
.an-sent-row { padding: 0 0 0 12px; }
.an-sent-main { display: grid; grid-template-columns: minmax(0, 1fr) auto; gap: 10px; align-items: center; min-width: 0; padding: 10px 0; border: 0; background: none; color: inherit; text-align: left; cursor: pointer; }
.an-sent-x { align-self: stretch; padding: 0 14px; border: 0; border-left: 1.5px solid var(--hair); background: none; font: 800 12px/1 var(--f-body); color: #D7263D; cursor: pointer; border-radius: 0 14px 14px 0; }
.an-sent-x:active { background: #FDECEE; }
.an-sent-k { font: 800 11px/1.2 var(--f-body); color: var(--muted); }
.al-edit { display: grid; gap: 8px; padding: 12px; border-radius: 14px; background: #fff; box-shadow: inset 0 0 0 2px var(--u-blue, #0A3BFF); }
.al-edit textarea { min-height: 150px; resize: vertical; font-weight: 600; }
.an-go-main { display: grid; grid-template-columns: 34px minmax(0, 1fr); gap: 12px; align-items: center; width: 100%; box-sizing: border-box; padding: 14px 16px; border: 0; border-radius: 18px; background: var(--u-blue, #0A3BFF); color: #fff; text-align: left; cursor: pointer; box-shadow: 0 6px 18px rgba(10, 59, 255, .22); }
.an-go-main:active { transform: translateY(1px); box-shadow: 0 3px 10px rgba(10, 59, 255, .22); }
.an-go-main:disabled { opacity: .6; }
.an-go-main svg { width: 30px; height: 30px; }
.an-go-main b { display: block; font: 800 16px/1.2 var(--f-body); }
.an-go-main small { display: block; margin-top: 2px; font: 600 12.5px/1.3 var(--f-body); opacity: .85; }
.an-go-main + .an-go-main.alt { margin-top: 8px; }
.an-go-main.alt { background: #fff; color: var(--u-ink, #0B1B4D); box-shadow: inset 0 0 0 2px var(--u-ink, #0B1B4D); }
.an-go { display: grid; gap: 10px; }
.ce-go.own { display: grid; gap: 8px; justify-items: center; }'''),
    # ---- removing an announcement: one shared confirm
    ('''  const openAnnounce = (preset) => {
    if (!isAnyHost()) return;''', '''  const annMeta = (g) => g === "community" ? { emoji: "✨", name: "Ивент" } : meta(g);
  const annFmtAt = (x) => new Date(x).toLocaleString("ru-RU", { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" });
  const annRow = (a, withGame) => `<div class="an-sent-row"><button type="button" class="an-sent-main" data-anedit="${a.id}"><span>${withGame ? `<small class="an-sent-k">${annMeta(a.game).emoji} ${esc(annMeta(a.game).name)}${a.day ? ` · ${a.game === "community" ? "ивент" : "игра"} ${esc(dayLabel(a.day))}` : ""}</small>` : ""}<b>${esc(annFmtAt(a.created_at))}${!withGame && a.day ? ` · игра ${esc(dayLabel(a.day))}` : ""}${a.edited_at ? " · исправлен" : ""}</b><small>${esc(String(a.text || "").split("\\n").find((l) => l.trim()) || "без текста").slice(0, 90)}</small></span><em>изменить</em></button><button type="button" class="an-sent-x" data-anrm="${a.id}" aria-label="Убрать анонс">убрать</button></div>`;
  // убрать анонс у всех; при желании — вместе с самой игрой или ивентом
  const annRemove = (a, done) => {
    if (!a) return;
    const run = async (drop) => {
      toast("Убираю анонс у всех…");
      try {
        const { data, error } = await sb.functions.invoke("tg", { body: { action: "announce_delete", id: a.id, drop_date: drop } });
        if (error || data?.error) throw new Error(data?.error || error.message);
        haptic("card");
        toast(`Анонс убран: удалён у ${data.removed}${data.struck ? `, у ${data.struck} помечен «снят»` : ""}${data.dateGone ? (a.game === "community" ? " · ивент убран" : " · игра убрана") : ""}`);
        if (drop) { if (a.game === "mafia") { ev.loaded = false; loadEvents().catch(() => {}); } else if (a.game === "community") loadCevents().catch(() => {}); else loadSports().catch(() => {}); }
        done?.();
      } catch (x) { toast("Не получилось: " + humanErr(x)); }
    };
    const opts = [{ label: "убрать анонс", cls: "red", run: () => run(false) }];
    if (a.event_id && a.game !== "fm") opts.push({ label: a.game === "community" ? "убрать анонс и сам ивент" : "убрать анонс и саму игру", cls: "ghost", run: () => run(true) });
    choose({ eyebrow: "Анонс", title: "Убрать анонс у всех?", text: `Пост исчезнет у всех, кому пришёл (${a.n}), и в группе. Посту старше двух суток Telegram удалить не даст — у него текст сменится на «Анонс снят», а кнопки пропадут.`, options: opts });
  };
  const openAnnounce = (preset) => {
    if (!isAnyHost()) return;'''),
    # the sheet's list: edit or remove
    ('''      box.innerHTML = sentList.length ? `<div class="an-sent"><span class="eyebrow">Уже разосланные · можно поправить текст</span>${sentList.map((a) => `<button type="button" class="an-sent-row" data-anedit="${a.id}"><span><b>${esc(fmtAt(a.created_at))}${a.day ? ` · игра ${esc(dayLabel(a.day))}` : ""}${a.edited_at ? " · исправлен" : ""}</b><small>${esc(String(a.text || "").split("\\n")[0].slice(0, 90) || "без текста")}</small></span><em>изменить</em></button>`).join("")}</div>` : "";''',
     '''      box.innerHTML = sentList.length ? `<div class="an-sent"><span class="eyebrow">Уже разосланные · поправить или убрать</span>${sentList.map((a) => annRow(a, false)).join("")}</div>` : "";'''),
    ('''      const ae = e.target.closest("[data-anedit]");
      if (ae) { haptic("tap"); return setEdit(sentList.find((x) => x.id === ae.dataset.anedit)); }''',
     '''      const ar = e.target.closest("[data-anrm]");
      if (ar) { haptic("tap"); return annRemove(sentList.find((x) => x.id === ar.dataset.anrm), loadSent); }
      const ae = e.target.closest("[data-anedit]");
      if (ae) { haptic("tap"); return setEdit(sentList.find((x) => x.id === ae.dataset.anedit)); }'''),
    # the main action: one big button — the game and the post together
    ('''      <div class="row-btns an-send" style="justify-content:flex-start"><button class="pill sm ghost" type="button" data-an="test">отправить себе</button><button class="pill sm" type="button" data-an="all">разослать всем</button><button class="pill sm ghost" type="button" data-an="save">сохранить без рассылки</button><button class="linkish" type="button" data-an="close">закрыть</button></div>''',
     '''      <div class="an-go an-send"><button class="an-go-main" type="button" data-an="all">${MK_IC.ann}<span><b id="anGoT">Создать игру и разослать анонс</b><small id="anGoS">игра появится в календаре, пост придёт всем в боте</small></span></button>
        <div class="row-btns" style="justify-content:flex-start"><button class="pill sm ghost" type="button" data-an="test">отправить себе</button><button class="pill sm ghost" type="button" data-an="save">только игра, без анонса</button><button class="linkish" type="button" data-an="close">закрыть</button></div></div>'''),
    ('''        <p class="bio-meta" style="margin:0">${ex ? "В этот день игра уже есть — при рассылке обновим её время, цену и место." : "Новая игра появится в календаре, когда разошлёшь анонс."} Кнопка «✋ Я буду» сразу запишет на неё.</p>`;
      drawHost();''', '''        <p class="bio-meta" style="margin:0">${ex ? "В этот день игра уже есть — при рассылке обновим её время, цену и место." : "Новая игра появится в календаре, когда разошлёшь анонс."} Кнопка «✋ Я буду» сразу запишет на неё.</p>`;
      const gt = v.querySelector("#anGoT"), gs = v.querySelector("#anGoS");
      if (gt) { gt.textContent = ex ? "Обновить игру и разослать анонс" : "Создать игру и разослать анонс"; gs.textContent = ex ? "время, цена и место обновятся, пост придёт всем в боте" : "игра появится в календаре, пост придёт всем в боте"; }
      drawHost();'''),
    ('''      const btn = v.querySelector(`[data-an="${test ? "test" : "all"}"]`), label = btn.textContent;''',
     '''      const btn = v.querySelector(`[data-an="${test ? "test" : "all"}"]`), label = btn.innerHTML;'''),
    ('''      finally { busy = false; btn.disabled = false; btn.textContent = label; }
    };
    v.addEventListener("click", (e) => {
      const gb = e.target.closest("[data-game]");''', '''      finally { busy = false; btn.disabled = false; btn.innerHTML = label; }
    };
    v.addEventListener("click", (e) => {
      const gb = e.target.closest("[data-game]");'''),
    # ---- every announcement in one list (the menu «Что делаем?»)
    ('''  /* ---------- polls through the bot: «кто за мафию?» (@tivishka only) ---------- */''',
     '''  // все разосланные анонсы за 30 дней: поправить текст у всех или убрать
  const openAnnList = () => {
    if (!isAnyHost()) return;
    let list = null, editing = null, busy = false;
    const v = document.createElement("div"); v.className = "veil bank-veil";
    const draw = () => {
      const sc = v.querySelector(".mk-sheet")?.scrollTop || 0;
      v.innerHTML = `<div class="bank mk-sheet" role="dialog" aria-modal="true" aria-label="Анонсы">
        <div class="ps-h"><h2 class="h2">Анонсы</h2></div>
        <div class="an-go">
          <button class="an-go-main" type="button" data-alnew="game">${MK_IC.ann}<span><b>Новый анонс игры</b><small>игра в календаре и пост всем в боте — сразу вместе</small></span></button>
          ${canGrant ? `<button class="an-go-main alt" type="button" data-alnew="ev">${MK_IC.ev}<span><b>Новый ивент с анонсом</b><small>встреча, поездка, вечеринка — в календаре и всем в боте</small></span></button>` : ""}
        </div>
        <span class="eyebrow" style="display:block;margin:16px 0 6px">Разосланные за 30 дней</span>
        ${list === null ? `<p class="bio-meta">Загружаю…</p>` : !list.length ? `<p class="bio-meta">Пока ни одного анонса. Новый — кнопкой выше.</p>` : `<div class="an-sent">${list.map((a) => a.id === editing ? `<div class="al-edit"><span class="an-sent-k">${annMeta(a.game).emoji} ${esc(annMeta(a.game).name)} · ${esc(annFmtAt(a.created_at))}</span><textarea class="field" id="alText" maxlength="4000">${esc(a.text || "")}</textarea><small class="bio-meta" style="margin:0">Новый текст заменит старый у всех, кому пришёл (${a.n})${a.media ? ". Под картинкой — до 1024 знаков" : ""}.</small><p class="err" id="alErr" role="alert"></p><div class="row-btns" style="justify-content:flex-start"><button class="pill sm" type="button" data-alsave>обновить у всех</button><button class="linkish" type="button" data-alno>не править</button></div></div>` : annRow(a, true)).join("")}</div>`}
        <button class="bank-x" type="button" data-close aria-label="Закрыть">×</button></div>`;
      const m = v.querySelector(".mk-sheet"); if (m) m.scrollTop = sc;
      if (editing) v.querySelector("#alText")?.focus();
    };
    const load = async () => { try { const { data } = await sb.functions.invoke("tg", { body: { action: "announce_list", game: "all" } }); list = data?.list || []; } catch { list = []; } draw(); };
    v.addEventListener("click", async (e) => {
      if (e.target === v || e.target.closest("[data-close]")) return v.remove();
      const nb = e.target.closest("[data-alnew]");
      if (nb) { haptic("tap"); v.remove(); return nb.dataset.alnew === "ev" ? openCevCreate() : openAnnounce(); }
      const ar = e.target.closest("[data-anrm]");
      if (ar) { haptic("tap"); return annRemove(list.find((x) => x.id === ar.dataset.anrm), load); }
      const ae = e.target.closest("[data-anedit]");
      if (ae) { haptic("tap"); editing = ae.dataset.anedit; return draw(); }
      if (e.target.closest("[data-alno]")) { editing = null; return draw(); }
      const sv = e.target.closest("[data-alsave]");
      if (sv && !busy) {
        const text = v.querySelector("#alText").value.trim(), err = v.querySelector("#alErr");
        if (!text) { err.textContent = "Текст не может быть пустым"; return; }
        busy = true; sv.disabled = true; sv.textContent = "обновляю…";
        try {
          const { data, error } = await sb.functions.invoke("tg", { body: { action: "announce_edit", id: editing, text } });
          if (error || data?.error) throw new Error(data?.error || error.message);
          haptic("card"); toast(`Анонс обновлён: ${data.edited} из ${data.total}`); editing = null; await load();
        } catch (x) { err.textContent = "Не получилось: " + humanErr(x); sv.disabled = false; sv.textContent = "обновить у всех"; }
        finally { busy = false; }
      }
    });
    document.body.append(v); draw(); load();
  };

  /* ---------- polls through the bot: «кто за мафию?» (@tivishka only) ---------- */'''),
    ('''      host ? ["ann", "Анонс игры", "мафия, волейбол, футбол, бункерные: дата в календаре и сообщение всем в боте — сразу вместе", () => openAnnounce()] : null,''',
     '''      host ? ["ann", "Анонс игры", "мафия, волейбол, футбол, бункерные: дата в календаре и сообщение всем в боте — сразу вместе", () => openAnnounce()] : null,
      host ? ["list", "Разосланные анонсы", "все анонсы за 30 дней: поправить текст или убрать у всех", () => openAnnList()] : null,'''),
    ('''    plus: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.600" stroke-linecap="round" aria-hidden="true"><path d="M12 5v14M5 12h14"/></svg>',''',
     '''    plus: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.600" stroke-linecap="round" aria-hidden="true"><path d="M12 5v14M5 12h14"/></svg>',
    list: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.100" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3.500" y="4" width="17" height="16" rx="3"/><path d="M7.500 9h9M7.500 12.500h9M7.500 16h5"/></svg>','''),
    # ---- the owner's own event: straight into the calendar, with the announcement or without
    ('''        <p class="ce-note">Бот проверит ивент и отправит @tivishka. После одобрения его увидят все, кто подписан на ивенты дачников.</p>
        <p class="err" id="ceErr" role="alert"></p>
        <div class="ce-go"><button class="pill wide" type="button" data-cesend>отправить на проверку</button></div></form>''',
     '''        ${canGrant ? `<p class="ce-note">Проверка не нужна: ивент сразу появится в календаре у всех.</p>` : `<p class="ce-note">Бот проверит ивент и отправит @tivishka. После одобрения его увидят все, кто подписан на ивенты дачников.</p>`}
        <p class="err" id="ceErr" role="alert"></p>
        ${canGrant ? `<div class="ce-go own"><button class="an-go-main" type="button" data-cesend="all">${MK_IC.ann}<span><b>${trip ? "Создать поездку и разослать анонс" : "Создать ивент и разослать анонс"}</b><small>сразу в календаре, пост придёт всем в боте с «✋ Я буду»</small></span></button><button class="linkish" type="button" data-cesend="quiet">создать без рассылки</button></div>` : `<div class="ce-go"><button class="pill wide" type="button" data-cesend>отправить на проверку</button></div>`}</form>'''),
    ('''          if (error) throw error;
          sb.functions.invoke("tg", { body: { action: "cevent_submitted", id } }).catch(() => {});
          haptic("card"); toast("Отправлено на проверку ✓ Бот напишет, когда одобрят"); v.remove();''',
     '''          if (error) throw error;
          if (canGrant) {
            const quiet = b.dataset.cesend === "quiet", main = v.querySelector('[data-cesend="all"]');
            if (main && !quiet) { main.disabled = true; main.querySelector("b").textContent = "Создаю и рассылаю…"; }
            const { data: d2, error: e2 } = await sb.functions.invoke("tg", { body: { action: "cevent_decide", id, ok: true, silent: quiet } });
            if (e2 || d2?.error || !d2?.ok) throw new Error(d2?.error || d2?.why || e2?.message || "не получилось одобрить");
            haptic("card"); toast(quiet ? "Ивент создан — он уже в календаре" : `Ивент создан и разослан: ${d2.sent}`); v.remove();
          } else {
            sb.functions.invoke("tg", { body: { action: "cevent_submitted", id } }).catch(() => {});
            haptic("card"); toast("Отправлено на проверку ✓ Бот напишет, когда одобрят"); v.remove();
          }'''),
])
