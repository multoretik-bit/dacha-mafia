// Остров: настоящий контур Пхукета, холмы, дороги, места. Координаты: x — восток, z — юг, 26 шагов на километр
import { clamp, lerp, smooth, noise, fbm, rng } from "./kit.js";
import isl from "../../../phuket.json";
export const SC = 26, LAT0 = 7.97, LON0 = 98.34;
export const ll = (lat, lon) => [(lon - LON0) * 110.25 * SC, -(lat - LAT0) * 110.57 * SC];
export const POLY = isl.coordinates[0].map(([lo, la]) => ll(la, lo));
// места. lv — сила зомби вокруг, r — ровная площадка
export const POI = Object.fromEntries([
  ["home", "Мой домик", 7.7895, 98.3185, 13, 0, "home"],
  ["naiharn", "Найхарн", 7.7785, 98.3055, 24, 1, "beach", "Волейбол на закате"],
  ["promthep", "Маяк Промтеп", 7.7625, 98.3065, 11, 1, "light", "Лучший закат острова"],
  ["rawai", "Раваи", 7.7785, 98.3290, 17, 2, "village", "Рыбацкая деревня"],
  ["chalong", "Пирс Чалонг", 7.8205, 98.3410, 21, 3, "pier", "Краб-Риелтор сдаёт пирс"],
  ["stadium", "Стадион", 7.8420, 98.3340, 17, 4, "stadium", "Пляжная арена"],
  ["kata", "Ката", 7.8190, 98.3010, 19, 4, "beach2", "Сёрферы и скалы"],
  ["view", "Смотровая", 7.8300, 98.3180, 12, 3, "view", "Весь юг как на ладони"],
  ["karon", "Карон", 7.8480, 98.2965, 19, 5, "beach2", "Поющий песок"],
  ["kondo", "Кондо", 7.8620, 98.3620, 19, 6, "condo", "Здесь играли в мафию прямо в ворк-зоне"],
  ["old", "Старый город", 7.8850, 98.3880, 34, 7, "old", "Лавки и рынок"],
  ["cafe", "Кафе в Кату", 7.9080, 98.3350, 21, 8, "cafe", "Стол, где Дача играет в мафию"],
  ["pitch", "Футполе", 7.9350, 98.3480, 20, 9, "pitch", "С собой вода и боевой настрой"],
  ["patong", "Патонг", 7.8970, 98.2990, 32, 11, "patong", "Тут не спят даже зомби"],
  ["bangtao", "Бангтао", 7.9960, 98.2960, 23, 14, "beach2", "Длинный тихий пляж"],
  ["jungle", "Джунгли", 8.0350, 98.3850, 24, 17, "jungle", "Владения Кокосового короля"],
  ["airport", "Аэропорт HKT", 8.1080, 98.3130, 32, 20, "airport", "Дом вдали от дома"],
  ["falls", "Водопад Там Нанг", 8.1650, 98.3250, 19, 24, "falls", "Сюда ездили на выезд"],
].map(([id, name, la, lo, r, lv, kind, sub]) => { const [x, z] = ll(la, lo); return [id, { id, name, x, z, r, lv, kind, sub: sub || "" }]; }));
export const ROADS = [["promthep", "naiharn"], ["naiharn", "home"], ["home", "rawai"], ["home", "chalong"], ["naiharn", "kata"], ["kata", "karon"], ["kata", "view"], ["view", "chalong"], ["karon", "patong"], ["chalong", "stadium"], ["stadium", "kondo"], ["kondo", "old"], ["stadium", "cafe"], ["cafe", "patong"], ["cafe", "pitch"], ["pitch", "old"], ["pitch", "bangtao"], ["patong", "bangtao"], ["pitch", "jungle"], ["old", "jungle"], ["bangtao", "airport"], ["jungle", "airport"], ["airport", "falls"]];

