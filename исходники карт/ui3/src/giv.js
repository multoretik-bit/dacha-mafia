
  /* ========== 24.12 розыгрыш LETO × DACHA: катание на e-foil. Плашка вверху главной, шаги, билет участника ========== */
  const GV_END = Date.parse("2027-01-01T00:00:00+07:00"), GV = { st: null, at: 0, away: {}, v: null, gl: null };
  const GV_LS = () => `dachaGiv.${me?.id || ""}`;
  const gvHas = (k) => !!GV.st?.mine?.includes(k);
  const gvCount = () => GV_STEPS.filter((s) => gvHas(s.k)).length;
  const gvLoad = async () => {
    if (!me || !sb) return; const id = me.id;
    if (!GV.st || GV.who !== id) { GV.who = id; try { GV.st = JSON.parse(localStorage.getItem(GV_LS()) || "null"); } catch { GV.st = null; } }
    const { data, error } = await sb.rpc("giv_state", { g: "efoil" }); if (error || !data || me?.id !== id) return;
    GV.st = data; GV.at = Date.now(); try { localStorage.setItem(GV_LS(), JSON.stringify(data)); } catch {}
  };
  const gvOpenUrl = (u) => { try { if (inTG && /^https:\/\/t\.me\//.test(u) && tg?.openTelegramLink) return tg.openTelegramLink(u); if (inTG && tg?.openLink) return tg.openLink(u); } catch {} window.open(u, "_blank"); };
  const GV_OK = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m5 12.500 4.500 4.500L19 7.500"/></svg>';
  const gvFinger = (x, y) => `<span class="gv-f" style="--fx:${x}px;--fy:${y}px"><svg viewBox="0 0 62 70"><path d="M16 9a7 7 0 0 1 14 0v21l1-3a6.500 6.500 0 0 1 12 2l.6 2a6.200 6.200 0 0 1 11.400 4c1 13-1 20-6 26-3 4-7 6-13 6-9 0-14-4-18-11L6.500 40.500a6.600 6.600 0 0 1 10-8.300z" fill="#fff" stroke="#0B1B4D" stroke-width="4" stroke-linejoin="round"/><path d="M31 30v9M43 32v8" fill="none" stroke="#0B1B4D" stroke-width="3.400" stroke-linecap="round"/><path d="M22 60h27v6H22z" fill="#0A3BFF" stroke="#0B1B4D" stroke-width="3.400" stroke-linejoin="round"/></svg></span><i style="--fx:${x}px;--fy:${y}px"></i>`;
  const gvTg = (ava, name, sub, a, b, body) => `<div class="gm"><div class="gm-h">${ava}<span><b>${name}</b><small>${sub}</small></span></div><div class="gm-m">${body}</div><div class="gm-t"><span>${a}</span><span>${b}</span></div></div>${gvFinger(132, 184)}`;
  const GV_LT = '<img src="giv/leto-ava.webp" alt="">';
  // порядок: сначала то, что делается одним касанием, карта в конце
  const GV_STEPS = [
    { k: "chat", t: "Вступи в чат «Дача Пхукет»", p: () => GV.st?.chat_url ? "Откроется чат. Нажми «Вступить» внизу экрана. Если уже там, сразу жми «Я уже в чате»." : "Если ты уже в чате, жми кнопку. Если нет, попроси ссылку у любого дачника.",
      url: () => GV.st?.chat_url, go: "Открыть чат", ok: "Я уже в чате",
      art: () => gvTg('<i><img src="logo-dacha-mini.webp?v=2" alt=""></i>', "Дача Пхукет", "чат", "Вступить", "Ты в чате", '<i class="gm-bb" style="top:14px"></i><i class="gm-bb" style="top:33px;right:96px"></i><i class="gm-bb r" style="top:58px"></i>') },
    { k: "party", t: "Приходи на Новый год Дачи", p: () => "31 декабря, там и выберем победителя. <b>Отметка бесплатная, но билет на вечеринку отдельно, от 6 000 ฿.</b>", go: "Я приду",
      art: () => `<div class="gm-ny"><div class="gm-tk"><div><b>Новый год на Пхукете</b><small>${nyGo.list.length ? `${plural(nyGo.list.length, "Идёт", "Идут", "Идут")} ${nyGo.list.length} ${plural(nyGo.list.length, "человек", "человека", "человек")}` : "Самый большой ивент Дачи"}</small></div><span>31<small>декабря</small></span></div></div>` },
    { k: "tgch", t: "Подпишись на канал LETO", p: () => "Откроется канал. Нажми «Подписаться» внизу экрана и вернись сюда.", url: () => "https://t.me/leto_finance", go: "Открыть канал", ok: "Подписка есть",
      art: () => gvTg(GV_LT, "LETO", "канал", "Подписаться", "Ты в канале", '<img class="cd" src="ads/leto-card.webp" alt="">') },
    { k: "post", t: "Поставь реакцию под постом", p: () => GV.st?.post_url ? "Откроется пост о розыгрыше. Нажми на любую реакцию под ним." : "Найди в чате «Дача Пхукет» пост с этой картинкой и нажми на любую реакцию под ним.", url: () => GV.st?.post_url, go: "Открыть пост", ok: "Реакция стоит",
      art: () => `<div class="gm ps"><div class="gm-p"><i></i><b>Розыгрыш от LETO и Dacha</b><div class="gm-r"><span class="me"><svg viewBox="0 0 24 24"><path d="M12 21C5 15.500 2.500 12 2.500 8.300A5.300 5.300 0 0 1 12 5.200a5.300 5.300 0 0 1 9.500 3.100C21.500 12 19 15.500 12 21z" fill="#FF3B4E"/></svg><em><i>24</i><i>25</i></em></span><span><svg viewBox="0 0 24 24"><path d="M12 2c1 4 6.500 6.500 6.500 12.500a6.500 6.500 0 0 1-13 0C5.500 11 7.500 9.500 8 7c1.500.8 2.300 1.800 2.500 3C11.800 8 12.300 5 12 2z" fill="#FF8A00"/></svg>17</span></div></div></div>${gvFinger(46, 172)}` },
    { k: "inst", t: "Подпишись на LETO в Instagram", p: () => "Откроется профиль letofinance. Нажми синюю кнопку «Подписаться» и вернись сюда.", url: () => "https://www.instagram.com/letofinance", go: "Открыть Instagram", ok: "Подписка есть",
      art: () => `<div class="gm ig"><div class="gm-h">${GV_LT}<span><b>letofinance</b><small>Instagram</small></span></div><div class="gm-t sq"><span>Подписаться</span><span>Подписки</span></div><div class="gm-g"><i></i><i></i><i></i></div></div>${gvFinger(132, 98)}` },
    { k: "card", t: "Оформи карту LETO", p: () => "Откроется бот LETO, это около 5 минут. <b>Карта стоит 10 $</b>, для проверки нужны паспорт и селфи. Потом активируй её.", url: () => "https://t.me/leto_finance_bot?startapp=ref_SKY-NYGTQKPZ", go: "Открыть бота LETO", ok: "Карта активна",
      art: () => `<div class="gm ld"><img class="cd" src="ads/leto-card.webp" alt=""><div class="gm-t"><span>Оформить карту</span><span>Карта готова</span></div></div>${gvFinger(132, 170)}` },
  ];

  // ---------- живая картинка: море идёт волной, райдеры покачиваются, солнце бликует. Без WebGL остаётся обычная картинка ----------
  const gvLive = (box) => {
    if (GV.gl && box.contains(GV.gl.c)) return; GV.gl?.stop(); GV.gl = null;
    if (matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    const im = box.querySelector("img"), c = document.createElement("canvas"); let gl;
    const start = () => { try {
      gl = c.getContext("webgl", { alpha: false, antialias: false, powerPreference: "low-power" }); if (!gl) return;
      const sh = (t, s) => { const x = gl.createShader(t); gl.shaderSource(x, s); gl.compileShader(x); if (!gl.getShaderParameter(x, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(x)); return x; }, p = gl.createProgram();
      gl.attachShader(p, sh(gl.VERTEX_SHADER, "attribute vec2 a;varying vec2 v;void main(){v=vec2(a.x*.5+.5,.5-a.y*.5);gl_Position=vec4(a,0.,1.);}"));
      gl.attachShader(p, sh(gl.FRAGMENT_SHADER, `precision highp float;varying vec2 v;uniform sampler2D s;uniform float t;
        float el(vec2 c,vec2 r){return smoothstep(1.,.5,length((v-c)/r));}
        void main(){
          float w=el(vec2(.80,.44),vec2(.25,.56)),m=el(vec2(.545,.44),vec2(.13,.36))*smoothstep(.435,.5,v.x)*(1.-w),sea=smoothstep(.66,.74,v.y),q=sea*(1.-max(max(w,m),max(el(vec2(.725,.93),vec2(.17,.3)),el(vec2(.45,.74),vec2(.09,.13))))),z=.3+(v.y-.66)*3.2;
          vec2 d=vec2(0.);
          d.y+=w*.0135*sin(t*1.9)+m*.0115*sin(t*2.2+1.7);d.x+=w*.0045*sin(t*.95+.6)+m*.004*sin(t*1.1);
          d.x+=w*(v.y-.45)*.014*sin(t*1.25);
          d.x+=q*.0052*z*sin(v.y*74.-t*2.4+sin(v.x*9.)*1.6);d.y+=q*.0062*z*sin(v.x*23.+v.y*31.+t*2.1);
          d+=el(vec2(.655,.27),vec2(.085,.17))*vec2(.0045*sin(v.y*46.+v.x*20.-t*7.),.003*sin(v.x*50.-t*6.));
          d.x+=el(vec2(.96,.38),vec2(.08,.17))*.0035*sin(t*1.6+v.y*12.);
          vec3 c=texture2D(s,clamp(v+d,.002,.998)).rgb;
          float r=smoothstep(.06,.0,abs(v.x-.108)-.02)*sea,g=smoothstep(.35,.95,sin(v.y*190.+sin(v.x*70.+t)*2.-t*3.));c+=r*g*vec3(.26,.23,.01);
          c+=el(vec2(.108,.635),vec2(.12,.2))*vec3(.10,.09,0.)*(.5+.5*sin(t*1.3))*step(v.y,.665);
          float b=smoothstep(.62,.95,dot(c,vec3(.33)))*q;c+=b*.16*sin(t*5.+v.x*60.+v.y*44.);
          gl_FragColor=vec4(c,1.);}`));
      gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) return; gl.useProgram(p);
      gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW); const a = gl.getAttribLocation(p, "a"); gl.enableVertexAttribArray(a); gl.vertexAttribPointer(a, 2, gl.FLOAT, false, 0, 0);
      gl.bindTexture(gl.TEXTURE_2D, gl.createTexture()); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, im);
      for (const [k, x] of [[gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR]]) gl.texParameteri(gl.TEXTURE_2D, k, x);
      const ut = gl.getUniformLocation(p, "t"), k = Math.min(2, devicePixelRatio || 1); c.width = Math.min(1280, Math.round(box.clientWidth * k)); c.height = Math.round(c.width * 9 / 16); gl.viewport(0, 0, c.width, c.height);
      let raf = 0, see = true, last = 0, dead = false;
      const tick = (n) => { raf = 0; if (dead || !see || document.hidden || S.view !== "hub") return; raf = requestAnimationFrame(tick); if (n - last < 32) return; last = n; gl.uniform1f(ut, (n / 1000) % 6283.185); gl.drawArrays(gl.TRIANGLES, 0, 3); if (!box.classList.contains("live")) box.classList.add("live"); };
      const wake = () => { if (!raf && !dead) raf = requestAnimationFrame(tick); }, io = new IntersectionObserver((e) => { see = e[e.length - 1].isIntersecting; if (see) wake(); }); io.observe(box);
      const vis = () => wake(); document.addEventListener("visibilitychange", vis);
      c.addEventListener("webglcontextlost", () => box.classList.remove("live"));
      im.after(c); GV.gl = { c, wake, stop: () => { dead = true; cancelAnimationFrame(raf); io.disconnect(); document.removeEventListener("visibilitychange", vis); gl.getExtension("WEBGL_lose_context")?.loseContext(); c.remove(); } }; wake();
    } catch (e) { console.warn("giv", e); box.classList.remove("live"); } };
    im.complete && im.naturalWidth ? start() : im.addEventListener("load", start, { once: true });
  };

  // ---------- плашка ----------
  const gvTile = () => {
    const box = $("hubGiv"); if (!box) return;
    if (Date.now() > GV_END) { GV.gl?.stop(); GV.gl = null; box.innerHTML = ""; return; }
    if (!box.firstElementChild) {
      const R = (i, k) => ((i * k + 13) % 100) / 100, sp = Array.from({ length: 16 }, (_, i) => { const w = i % 3; return `<u style="left:${(w ? 84 : 56) + R(i, 37) * 5}%;top:${(w ? 84 : 72) + R(i, 53) * 6}%;--x:${Math.round((w ? 34 : 26) + R(i, 71) * 44)}px;--y:${-Math.round(8 + R(i, 29) * 46)}px;--t:${(0.9 + R(i, 61) * .9).toFixed(2)}s;--d:${(-R(i, 43) * 2).toFixed(2)}s;width:${2 + i % 4}px;height:${2 + i % 4}px"></u>`; }).join("");
      box.innerHTML = `<article class="gv" aria-label="Розыгрыш катания на e-foil от LETO и DACHA"><button class="gv-art" type="button" data-gvgo aria-label="Розыгрыш: катание на e-foil для двоих"><img src="giv/efoil.webp?v=1" alt="" draggable="false"><span class="gv-fx" aria-hidden="true">${sp}<s style="left:60%;top:16%;--d:.4s"></s><s style="left:-8%;top:98%;--d:2s"></s></span></button><div class="gv-b"></div><div class="gv-ps"></div></article>`; gvPs();
    }
    gvLive(box.querySelector(".gv-art")); GV.gl?.wake();
    const n = gvCount(), all = n === GV_STEPS.length, b = box.querySelector(".gv-b"), cnt = GV.st?.n || 0;
    const h = `<div class="gv-l"><span>${all ? "Ты в списке участников" : n ? (n === 5 ? "Остался один шаг" : `Осталось ${6 - n} ${plural(6 - n, "шаг", "шага", "шагов")}`) : "Итоги 31 декабря на вечеринке"}</span>${all ? (cnt > 1 ? `<b>Участвуют ${cnt}</b>` : "") : `<b>${n ? `${n} из 6` : "6 шагов"}</b>`}</div>${n && !all ? `<div class="gv-pr" aria-hidden="true">${GV_STEPS.map((s) => `<i class="${gvHas(s.k) ? "on" : ""}"></i>`).join("")}</div>` : ""}<button class="gv-go${all ? " ok" : ""}" type="button" data-gvgo>${all ? "Мой билет" : n ? "Продолжить" : "Участвовать"}</button>`;
    if (b.dataset.h !== h) { b.innerHTML = h; b.dataset.h = h; }
  };
  // P.S. карта LETO в подарок: промокод спрятан, пока не нажмут; второе нажатие копирует
  const gvPs = () => { const p = document.querySelector("#hubGiv .gv-ps"); if (p) p.innerHTML = `<p><b>P.S.</b> Дарим дачникам карту LETO на Новый год</p>${GV.ps ? '<button class="gv-pc on" type="button" data-gvcode aria-label="Промокод LETODACHA, скопировать"><b>LETODACHA</b><span>Скопировать</span></button>' : '<button class="gv-pc" type="button" data-gvcode>Показать промокод</button>'}<img src="ads/leto-card.webp" alt="" draggable="false">`; };
  const gvDraw = async () => { if (Date.now() > GV_END) return gvTile(); if (GV.who !== (me?.id || "")) { GV.st = null; GV.who = ""; if (me) { GV.who = me.id; try { GV.st = JSON.parse(localStorage.getItem(GV_LS()) || "null"); } catch {} } } gvTile(); if (me && Date.now() - GV.at > 15000) { await gvLoad(); gvTile(); } };
  $("hubGiv").addEventListener("click", (e) => { if (e.target.closest("[data-gvcode]")) { haptic("tap"); if (GV.ps) return copyText("LETODACHA", "Промокод скопирован"); GV.ps = 1; return gvPs(); } if (e.target.closest("[data-gvgo]")) { haptic("tap"); if (!me) return go("auth"); gvSheet(); } });

  // ---------- шаги ----------
  const gvNext = () => { const i = GV_STEPS.findIndex((s) => !gvHas(s.k)); return i < 0 ? GV_STEPS.length : i; };
  const gvSheet = async () => {
    if (GV.v) return; const v = document.createElement("div"); v.className = "veil bank-veil"; v.innerHTML = '<div class="bank gv-s" role="dialog" aria-modal="true" aria-label="Участие в розыгрыше"></div>'; document.body.append(v); GV.v = v;
    const b = v.firstElementChild; let i = gvNext(), busy = false, own = false;
    const close = () => { v.remove(); GV.v = null; document.removeEventListener("visibilitychange", back); gvTile(); };
    const back = () => { if (!document.hidden && GV.v === v && !own) draw(); };
    document.addEventListener("visibilitychange", back);
    const top = () => `<div class="gv-top"><div class="gv-n">${GV_STEPS.map((s, j) => `<button type="button" data-gi="${j}" class="${gvHas(s.k) ? "ok" : ""}"${j === i ? ' aria-current="step"' : ""} aria-label="Шаг ${j + 1}: ${s.t}${gvHas(s.k) ? ", сделано" : ""}">${gvHas(s.k) && j !== i ? GV_OK : j + 1}</button>`).join("")}</div><button class="gv-x" type="button" data-close aria-label="Закрыть">×</button></div>`;
    const ownBtn = () => canGrant ? '<button class="gv-own" type="button" data-gown>Участники и ссылки</button>' : "";
    let shown = "";
    const draw = () => {
      if (i >= GV_STEPS.length) { shown = "";
        b.innerHTML = `${top()}<div class="gv-end"><div class="gv-pass"><img src="giv/efoil.webp?v=1" alt=""><div><span><small>Участник</small><b>${esc(me.nick || "Дачник")}</b></span><span><small>Итоги</small><b>31 декабря</b></span></div></div></div><div class="gv-tx"><h2>Ты участвуешь!</h2><p>Победителя выберем случайно на новогодней вечеринке. Приз на двоих, так что возьмёшь с собой друга.</p></div><div class="gv-ac"><button class="gv-go" type="button" data-close>Отлично</button></div>${ownBtn()}`; return; }
      const s = GV_STEPS[i], done = gvHas(s.k), url = s.url?.(), was = GV.away[s.k];
      const main = done ? `<button class="gv-go" type="button" data-gnext>Дальше</button><button class="gv-2" type="button" data-gundo>${s.k === "party" ? "Не смогу прийти" : "Отметить как несделанное"}</button>`
        : s.k === "party" ? `<button class="gv-go" type="button" data-gok>${s.go}</button><button class="gv-2" type="button" data-gny>Программа и билеты</button>`
        : !url ? `<button class="gv-go" type="button" data-gok>${s.ok}</button>`
        : was ? `<button class="gv-go" type="button" data-gok>${s.ok}</button><button class="gv-2" type="button" data-gurl>${s.go} ещё раз</button>`
        : `<button class="gv-go" type="button" data-gurl>${s.go}</button><button class="gv-2" type="button" data-gok>${s.ok}</button>`;
      const key = s.k + (s.k === "party" ? nyGo.list.length : "");
      if (shown === key && b.querySelector(".gv-st")) { b.querySelector(".gv-top").outerHTML = top(); b.querySelector(".gv-tx").innerHTML = `<h2>${s.t}</h2><p>${s.p()}</p>`; b.querySelector(".gv-ac").innerHTML = main; return; }
      shown = key; b.innerHTML = `${top()}<div class="gv-st" aria-hidden="true">${s.art()}</div><div class="gv-tx"><h2>${s.t}</h2><p>${s.p()}</p></div><div class="gv-ac">${main}</div>${ownBtn()}`;
    };
    const mark = async (on) => {
      if (busy) return; busy = true; const s = GV_STEPS[i];
      const { error } = s.k === "party" ? (on ? await sb.from("ny_going").insert({ user_id: me.id }) : await sb.from("ny_going").delete().eq("user_id", me.id)) : await sb.rpc("giv_step", { g: "efoil", k_: s.k, on_: on });
      busy = false; if (GV.v !== v) return;
      if (error && !/duplicate key/i.test(error.message || "")) return toast(/giveaway closed/.test(error.message || "") ? "Приём участников уже закончился" : "Не получилось: " + humanErr(error));
      GV.st = GV.st || { mine: [], n: 0 }; GV.st.mine = GV.st.mine.filter((k) => k !== s.k).concat(on ? [s.k] : []); try { localStorage.setItem(GV_LS(), JSON.stringify(GV.st)); } catch {}
      if (s.k === "party") nyGoLoad(true).catch(() => {});
      if (!on) { GV.away[s.k] = 0; return draw(); }
      haptic("card"); u3Burst(); const nx = GV_STEPS.findIndex((q, j) => j > i && !gvHas(q.k)); i = nx < 0 ? gvNext() : nx; draw(); gvLoad().then(() => gvTile());
    };
    const owner = async () => {
      own = true; const { data, error } = await sb.rpc("giv_list", { g: "efoil" }); if (GV.v !== v) return; if (error) { own = false; return toast("Не получилось: " + humanErr(error)); }
      const L = data || [], full = L.filter((x) => x.n >= 6);
      b.innerHTML = `<div class="gv-top"><button class="gv-2" type="button" data-gback>Назад</button><span style="flex:1"></span><button class="gv-x" type="button" data-close aria-label="Закрыть">×</button></div><div class="gv-ow"><h2>Участвуют ${full.length}</h2><div class="gv-pp">${L.map((x) => `<div class="${x.n >= 6 ? "ok" : ""}"><span>${esc(x.nick || "Дачник")}${x.tg ? `, @${esc(x.tg)}` : ""}</span><em>${x.n >= 6 ? "все шаги" : `${x.n} из 6`}</em></div>`).join("") || "<p>Пока никто не начал.</p>"}</div>${full.length ? '<button class="gv-go" type="button" data-gcopy>Скопировать участников</button>' : ""}
        <label>Ссылка на чат «Дача Пхукет»<input id="gvChat" inputmode="url" autocomplete="off" placeholder="https://t.me/…" value="${esc(GV.st?.chat_url || "")}"></label><label>Ссылка на пост о розыгрыше<input id="gvPost" inputmode="url" autocomplete="off" placeholder="https://t.me/…" value="${esc(GV.st?.post_url || "")}"></label><button class="gv-go ok" type="button" data-gsave>Сохранить ссылки</button></div>`;
      b.querySelector("[data-gcopy]")?.addEventListener("click", async () => { try { await navigator.clipboard.writeText(full.map((x) => x.tg ? "@" + x.tg : x.nick).join("\n")); toast("Список скопирован"); } catch { toast("Не получилось скопировать"); } });
    };
    v.addEventListener("click", async (e) => {
      const q = (x) => e.target.closest(x); if (e.target === v || q("[data-close]")) { haptic("tap"); return close(); }
      const g = q("[data-gi]"); if (g) { haptic("tap"); i = +g.dataset.gi; return draw(); }
      if (q("[data-gurl]")) { haptic("tap"); const s = GV_STEPS[i]; GV.away[s.k] = 1; gvOpenUrl(s.url()); return setTimeout(() => { if (GV.v === v && !own) draw(); }, 700); }
      if (q("[data-gok]")) return mark(true); if (q("[data-gundo]")) return mark(false); if (q("[data-gnext]")) { haptic("tap"); const nx = GV_STEPS.findIndex((s, j) => j > i && !gvHas(s.k)); i = nx < 0 ? gvNext() : nx; return draw(); }
      if (q("[data-gny]")) { close(); const c = document.querySelector("#hubPoster .ny"); if (c) { nyAll(c, true); setTimeout(() => c.querySelector(".ny-ts")?.scrollIntoView({ behavior: "smooth", block: "start" }), 80); } return; }
      if (q("[data-gown]")) { haptic("tap"); return owner(); } if (q("[data-gback]")) { own = false; shown = ""; i = gvNext(); return draw(); }
      if (q("[data-gsave]")) { const fix = (x) => { x = x.trim(); return x && !/^https?:/i.test(x) ? "https://" + x.replace(/^\/+/, "") : x.replace(/^http:/i, "https:"); }, ch = fix($("gvChat").value), po = fix($("gvPost").value), { error } = await sb.rpc("giv_links", { g: "efoil", chat_: ch, post_: po }); if (error) return toast(/bad link/.test(error.message || "") ? "Ссылка должна начинаться с https://t.me/" : "Не получилось: " + humanErr(error)); if (GV.st) { GV.st.chat_url = ch || null; GV.st.post_url = po || null; } haptic("card"); toast("Ссылки сохранены", null, { kind: "ok" }); }
    });
    draw(); nyGoLoad().then(() => { if (GV.v === v && !own && GV_STEPS[i]?.k === "party") draw(); }).catch(() => {});
    if (Date.now() - GV.at > 3000) { const was = gvNext(); await gvLoad(); if (GV.v === v && !own) { if (i === was) i = gvNext(); draw(); } }
  };
