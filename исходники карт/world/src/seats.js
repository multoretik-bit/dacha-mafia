// Пассажиры: места в транспорте (водитель не считается) и посадка фигурки с поворотом
// место: [x, y, z, поворот вокруг y (0 — лицом вперёд, PI/2 — к +x), поза, наклон (минус — назад)]
const PI = Math.PI;
export const SEATS = {
  bike: [[0, 1.12, -1.06, 0, "bike", -0.24]],
  scooter: [[0, 1.12, -1.06, 0, "bike", -0.24], [0, 1.34, 0.68, 0, "sit", 0.24]],
  bigbike: [[0, 1.14, -1.08, 0, "bike", -0.22]],
  grab: [[0, 1.8, -1.08, PI, "sit"]],
  saleng: [[-0.55, 1.12, -1.06, 0, "bike", -0.24], [0.66, 0.96, 0.9, 0, "sit", 0.38], [1.44, 0.84, 0.3, PI / 2, "sit"]],
  tuktuk: [[0, 1.06, -0.74, 0, "sit", -0.14], [0.7, 0.5, -1.42, 0, "stand", -0.26], [-0.7, 0.5, -1.42, 0, "stand", -0.26]],
  buggy: [[0, 1.3, -1.18, 0, "sit", -0.16]],
  sport: [[0, 1.2, -1.38, 0, "sit", -0.08]],
  pickup: [[0.65, 1.15, -1.38, 0, "sit"], [-0.65, 1.15, -1.38, 0, "sit"], [0.7, 2.76, -0.15, 0, "sit"], [-0.7, 2.76, -0.15, 0, "sit"], [0, 1.48, -1.99, PI, "sit", 0.16]],
  songthaew: [[0, 1.12, -1.62, PI, "sit"], [0.7, 0.64, -2.55, 0, "stand", -0.24], [-0.7, 0.64, -2.55, 0, "stand", -0.24], [0.7, 3.22, 0.1, 0, "sit"], [-0.7, 3.22, 0.1, 0, "sit"], [0.7, 3.22, -0.98, 0, "sit"], [-0.7, 3.22, -0.98, 0, "sit"], [0, 3.28, -1.95, 0, "sit"]],
  boat: [[0, 0.42, -0.2, 0, "sit"], [0, 0.95, 2.02, 0, "sit"], [0.69, 2.36, 0.88, 0, "sit"], [-0.69, 2.36, 0.88, 0, "sit"], [0.69, 2.36, -0.2, 0, "sit"], [-0.69, 2.36, -0.2, 0, "sit"]],
  tank: [[1.12, 1.33, 0.8, 0, "sit"], [-1.12, 1.33, 0.8, 0, "sit"], [0, 1.66, -1.5, PI, "sit"]],
  plane: [[0, 1.8, -1.55, 0, "bike"], [1.35, 2.92, 0.45, 0, "sit"], [-1.35, 2.92, 0.45, 0, "sit"]],
  ufo: [[1.8, 1.02, 0, PI / 2, "sit"], [-1.8, 1.02, 0, -PI / 2, "sit"]],
  flam: [[0.95, 1.04, 0.75, 0.5, "sit"], [-0.95, 1.04, 0.75, -0.5, "sit"], [0, 1.12, -1.25, 0, "sit", -0.14]],
  tub: [[0, 0.64, 0.64, PI, "sit"]],
  trol: [[0, 1.38, -1.4, 0, "bike"]],
  jetski: [[0, 1.12, -1.08, 0, "bike", -0.1]],
  swan: [[0.36, 0.66, -0.42, 0, "sit"]],
  sofa: [[1.02, 1.18, 0.05, 0, "sit"], [-1.02, 1.18, 0.05, 0, "sit"], [0, 1.86, -0.62, 0, "sit"]],
  wc: [[0, 2.42, -0.86, 0, "sit"]],
  ...Object.fromEntries(["monkey", "click", "osa", "pcx"].map((k) => [k, [[0, 1.12, -0.98, 0, "bike", -0.2]]])),
  cross: [[0, 1.2, -0.98, 0, "bike", -0.2]], cafe: [[0, 1.14, -0.96, 0, "bike", -0.2]], chop: [[0, 1.06, -0.86, 0, "bike", -0.12]], samurai: [[0, 1.24, -0.94, 0, "bike", 0.05]], cyber: [[0, 1.14, -0.98, 0, "bike", -0.15]],
  quad: [[0, 1.16, -0.96, 0, "bike", -0.15]],
  golf: [[0.38, 1.22, -0.36, 0, "sit"], [0.36, 2.98, -0.2, 0, "sit"], [-0.36, 2.98, -0.2, 0, "sit"]],
};
// руки и ноги пассажира: водитель держит руль, а гость — колени, спину водителя или поручень
const LIMB = {
  sit: (d) => { const k = Math.sin(d.t * 1.7) * 0.05; d.armL.rotation.set(-0.72 + k, 0, 0.16); d.armR.rotation.set(-0.72 - k, 0, -0.16); },
  stand: (d) => { d.hip.rotation.set(0.05, 0, Math.sin(d.t * 1.9) * 0.03); d.legL.rotation.x = 0.06; d.legR.rotation.x = -0.06; d.armL.rotation.set(-1.75, 0, -0.1); d.armR.rotation.set(-1.75, 0, 0.1); },
};
// Сажает фигурку на место. Корень фигурки стоит там же и повёрнут так же, как корень машины. Вызвать один раз (повтор с тем же местом бесплатен); снимает doll.sit(null) или любой другой doll.sit(...)
export function seatDoll(d, pose, seat) {
  if (!seat) return d.sit(null);
  const p = seat[4] || pose || "sit"; if (d.onSeat === seat && d.seatPose === p) return;
  if (d.onSeat) d.sit(null);
  const s = d.root.scale.x || 1, up = p === "stand" ? 0 : 0.62, extra = d.extra, had = Object.hasOwn(d, "extra");
  // update() каждый кадр переписывает hip, поэтому поворот живёт в отдельном узле между root и hip
  const v = d.hip.clone(false); v.position.set(seat[0] / s, seat[1] / s - up, seat[2] / s); v.scale.setScalar(1); v.rotation.set(seat[5] || 0, seat[3] || 0, 0, "YXZ");
  d.sit(p === "bike" ? "bike" : "sit", [0, 0.62, 0]); d.root.add(v); v.add(d.hip); d.onSeat = seat; d.seatPose = p;
  const limb = LIMB[p]; if (limb) d.extra = (q, dt) => { extra?.call(d, q, dt); limb(d); };
  d.sit = (a, b) => { delete d.sit; d.root.add(d.hip); d.root.remove(v); d.onSeat = d.seatPose = null; if (had) d.extra = extra; else delete d.extra; d.sit(a, b); };
}
