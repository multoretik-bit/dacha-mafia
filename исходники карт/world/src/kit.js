// Конструктор игрушек: гладкие скруглённые формы из матового винила, мягкие тени в стыках, без контуров
import * as THREE from "three";
import { mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";
export { THREE };
export const INK = "#0B1A5E", BLUE = "#0A3BFF", SKYB = "#7FA4FF", GOLD = "#FFC533", GOLD2 = "#F5A800", WHITE = "#FFFFFF";
export const BEND = 0.00012;
// мир чуть закругляется к горизонту, как глобус; в карте теней (ортокамера) — нет
THREE.ShaderChunk.project_vertex = THREE.ShaderChunk.project_vertex.replace("gl_Position = projectionMatrix * mvPosition;",
  `if (projectionMatrix[3][3] != 1.0) mvPosition.y -= mvPosition.z * mvPosition.z * ${BEND};\ngl_Position = projectionMatrix * mvPosition;`);

export const clamp = (v, a, b) => (v < a ? a : v > b ? b : v), lerp = (a, b, t) => a + (b - a) * t;
export const smooth = (a, b, v) => { const t = clamp((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
export const rng = (s) => () => { s |= 0; s = (s + 0x6d2b79f5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
export const hash = (str) => { let h = 2166136261; for (const c of String(str)) { h ^= c.codePointAt(0); h = Math.imul(h, 16777619); } return h >>> 0; };
const h2 = (x, y) => { let h = Math.imul(x, 374761393) + Math.imul(y, 668265263); h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };
export const noise = (x, y) => { const X = Math.floor(x), Y = Math.floor(y), fx = x - X, fy = y - Y, u = fx * fx * (3 - 2 * fx), v = fy * fy * (3 - 2 * fy);
  return lerp(lerp(h2(X, Y), h2(X + 1, Y), u), lerp(h2(X, Y + 1), h2(X + 1, Y + 1), u), v); };
export const fbm = (x, y, o = 4) => { let a = 0.5, s = 0, n = 0; for (let i = 0; i < o; i++) { s += a * noise(x, y); n += a; x = x * 2.03 + 17.1; y = y * 2.03 + 9.7; a *= 0.5; } return s / n; };
export const angDiff = (a, b) => { let d = (a - b) % (Math.PI * 2); if (d > Math.PI) d -= Math.PI * 2; if (d < -Math.PI) d += Math.PI * 2; return d; };

const col = new THREE.Color(), V2 = (a, b) => new THREE.Vector2(a, b), PI = Math.PI;
class Part {
  constructor(g, c) { this.g = g; this.c = c; }
  at(x = 0, y = 0, z = 0) { this.g.translate(x, y, z); return this; }
  rot(x = 0, y = 0, z = 0) { if (x) this.g.rotateX(x); if (y) this.g.rotateY(y); if (z) this.g.rotateZ(z); return this; }
  sc(x, y = x, z = x) { this.g.scale(x, y, z); return this; }
}
// всё скруглено, как у деревянных и виниловых игрушек: у коробки, цилиндра и конуса нет острых рёбер
const roundG = (w, h, d, r) => { const q = r * 0.42, g = new THREE.BoxGeometry(w, h, d, 3, 3, 3), P = g.attributes.position, N = g.attributes.normal, H = [w / 2, h / 2, d / 2], v = new THREE.Vector3();
  for (let i = 0; i < P.count; i++) { const o = [P.getX(i), P.getY(i), P.getZ(i)], n = [0, 0, 0], e = []; let out = 0; for (let k = 0; k < 3; k++) { const on = Math.abs(o[k]) > H[k] - 1e-5; e.push(on); if (on) out++; }
    for (let k = 0; k < 3; k++) { if (!e[k]) { o[k] = Math.sign(o[k]) * (H[k] - r); } else n[k] = Math.sign(o[k]); }
    if (out > 1) { const m = out === 2 ? q * 0.7 : q; for (let k = 0; k < 3; k++) if (e[k]) o[k] -= n[k] * m; } else { v.fromArray(n); }
    v.fromArray(n).normalize(); P.setXYZ(i, ...o); N.setXYZ(i, v.x, v.y, v.z); } return g; };
export const box = (w, h, d, c, r) => { const m = Math.min(w, h, d); r ??= Math.min(0.42 * m, 0.22); return new Part(m < 0.115 ? new THREE.BoxGeometry(w, h, d) : roundG(w, h, d, r), c); };
export const ball = (r, c, n = 16) => new Part(new THREE.SphereGeometry(r, Math.max(10, n), Math.max(8, (n * 0.75) | 0)), c);
const turn = (pts, n) => new THREE.LatheGeometry(pts.map((p) => V2(Math.max(0, p[0]), p[1])), n);
export const cyl = (a, b, h, c, n = 14) => { const m = Math.min(a, b, h * 0.5); if (m < 0.13) return new Part(new THREE.CylinderGeometry(a, b, h, Math.max(a, b) > 0.17 ? Math.max(26, n) : Math.min(n, 10)), c); const r = Math.min(0.16, m * 0.4), y = h / 2, q = r * 0.3; return new Part(turn([[0, -y], [b - r, -y], [b - q, -y + q], [b, -y + r], [a, y - r], [a - q, y - q], [a - r, y], [0, y]], Math.max(12, n)), c); };
export const cone = (R, h, c, n = 14) => { const y = h / 2, t = Math.min(R * 0.32, h * 0.2); return new Part(turn([[0, -y], [R * 0.86, -y], [R * 0.97, -y + h * 0.03], [R * 0.98, -y + h * 0.08], [t, y - t * 1.1], [t * 0.72, y - t * 0.4], [t * 0.35, y - t * 0.08], [0, y]], n > 6 ? Math.max(12, n) : 8), c); };
export const caps = (r, l, c, n = 12) => new Part(new THREE.CapsuleGeometry(r, l, r < 0.05 ? 2 : 4, r < 0.05 ? Math.min(n, 8) : n), c);
export const tor = (r, t, c, arc = PI * 2, n = 24) => new Part(new THREE.TorusGeometry(r, t, t < 0.12 ? 6 : 10, n, arc), c);
export const dome = (r, c, part = 0.5, n = 18) => new Part(new THREE.SphereGeometry(r, n, 10, 0, PI * 2, 0, PI * part), c);
export const disc = (r, c, n = 28) => new Part(new THREE.CircleGeometry(r, n), c);
const extr = (s, d, bv) => { const g = new THREE.ExtrudeGeometry(s, { depth: Math.max(0.001, d - 2 * bv), bevelEnabled: bv > 0, bevelSize: bv, bevelThickness: bv, bevelOffset: -bv, bevelSegments: d < 0.2 ? 1 : 2, curveSegments: 8 }); g.translate(0, 0, -d / 2 + bv); return g; };
export const prism = (w, h, d, c) => { const s = new THREE.Shape(), a = 0.16 * h; s.moveTo(-w / 2 + a, 0); s.lineTo(w / 2 - a, 0); s.quadraticCurveTo(w / 2, 0, w / 2 - a * 0.8, a * 0.9); s.lineTo(w * 0.09, h - a * 0.7); s.quadraticCurveTo(0, h, -w * 0.09, h - a * 0.7); s.lineTo(-w / 2 + a * 0.8, a * 0.9); s.quadraticCurveTo(-w / 2, 0, -w / 2 + a, 0); return new Part(extr(s, d, Math.min(0.14, d * 0.2)), c); };
export const slab = (pts, d, c, bevel) => new Part(extr(new THREE.Shape(pts.map((p) => V2(p[0], p[1]))), d, bevel ?? Math.min(0.05, d * 0.3)), c);
// арка, вывеска, дорожка: любой плоский контур, нарисованный как в canvas
export const cut = (fn, d, c, bv = 0.05) => { const s = new THREE.Shape(); fn(s); return new Part(extr(s, d, bv), c); };
// тело вращения с овальным сечением: кольца [y, rx, rz, z]; развёртка ровная — на неё ложится рисунок ткани
export const loft = (R, c, n = 28, pw = 2.35) => { const P = [], U = [], I = [], K = R.length; const L = [0]; for (let j = 1; j < K; j++) L.push(L[j - 1] + Math.hypot(R[j][0] - R[j - 1][0], R[j][1] - R[j - 1][1])); for (let j = 0; j < K; j++) for (let i = 0; i <= n; i++) { const a = (i / n) * 2 * PI + PI, s = Math.sin(a), q = Math.cos(a), e = 2 / pw; P.push(Math.sign(s) * Math.abs(s) ** e * R[j][1], R[j][0], Math.sign(q) * Math.abs(q) ** e * R[j][2] + (R[j][3] || 0)); U.push(i / n, (R[j][0] - R[0][0]) / (R[K - 1][0] - R[0][0] || 1)); if (i < n && j < K - 1) { const k = j * (n + 1) + i; I.push(k, k + 1, k + n + 1, k + 1, k + n + 2, k + n + 1); } }
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(P, 3)); g.setAttribute("uv", new THREE.Float32BufferAttribute(U, 2)); g.setIndex(I); g.computeVertexNormals(); const N = g.attributes.normal; for (let j = 0; j < K; j++) { const a = j * (n + 1), b = a + n, v = new THREE.Vector3(N.getX(a) + N.getX(b), N.getY(a) + N.getY(b), N.getZ(a) + N.getZ(b)).normalize(); N.setXYZ(a, v.x, v.y, v.z); N.setXYZ(b, v.x, v.y, v.z); } return new Part(g, c); };

/* лепка: комки плавно сливаются в одну гладкую форму (волосы, кроны, камни, головы).
   e — овал [x,y,z, rx,ry,rz], c — колбаска [x1,y1,z1, x2,y2,z2, r1, r2], b — подушка [x,y,z, w,h,d, r]; четвёртый аргумент "-" вычитает */
export const E = (...a) => ({ t: 0, a }), C = (...a) => ({ t: 1, a }), Q = (...a) => ({ t: 2, a }), NOT = (o) => ({ ...o, not: 1 });
const dist = (o, x, y, z) => { const a = o.a; if (o.t === 0) { const px = x - a[0], py = y - a[1], pz = z - a[2], rx = a[3], ry = a[4] ?? rx, rz = a[5] ?? rx, k0 = Math.hypot(px / rx, py / ry, pz / rz), k1 = Math.hypot(px / (rx * rx), py / (ry * ry), pz / (rz * rz)); return k1 < 1e-6 ? -Math.min(rx, ry, rz) : (k0 * (k0 - 1)) / k1; }
  if (o.t === 1) { const bx = a[3] - a[0], by = a[4] - a[1], bz = a[5] - a[2], px = x - a[0], py = y - a[1], pz = z - a[2], t = clamp((px * bx + py * by + pz * bz) / (bx * bx + by * by + bz * bz || 1), 0, 1); return Math.hypot(px - bx * t, py - by * t, pz - bz * t) - (a[6] + ((a[7] ?? a[6]) - a[6]) * t); }
  const r = a[6], qx = Math.abs(x - a[0]) - a[3] / 2 + r, qy = Math.abs(y - a[1]) - a[4] / 2 + r, qz = Math.abs(z - a[2]) - a[5] / 2 + r; return Math.hypot(Math.max(qx, 0), Math.max(qy, 0), Math.max(qz, 0)) + Math.min(0, Math.max(qx, qy, qz)) - r; };
// подробность лепки: на слабом телефоне крупнее шаг
export const DET = { k: 1, low: 0 };
// та же форма другого цвета второй раз не лепится
const CM = new Map(); export const clay = (L, c, h = 0.06, k = 0.1) => { L = L.flat(9).filter(Boolean); const key = JSON.stringify([L.map((o) => [o.t, o.not, o.a]), h, k, DET.k, DET.full]); let g = CM.get(key); if (g) CM.delete(key); else g = clayG(L, h, k); CM.set(key, g); if (CM.size > 90) CM.delete(CM.keys().next().value); return new Part(g.clone(), c); };
const clayG = (L, h, k) => { h *= DET.k; k = Math.max(k, 0.0005); const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9], pad = h * 2 + k * 0.5; for (const o of L) if (!o.not) { const a = o.a; for (let q = 0; q < 3; q++) { let m, M; if (o.t === 0) { m = a[q] - (a[3 + q] ?? a[3]); M = a[q] + (a[3 + q] ?? a[3]); } else if (o.t === 1) { const r = Math.max(a[6], a[7] ?? 0); m = Math.min(a[q], a[q + 3]) - r; M = Math.max(a[q], a[q + 3]) + r; } else { m = a[q] - a[3 + q] / 2; M = a[q] + a[3 + q] / 2; } lo[q] = Math.min(lo[q], m - pad); hi[q] = Math.max(hi[q], M + pad); } }
  const f = (x, y, z) => { let d = 1e9; for (const o of L) { const e = dist(o, x, y, z); if (o.not) { const g = Math.max(0, k * 0.5 - Math.abs(d + e)) / (k * 0.5); d = Math.max(d, -e) + g * g * k * 0.125; } else { const g = Math.max(0, k - Math.abs(d - e)) / k; d = Math.min(d, e) - g * g * k * 0.25; } } return d; };
  const nx = Math.ceil((hi[0] - lo[0]) / h) + 1, ny = Math.ceil((hi[1] - lo[1]) / h) + 1, nz = Math.ceil((hi[2] - lo[2]) / h) + 1, D = new Float32Array(nx * ny * nz), id = (i, j, l) => (l * ny + j) * nx + i; 
  // блоки 4×4×4 далеко от поверхности не считаем поточечно: хватает знака
  const far = h * 4.9 + k * 0.5; for (let l = 0; l < nz; l += 4) for (let j = 0; j < ny; j += 4) for (let i = 0; i < nx; i += 4) { const c0 = f(lo[0] + (i + 1.5) * h, lo[1] + (j + 1.5) * h, lo[2] + (l + 1.5) * h), out = !DET.full && Math.abs(c0) > far, l1 = Math.min(nz, l + 4), j1 = Math.min(ny, j + 4), i1 = Math.min(nx, i + 4); for (let z = l; z < l1; z++) for (let y = j; y < j1; y++) for (let x = i; x < i1; x++) D[id(x, y, z)] = out ? c0 : f(lo[0] + x * h, lo[1] + y * h, lo[2] + z * h); }
  const VI = new Int32Array(D.length).fill(-1), P = [], N = [], I = [], ED = [[0, 1], [2, 3], [4, 5], [6, 7], [0, 2], [1, 3], [4, 6], [5, 7], [0, 4], [1, 5], [2, 6], [3, 7]], e = h * 0.5;
  for (let l = 0; l < nz - 1; l++) for (let j = 0; j < ny - 1; j++) for (let i = 0; i < nx - 1; i++) { const v = []; let s = 0; for (let q = 0; q < 8; q++) { const d = D[id(i + (q & 1), j + ((q >> 1) & 1), l + (q >> 2))]; v.push(d); if (d < 0) s++; } if (!s || s === 8) continue; let x = 0, y = 0, z = 0, n = 0; for (const [a, b] of ED) if (v[a] < 0 !== v[b] < 0) { const t = v[a] / (v[a] - v[b]); x += (a & 1) + ((b & 1) - (a & 1)) * t; y += ((a >> 1) & 1) + (((b >> 1) & 1) - ((a >> 1) & 1)) * t; z += (a >> 2) + ((b >> 2) - (a >> 2)) * t; n++; }
    x = lo[0] + (i + x / n) * h; y = lo[1] + (j + y / n) * h; z = lo[2] + (l + z / n) * h; const gx = f(x + e, y, z) - f(x - e, y, z), gy = f(x, y + e, z) - f(x, y - e, z), gz = f(x, y, z + e) - f(x, y, z - e), m = Math.hypot(gx, gy, gz) || 1, d = f(x, y, z); VI[id(i, j, l)] = P.length / 3; P.push(x - (gx / m) * d, y - (gy / m) * d, z - (gz / m) * d); N.push(gx / m, gy / m, gz / m); }
  const quad = (a, b, c2, d, fl) => { if (a < 0 || b < 0 || c2 < 0 || d < 0) return; fl ? I.push(a, b, c2, a, c2, d) : I.push(a, c2, b, a, d, c2); };
  for (let l = 1; l < nz - 1; l++) for (let j = 1; j < ny - 1; j++) for (let i = 1; i < nx - 1; i++) { const a = D[id(i, j, l)] < 0; if (a !== D[id(i + 1, j, l)] < 0) quad(VI[id(i, j - 1, l - 1)], VI[id(i, j, l - 1)], VI[id(i, j, l)], VI[id(i, j - 1, l)], a); if (a !== D[id(i, j + 1, l)] < 0) quad(VI[id(i - 1, j, l - 1)], VI[id(i - 1, j, l)], VI[id(i, j, l)], VI[id(i, j, l - 1)], a); if (a !== D[id(i, j, l + 1)] < 0) quad(VI[id(i - 1, j - 1, l)], VI[id(i, j - 1, l)], VI[id(i, j, l)], VI[id(i - 1, j, l)], a); }
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(P, 3)); g.setAttribute("normal", new THREE.Float32BufferAttribute(N, 3)); g.setAttribute("uv", new THREE.Float32BufferAttribute(new Float32Array((P.length / 3) * 2), 2)); g.setIndex(I); return g; };

// мягкие тени в стыках запекаются прямо в цвет: форма разбивается на кубики, и точки рядом с занятыми кубиками темнеют
const bake = (g, gnd, pow) => { const P = g.attributes.position, N = g.attributes.normal, Cc = g.attributes.color, I = g.index.array; g.computeBoundingBox(); const b = g.boundingBox, S = Math.max(b.max.x - b.min.x, b.max.y - b.min.y, b.max.z - b.min.z), h = S / 26, nx = Math.ceil((b.max.x - b.min.x) / h) + 5, ny = Math.ceil((b.max.y - b.min.y) / h) + 5, nz = Math.ceil((b.max.z - b.min.z) / h) + 5, O = new Float32Array(nx * ny * nz), at = (x, y, z) => { const i = ((x - b.min.x) / h + 2) | 0, j = ((y - b.min.y) / h + 2) | 0, l = ((z - b.min.z) / h + 2) | 0; return i < 0 || j < 0 || l < 0 || i >= nx || j >= ny || l >= nz ? -1 : (l * ny + j) * nx + i; };
  for (let t = 0; t < I.length; t += 3) { const [a, q, c] = [I[t], I[t + 1], I[t + 2]], ax = P.getX(a), ay = P.getY(a), az = P.getZ(a), ux = P.getX(q) - ax, uy = P.getY(q) - ay, uz = P.getZ(q) - az, vx = P.getX(c) - ax, vy = P.getY(c) - ay, vz = P.getZ(c) - az, n = clamp(Math.ceil(Math.max(Math.hypot(ux, uy, uz), Math.hypot(vx, vy, vz)) / h / 0.8), 1, 30); for (let i = 0; i <= n; i++) for (let j = 0; j <= n - i; j++) { const k = at(ax + (ux * i + vx * j) / n, ay + (uy * i + vy * j) / n, az + (uz * i + vz * j) / n); if (k >= 0) O[k] = 1; } }
  const lo = b.min.y; for (let i = 0; i < P.count; i++) { let s = 0; const x = P.getX(i), y = P.getY(i), z = P.getZ(i), u = N.getX(i), v = N.getY(i), w = N.getZ(i); for (const [d, k] of [[1.7, 0.34], [2.7, 0.24], [4, 0.17], [5.6, 0.12]]) { let m = 0; for (const [ox, oy, oz] of [[0, 0, 0], [0.8, 0, 0], [-0.8, 0, 0], [0, 0.8, 0], [0, -0.8, 0], [0, 0, 0.8], [0, 0, -0.8]]) { const q = at(x + (u + ox * 0.6) * d * h, y + (v + oy * 0.6) * d * h, z + (w + oz * 0.6) * d * h); if (q >= 0 && O[q]) m++; } s += (m / 7) * k; }
    let a = 1 - Math.min(0.62, s * pow); if (gnd) a *= 1 - 0.22 * Math.exp(-(y - lo) / Math.max(0.25, Math.min(1.1, (b.max.y - lo) * 0.18))); a *= 0.95 + 0.05 * v; Cc.setXYZ(i, Cc.getX(i) * a, Cc.getY(i) * Math.pow(a, 0.9), Cc.getZ(i) * Math.pow(a, 0.72)); } };
export const fuse = (...parts) => solid(parts, 1); export const plain = (...parts) => solid(parts, 0);
const solid = (parts, gnd) => { const gs = parts.flat(9).filter(Boolean).map((q) => { const g = q.g.clone(); if (!g.index) { const n = g.attributes.position.count; g.setIndex(Array.from({ length: n }, (_, i) => i)); } if (!g.attributes.uv) g.setAttribute("uv", new THREE.Float32BufferAttribute(new Float32Array(g.attributes.position.count * 2), 2)); g.morphAttributes = {}; col.set(q.c); const n = g.attributes.position.count, a = new Float32Array(n * 3); for (let i = 0; i < n; i++) { a[i * 3] = col.r; a[i * 3 + 1] = col.g; a[i * 3 + 2] = col.b; } g.setAttribute("color", new THREE.BufferAttribute(a, 3)); return g; });
  const out = mergeGeometries(gs); bake(out, gnd, gnd ? 0.8 : 0.6); out.computeBoundingSphere(); return out; };

// всё, что встало между камерой и героем, становится сеточкой: пальма или крыша не закрывает игру
export const SEE = { value: 0 }, RIM = { value: 0.2 }, LAMP = { value: new THREE.Vector4(0, 0, 0, 0) }; // LAMP — тёплый свет над игровым столом ночью (точка в координатах камеры, w — сила)
const see = (s) => { s.uniforms.uSee = SEE; s.uniforms.uRim = RIM; s.uniforms.uLamp = LAMP; s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\nvarying vec3 vSee;").replace("#include <project_vertex>", "#include <project_vertex>\nvSee = mvPosition.xyz;"); s.fragmentShader = s.fragmentShader.replace("#include <common>", "#include <common>\nvarying vec3 vSee; uniform float uSee, uRim; uniform vec4 uLamp;").replace("#include <clipping_planes_fragment>", "#include <clipping_planes_fragment>\nif (uSee > 0. && -vSee.z < uSee - 1.7) { float q = length(vSee.xy * vec2(1., .8)); if (q < 1.35 || (q < 2.1 && mod(floor(gl_FragCoord.x * .5) + floor(gl_FragCoord.y * .5), 2.) < 1.)) discard; }")
  .replace("#include <opaque_fragment>", "{ float f = 1. - saturate(dot(normalize(vSee), -normal)); outgoingLight += diffuseColor.rgb * uRim * f * f * f * 2.2 + vec3(uRim * .35) * f * f * f * f; }\nif (uLamp.w > 0.) { vec3 q = uLamp.xyz - vSee; float d = length(q); outgoingLight += diffuseColor.rgb * vec3(1., .93, .8) * uLamp.w * (1. - smoothstep(2.5, 8.5, d)) * (.5 + .5 * max(0., dot(normal, q / d))); }\n#include <opaque_fragment>"); };
// матовый винил: мягкий блик и светлая кромка
export const toon = (o = {}) => { const m = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.62, metalness: 0, ...o }); m.onBeforeCompile = see; return m; };
export const WIND = { value: 0 };
// крона и трава качаются на ветру, чем выше — тем сильнее
export const toonW = (o = {}) => { const m = toon(o), f = m.onBeforeCompile; m.onBeforeCompile = (s, r) => { f(s, r); s.uniforms.uWind = WIND; s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\nuniform float uWind;").replace("#include <begin_vertex>", "#include <begin_vertex>\n#ifdef USE_INSTANCING\n{ float h = transformed.y, a = uWind + instanceMatrix[3].x * .13 + instanceMatrix[3].z * .17; float k = min(h * h * .0032, .05 + h * .018); transformed.x += (sin(a * 1.3) + .5 * sin(a * 3.1 + transformed.z)) * k; transformed.z += cos(a * 1.1 + transformed.x) * k * .7; }\n#endif"); }; m.customProgramCacheKey = () => "toonW"; return m; };
export const MATW = toonW();
export const MAT = toon(), FLASH = new THREE.MeshBasicMaterial({ color: "#ffffff" });
export const LINE = null, LINE2 = null, LINE3 = null;
export const mesh = (g, mat = MAT, line, shadow = true) => { const m = new THREE.Mesh(g, mat); m.castShadow = shadow; m.receiveShadow = true; return m; };
export const canvasTex = (w, h, draw) => { const c = document.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d"), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t; };
export const FONT = '"Manrope","Nunito","Segoe UI",system-ui,sans-serif', DISP = '"Unbounded","Montserrat","Segoe UI",system-ui,sans-serif';
// надпись как на логотипе dacha: жирные наклонные синие буквы, белая наклейка, тёмно-синий край
export const letter = (g, t, x, y, f, max, fill = BLUE, edge = 1) => { g.save(); g.textAlign = "center"; g.textBaseline = "middle"; g.lineJoin = "round"; let w; do { g.font = `900 ${f}px ${DISP}`; w = g.measureText(t).width + f * 0.85; f -= 2; } while (w > max); g.translate(x, y); g.transform(1, 0, -0.2, 1, 0, 0); for (const [c, l] of [[INK, f * 0.52], ["#FFFFFF", f * 0.32]].slice(edge ? 0 : 1)) { g.strokeStyle = c; g.lineWidth = l; g.strokeText(t, 0, f * 0.04); } g.fillStyle = fill; g.fillText(t, 0, f * 0.04); g.restore(); return Math.min(max + 20, w + f * 0.1); };
