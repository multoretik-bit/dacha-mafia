  /* ========== 26.12 «Дачники»: кто что ведёт и у кого PREMIUM. Только владелец: видит, забирает, выдаёт ========== */
  const HB = [["mafia", "Мафия"], ["volley", "Волейбол"], ["foot", "Футбол"], ["bunker", "Бункерные"], ["pool", "Бильярд"], ["prem", "PREMIUM"]];
  const hbIds = (k) => (k === "mafia" ? people.filter((p) => p.is_host).sort((a, b) => (+b.hosted || 0) - (+a.hosted || 0)).map((p) => p.id)
    : k === "prem" ? [...premiumIds] : sp.hosts.filter((h) => h.sport === k).map((h) => h.user_id)).sort((a, b) => (a === me?.id) - (b === me?.id));
  const hbImg = (k) => `<img src="ui3/${k === "prem" ? "star" : k}.webp?v=1" alt="" draggable="false">`;
  function hbDraw() {
    let el = document.getElementById("hbBox"); const on = canGrant && !!me && u3On() && S.view === "crew" && crewTab !== "map" && sp.loaded && people.length;
    if (!on) { if (el) el.hidden = true; return; }
    if (!el) { el = document.createElement("div"); el.id = "hbBox"; el.className = "hb"; $("crewListBox").before(el);
      el.addEventListener("click", (e) => { const b = e.target.closest("[data-hb]"); if (b) { haptic("tap"); hbSheet(b.dataset.hb); } }); }
    el.hidden = false;
    const h = `<h2>Ведущие и PREMIUM</h2>${HB.map(([k, n]) => { const ids = hbIds(k);
      return `<button class="hb-r" type="button" data-hb="${k}">${hbImg(k)}<span><b>${n}</b><small>${ids.length ? ids.map((id) => id === me.id ? "ты" : esc(personOf(id).nick)).join(", ") : "Пока никому не выдано"}</small></span><em${ids.length ? "" : ' class="no"'}>${ids.length}</em></button>`; }).join("")}`;
    if (el.dataset.h !== h) { el.dataset.h = h; el.innerHTML = h; }
  }
  const hbSheet = (k) => {
    const name = HB.find((x) => x[0] === k)[1], prem = k === "prem", v = document.createElement("div"), until = new Map(); v.className = "veil bank-veil"; let busy = false;
    v.innerHTML = `<div class="bank hb-s" role="dialog" aria-modal="true" aria-label="${prem ? "У кого PREMIUM" : `Ведущие: ${name}`}"></div>`;
    const more = (id) => HB.filter(([q]) => q !== k && hbIds(q).includes(id)).map((x) => x[1]);
    const line = (id) => { const p = personOf(id), m = more(id), g = +p.hosted || 0;
      return [prem ? until.get(id) || "" : k === "mafia" ? (g ? `Проведено игр: ${g}` : "Пока без игр") : "", m.length ? `Ещё: ${m.join(", ")}` : ""].filter(Boolean).map(esc).join("<br>") || esc(tgLine(p) || ""); };
    const draw = () => { const ids = hbIds(k), sc = v.querySelector(".hb-l")?.scrollTop || 0;
      v.firstChild.innerHTML = `<div class="hb-h">${hbImg(k)}<div><h2>${name}</h2><p>${prem ? "У кого есть PREMIUM" : "Кто ведёт и раздаёт"}</p></div><button type="button" data-x aria-label="Закрыть">×</button></div>
        <div class="hb-l">${ids.length ? ids.map((id) => { const p = personOf(id), t = line(id); return `<div class="hb-p"><button class="hb-w" type="button" data-go="${id}">${avaP({ ...p, id })}<span><b>${esc(p.nick)}</b>${t ? `<small>${t}</small>` : ""}</span></button>${id === me.id && k === "mafia" ? '<span class="hb-me">Это ты</span>' : `<button class="hb-t" type="button" data-take="${id}" aria-label="Забрать: ${esc(p.nick)}">Забрать</button>`}</div>`; }).join("") : `<div class="hb-n">${prem ? "PREMIUM пока никому не выдан" : "Ведущих пока нет"}</div>`}</div>
        <button class="u3-all blue" type="button" data-add>${prem ? "Выдать PREMIUM" : "Добавить ведущего"}</button>`;
      v.querySelector(".hb-l").scrollTop = sc; };
    const set = async (id, on, to) => {
      if (busy) return; busy = true; v.querySelectorAll(".hb-t, [data-add]").forEach((b) => (b.disabled = true));
      const { error } = prem ? await sb.rpc("set_premium", { u: id, until: on ? to : null }) : k === "mafia" ? await sb.rpc("set_host", { u: id, on_: on }) : await sb.rpc("set_sport_host", { u: id, s: k, on_: on });
      busy = false; if (error) { draw(); return toast("Не получилось: " + humanErr(error)); }
      if (prem) { on ? premiumIds.add(id) : premiumIds.delete(id); await dates(); }
      else if (k === "mafia") people = people.map((p) => (p.id === id ? { ...p, is_host: on } : p));
      else { sp.hosts = sp.hosts.filter((h) => !(h.sport === k && h.user_id === id)); if (on) sp.hosts.push({ sport: k, user_id: id }); if (k === "bunker") SH.hosts = new Set(hbIds(k)); }
      haptic("ok"); draw(); hbDraw(); toast(`${personOf(id).nick}: ${name}, ${on ? "выдано" : "забрано"}`);
    };
    const dates = async () => { const ids = [...premiumIds]; if (!ids.length) return; const { data } = await sb.from("profiles").select("id, premium_until").in("id", ids);
      (data || []).forEach((r) => { if (r.premium_until) until.set(r.id, /infinity/i.test(String(r.premium_until)) ? "Навсегда" : `До ${new Date(r.premium_until).toLocaleDateString("ru-RU", { day: "numeric", month: "long", year: "numeric" })}`); }); };
    v.addEventListener("click", (e) => {
      if (e.target === v || e.target.closest("[data-x]")) return v.remove();
      const g = e.target.closest("[data-go]"); if (g) { haptic("tap"); v.remove(); return go("profile", g.dataset.go); }
      const t = e.target.closest("[data-take]");
      if (t) { const id = t.dataset.take, nick = personOf(id).nick; haptic("tap");
        return sheet({ eyebrow: prem ? "PREMIUM" : `Ведущий: ${name}`, title: prem ? `Забрать PREMIUM? ${nick}` : `Забрать права ведущего? ${nick}`,
          text: prem ? "PREMIUM закончится сразу. Вернуть можно здесь же." : k === "mafia" ? "Раздача карт, игры и отметки оплаты закроются сразу. Сыгранные игры и статистика останутся." : "Записи и результаты этой игры закроются для правок сразу. Сыгранное останется.",
          ok: "Забрать", okClass: "red", onOk: () => set(id, false) }); }
      if (e.target.closest("[data-add]")) { haptic("tap");
        pickPerson({ title: prem ? "Кому выдать PREMIUM?" : "Кто будет вести?", sub: name, exclude: hbIds(k), onPick: (id) => { if (!prem) return set(id, true);
          const m = new Date(); m.setMonth(m.getMonth() + 1);
          choose({ eyebrow: "PREMIUM", title: personOf(id).nick, text: "На какой срок выдать?", options: [{ label: "На месяц", run: () => set(id, true, m.toISOString()) }, { label: "Навсегда", run: () => set(id, true, "infinity") }] }); } }); }
    });
    draw(); document.body.append(v); if (prem) dates().then(() => v.isConnected && !busy && draw(), () => {});
  };
