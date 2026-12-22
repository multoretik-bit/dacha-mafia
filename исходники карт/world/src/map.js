// Карта острова: берег, рельеф и дороги приходят готовым файлом map.bin (его делает mapgen), здесь быстрые выборки из него
import { clamp, lerp, smooth, noise, fbm } from "./kit.js"; import { gunzipSync } from "fflate"; import { POIS } from "./places.js";
export const POI = POIS, PL = Object.values(POIS), LIP = 0.42;
export let B, W, H, PATHS = []; let SH, sw, sh, s1, HT, hw, hh, s2, RD, rw, rh, s3;
export const loadMap = (buf) => { const b = gunzipSync(new Uint8Array(buf)), n = new DataView(b.buffer, b.byteOffset).getUint32(0, true), m = JSON.parse(new TextDecoder().decode(b.subarray(4, 4 + n))); let o = 4 + n; const cp = (T, c) => { const a = new T(b.buffer.slice(b.byteOffset + o, b.byteOffset + o + c * T.BYTES_PER_ELEMENT)); o += c * T.BYTES_PER_ELEMENT; return a; }, un = (A, w) => { for (let i = 1; i < A.length; i++) if (i % w) A[i] += A[i - 1]; return A; };
  B = m.B; W = B.x1 - B.x0; H = B.z1 - B.z0; [sw, sh, s1] = m.sh; [hw, hh, s2] = m.ht; [rw, rh, s3] = m.rd; SH = un(cp(Int16Array, sw * sh), sw); HT = un(cp(Int16Array, hw * hh), hw); const P = cp(Uint16Array, m.paths.reduce((a, p) => a + p[2] * 2, 0)); RD = un(cp(Int8Array, rw * rh), rw); let k = 0; PATHS = m.paths.map(([c, w, n]) => ({ c, w, p: Array.from({ length: n }, () => [P[k++] / 16 + B.x0, P[k++] / 16 + B.z0]) }));
  // перекрёстки: где внутри одной дороги проходит другая
  const G = new Map(), key = (x, z) => ((x - B.x0) / 16 | 0) * 4096 + ((z - B.z0) / 16 | 0); PATHS.forEach((q, i) => q.p.forEach((c) => { const k = key(c[0], c[1]); let a = G.get(k); if (!a) G.set(k, (a = [])); a.push([c[0], c[1], q.w, i]); })); PATHS.forEach((q, i) => { q.j = q.p.map((c) => { for (let u = -1; u < 2; u++) for (let v = -1; v < 2; v++) for (const e of G.get(key(c[0] + u * 16, c[1] + v * 16)) || []) if (e[3] !== i && Math.hypot(e[0] - c[0], e[1] - c[1]) < e[2] + 1.6) return 1; return 0; }); }); };
export const sdfTex = () => ({ D: SH, w: sw, h: sh, s: s1 });
const bil = (A, w, h, s, k, x, z) => { const fx = clamp((x - B.x0) / s, 0, w - 1.001), fz = clamp((z - B.z0) / s, 0, h - 1.001), i = fx | 0, j = fz | 0, u = fx - i, v = fz - j, q = j * w + i; return ((A[q] * (1 - u) + A[q + 1] * u) * (1 - v) + (A[q + w] * (1 - u) + A[q + w + 1] * u) * v) * k; };
export const shore = (x, z) => bil(SH, sw, sh, s1, 1 / 16, x, z);
// расстояние до края дороги: внутри дороги меньше нуля
export const roadD = (x, z) => bil(RD, rw, rh, s3, 0.25, x, z);
// участки дачников выравнивают землю под дом
export const FLATS = []; export const addFlat = (id, x, z) => { delFlat(id); FLATS.push({ id, x, z, h: raw(x, z) }); }; export const delFlat = (id) => { const i = FLATS.findIndex((f) => f.id === id); if (i >= 0) FLATS.splice(i, 1); };
const raw = (x, z) => bil(HT, hw, hh, s2, 1 / 64, x, z);
export const base = (x, z) => { let h = raw(x, z); for (const f of FLATS) { const dx = x - f.x, dz = z - f.z; if (dx > 24 || dx < -24 || dz > 24 || dz < -24) continue; const d = Math.hypot(dx, dz); if (d < 24) h = lerp(h, f.h, smooth(24, 15, d)); } return h; };
// низкие ровные площадки: корты, поле, полоса; [место, dx, dz, полуширина, полуглубина]
export const LOWS = [["stadium", 0, 0, 13, 10.5], ["pitch", 0, 0, 25, 16], ["airport", 0, 30, 66, 9], ["airport", 0, -8, 34, 13], ["naiharn", -10, 8, 9.6, 5.6]].map(([id, x, z, a, b]) => ({ x: POIS[id].x + x, z: POIS[id].z + z, a, b }));
export const townK = (x, z) => { let k = 0; for (const p of PL) if (p.plaza) { const d = Math.hypot(x - p.x, z - p.z); k = Math.max(k, smooth(p.r * 1.75, p.r * 1.25, d)); } return k; };
// трава (> 0) лежит толстым ковром над песком, дорогой и плиткой
export const grass = (x, z) => { let g = shore(x, z) - 13 - (noise(x / 22, z / 22) - 0.5) * 11; if (g < -30) return g; const r = roadD(x, z); if (r < 5) g = Math.min(g, r - (r < 4 ? 1.1 + 1.7 * townK(x, z) : 1.1)); for (const p of PL) { const dx = x - p.x, dz = z - p.z; if (Math.abs(dx) > 90 || Math.abs(dz) > 90) continue; if (p.plaza) g = Math.min(g, Math.hypot(dx, dz) - p.plaza - 1.2); if (p.id === "falls") g = Math.min(g, Math.hypot(dx, dz + 6) - 13.5); }
  for (const q of LOWS) { const dx = Math.abs(x - q.x) - q.a, dz = Math.abs(z - q.z) - q.b; if (dx > 40 || dz > 40) continue; g = Math.min(g, Math.hypot(Math.max(dx, 0), Math.max(dz, 0)) + Math.min(0, Math.max(dx, dz))); } return g; };
