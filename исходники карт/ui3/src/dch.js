  /* ========== 30.12 в какой ты даче: выбор с логотипа на главной и сверху на планете. Ивенты других дач не показываются; онлайн виден везде ========== */
  const DCH_Z = { phuket: ["TH", "Asia/Bangkok"], bali: ["ID", "Asia/Makassar"], danang: ["VN", "Asia/Ho_Chi_Minh"], moscow: ["RU", "Europe/Moscow"], spb: ["RU", "Europe/Moscow"] }, DCH_O = ["phuket", "danang", "bali", "moscow", "spb"];
  const DCH = { mine: null }, DCH_CT = { phuket: "Пхукет", danang: "Дананг", bali: "Бали", moscow: "Москва", spb: "Санкт-Петербург" };
  // город выбранной дачи: в нём человека и видно, пока он сам не назвал другой
  const dchCt = (k) => { const g = dchG(k); return { n: DCH_CT[k], cc: DCH_Z[k][0], la: g.la, ln: g.ln }; };
  const dchG = (k) => { const g = DX_GEO[k]; return { la: g[1], ln: g[0], z: g[2] }; };
  const dchCur = () => { if (!DCH.mine) try { DCH.mine = localStorage.getItem("dachaIn:" + (me?.id || "")); } catch {} const k = DCH.mine || EVW.dacha; return DCH_O.includes(k) ? k : "phuket"; };
  const dchNear = (la, ln, km = 150) => DCH_O.find((k) => { const g = dchG(k); return gbKm(la, ln, g.la, g.ln) < km; }) || null;
  // дача ивента: онлайн — ничья, созданный здесь помнит свою, остальное — клуб на Пхукете
  const dchOf = (x) => { if (evOnl(x)) return null; const X = evX(x); if (X.dacha) return X.dacha; return (X.la != null && X.ln != null && dchNear(+X.la, +X.ln)) || "phuket"; };
  // чужие дачи не показываются совсем; свои записи со всех дач — в «Моих планах» на страничке
  const dchHere = (x) => { const k = dchOf(x); return !k || k === dchCur(); };
  const dchPpl = (k) => people.filter((p) => !lockedIds.has(p.id) && (p.id === me?.id ? dchCur() : EVW.dof[p.id] || "phuket") === k).map((p) => p.id);
  const dchEvN = (k) => ehUniq(sqEvs(45, 1).filter((x) => dchOf(x) === k)).length;
  const dchSet = (k) => { if (!DCH_O.includes(k)) return; const ch = k !== dchCur(); DCH.mine = k; try { localStorage.setItem("dachaIn:" + me.id, k); } catch {} if (ch) { EVW.city = EVW.city.filter((c) => c.u !== me.id); sqRpc("so_dacha_set", { p_k: k }).then(() => { EVW.dacha = k; }, () => {}); onlMove(); } EH.d = null; EH.all = false; try { sqHome(); evWallDraw(); } catch {} if (S.view === "map") { gbData(); gbSee1(k); } else if (ch) toast(`Ты в Даче ${dxOf(k).short}`); };
  function dchSheet() { if (document.querySelector(".dc-sh")) return; const cur = dchCur(), map = S.view === "map", v = sqSheet("Выбрать дачу", `<h2 class="h2">Где ты сейчас?</h2><div class="dc-l" role="radiogroup" aria-label="Дача">${DCH_O.map((k) => { const d = dxOf(k), n = dchPpl(k).length, e = dchEvN(k), s = [n ? gbN(n) : "", e ? `${e} ${plural(e, "ивент", "ивента", "ивентов")}` : ""].filter(Boolean).join(", "); return `<button type="button" role="radio" aria-checked="${k === cur}" data-dc="${k}" class="c-${k}">${dxTag(d)}<span><b>${d.short}</b><small>${s || "Пока пусто, будь первым"}</small></span><i>${u3Svg('<path d="m5 12.500 4.500 4.500L19 7.500"/>')}</i></button>`; }).join("")}</div><button class="u3-all" type="button" data-dc="all">${stk("planet")}Вся планета</button>`, "dc-sh");
    v.addEventListener("click", (e) => { const b = e.target.closest("[data-dc]"); if (!b) return; haptic("card"); v.remove(); const k = b.dataset.dc; if (k !== "all") return dchSet(k); if (map) { GB.sel = GB.who = null; gbNodes(); gbMark(); gbHome(); } else socMapGo({ all: 1 }); }); }