const xs = POLY.map((p) => p[0]), zs = POLY.map((p) => p[1]);
export const B = { x0: Math.min(...xs) - 70, x1: Math.max(...xs) + 70, z0: Math.min(...zs) - 70, z1: Math.max(...zs) + 70 };
export const W = B.x1 - B.x0, H = B.z1 - B.z0;
const segDist = (x, z, a, b) => { const dx = b[0] - a[0], dz = b[1] - a[1], t = clamp(((x - a[0]) * dx + (z - a[1]) * dz) / (dx * dx + dz * dz || 1), 0, 1); return Math.hypot(x - a[0] - dx * t, z - a[1] - dz * t); };
// расстояние до берега (внутри острова > 0)
const SC1 = 5, sw = Math.ceil(W / SC1) + 1, sh = Math.ceil(H / SC1) + 1; export const SDF = new Float32Array(sw * sh); export const SDW = sw, SDH = sh;
const inside = (x, z) => { let c = false; for (let i = 0, j = POLY.length - 1; i < POLY.length; j = i++) { const a = POLY[i], b = POLY[j]; if (a[1] > z !== b[1] > z && x < ((b[0] - a[0]) * (z - a[1])) / (b[1] - a[1]) + a[0]) c = !c; } return c; };
for (let j = 0; j < sh; j++) for (let i = 0; i < sw; i++) { const x = B.x0 + i * SC1, z = B.z0 + j * SC1; let m = 1e9; for (let k = 1; k < POLY.length; k++) { const a = POLY[k - 1], b = POLY[k]; if (Math.min(a[0], b[0]) - m > x || Math.max(a[0], b[0]) + m < x || Math.min(a[1], b[1]) - m > z || Math.max(a[1], b[1]) + m < z) continue; const d = segDist(x, z, a, b); if (d < m) m = d; } SDF[j * sw + i] = inside(x, z) ? m : -m; }
// места всегда на суше: если точка у самой воды, берег чуть отодвигается
for (const p of Object.values(POI)) { const need = p.r * (p.kind.startsWith("beach") || p.kind === "pier" || p.kind === "patong" ? 0.55 : 1) + 6; const R = p.r + 14; for (let j = 0; j < sh; j++) for (let i = 0; i < sw; i++) { const x = B.x0 + i * SC1, z = B.z0 + j * SC1, d = Math.hypot(x - p.x, z - p.z); if (d < R + 10) { const v = need - d * (need / R); if (SDF[j * sw + i] < v) SDF[j * sw + i] = v; } } }
const bil = (A, w, h, s, x, z) => { const fx = clamp((x - B.x0) / s, 0, w - 1.001), fz = clamp((z - B.z0) / s, 0, h - 1.001), i = fx | 0, j = fz | 0, u = fx - i, v = fz - j, k = j * w + i; return (A[k] * (1 - u) + A[k + 1] * u) * (1 - v) + (A[k + w] * (1 - u) + A[k + w + 1] * u) * v; };
export const shore = (x, z) => bil(SDF, sw, sh, SC1, x, z) + (noise(x / 9, z / 9) - 0.5) * 3;
// дороги — плавные кривые
export const PATHS = ROADS.map(([a, b], n) => { const p = POI[a], q = POI[b], R = rng(n * 77 + 5), pts = [], L = Math.hypot(q.x - p.x, q.z - p.z), nx = -(q.z - p.z) / L, nz = (q.x - p.x) / L, k1 = (R() - 0.5) * L * 0.22, k2 = (R() - 0.5) * L * 0.16, N = Math.max(4, Math.ceil(L / 9));
  for (let i = 0; i <= N; i++) { const t = i / N; let o = Math.sin(t * Math.PI) * k1 + Math.sin(t * Math.PI * 2) * k2, x = lerp(p.x, q.x, t) + nx * o, z = lerp(p.z, q.z, t) + nz * o;
    for (let s = 0; s < 12 && bil(SDF, sw, sh, SC1, x, z) < 13; s++) { const e = 4, gx = bil(SDF, sw, sh, SC1, x + e, z) - bil(SDF, sw, sh, SC1, x - e, z), gz = bil(SDF, sw, sh, SC1, x, z + e) - bil(SDF, sw, sh, SC1, x, z - e), g = Math.hypot(gx, gz) || 1; x += (gx / g) * 3; z += (gz / g) * 3; }
    pts.push([x, z]); }
  return pts.map((c, i) => { if (!i || i === pts.length - 1) return c; const a = pts[i - 1], d = pts[i + 1]; return [(a[0] + 2 * c[0] + d[0]) / 4, (a[1] + 2 * c[1] + d[1]) / 4]; }); });
