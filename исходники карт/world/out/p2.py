import io
def P(f,L):
    s=io.open("src/"+f,encoding="utf8").read()
    for a,b in L: assert s.count(a)==1,(f,s.count(a),a[:70]); s=s.replace(a,b)
    io.open("src/"+f,"w",encoding="utf8",newline="\n").write(s)
P("kit.js",[
("export const toon = (o = {}) => new THREE.MeshToonMaterial({ gradientMap: ramp, vertexColors: true, ...o });",
"""// всё, что встало между камерой и героем, становится сеточкой: пальма или крыша не закрывает игру
export const SEE = { value: 0 };
const see = (s) => { s.uniforms.uSee = SEE; s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\\nvarying vec3 vSee;").replace("#include <project_vertex>", "#include <project_vertex>\\nvSee = mvPosition.xyz;"); s.fragmentShader = s.fragmentShader.replace("#include <common>", "#include <common>\\nvarying vec3 vSee; uniform float uSee;").replace("#include <clipping_planes_fragment>", "#include <clipping_planes_fragment>\\nif (uSee > 0. && -vSee.z < uSee - 1.7) { float q = length(vSee.xy * vec2(1., .8)); if (q < 1.35 || (q < 2.1 && mod(floor(gl_FragCoord.x * .5) + floor(gl_FragCoord.y * .5), 2.) < 1.)) discard; }"); };
export const toon = (o = {}) => { const m = new THREE.MeshToonMaterial({ gradientMap: ramp, vertexColors: true, ...o }); m.onBeforeCompile = see; return m; };"""),
('position + onormal * ${w.toFixed(3)};`); };','position + onormal * ${w.toFixed(3)};`); see(s); };')])
P("css.js",[(".dw-bar{width:118px",".dw-bar{display:block;width:118px"),(".dw-zn{position:absolute;left:0;right:0",".dw-zn{position:absolute;left:12px;right:76px"),(".dw-zn b{display:block;font-size:34px",".dw-zn b{display:block;font-size:31px"),
(".dw-mt b{display:block;font-size:30px",".dw-mt b{display:block;font-size:25px"),
(".dw-mp button:before{content:\"\";display:block;width:17px;height:17px;border-radius:50%;background:#A9B6E6;border:3px solid var(--ink);margin:0 auto 3px;",".dw-mp button{width:24px;height:24px}.dw-mp button span{position:absolute;top:6px;left:25px}.dw-mp button.lf span{left:auto;right:25px}.dw-mp button.dn span{left:50%;top:25px;transform:translateX(-50%)}.dw-mp button:before{content:\"\";display:block;width:18px;height:18px;border-radius:50%;background:#A9B6E6;border:3px solid var(--ink);margin:0;"),
(".dw-hud.off{opacity:0}",".dw-hud.off{opacity:0}.dw-hud.fight .dw-tr{display:none}.dw-hud.fight .dw-bs,.dw-hud.fight .dw-cm{top:calc(92px + var(--st));left:12px;transform:none}")])
P("char.js",[("const cap = dome(0.6, c, 0.5).sc(1.06, 0.98, 1.05)","const cap = dome(L.hat ? 0.585 : 0.6, c, 0.5).sc(1.06, L.hat ? 0.86 : 0.98, 1.05)"),
("[cyl(0.5, 0.6, 0.42, c, 16).at(0, 0.38, 0)","[cyl(0.5, 0.62, 0.56, c, 16).at(0, 0.43, 0)"),
("[-1, 1].map((q) => caps(0.04, 0.13, c).rot(0, 0, 1.57 + q * 0.18).at(q * 0.23, 0.28, 0.51))","[2, 3, 1].includes(L.hat) ? null : [-1, 1].map((q) => caps(0.04, 0.13, c).rot(0, 0, 1.57 + q * 0.18).at(q * 0.23, 0.28, 0.51))"),
("cyl(0.42, 0.58, 0.42, \"#F3CF74\", 14).at(0, 0.4, 0)","cyl(0.46, 0.6, 0.52, \"#F3CF74\", 14).at(0, 0.45, 0)")])
P("models.js",[('box(0.62, 0.36, 0.2, GOLD).at(0, 3.02, 0.05), ball(0.11, WHITE, 6).at(-0.18, 2.8, 0.12), ball(0.11, WHITE, 6).at(0.18, 2.8, 0.12)','box(0.72, 0.42, 0.24, GOLD).at(0, 3.05, 0), [-0.2, 0.2].map((x) => cyl(0.12, 0.12, 0.3, WHITE, 10).rot(Math.PI / 2, 0, 0).at(x, 2.8, 0))')])
P("map.js",[(' for (const P of PATHS) line(P, 0.45, "#FFD85E", [2.4, 2.2]);',''),
("else if (d < 9 + n * 5) q = d < 2.4 ? SAND2 : SAND; else { q = h > 14 + n * 6 ? G3 : n > 0.56 ? G2 : G1; if (h > 25 + n * 7) q = ROCK; }","else { const gr = mix(mix(G1, G2, smooth(0.5, 0.6, n)), G3, smooth(13, 16, h - n * 6)); q = mix(mix(SAND2, SAND, smooth(1.8, 3, d)), h > 24 ? mix(gr, ROCK, smooth(24, 26, h - n * 7)) : gr, smooth(-0.8, 0.8, d - 9 - n * 5)); }")])
P("world.js",[("vec3 asp = mix(vec3(.153,.195,.392), diffuseColor.rgb, smoothstep(.45,.3,r)*step(.25, diffuseColor.r));","vec3 asp = vec3(.153,.195,.392);"),
("import { THREE, clamp,","import { SEE, THREE, clamp,"),
("ir.render(is, ic); is.remove(m);","const sv = SEE.value; SEE.value = 0; ir.render(is, ic); SEE.value = sv; is.remove(m);"),
("&& !hits(x, z, 1.4)) { bx","&& !hits(x, z, 3.2)) { bx")])
P("game.js",[("import { THREE, clamp,","import { SEE, THREE, clamp,"),
("if (this.view) { const v","SEE.value = 0; if (this.view) { const v"),
("const cp = Math.cos(this.pitch), sx = Math.sin(this.yaw) * cp, sz = Math.cos(this.yaw) * cp; let x = this.fx + sx * this.fd, z = this.fz + sz * this.fd, y = this.fy + 1.6 + Math.sin(this.pitch) * this.fd; if (this.scene === \"world\") { const q =",
"const at = (p) => { const cp = Math.cos(p); return [this.fx + Math.sin(this.yaw) * cp * this.fd, this.fy + 1.6 + Math.sin(p) * this.fd, this.fz + Math.cos(this.yaw) * cp * this.fd]; }; if (this.scene === \"world\" && (this.ct = (this.ct || 0) - dt) < 0) { this.ct = 0.12; let up = 0; for (; up < 0.7; up += 0.18) { if (camClear(this.fx, this.fy + 1.9, this.fz, ...at(Math.min(1.25, this.pitch + up))) > 0.95) break; } this.upT = up; } if (this.scene !== \"world\") this.upT = 0; this.up = lerp(this.up || 0, this.upT || 0, Math.min(1, dt * 4)); let [x, y, z] = at(Math.min(1.25, this.pitch + this.up)); if (this.scene === \"world\") { const q ="),
("C.updateMatrixWorld(); this.cx = this.cy = this.cz = undefined; }","C.updateMatrixWorld(); SEE.value = C.position.distanceTo(this._sv ??= new THREE.Vector3()) * 0 + Math.hypot(x - this.fx, y - this.fy - 1.75, z - this.fz); this.cx = this.cy = this.cz = undefined; }"),
("r: first ? 0 : Math.PI, vx: 0, vz: 0 }); this.yaw = 0;","r: first ? 0 : Math.PI, vx: 0, vz: 0 }); this.yaw = first ? Math.PI : 0;")])
P("ui.js",[("const G = (v) => { v /= 255; return 255 * (v <= 0.0031308 ? v * 12.92 : 1.055 * Math.pow(v, 1 / 2.4) - 0.055); }; ",""),("im.data[q + k] = G(px[p + k])","im.data[q + k] = px[p + k]"),
("a = r.getClearAlpha(); r.setRenderTarget(rt)","a = r.getClearAlpha(), sv = SEE.value; SEE.value = 0; r.setRenderTarget(rt)"),("r.setRenderTarget(null); r.setClearAlpha(a);","r.setRenderTarget(null); r.setClearAlpha(a); SEE.value = sv;"),
("import { clamp, INK,","import { SEE, clamp, INK,"),
('"Нажми на жёлтую точку, где уже был"','"Жёлтые точки уже открыты, нажми на любую"'),('"Сначала доберись туда сам"','"Сначала доберись туда своим ходом"'),('"Ещё не заходил на остров"','"Пока не на острове"'),('"Собирай вещи из того, что нашёл"','"Делай вещи из того, что найдётся на острове"'),
("m.style.width = Math.min(this.root.clientWidth - 32, (vh * cw) / chh, 430) + \"px\";","m.style.width = Math.min(this.root.clientWidth - 32, 400) + \"px\";"),
("t.append(p.name); at(t, p.x, p.z);","t.append(el(`<span>${p.name}</span>`)); if ([\"kata\", \"karon\", \"patong\", \"bangtao\", \"naiharn\", \"view\", \"airport\"].includes(p.id)) t.classList.add(\"lf\"); if ([\"old\", \"promthep\"].includes(p.id)) t.classList.add(\"dn\"); at(t, p.x, p.z);"),
("b.querySelector(\"[data-home]\")?.","{ const y = g.scene === \"world\" ? g.P.z : POI.home.z; b.scrollTop = ((y - B.z0 - cut) / chh) * m.clientHeight - b.clientHeight * 0.55; } b.querySelector(\"[data-home]\")?."),
("c.fillStyle = BLUE; c.beginPath(); c.arc(96 + (P.x - 4000) * 3.9","c.save(); c.translate(96, 96 + 13.4 * 3.9); c.rotate(Math.PI / 4); c.fillStyle = \"#FF4B55\"; c.strokeStyle = \"#fff\"; c.lineWidth = 3; c.fillRect(-8, -8, 16, 16); c.strokeRect(-8, -8, 16, 16); c.restore(); c.fillStyle = BLUE; c.beginPath(); c.arc(96 + (P.x - 4000) * 3.9"),
("boss(e) { if (!this.bs) return;","boss(e) { if (!this.bs) return; this.bsOn = !!e; this.hud.classList.toggle(\"fight\", !!(e || this.g.camp));"),
("camp(k, left) { if (!this.cm) return;","camp(k, left) { if (!this.cm) return; this.hud.classList.toggle(\"fight\", !!(k || this.bsOn));"),
('.replace("К нему", "Подойти").replace("Только что зашёл", "Только что на острове")',''),(">К нему<",">Подойти<"),('"Только что зашёл"','"Только что на острове"'),
])
