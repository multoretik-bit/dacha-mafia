// Конструктор фигур: всё в игре собрано из простых форм с заливкой и тёмно-синим контуром — как наклейки DACHA
import * as THREE from "three";
import { mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";
export { THREE };
export const INK = "#0B1A5E", BLUE = "#0A3BFF", SKYB = "#7FA4FF", GOLD = "#FFC533", GOLD2 = "#F5A800", WHITE = "#FFFFFF";
export const BEND = 0.00105;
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

const col = new THREE.Color();
class Part {
  constructor(g, c) { this.g = g; this.c = c; }
  at(x = 0, y = 0, z = 0) { this.g.translate(x, y, z); return this; }
  rot(x = 0, y = 0, z = 0) { if (x) this.g.rotateX(x); if (y) this.g.rotateY(y); if (z) this.g.rotateZ(z); return this; }
  sc(x, y = x, z = x) { this.g.scale(x, y, z); return this; }
}
export const box = (w, h, d, c) => new Part(new THREE.BoxGeometry(w, h, d), c);
export const ball = (r, c, n = 14) => new Part(new THREE.SphereGeometry(r, n, Math.max(6, (n * 0.7) | 0)), c);
export const cyl = (a, b, h, c, n = 12) => new Part(new THREE.CylinderGeometry(a, b, h, n), c);
export const cone = (r, h, c, n = 12) => new Part(new THREE.ConeGeometry(r, h, n), c);
export const caps = (r, l, c, n = 10) => new Part(new THREE.CapsuleGeometry(r, l, 4, n), c);
export const tor = (r, t, c, arc = Math.PI * 2, n = 18) => new Part(new THREE.TorusGeometry(r, t, 8, n, arc), c);
export const dome = (r, c, part = 0.5, n = 14) => new Part(new THREE.SphereGeometry(r, n, 8, 0, Math.PI * 2, 0, Math.PI * part), c);
export const disc = (r, c, n = 20) => new Part(new THREE.CircleGeometry(r, n), c);
export const prism = (w, h, d, c) => { const s = new THREE.Shape(); s.moveTo(-w / 2, 0); s.lineTo(w / 2, 0); s.lineTo(0, h); s.closePath(); const g = new THREE.ExtrudeGeometry(s, { depth: d, bevelEnabled: false }); g.translate(0, 0, -d / 2); return new Part(g, c); };
export const slab = (pts, d, c, bevel = 0) => { const s = new THREE.Shape(pts.map((p) => new THREE.Vector2(p[0], p[1]))); const g = new THREE.ExtrudeGeometry(s, { depth: d, bevelEnabled: !!bevel, bevelSize: bevel, bevelThickness: bevel, bevelSegments: 2 }); g.translate(0, 0, -d / 2); return new Part(g, c); };
// сглаженные нормали для контура: одинаковые точки получают общую нормаль, контур не рвётся на углах
const hull = (g) => { const p = g.attributes.position, n = g.attributes.normal, m = new Map(), o = new Float32Array(p.count * 3), k = (i) => `${Math.round(p.getX(i) * 500)},${Math.round(p.getY(i) * 500)},${Math.round(p.getZ(i) * 500)}`;
  const ks = []; for (let i = 0; i < p.count; i++) { const q = k(i); ks.push(q); let a = m.get(q); if (!a) m.set(q, (a = [0, 0, 0])); a[0] += n.getX(i); a[1] += n.getY(i); a[2] += n.getZ(i); }
  for (let i = 0; i < p.count; i++) { const a = m.get(ks[i]), l = Math.hypot(...a) || 1; o[i * 3] = a[0] / l; o[i * 3 + 1] = a[1] / l; o[i * 3 + 2] = a[2] / l; }
  g.setAttribute("onormal", new THREE.BufferAttribute(o, 3)); return g; };
export const fuse = (...parts) => { const gs = parts.flat(9).filter(Boolean).map((q) => { let g = q.g.index ? q.g.toNonIndexed() : q.g.clone(); g.deleteAttribute("uv"); hull(g); col.set(q.c); const n = g.attributes.position.count, a = new Float32Array(n * 3); for (let i = 0; i < n; i++) { a[i * 3] = col.r; a[i * 3 + 1] = col.g; a[i * 3 + 2] = col.b; } g.setAttribute("color", new THREE.BufferAttribute(a, 3)); return g; });
  const out = mergeGeometries(gs); out.computeBoundingSphere(); return out; };
export const withHull = (g) => { if (g.index) g = g.toNonIndexed(); return hull(g); };

const ramp = new THREE.DataTexture(new Uint8Array([150, 150, 150, 255, 214, 214, 214, 255, 255, 255, 255, 255]), 3, 1); ramp.minFilter = ramp.magFilter = THREE.NearestFilter; ramp.needsUpdate = true;
// всё, что встало между камерой и героем, становится сеточкой: пальма или крыша не закрывает игру
export const SEE = { value: 0 };
const see = (s, wide) => { s.uniforms.uSee = SEE; s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\nvarying vec3 vSee;").replace("#include <project_vertex>", "#include <project_vertex>\nvSee = mvPosition.xyz;"); s.fragmentShader = s.fragmentShader.replace("#include <common>", "#include <common>\nvarying vec3 vSee; uniform float uSee;").replace("#include <clipping_planes_fragment>", "#include <clipping_planes_fragment>\nif (uSee > 0. && -vSee.z < uSee - 1.7) { float q = length(vSee.xy * vec2(1., .8)); if (q < " + (wide === 1 ? "3.4" : "1.35") + " || (q < 2.1 && mod(floor(gl_FragCoord.x * .5) + floor(gl_FragCoord.y * .5), 2.) < 1.)) discard; }"); };
export const toon = (o = {}) => { const m = new THREE.MeshToonMaterial({ gradientMap: ramp, vertexColors: true, ...o }); m.onBeforeCompile = (s) => see(s); return m; };
export const MAT = toon(), FLASH = new THREE.MeshBasicMaterial({ color: "#ffffff" });
const outlineOf = (w) => { const m = new THREE.MeshBasicMaterial({ color: INK, side: THREE.BackSide }); m.onBeforeCompile = (s) => { s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\nattribute vec3 onormal;").replace("#include <begin_vertex>", `vec3 transformed = position + onormal * ${w.toFixed(3)};`); see(s, 1); }; m.customProgramCacheKey = () => "ol" + w; return m; };
export const LINE = outlineOf(0.04), LINE2 = outlineOf(0.07), LINE3 = outlineOf(0.1);
export const mesh = (g, mat = MAT, line = LINE, shadow = true) => { const m = new THREE.Mesh(g, mat); m.castShadow = shadow; if (line) { const o = new THREE.Mesh(g, line); o.userData.line = 1; m.add(o); } return m; };
export const canvasTex = (w, h, draw) => { const c = document.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d"), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t; };
export const FONT = '"Nunito","Montserrat","Segoe UI",system-ui,sans-serif';
