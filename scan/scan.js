// 03.12: сканер бумажных карт DACHA. Нейросеть работает прямо в телефоне (onnxruntime-web), снимок никуда не отправляется.
// Обучение: tools/scan/train_all.py (новая печатная колода → запустить ещё раз).
const V = "1", BASE = new URL("./", import.meta.url), ORT = "https://cdn.jsdelivr.net/npm/onnxruntime-web@1.20.1/dist/";
const F = 3840, K = 32, NONE = 31, BACK = 0;               // классы: 0 — рубашка, 1…30 — карты, 31 — не карта
const url = (f) => new URL(f + "?v=" + V, BASE).href;
let cards = null, brain = null;

export const loadCards = () => cards || (cards = fetch(url("cards.json")).then((r) => r.json()).catch((e) => { cards = null; throw e; }));

const loadBrain = () => brain || (brain = (async () => {
  if (!window.ort) await new Promise((ok, no) => { const s = document.createElement("script"); s.src = ORT + "ort.wasm.min.js"; s.onload = ok; s.onerror = () => no(new Error("net")); document.head.append(s); });
  ort.env.wasm.wasmPaths = ORT; ort.env.wasm.numThreads = 1;
  const [net, h] = await Promise.all([ort.InferenceSession.create(url("net.onnx"), { executionProviders: ["wasm"] }), fetch(url("head.bin")).then((r) => r.arrayBuffer())]);
  let o = 0; const f32 = (n) => { const a = new Float32Array(h, o, n); o += n * 4; return a; };
  return { net, mu: f32(F), isd: f32(F), sc: f32(K), b: f32(K), Q: new Int8Array(h, o, F * K) };
})().catch((e) => { brain = null; throw e; }));

const mid = document.createElement("canvas"), small = document.createElement("canvas"); small.width = small.height = 224;
const sctx = small.getContext("2d", { willReadFrequently: true });
// что на кусочке снимка (x, y, w, h — пропорции карты 2:3): вероятности по классам
async function look(B, src, x, y, w, h) {
  mid.width = 448; mid.height = 448; const m = mid.getContext("2d"); m.imageSmoothingQuality = "high"; m.drawImage(src, x, y, w, h, 0, 0, 448, 448);
  sctx.imageSmoothingQuality = "high"; sctx.drawImage(mid, 0, 0, 224, 224);
  const d = sctx.getImageData(0, 0, 224, 224).data, n = 224 * 224, t = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) { t[i] = (d[i * 4] / 255 - .485) / .229; t[n + i] = (d[i * 4 + 1] / 255 - .456) / .224; t[2 * n + i] = (d[i * 4 + 2] / 255 - .406) / .225; }
  const out = (await B.net.run({ input: new ort.Tensor("float32", t, [1, 3, 224, 224]) }))["627"].data;
  const v = new Float32Array(F); let len = 0;
  [[0, 3], [2, 5], [4, 7]].forEach(([a, z], p) => { for (let c = 0; c < 1280; c++) { let s = 0; for (let r = a * 7; r < z * 7; r++) s += out[c * 49 + r]; const j = p * 1280 + c, q = (s / 21 - B.mu[j]) * B.isd[j]; v[j] = q; len += q * q; } });
  len = 12 / Math.sqrt(len || 1); const z = new Float32Array(K);
  for (let j = 0; j < F; j++) { const q = v[j] * len, r = j * K; for (let k = 0; k < K; k++) z[k] += q * B.Q[r + k]; }
  let mx = -1e9; for (let k = 0; k < K; k++) { z[k] = z[k] * B.sc[k] + B.b[k]; mx = Math.max(mx, z[k]); }
  let s = 0; for (let k = 0; k < K; k++) s += z[k] = Math.exp(z[k] - mx); for (let k = 0; k < K; k++) z[k] /= s;
  return z;
}
const best = (p) => { let k = 0; for (let i = 1; i < K; i++) if (p[i] > p[k]) k = i; return { k, p: p[k] }; };
// снимок, где карта может лежать где угодно: проходим окнами разного размера, лучшее перепроверяем со сдвигом
async function search(B, src, W, H) {
  let top = { k: NONE, p: 0 }; const full = Math.min(W, H / 1.5);
  for (const s of [.72, .9, .56, 1, .44]) {
    const w = full * s, h = w * 1.5, nx = Math.max(1, Math.round((W - w) / (w * .34)) + 1), ny = Math.max(1, Math.round((H - h) / (h * .3)) + 1);
    for (let i = 0; i < Math.min(nx, 6); i++) for (let j = 0; j < Math.min(ny, 6); j++) {
      const x = nx > 1 ? (W - w) * i / (Math.min(nx, 6) - 1) : (W - w) / 2, y = ny > 1 ? (H - h) * j / (Math.min(ny, 6) - 1) : (H - h) / 2, r = best(await look(B, src, x, y, w, h));
      if (r.k !== NONE && r.p > top.p) top = { ...r, x, y, w, h };
    }
    if (top.p > .96) break;
  }
  if (top.k === NONE || top.p < .8) return { k: NONE, p: 0 };
  let sum = 0; const J = [[.04, 0], [-.04, .02], [0, -.04]];
  for (const [a, b] of J) sum += (await look(B, src, Math.max(0, Math.min(W - top.w, top.x + a * top.w)), Math.max(0, Math.min(H - top.h, top.y + b * top.h)), top.w, top.h))[top.k];
  return sum / J.length > .6 ? top : { k: NONE, p: 0 };
}

