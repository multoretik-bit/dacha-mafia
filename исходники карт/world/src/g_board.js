// Игры на доске: шашки (образец для остальных наборов). Договор — S/PLAY.md, «Договор кода»
import { THREE, MAT, box, loft, cyl, cone, ball, tor, plain, mesh, BLUE, GOLD, WHITE } from "./kit.js"; import { SETS } from "./sets.js";
const U = 0.282, H = 0.1, HALF = U * 4 + 0.09, M4 = new THREE.Matrix4(), QT = new THREE.Quaternion(), VS = new THREE.Vector3(), HID = new THREE.Matrix4().makeScale(0, 0, 0);
const memo = {}, G = (k, f) => (memo[k] ??= f());
// доска 8×8: рамка, светлые и синие клетки одним предметом
const rnd = (R, c) => loft(R.map(([y, r]) => [y, Math.max(r, 0.001), Math.max(r, 0.001)]), c, 30, 2);
const boardG = () => G("bd", () => plain(box(HALF * 2, H, HALF * 2, "#0B2FC4", 0.045).at(0, H / 2, 0), box(U * 8 + 0.05, 0.02, U * 8 + 0.05, GOLD).at(0, H, 0), Array.from({ length: 64 }, (_, i) => { const r = i >> 3, c = i & 7; return box(U * 0.985, 0.022, U * 0.985, (r + c) % 2 ? "#3D6BFF" : "#FFF3D8").at((c - 3.5) * U, H + 0.008, (r - 3.5) * U); })));
const manG = (c, d) => G("m" + c, () => plain(rnd([[0, 0], [0, 0.112], [0.012, 0.12], [0.052, 0.12], [0.066, 0.108], [0.066, 0.092]], c), rnd([[0.066, 0.092], [0.058, 0.086], [0.058, 0.072], [0.066, 0.066]], d), rnd([[0.066, 0.066], [0.066, 0.001]], c)));
const crownG = () => G("cr", () => plain(cyl(0.07, 0.062, 0.035, GOLD, 20).at(0, 0.09, 0), [0, 1, 2, 3, 4].map((i) => { const a = i * 1.2566; return [cone(0.026, 0.06, GOLD, 8).at(Math.sin(a) * 0.055, 0.13, Math.cos(a) * 0.055), ball(0.014, "#FF5A5F", 8).at(Math.sin(a) * 0.055, 0.166, Math.cos(a) * 0.055)]; }), ball(0.03, BLUE, 12).at(0, 0.115, 0)));
const plateG = () => G("pl", () => new THREE.PlaneGeometry(U * 0.96, U * 0.96).rotateX(-Math.PI / 2)), dotG = () => G("dt", () => new THREE.CylinderGeometry(0.066, 0.066, 0.016, 24)), ringG = () => G("rg", () => new THREE.TorusGeometry(0.142, 0.016, 8, 32).rotateX(Math.PI / 2));