const RG = 4, rw = Math.ceil(W / RG) + 1, rh = Math.ceil(H / RG) + 1, ROAD = new Float32Array(rw * rh).fill(60);
for (const P of PATHS) for (let k = 1; k < P.length; k++) { const a = P[k - 1], b = P[k], R = 34, i0 = Math.max(0, ((Math.min(a[0], b[0]) - R - B.x0) / RG) | 0), i1 = Math.min(rw - 1, ((Math.max(a[0], b[0]) + R - B.x0) / RG) | 0), j0 = Math.max(0, ((Math.min(a[1], b[1]) - R - B.z0) / RG) | 0), j1 = Math.min(rh - 1, ((Math.max(a[1], b[1]) + R - B.z0) / RG) | 0);
  for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) { const d = segDist(B.x0 + i * RG, B.z0 + j * RG, a, b), q = j * rw + i; if (d < ROAD[q]) ROAD[q] = d; } }
// поле расстояний до дороги помельче — из него шейдер рисует ровный край асфальта; на площадях дорога уступает плитке
export const roadTex = () => { const s = 1.1, w = Math.ceil(W / s) + 1, h = Math.ceil(H / s) + 1, A = new Float32Array(w * h).fill(9), pl = [["old", 13], ["patong", 11], ["cafe", 9], ["kondo", 9], ["view", 9], ["promthep", 7], ["rawai", 7], ["home", 8], ["jungle", 11], ["stadium", 16], ["pitch", 18]].map(([k, r]) => [POI[k].x, POI[k].z, r]);
  for (const P of PATHS) for (let k = 1; k < P.length; k++) { const a = P[k - 1], b = P[k], R = 7, i0 = Math.max(0, ((Math.min(a[0], b[0]) - R - B.x0) / s) | 0), i1 = Math.min(w - 1, ((Math.max(a[0], b[0]) + R - B.x0) / s) | 0), j0 = Math.max(0, ((Math.min(a[1], b[1]) - R - B.z0) / s) | 0), j1 = Math.min(h - 1, ((Math.max(a[1], b[1]) + R - B.z0) / s) | 0); for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) { const x = B.x0 + i * s, z = B.z0 + j * s, d = segDist(x, z, a, b), q = j * w + i; if (d < A[q]) A[q] = d; } }
  for (const [x, z, r] of pl) { const i0 = ((x - r - 6 - B.x0) / s) | 0, i1 = ((x + r + 6 - B.x0) / s) | 0, j0 = ((z - r - 6 - B.z0) / s) | 0, j1 = ((z + r + 6 - B.z0) / s) | 0; for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) { const q = j * w + i, v = r - Math.hypot(B.x0 + i * s - x, B.z0 + j * s - z) + 3.2; if (v > A[q]) A[q] = v; } }
  const D = new Uint8Array(w * h * 4); for (let i = 0; i < A.length; i++) { D[i * 4] = D[i * 4 + 1] = D[i * 4 + 2] = clamp(A[i] * 28, 0, 255); D[i * 4 + 3] = 255; } return { D, w, h, s }; };