export const height = (x, z) => { const h = base(x, z); return h < -0.4 ? h : h + LIP * smooth(-0.3, 0.3, grass(x, z)); };
export const nearPoi = (x, z, k = 1) => { let best = null, bd = 1e9; for (const p of PL) { const d = Math.hypot(x - p.x, z - p.z); if (d < p.r * k && d < bd) { bd = d; best = p; } } return best; };
export const zoneLv = (x, z) => { let s = 0, n = 0; for (const p of PL) { const w = 1 / (2400 + (x - p.x) ** 2 + (z - p.z) ** 2); s += Math.max(1, p.lv) * w * w; n += w * w; } return Math.max(1, Math.round(s / n)); };
// где лес гуще: джунгли в горах и на севере
export const forest = (x, z) => fbm(x / 95, z / 95, 3) + smooth(18, 60, raw(x, z)) * 0.16 + (Math.hypot(x - POIS.jungle.x, z - POIS.jungle.z) < 190 ? 0.14 : 0);
export const steep = (x, z, e = 5) => Math.max(Math.abs(raw(x + e, z) - raw(x - e, z)), Math.abs(raw(x, z + e) - raw(x, z - e))) / (2 * e);
// картинка для карты и мини-карты
export const PX = 0.6;
export const paint = () => { const w = Math.round(W * PX), h = Math.round(H * PX), c = document.createElement("canvas"); c.width = w; c.height = h; const g = c.getContext("2d"), im = g.createImageData(w, h), D = im.data, mix = (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];
  for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) { const x = B.x0 + i / PX, z = B.z0 + j / PX, d = shore(x, z); let q; if (d < 0) q = mix([126, 226, 228], [44, 160, 222], smooth(0, -46, d)); else if (d < 12) q = [250, 226, 178]; else { const y = raw(x, z), s = raw(x + 7, z) - raw(x - 7, z); q = mix([150, 210, 92], [70, 148, 66], smooth(6, 60, y) * 0.8 + (noise(x / 30, z / 30) > 0.6 ? 0.16 : 0)); const k = clamp(1 + s * 0.028, 0.72, 1.18); q = [q[0] * k, q[1] * k, q[2] * k]; } const k = (j * w + i) * 4; D[k] = q[0]; D[k + 1] = q[1]; D[k + 2] = q[2]; D[k + 3] = 255; }
  g.putImageData(im, 0, 0); g.setTransform(PX, 0, 0, PX, -B.x0 * PX, -B.z0 * PX); g.lineJoin = g.lineCap = "round"; for (const [k, col] of [[1.3, "#B98C4E"], [0, "#FFF3D6"]]) for (const q of PATHS) { g.beginPath(); q.p.forEach((c, i) => (i ? g.lineTo(c[0], c[1]) : g.moveTo(c[0], c[1]))); g.lineWidth = { H: 11, R: 8, S: 5.5, T: 6 }[q.c] + k * 3; g.strokeStyle = q.c === "H" && !k ? "#FFC533" : col; g.stroke(); } for (const p of PL) if (p.plaza) { g.beginPath(); g.arc(p.x, p.z, p.plaza, 0, 7); g.fillStyle = "#FFC533"; g.fill(); } g.setTransform(1, 0, 0, 1, 0, 0); return c; };