SETS.checkers = {
  size: HALF,
  see: (d) => (d === "" || /^[wbWB.]{64},[wb],[\d.]*$/.test(d) ? (() => { const [b, turn, l] = d ? d.split(",") : ["", "w", ""]; return { b: b || start(), turn, last: l ? l.split(".").map(Number).filter((n) => n >= 0 && n < 64) : [], can: [], tgt: [], sel: null }; })() : null),
  make(ctx) {
    const { group } = ctx, base = mesh(boardG()); group.add(base); base.userData.nohit = 1;
    const inst = (g, m, n, sh = true) => { const I = new THREE.InstancedMesh(g, m, n); I.castShadow = sh; I.receiveShadow = sh; I.frustumCulled = false; I.userData.nohit = 1; for (let i = 0; i < n; i++) I.setMatrixAt(i, HID); group.add(I); return I; };
    const mats = { last: new THREE.MeshBasicMaterial({ color: "#FFD766" }), dot: new THREE.MeshBasicMaterial({ color: "#FFC533" }), ring: new THREE.MeshBasicMaterial({ color: "#FFC533" }), can: new THREE.MeshBasicMaterial({ color: "#FFFFFF", transparent: true, opacity: 0.85 }) };
    const I = { w: inst(manG("#FFFFFF", "#C9D6FF"), MAT, 12), b: inst(manG("#FF5A5F", "#D93A45"), MAT, 12), k: inst(crownG(), MAT, 24), last: inst(plateG(), mats.last, 2, false), dot: inst(dotG(), mats.dot, 28, false), ring: inst(ringG(), mats.ring, 1, false), hov: inst(ringG(), mats.can, 1, false) };
    let P = [], v = null, t = 0, drag = null, hov = null, dirty = 1; const col = (c) => c.toLowerCase(), xy = (i) => { const r = i >> 3, c = i & 7, f = v?.flip ? -1 : 1; return { x: (c - 3.5) * U * f, y: H + 0.02, z: (r - 3.5) * U * f }; }, L = (A) => A.map((i) => ({ i, ...xy(i) }));
    const add = (i, ch) => { const o = { i, ch, position: new THREE.Vector3(), s: 1 }, q = xy(i); o.position.set(q.x, q.y, q.z); P.push(o); return o; };
    const seatOf = (c) => { const n = v.seats?.findIndex((s) => s.side === c); return n >= 0 ? n : c === "w" ? 0 : 1; };
    const reset = () => { P = []; [...v.b].forEach((c, i) => c !== "." && add(i, c)); dirty = 1; };
    // сняли шашку: улетает к тому, кто взял, и пропадает
    const take = (o, by, wait) => { o.gone = 1; o.wait = wait; o.by = by; };
    const put = (I2, i, x, y, z, s = 1) => I2.setMatrixAt(i, M4.compose(VS.set(x, y, z), QT.identity(), new THREE.Vector3(s, s, s)));
    const draw = () => { const n = { w: 0, b: 0, k: 0 }; for (const o of P) { const c = col(o.ch), y = o.position.y + (o.lift || 0); if (n[c] < 12) put(I[c], n[c]++, o.position.x, y, o.position.z, o.s); if (o.ch !== c && n.k < 24) put(I.k, n.k++, o.position.x, y, o.position.z, o.s); } for (const k of ["w", "b", "k"]) { I[k].count = n[k]; I[k].instanceMatrix.needsUpdate = true; } };
    const marks = () => { const la = (v.last || []).slice(0, 2); I.last.count = la.length; la.forEach((i, n) => { const q = xy(i); put(I.last, n, q.x, H + 0.022, q.z); }); I.last.instanceMatrix.needsUpdate = true; const T = L(v.tgt || []); I.dot.count = T.length; T.forEach((q, n) => put(I.dot, n, q.x, H + 0.03, q.z)); I.dot.instanceMatrix.needsUpdate = true; };
    return {
      update(nv, prev) {
        const flip = v && v.flip !== nv.flip; v = nv; if (!prev || flip) reset(); else if (prev.b !== v.b) {
          const l = v.last || [], A = P.filter((o) => !o.gone), m = l.length > 1 && A.find((o) => o.i === l[0]), c = v.b[l[1]];
          if (m && c !== "." && prev.b[l[0]] !== "." && prev.b[l[1]] === ".") { const q = xy(l[1]), d = 0.42 + Math.hypot(q.x - m.position.x, q.z - m.position.z) * 0.12, si = seatOf(col(m.ch)), from = m.position.clone(); m.i = l[1]; m.mv = 1; const dropped = drag?.o === m || m.drop; m.drop = 0; if (!dropped) ctx.reach(si, xy(l[0]), d + 0.35); for (const i of l.slice(2)) { const o = A.find((p) => p.i === i); o && take(o, si, dropped ? 0.02 : 0.16 + d * 0.6); } const end = () => { m.mv = 0; m.ch = v.b[m.i] !== "." ? v.b[m.i] : m.ch; m.pop = 1; }; m.arc = { from, wait: dropped ? 0 : 0.16, d: dropped ? 0.12 : d, q, end, h: dropped ? 0.02 : undefined, si }; }
          // что-то не сошлось (пропустили ход, новая партия) — ставим как есть
          const want = [...v.b], have = P.filter((o) => !o.gone); if (have.length !== want.filter((x) => x !== ".").length || have.some((o) => want[o.i] === "." || col(want[o.i]) !== col(o.ch))) reset(); }
        if (drag && !(v.can || []).includes(drag.o.i)) drag = null; hov = null; marks(); dirty = 1; },
      // касание: сначала свои шашки и подсвеченные клетки рядом с пальцем, точность не нужна
      hit(o, p, ph) {
        if (!v) return false; const T = L(v.tgt || []), C = L(v.can || []), t0 = ctx.near(p, T, U * 0.95), c0 = ctx.near(p, C, U * 0.95);
        if (ph === "hover") { hov = t0 || c0 ? (t0 || c0).i : null; dirty = 1; return hov != null; } if (ph === "out") { hov = null; dirty = 1; return false; }
        if (ph === "down") { if (!c0 || (t0 && Math.hypot(t0.x - p.x, t0.z - p.z) < Math.hypot(c0.x - p.x, c0.z - p.z))) return false; const m = P.find((q) => q.i === c0.i && !q.gone); if (!m || m.mv) return false; drag = { o: m, on: 0 }; return true; }
        if (ph === "move") { if (!drag) return; if (!drag.on) { drag.on = 1; if (v.sel !== drag.o.i) ctx.act(`[data-sq="${drag.o.i}"]`); } if (drag) { drag.o.position.set(Math.max(-1.3, Math.min(1.3, p.x)), H + 0.12, Math.max(-1.3, Math.min(1.3, p.z))); dirty = 1; } return; }
        if (ph === "up" || ph === "cancel") { const d = drag; drag = null; if (!d) return; const q = ph === "up" && ctx.near(p, T, U * 1.1); if (q) { d.o.drop = 1; ctx.act(`[data-sq="${q.i}"]`); } else { const b = xy(d.o.i); d.o.position.set(b.x, b.y, b.z); } dirty = 1; return; }
        drag = null; const q = t0 && (!c0 || Math.hypot(t0.x - p.x, t0.z - p.z) <= Math.hypot(c0.x - p.x, c0.z - p.z)) ? t0 : c0; if (q) ctx.act(`[data-sq="${q.i}"]`); else if (v.sel != null) ctx.act(`[data-sq="${v.sel}"]`); return !!q; },
      tick(dt) {
        t += dt; for (const o of [...P]) { if (o.arc && (o.arc.wait -= dt) <= 0) { const a = o.arc; o.arc = null; ctx.moveArc(o, a.from, a.q, a.d, a.end, a.h); } if (o.mv || o.arc) dirty = 1; if (o.pop) { o.pop -= dt * 5; o.s = 1 + Math.max(0, o.pop) * 0.12; if (o.pop <= 0) { o.pop = 0; o.s = 1; } dirty = 1; }
          if (o.gone) { dirty = 1; if ((o.wait -= dt) < 0 && !o.fly) { o.fly = 1; const s = ctx.seats[o.by] || { x: 0, z: 1 }, l = Math.hypot(s.x, s.z) || 1; ctx.moveArc(o, o.position, { x: (s.x / l) * 1.55 + (o.i % 3) * 0.1 - 0.1, y: 0.02, z: (s.z / l) * 1.55 }, 0.5, () => { P = P.filter((q) => q !== o); dirty = 1; }, 0.5); } if (o.fly) o.s = Math.max(0.05, o.s - dt * 1.3); }
          const want = v && v.sel === o.i && !o.gone && !o.mv && drag?.o !== o ? 0.07 : 0; if (Math.abs((o.lift || 0) - want) > 0.001) { o.lift = (o.lift || 0) + (want - (o.lift || 0)) * Math.min(1, dt * 14); dirty = 1; } }
        const s = v?.sel != null ? P.find((o) => o.i === v.sel && !o.gone) : null; I.ring.count = s ? 1 : 0; if (s) { put(I.ring, 0, s.position.x, s.position.y + 0.012, s.position.z, 1 + Math.sin(t * 5) * 0.04); I.ring.instanceMatrix.needsUpdate = true; } I.hov.count = hov != null ? 1 : 0; if (hov != null) { const q = xy(hov); put(I.hov, 0, q.x, H + 0.03, q.z); I.hov.instanceMatrix.needsUpdate = true; }
        if (dirty) { dirty = 0; draw(); } },
      dispose() { group.remove(base); for (const k in I) { group.remove(I[k]); I[k].dispose(); } for (const k in mats) mats[k].dispose(); } };
  } };
const start = () => Array.from({ length: 64 }, (_, i) => { const r = i >> 3; return (r + (i & 7)) % 2 ? (r < 3 ? "b" : r > 4 ? "w" : ".") : "."; }).join("");