export const roadD = (x, z) => bil(ROAD, rw, rh, RG, x, z);
const PL = Object.values(POI); const padH = { promthep: 5.5, view: 15, falls: 4, jungle: 3 };
const rawH = (x, z) => { const d = shore(x, z); if (d < 0) return Math.max(-5, d * 0.16); let h = Math.min(d / 13, 1) * 1.5;
  const west = clamp(1 - (x - (-60)) / 190, 0.25, 1), hill = Math.pow(fbm(x / 78 + 3, z / 78 + 8), 2.1) * 56 * west; h += hill * smooth(14, 60, d) * smooth(5, 30, roadD(x, z)); 
  for (const p of PL) { const q = Math.hypot(x - p.x, z - p.z); if (q < p.r * 2.6) { const k = smooth(p.r * 2.6, p.r * 1.02, q), t = Math.min(padH[p.id] ?? 1.5, Math.max(0.4, d / 6)); h = lerp(h, d > 7 ? Math.max(t, 0.9) : h, k); } } return h; };
export const HG = 2.5, hw = Math.ceil(W / HG) + 1, hh = Math.ceil(H / HG) + 1, HT = new Float32Array(hw * hh);
for (let j = 0; j < hh; j++) for (let i = 0; i < hw; i++) HT[j * hw + i] = rawH(B.x0 + i * HG, B.z0 + j * HG);
export const HOME = { x: 4000, z: 0, r: 17 };   // свой участок — отдельный островок
export const height = (x, z) => { if (x > 3000) { const d = HOME.r - Math.hypot(x - HOME.x, z - HOME.z) + (noise(x / 3, z / 3) - 0.5) * 0.8; return d > 3 ? 0.9 : d * 0.3; } return bil(HT, hw, hh, HG, x, z); };
export const nearPoi = (x, z, k = 1) => { let best = null, bd = 1e9; for (const p of PL) { const d = Math.hypot(x - p.x, z - p.z); if (d < p.r * k && d < bd) { bd = d; best = p; } } return best; };
export const zoneLv = (x, z) => { let s = 0, n = 0; for (const p of PL) { const w = 1 / (400 + (x - p.x) ** 2 + (z - p.z) ** 2); s += Math.max(1, p.lv) * w * w; n += w * w; } return Math.max(1, Math.round(s / n)); };