const CSS = `
.pc { position: fixed; inset: 0; z-index: 90; overflow-y: auto; overscroll-behavior: contain; background: #F3F5FA; color: #0B1B4D; font-family: var(--f-body); }
.pc * { box-sizing: border-box; } .pc button { font-family: inherit; cursor: pointer; border: 0; } .pc :focus-visible { outline: 3px solid #FFC533; outline-offset: 2px; }
.pc-in { max-width: 460px; margin: 0 auto; padding: calc(14px + env(safe-area-inset-top, 0px)) 16px calc(112px + env(safe-area-inset-bottom, 0px)); }
.pc-top { display: flex; align-items: center; gap: 14px; } .pc-top h1 { margin: 0; font: 800 21px/1.1 var(--f-display); letter-spacing: -.02em; }
.pc-x { flex: none; width: 44px; height: 44px; border-radius: 50%; background: #fff; color: #0B1B4D; display: grid; place-items: center; box-shadow: 0 8px 18px -12px rgba(11,27,77,.6); } .pc-x svg { width: 20px; height: 20px; }
.pc-sum { margin: 18px 0 4px; padding: 18px; border-radius: 24px; color: #fff; background: #0A3BFF; }
.pc-sum b { font: 800 34px/1 var(--f-display); letter-spacing: -.03em; } .pc-sum span { display: block; margin-top: 8px; font: 700 15px/1.3 var(--f-body); }
.pc-bar { height: 10px; margin-top: 14px; border-radius: 9px; background: rgba(255,255,255,.24); overflow: hidden; } .pc-bar i { display: block; height: 100%; border-radius: 9px; background: #FFC533; transition: width .6s cubic-bezier(.2,.8,.2,1); }
.pc h2 { margin: 24px 2px 10px; font: 800 17px/1.2 var(--f-display); letter-spacing: -.02em; }
.pc-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 12px 10px; }
.pc-c { display: grid; gap: 6px; align-content: start; padding: 0; background: none; color: inherit; text-align: left; }
.pc-c img { width: 100%; aspect-ratio: 2 / 3; border-radius: 9px; display: block; object-fit: cover; background: #14225c; box-shadow: 0 12px 20px -14px rgba(11,27,77,.8); }
.pc-c.no img { opacity: .26; box-shadow: none; filter: saturate(.5); } .pc-c b { font: 800 13px/1.2 var(--f-body); } .pc-c small { font: 600 12px/1.2 var(--f-body); color: #5B647A; } .pc-c.no b { color: #5B647A; font-weight: 700; }
.pc-c.fresh img { animation: pcFresh 1.6s .2s ease-out both; } @keyframes pcFresh { 0% { box-shadow: 0 0 0 0 #FFC533; } 40% { box-shadow: 0 0 0 5px #FFC533; } }
.pc-go { position: fixed; z-index: 2; left: 50%; bottom: calc(18px + env(safe-area-inset-bottom, 0px)); transform: translateX(-50%); width: min(calc(100% - 32px), 428px); min-height: 60px; display: flex; align-items: center; justify-content: center; gap: 10px; border-radius: 22px; background: #FFC533; color: #0B1B4D; font: 800 17px/1 var(--f-body); box-shadow: 0 18px 30px -14px rgba(120,80,0,.6); } .pc-go svg { width: 24px; height: 24px; } .pc-go:active { transform: translateX(-50%) scale(.98); }
.pc-note { margin: 26px 2px 0; font: 600 13px/1.45 var(--f-body); color: #5B647A; } .pc-note button { padding: 8px 0; background: none; color: #0A3BFF; font-weight: 800; }
.pcs { position: fixed; inset: 0; z-index: 95; background: #060B1F; color: #fff; font-family: var(--f-body); overflow: hidden; } .pcs * { box-sizing: border-box; } .pcs button { font-family: inherit; cursor: pointer; border: 0; }
.pcs video { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }
.pcs-f { position: absolute; left: 50%; top: 45%; transform: translate(-50%, -50%); width: min(74vw, 40vh, 320px); aspect-ratio: 2 / 3; border-radius: 16px; box-shadow: 0 0 0 200vmax rgba(6,11,31,.62); outline: 3px solid rgba(255,255,255,.85); outline-offset: 2px; transition: outline-color .2s; }
.pcs.near .pcs-f { outline-color: #FFC533; } .pcs.nocam .pcs-f { box-shadow: none; background: #101A45 url(${url("back.webp")}) center / cover; opacity: .5; }
.pcs .pc-x { position: absolute; z-index: 2; left: 16px; top: calc(14px + env(safe-area-inset-top, 0px)); }
.pcs-t { position: absolute; left: 24px; right: 24px; top: calc(24px + env(safe-area-inset-top, 0px)); padding: 0 48px; text-align: center; font: 800 16px/1.3 var(--f-body); text-wrap: balance; }
.pcs-b { position: absolute; left: 0; right: 0; bottom: calc(26px + env(safe-area-inset-bottom, 0px)); display: grid; justify-items: center; gap: 24px; }
.pcs-s { width: 76px; height: 76px; border-radius: 50%; background: #fff; box-shadow: 0 0 0 5px #060B1F, 0 0 0 9px #fff; } .pcs-s:active { transform: scale(.94); } .pcs-s:disabled { opacity: .45; }
.pcs-p { min-height: 44px; padding: 0 18px; border-radius: 22px; background: rgba(255,255,255,.16); color: #fff; font: 800 14px/1 var(--f-body); } .pcs.nocam .pcs-s { display: none; } .pcs.nocam .pcs-p { min-height: 58px; padding: 0 28px; background: #FFC533; color: #0B1B4D; font-size: 16px; }
.pcr { position: absolute; inset: 0; z-index: 3; display: grid; align-content: center; justify-items: center; gap: 8px; padding: 24px; text-align: center; background: #0A3BFF; } .pcr.old { background: #14225C; }
.pcr-card { position: relative; width: min(58vw, 34vh, 250px); aspect-ratio: 2 / 3; margin-bottom: 18px; transform-style: preserve-3d; animation: pcFlip .9s cubic-bezier(.2,.8,.2,1) both; } .pcr-card img { position: absolute; inset: 0; width: 100%; height: 100%; border-radius: 12px; backface-visibility: hidden; -webkit-backface-visibility: hidden; box-shadow: 0 30px 50px -24px rgba(0,0,0,.7); } .pcr-card img + img { transform: rotateY(180deg); }
@keyframes pcFlip { from { transform: perspective(900px) rotateY(180deg) scale(.8); } to { transform: perspective(900px) rotateY(0) scale(1); } }
.pcr h2 { margin: 0; font: 800 25px/1.12 var(--f-display); letter-spacing: -.02em; text-wrap: balance; } .pcr p { margin: 0 0 18px; font: 700 15px/1.4 var(--f-body); }
.pcr button { width: min(100%, 320px); min-height: 56px; border-radius: 20px; font: 800 16px/1 var(--f-body); background: #FFC533; color: #0B1B4D; } .pcr button + button { background: rgba(255,255,255,.16); color: #fff; }
@media (prefers-reduced-motion: reduce) { .pcr-card, .pc-c.fresh img { animation: none; } }`;
const X = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg>';
const CAM = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 8V6a2 2 0 0 1 2-2h2M16 4h2a2 2 0 0 1 2 2v2M20 16v2a2 2 0 0 1-2 2h-2M8 20H6a2 2 0 0 1-2-2v-2"/><rect x="8.500" y="7.500" width="7" height="9" rx="1.200"/></svg>';
const ORDER = ["don", "maf", "man", "kom", "pat", "doc", "pri", "kur", "mir"], HEAD = { don: "Дон мафии", maf: "Мафия", man: "Маньяк", kom: "Комиссар", pat: "Патрульный", doc: "Доктор", pri: "Священник", kur: "Куртизанка", mir: "Мирные жители" }, ONE = { ...HEAD, mir: "Мирный житель" };
const day = (d) => new Date(d).toLocaleDateString("ru-RU", { day: "numeric", month: "long" });

