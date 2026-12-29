  // просто анонс: текст и, если хочется, картинка или видео. Без игры и даты, уходит всем в бот и в группу
  const NW_DRAFT = "dachaMafia.news";
  const openNews = () => {
    if (!canGrant) return;
    let file = null, uploaded = "", busy = false, list = null, editing = null, all = false;
    const v = document.createElement("div"); v.className = "veil bank-veil";
    v.innerHTML = `<div class="bank mk-sheet nw" role="dialog" aria-modal="true" aria-label="Новый анонс">
      <div class="nw-h"><h2 class="h2">Новый анонс</h2><small>Придёт всем дачникам в бот и в группу DACHA</small>${stk("horn")}</div>
      <div class="nw-post"><div class="nw-pic" hidden><img alt="Картинка анонса" hidden><video controls playsinline preload="metadata" hidden></video><button type="button" data-nw="nopic">Убрать</button></div>
        <textarea id="nwText" maxlength="4000" aria-label="Текст анонса" placeholder="Что рассказать дачникам?"></textarea>
        <button class="nw-add" type="button" data-nw="pic"><svg viewBox="0 0 24 24" width="22" height="22" fill="currentColor" aria-hidden="true"><path fill-rule="evenodd" d="M6 4h12a3 3 0 0 1 3 3v10a3 3 0 0 1-3 3H6a3 3 0 0 1-3-3V7a3 3 0 0 1 3-3zm2.2 3.2a1.9 1.9 0 1 0 0 3.8 1.9 1.9 0 0 0 0-3.8zM5.6 17.4h12.8c.6 0 .9-.7.5-1.2l-3.6-4.6a.7.7 0 0 0-1.1 0l-2.7 3.4-1.4-1.7a.7.7 0 0 0-1.1 0l-3.7 3a.7.7 0 0 0 .5 1.1z"/></svg><span>Добавить картинку или видео</span></button></div>
      <input type="file" id="nwFile" accept="image/png,image/jpeg,image/webp,video/mp4,video/quicktime,video/webm" hidden>
      <p class="err" id="nwErr" role="alert"></p>
      <button class="nw-go" type="button" data-nw="all">Отправить всем</button>
      <button class="nw-me" type="button" data-nw="test">Сначала прислать себе</button>
      <div id="nwSent"></div>
      <button class="bank-x" type="button" data-nw="close" aria-label="Закрыть">×</button></div>`;
    const q = (x) => v.querySelector(x), ta = q("#nwText"), err = q("#nwErr");
    try { ta.value = localStorage.getItem(NW_DRAFT) || ""; } catch {}
    const grow = () => { ta.style.height = "auto"; ta.style.height = Math.min(360, Math.max(120, ta.scrollHeight)) + "px"; };
    ta.addEventListener("input", () => { grow(); err.textContent = ""; try { localStorage.setItem(NW_DRAFT, ta.value); } catch {} });
    const drawPic = () => {
      const img = q(".nw-pic img"), vid = q(".nw-pic video"), isVid = !!file && file.type.startsWith("video/");
      [img, vid].forEach((x) => { if (x.src) URL.revokeObjectURL(x.src); x.removeAttribute("src"); x.hidden = true; }); vid.load();
      if (file) { const x = isVid ? vid : img; x.src = URL.createObjectURL(file); x.hidden = false; }
      q(".nw-pic").hidden = !file; q(".nw-add span").textContent = file ? "Заменить" : "Добавить картинку или видео";
    };
    const take = async (f0) => {
      if (!f0) return; const f = await shrinkImage(f0), isVid = f.type.startsWith("video/");
      if (!isVid && !/^image\/(png|jpeg|webp)$/.test(f.type)) return toast("Подойдёт картинка JPG, PNG, WebP или видео");
      if (f.size > (isVid ? 20 : 8) * 1048576) return toast(isVid ? "Видео больше 20 МБ, выбери покороче" : "Картинка больше 8 МБ");
      file = f; uploaded = ""; err.textContent = ""; drawPic();
    };
    q("#nwFile").addEventListener("change", (e) => { const f = e.target.files[0]; e.target.value = ""; take(f); });
    v.addEventListener("paste", (e) => { const it = [...(e.clipboardData?.items || [])].find((i) => i.type.startsWith("image/")); if (it) { e.preventDefault(); take(it.getAsFile()); } });
    v.addEventListener("dragover", (e) => e.preventDefault());
    v.addEventListener("drop", (e) => { e.preventDefault(); take(e.dataTransfer?.files?.[0]); });
    const drawSent = () => {
      const box = q("#nwSent"), L = list || []; if (!L.length) { box.innerHTML = ""; return; }
      box.innerHTML = `<div class="nw-sh">Уже отправлены</div>${(all ? L : L.slice(0, 3)).map((a) => a.id === editing
        ? `<div class="nw-row ed"><textarea id="nwEd" maxlength="${a.media ? 1024 : 4000}" aria-label="Новый текст">${esc(a.text || "")}</textarea><small>Новый текст заменит старый у всех, кому пришёл анонс</small><span class="nw-acts"><button type="button" data-nwsave="${a.id}">Обновить у всех</button><button type="button" data-nw="noedit">Не править</button></span></div>`
        : `<div class="nw-row"><b>${esc(String(a.text || "").split("\n").find((l) => l.trim()) || "Только картинка")}</b><small>${esc(annFmtAt(a.created_at))}${a.game === "news" ? "" : `, ${esc(annMeta(a.game).name.toLowerCase())}`}${a.edited_at ? ", исправлен" : ""}</small><span class="nw-acts"><button type="button" data-nwed="${a.id}">Изменить</button><button type="button" class="bad" data-nwrm="${a.id}">Удалить</button></span></div>`).join("")}${!all && L.length > 3 ? `<button class="nw-me" type="button" data-nw="more">Показать ещё ${L.length - 3}</button>` : ""}`;
    };
    const load = async () => { try { const { data } = await sb.functions.invoke("tg", { body: { action: "announce_list", game: "all" } }); list = data?.list || []; } catch { list = []; } drawSent(); };
    const send = async (test) => {
      if (busy) return; const text = ta.value.trim();
      const btn = q(`[data-nw="${test ? "test" : "all"}"]`), label = btn.textContent;
      busy = true; err.textContent = ""; btn.disabled = true; btn.textContent = "Отправляю…";
      try {
        const isVid = !!file && file.type.startsWith("video/");
        if (file && !uploaded) {
          const ext = { "image/jpeg": "jpg", "image/png": "png", "image/webp": "webp", "video/mp4": "mp4", "video/quicktime": "mov", "video/webm": "webm" }[file.type] || "bin", path = `a-${Date.now()}.${ext}`;
          const up = await sb.storage.from("announce").upload(path, file, { contentType: file.type, cacheControl: "31536000" });
          if (up.error) throw up.error;
          uploaded = sb.storage.from("announce").getPublicUrl(path).data.publicUrl;
        }
        const { data, error } = await sb.functions.invoke("tg", { body: { action: "broadcast", game: "news", text, photo_url: !isVid && uploaded || null, video_url: isVid && uploaded || null, test } });
        if (error || data?.error) throw new Error(data?.error || error.message);
        if (test) toast(data.sent ? "Анонс пришёл тебе в Telegram" : "Не дошло: открой чат с ботом и нажми Start");
        else { haptic("card"); toast(`Отправлено ${data.sent} из ${data.total}${data.group === "ok" ? " и в группу" : data.group ? `. В группу не ушло: ${data.group}` : ""}`); try { localStorage.removeItem(NW_DRAFT); } catch {} v.remove(); }
      } catch (x) { err.textContent = "Не получилось: " + humanErr(x); }
      finally { busy = false; btn.disabled = false; btn.textContent = label; }
    };
    v.addEventListener("click", async (e) => {
      if (e.target === v) { if (!busy) v.remove(); return; }
      const b = e.target.closest("button"); if (!b) return; const k = b.dataset.nw; haptic("tap");
      if (k === "close") return v.remove();
      if (k === "pic") return q("#nwFile").click();
      if (k === "nopic") { file = null; uploaded = ""; return drawPic(); }
      if (k === "more") { all = true; return drawSent(); }
      if (k === "noedit") { editing = null; return drawSent(); }
      if (k === "test" || k === "all") {
        if (!ta.value.trim() && !file) { err.textContent = "Напиши текст или добавь картинку"; return ta.focus(); }
        if (k === "test") return send(true);
        return sheet({ eyebrow: "Анонс", title: "Отправить всем дачникам?", text: "Анонс придёт каждому в бот и появится в группе DACHA.", ok: "Отправить", onOk: () => send(false) });
      }
      if (b.dataset.nwrm) return annRemove(list.find((x) => x.id === b.dataset.nwrm), load);
      if (b.dataset.nwed) { editing = b.dataset.nwed; drawSent(); return q("#nwEd")?.focus(); }
      if (b.dataset.nwsave && !busy) {
        const text = q("#nwEd").value.trim(); if (!text) return toast("Текст не может быть пустым");
        busy = true; b.disabled = true; b.textContent = "Обновляю…";
        try {
          const { data, error } = await sb.functions.invoke("tg", { body: { action: "announce_edit", id: b.dataset.nwsave, text } });
          if (error || data?.error) throw new Error(data?.error || error.message);
          toast(`Анонс обновлён: ${data.edited} из ${data.total}`); editing = null; await load();
        } catch (x) { toast("Не получилось: " + humanErr(x)); b.disabled = false; b.textContent = "Обновить у всех"; }
        finally { busy = false; }
      }
    });
    document.body.append(v); grow(); load();
  };