// раскраска земли: одна большая картинка, она же карта и мини-карта
export const PX = 2.2;
export const paint = () => { const cw = Math.round(W * PX), ch = Math.round(H * PX), c = document.createElement("canvas"); c.width = cw; c.height = ch; const g = c.getContext("2d"), im = g.createImageData(cw, ch), D = im.data;
  const mix = (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];
  const SAND = [249, 224, 174], SAND2 = [236, 202, 146], G1 = [142, 204, 88], G2 = [130, 195, 78], G3 = [104, 176, 72], EDGE = [109, 172, 62], ROCK = [184, 178, 182], SH = [122, 224, 226], MID = [58, 194, 216], DEEP = [34, 150, 214];
  for (let j = 0; j < ch; j++) for (let i = 0; i < cw; i++) { const x = B.x0 + i / PX, z = B.z0 + j / PX, d = shore(x, z), n = noise(x / 7, z / 7), h = height(x, z); let q;
    if (d < 0) q = d > -9 ? mix(SAND2, SH, smooth(0, -7, d)) : d > -26 ? mix(SH, MID, smooth(-9, -26, d)) : mix(MID, DEEP, smooth(-26, -60, d));
    else { const gr = mix(mix(G1, G2, smooth(0.5, 0.6, n)), G3, smooth(13, 16, h - n * 6)); q = mix(mix(SAND2, SAND, smooth(1.8, 3, d)), h > 24 ? mix(gr, ROCK, smooth(24, 26, h - n * 7)) : gr, smooth(-0.35, 0.35, d - 9 - n * 5)); const e = d - 9 - n * 5; if (e > -0.2 && e < 0.9) q = mix(q, EDGE, smooth(-0.2, 0.1, e) * smooth(0.9, 0.5, e)); }
    const k = (j * cw + i) * 4; D[k] = q[0]; D[k + 1] = q[1]; D[k + 2] = q[2]; D[k + 3] = 255; }
  g.putImageData(im, 0, 0); g.setTransform(PX, 0, 0, PX, -B.x0 * PX, -B.z0 * PX); g.lineJoin = g.lineCap = "round";
  const line = (P, w, col, dash) => { g.beginPath(); P.forEach((p, i) => (i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]))); g.lineWidth = w; g.strokeStyle = col; g.setLineDash(dash || []); g.stroke(); g.setLineDash([]); };
  for (const P of PATHS) line(P, 6.4, "#DDB477"); for (const P of PATHS) line(P, 5.4, "#F6DBA6");
  const circ = (x, z, r, col) => { g.beginPath(); g.arc(x, z, r, 0, 7); g.fillStyle = col; g.fill(); }, rect = (x, z, w, h, col, st, lw = 0.4, a = 0) => { g.save(); g.translate(x, z); g.rotate(a); if (col) { g.fillStyle = col; g.fillRect(-w / 2, -h / 2, w, h); } if (st) { g.strokeStyle = st; g.lineWidth = lw; g.strokeRect(-w / 2, -h / 2, w, h); } g.restore(); };
  const tiles = (p, r, a, b) => { g.save(); g.beginPath(); g.arc(p.x, p.z, r, 0, 7); g.clip(); g.fillStyle = a; g.fillRect(p.x - r, p.z - r, 2 * r, 2 * r); g.fillStyle = b; for (let i = -r; i < r; i += 3) for (let k = -r; k < r; k += 3) { if (((i / 3) | 0) + ((k / 3) | 0) & 1) continue; g.beginPath(); g.moveTo(p.x + i, p.z + k - 1.35); g.lineTo(p.x + i + 1.35, p.z + k); g.lineTo(p.x + i, p.z + k + 1.35); g.lineTo(p.x + i - 1.35, p.z + k); g.fill(); } g.restore(); g.beginPath(); g.arc(p.x, p.z, r, 0, 7); g.lineWidth = 0.6; g.strokeStyle = "#fff"; g.stroke(); };
  const Q = POI; tiles(Q.old, 13, "#FFD98A", "#FFCB63"); tiles(Q.patong, 11, "#C9BDF5", "#B9ABF0"); tiles(Q.cafe, 9, "#FFD98A", "#FFCB63"); tiles(Q.kondo, 9, "#D9E3FF", "#C6D5FF"); tiles(Q.view, 9, "#FFF1CC", "#FFE3A0"); tiles(Q.promthep, 7, "#FFF1CC", "#FFE3A0"); tiles(Q.rawai, 7, "#F1DCA6", "#E7CC8C"); tiles(Q.home, 8, "#FFD968", "#FFCB45"); tiles(Q.jungle, 11, "#C6A56E", "#B99660");
  const court = (x, z, a = 0) => { rect(x, z, 17, 9, "#FFE9B8", "#0A3BFF", 0.35, a); }; court(Q.naiharn.x - 6, Q.naiharn.z + 4, 0.2); rect(Q.stadium.x, Q.stadium.z, 26, 20, "#86AEEA"); court(Q.stadium.x, Q.stadium.z);
  { const p = Q.pitch; for (let i = 0; i < 6; i++) rect(p.x - 13.75 + i * 5.5, p.z, 5.5, 20, i & 1 ? "#7CCB62" : "#6BBD55"); rect(p.x, p.z, 32, 19, null, "#fff"); rect(p.x - 13.5, p.z, 5, 9, null, "#fff"); rect(p.x + 13.5, p.z, 5, 9, null, "#fff"); line([[p.x, p.z - 9.500], [p.x, p.z + 9.500]], 0.4, "#fff"); g.beginPath(); g.arc(p.x, p.z, 3.4, 0, 7); g.stroke(); }
  { const p = Q.airport; rect(p.x, p.z + 9, 60, 11, "#8E97B3", "#fff", 0.5); line([[p.x - 27, p.z + 9], [p.x + 27, p.z + 9]], 0.7, "#fff", [3, 3]); rect(p.x, p.z - 6, 40, 13, "#C9D3F2"); }
  { const p = Q.falls; circ(p.x, p.z - 4, 9, "#8BE0EC"); circ(p.x, p.z - 4, 6.500, "#5CCBE2"); } 
  g.setTransform(1, 0, 0, 1, 0, 0); return c; };