export async function open(ctx) {                            // ctx: { sb, me, esc, haptic, toast, onChange }
  const { sb, me, esc, haptic, toast } = ctx;
  if (!document.getElementById("pcCss")) { const s = document.createElement("style"); s.id = "pcCss"; s.textContent = CSS; document.head.append(s); }
  document.querySelector(".pc")?.remove();
  const el = document.createElement("div"); el.className = "pc"; el.setAttribute("role", "dialog"); el.setAttribute("aria-label", "Бумажные карты"); document.body.append(el);
  const bodyOv = document.body.style.overflow; document.body.style.overflow = "hidden";
  let list = [], got = new Map(), fresh = "", scan = null;
  const close = () => { scan?.stop(); el.remove(); document.body.style.overflow = bodyOv; window.__pcBack = null; ctx.onChange?.(); };
  window.__pcBack = () => (scan ? scan.stop() : close());   // кнопка «назад» в Telegram: сначала камера, потом альбом
  const draw = () => {
    const n = list.filter((c) => got.has(c.k)).length;
    el.innerHTML = `<div class="pc-in"><div class="pc-top"><button class="pc-x" type="button" data-x aria-label="Закрыть">${X}</button><h1>Бумажные карты</h1></div>
      <div class="pc-sum"><b>${n} из ${list.length}</b><span>${n === list.length && n ? "вся колода твоя" : n ? "в твоей коллекции" : "сфоткай первую карту"}</span><div class="pc-bar"><i style="width:${list.length ? n / list.length * 100 : 0}%"></i></div></div>
      ${ORDER.map((r) => { const L = list.filter((c) => c.r === r); return L.length ? `<h2>${HEAD[r]}</h2><div class="pc-grid">${L.map((c) => { const d = got.get(c.k);
        return d ? `<div class="pc-c ${fresh === c.k ? "fresh" : ""}"><img src="${url(c.k + ".webp")}" alt="${esc(c.n)}, ${ONE[r]}" loading="lazy"><b>${esc(c.n)}</b><small>${day(d)}</small></div>` : `<div class="pc-c no"><img src="${url("back.webp")}" alt="Карта ещё не найдена" loading="lazy"><b>не найдена</b></div>`; }).join("")}</div>` : ""; }).join("")}
      <p class="pc-note">Тест: этот раздел видишь только ты.<br><button type="button" data-clear>Очистить мою коллекцию</button></p></div>
      <button class="pc-go" type="button" data-scan>${CAM}Сканировать карту</button>`;
  };
  el.addEventListener("click", async (e) => {
    if (e.target.closest("[data-x]")) return close();
    if (e.target.closest("[data-scan]")) { haptic("tap"); scan = scanner(); return; }
    const c = e.target.closest("[data-clear]");
    if (c) { if (!c.dataset.sure) { c.dataset.sure = 1; c.textContent = "Точно очистить? Нажми ещё раз"; return; }
      const { error } = await sb.rpc("paper_cards_clear"); if (error) return toast("Не получилось очистить. Попробуй ещё раз"); got.clear(); fresh = ""; draw(); }
  });
  el.innerHTML = `<div class="pc-in"><div class="pc-top"><button class="pc-x" type="button" data-x aria-label="Закрыть">${X}</button><h1>Бумажные карты</h1></div></div>`;
  try {
    const [l, r] = await Promise.all([loadCards(), sb.from("paper_cards").select("card, found_at").eq("user_id", me.id)]);
    if (r.error) throw r.error; list = l; got = new Map((r.data || []).map((x) => [x.card, x.found_at]));
  } catch { if (el.isConnected) { toast("Не открылось. Проверь интернет"); close(); } return; }
  if (!el.isConnected) return; draw();
  loadBrain().catch(() => {});                               // модель греется заранее, пока смотрят альбом

  function scanner() {
    const v = document.createElement("div"); v.className = "pcs"; v.setAttribute("role", "dialog"); v.setAttribute("aria-label", "Сканер карт");
    v.innerHTML = `<video playsinline muted autoplay></video><div class="pcs-f"></div><div class="pcs-t" role="status">Включаю камеру…</div><button class="pc-x" type="button" data-x aria-label="Закрыть сканер">${X}</button>
      <div class="pcs-b"><button class="pcs-s" type="button" data-shot aria-label="Сфоткать карту" disabled></button><button class="pcs-p" type="button" data-file>Снять камерой телефона</button></div><input type="file" accept="image/*" capture="environment" hidden>`;
    document.body.append(v);
    const vid = v.querySelector("video"), txt = v.querySelector(".pcs-t"), frame = v.querySelector(".pcs-f"), file = v.querySelector("input"), shot = v.querySelector(".pcs-s");
    let on = true, busy = false, stream = null, last = { k: NONE, n: 0 }, B = null;
    const say = (t) => { if (txt.textContent !== t) txt.textContent = t; };
    const off = () => { stream?.getTracks().forEach((t) => t.stop()); stream = null; };
    const stop = () => { on = false; off(); v.remove(); scan = null; };
    const HINT = "Положи карту в рамку";
    const box = (k = 1) => {                                  // рамка на экране → кусок кадра камеры
      const r = frame.getBoundingClientRect(), W = vid.videoWidth, H = vid.videoHeight, c = vid.getBoundingClientRect(), s = Math.max(c.width / W, c.height / H);
      const w = r.width * k / s, h = r.height * k / s, x = W / 2 + (r.left + r.width / 2 - c.left - c.width / 2) / s - w / 2, y = H / 2 + (r.top + r.height / 2 - c.top - c.height / 2) / s - h / 2; return [x, y, w, h];
    };
    const found = async (k) => {
      const c = list[k - 1]; busy = true; say("Узнал карту…");
      const { data, error } = await sb.rpc("paper_card_add", { c: c.k });
      if (!on) return;
      if (error) { busy = false; last = { k: NONE, n: 0 }; say("Не сохранилось. Проверь интернет и сними ещё раз"); return; }
      const isNew = data === true; if (isNew || !got.has(c.k)) got.set(c.k, new Date().toISOString()); fresh = isNew ? c.k : ""; haptic("card"); draw();
      const n = list.filter((x) => got.has(x.k)).length, r = document.createElement("div"); r.className = "pcr" + (isNew ? "" : " old");
      r.innerHTML = `<div class="pcr-card"><img src="${url(c.k + ".webp")}" alt=""><img src="${url("back.webp")}" alt=""></div><h2>${esc(c.n)}, ${ONE[c.r].toLowerCase()}</h2><p>${isNew ? `Новая карта в коллекции. Теперь их ${n} из ${list.length}` : "Эта карта у тебя уже есть"}</p><button type="button" data-more>Сканировать ещё</button><button type="button" data-done>К коллекции</button>`;
      v.append(r);
    };
    const loop = async () => {
      while (on) {
        await new Promise((r) => setTimeout(r, 160));
        if (!on || busy || !stream || !vid.videoWidth || document.hidden) continue;
        const a = await look(B, vid, ...box(1.02)), b = await look(B, vid, ...box(1.14)); if (!on || busy) continue;
        for (let i = 0; i < K; i++) a[i] = (a[i] + b[i]) / 2; const r = best(a);
        if (r.k !== NONE && r.p > .62) { last = last.k === r.k ? { k: r.k, n: last.n + 1 } : { k: r.k, n: 1 }; v.classList.add("near"); if (r.k === BACK) { if (last.n > 2) say("Это рубашка. Переверни карту"); } else if (last.n >= 3) await found(r.k); else say("Держи ровно…"); }
        else { last = { k: NONE, n: 0 }; v.classList.remove("near"); if (!txt.dataset.hold) say(HINT); }
      }
    };
    const hold = (t) => { txt.dataset.hold = 1; say(t); setTimeout(() => delete txt.dataset.hold, 3500); };
    const photo = async (src, W, H) => {
      busy = true; shot.disabled = true; txt.dataset.hold = 1; say("Смотрю, что за карта…");
      try { const r = await search(B, src, W, H); if (!on) return; delete txt.dataset.hold;
        if (r.k > 0 && r.k < NONE) await found(r.k); else { busy = false; hold(r.k === BACK ? "Это рубашка. Переверни карту" : "Не узнал карту. Поднеси ближе и убери блик"); } }
      catch { busy = false; hold("Не получилось прочитать снимок. Сними ещё раз"); }
      shot.disabled = false;
    };
    v.addEventListener("click", async (e) => {
      if (e.target.closest("[data-x], [data-done]")) return stop();
      if (e.target.closest("[data-more]")) { v.querySelector(".pcr")?.remove(); last = { k: NONE, n: 0 }; busy = false; v.classList.remove("near"); say(v.classList.contains("nocam") ? "Сними карту, и я её узнаю" : HINT); return; }
      if (e.target.closest("[data-file]")) return file.click();
      if (e.target.closest("[data-shot]") && !busy && B && vid.videoWidth) { haptic("tap"); const c = document.createElement("canvas"), [x, y, w, h] = box(1.5), k = Math.min(1, 1000 / h); c.width = w * k; c.height = h * k; const g = c.getContext("2d"); g.fillStyle = "#777"; g.fillRect(0, 0, c.width, c.height); g.drawImage(vid, x, y, w, h, 0, 0, c.width, c.height); photo(c, c.width, c.height); }
    });
    file.addEventListener("change", async () => {
      const f = file.files[0]; file.value = ""; if (!f || !B || busy) return; busy = true; txt.dataset.hold = 1; say("Смотрю, что за карта…"); const u = URL.createObjectURL(f), im = new Image(); im.src = u;
      try { await im.decode(); } catch { URL.revokeObjectURL(u); busy = false; return hold("Не открылся снимок. Сними ещё раз"); }
      const k = Math.min(1, 1200 / Math.max(im.naturalWidth, im.naturalHeight)), c = document.createElement("canvas"); c.width = im.naturalWidth * k; c.height = im.naturalHeight * k; c.getContext("2d").drawImage(im, 0, 0, c.width, c.height); URL.revokeObjectURL(u); photo(c, c.width, c.height);
    });
    (async () => {
      const cam = (async () => { if (!navigator.mediaDevices?.getUserMedia) throw 0; const s = await navigator.mediaDevices.getUserMedia({ video: { facingMode: { ideal: "environment" }, width: { ideal: 1280 }, height: { ideal: 720 } }, audio: false }); if (!on) { s.getTracks().forEach((t) => t.stop()); return; } stream = s; vid.srcObject = s; await vid.play().catch(() => {}); })().catch(() => { if (on) v.classList.add("nocam"); });
      await cam; if (!on) return; say("Загружаю сканер…");
      try { B = await loadBrain(); } catch { if (on) { say("Сканер не загрузился. Проверь интернет и открой заново"); v.querySelector(".pcs-b").hidden = true; } return; }
      if (!on) return; shot.disabled = false; say(stream ? HINT : "Сними карту, и я её узнаю"); if (stream) loop().catch(() => {});
    })();
    return { stop };
  }
}
